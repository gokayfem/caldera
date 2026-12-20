"""Channel layout, bit depth and opposite-edge continuity audit. Run after bake.py."""

import numpy as np, cv2 as cv, json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
rows = json.loads((root / "source/catalog.json").read_text())
maps = ["BaseColor", "Normal", "Height", "Roughness", "Metallic", "AO"]
out = {}
for m in rows:
    results = {}
    path = root / "materials" / m["slug"]
    assert (path / "material.frag").exists()
    for key in maps:
        a = cv.imread(str(path / (key + ".png")), cv.IMREAD_UNCHANGED)
        assert a is not None and a.shape == (
            (2048, 2048, 3) if key in maps[:2] else (2048, 2048)
        )
        assert a.dtype == (np.uint16 if key in ["Height", "Normal"] else np.uint8)
        f = a.astype("f") / np.iinfo(a.dtype).max
        metrics = []
        for j in [0, 1]:
            z = np.swapaxes(f, j, 0)
            edge = np.abs(z[0] - z[-1]).mean()
            steps = np.abs(z[1::2] - z[0::2]).mean(tuple(range(1, z.ndim)))
            metrics.append(float(edge / (np.mean(steps) + 1e-7)))
        if key == "Normal":
            assert np.max(abs(np.sum((2 * f - 1) ** 2, axis=2) - 1.0)) < 0.00012
        results[key] = [round(t, 3) for t in metrics]
    out[m["slug"]] = results
    print(m["slug"], max((max(v), k) for k, v in results.items()), flush=True)
(root / "inspection.json").write_text(json.dumps(out, indent=1))
