"""Extract reference texels in native resolution. No material model calls."""

import subprocess as sp, json
from pathlib import Path
import numpy as np, cv2 as cv

root = Path(__file__).resolve().parents[1]
(root / "source/chips").mkdir(exist_ok=True, parents=True)


def atlas():
    entries = []
    for i, line in enumerate((root / "scripts/atlas.txt").read_text().splitlines(), 1):
        name, kind, loc, repeat, depth, note, tag = line.split("|")
        x, y, w, h = map(int, loc.split())
        r = 10880 / 1920
        roi = [
            round((x - w / 2) * r),
            round((y - h / 2) * r),
            round(w * r),
            round(h * r),
        ]
        entries.append(
            dict(
                id=i,
                slug=f"{i:02d}-{tag}",
                name=name,
                kind=kind,
                region=roi,
                center=[x, y],
                repeat=float(repeat),
                depth=float(depth),
                note=note,
                tag=tag,
            )
        )
    return entries


if __name__ == "__main__":
    entries = atlas()
    tags = [f"t{d['id']}" for d in entries]
    ops = "[0:v]split=" + str(len(tags)) + "".join("[" + t + "]" for t in tags)
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-i",
        str(root / "source/Caldera.png"),
        "-filter_complex",
    ]
    for d, t in zip(entries, tags):
        x, y, w, h = d["region"]
        ops += f";[{t}]crop={w}:{h}:{x}:{y}[out{t}]"
    cmd.append(ops)
    for d, t in zip(entries, tags):
        cmd += [
            "-map",
            f"[out{t}]",
            "-threads",
            "1",
            "-frames:v",
            "1",
            str(root / "source/chips" / (d["slug"] + ".png")),
        ]
    sp.run(cmd, check=True)
    for d in entries:
        p = cv.imread(str(root / "source/chips" / (d["slug"] + ".png")))
        colors = (
            np.percentile(p[:, :, ::-1].reshape(-1, 3), [10, 50, 90], axis=0)
            .round()
            .astype(int)
        )
        d["swatches"] = colors.tolist()
        print(d["slug"], *["#%02x%02x%02x" % tuple(a) for a in colors])
    (root / "source/catalog.json").write_text(
        json.dumps(entries, indent=2, ensure_ascii=False)
    )
