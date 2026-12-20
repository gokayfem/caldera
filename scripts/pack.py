"""Build the fully offline HTML from shader textures, 3D shape and Cycles plates."""

from pathlib import Path
import os, base64, json, gzip, cv2 as cv

base = Path(__file__).resolve().parents[1]
web = base / "web"
cv.setNumThreads(3)


def b64(x):
    return base64.b64encode(x).decode("ascii")


def photo(p, w, q):
    a = cv.imread(str(p))
    assert a is not None, p
    return b64(
        cv.imencode(
            ".webp",
            cv.resize(a, (w, w), interpolation=cv.INTER_AREA),
            [cv.IMWRITE_WEBP_QUALITY, q],
        )[1]
    )


rows = json.loads((base / "source/catalog.json").read_text())
for r in rows:
    folder = base / "materials" / r["slug"]
    render = base / "renders" / (r["slug"] + ".png")
    r["maps"] = [
        photo(folder / (k + ".png"), 768, 91)
        for k in ["BaseColor", "Normal", "Height", "Roughness", "Metallic", "AO"]
    ]
    r["render"] = photo(render, 1440, 92)
    r["thumb"] = photo(render, 144, 87)
scene = (base / "example/scene.jpg").read_bytes()
data = json.dumps(
    dict(
        rows=rows,
        form=b64(
            gzip.compress((web / "shape.bin").read_bytes(), compresslevel=5, mtime=0)
        ),
        scene=b64(scene),
    ),
    separators=(",", ":"),
)
app = (web / "app.js").read_text().replace("</script", "<\\/script")
page = (
    (web / "frame.html")
    .read_text()
    .replace("__APP__", app)
    .replace("__STYLES__", (web / "studio.css").read_text())
    .replace("__LICENSE__", (web / "three-LICENSE").read_text())
    .replace("__DATA__", data)
)
(base / "Caldera.html").write_text(page)
print("Standalone viewer %.1f MB" % (len(page) * 1e-6))
