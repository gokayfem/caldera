"""Calibration form with two rebated meridians, five test wells and a turned foot."""

import numpy as np, os
from pathlib import Path

root = Path(__file__).resolve().parents[1]
for folder in ("cache", "web"):
    (root / folder).mkdir(exist_ok=True)


def mesh(hi):
    vertices = []
    tex = []
    faces = []
    base = 0

    def ring(r, z, s, typ):
        nonlocal base
        t = np.linspace(-np.pi, np.pi, s + 1)[None, :]
        x = r * np.sin(t)
        y = -r * np.cos(t)
        zz = np.broadcast_to(z, x.shape)
        if typ == "ball":
            # Shortest geodesic to each calibration dimple.
            for i, (az, el, radius) in enumerate(
                [
                    (0.22, 0.47, 0.105),
                    (0.451, 0.47, 0.073),
                    (0.625, 0.47, 0.051),
                    (0.758, 0.47, 0.034),
                    (0.861, 0.47, 0.021),
                ]
            ):
                d = 1.0 - (
                    x * np.cos(el) * np.sin(az)
                    - y * np.cos(az) * np.cos(el)
                    + zz * np.sin(el)
                )
                b = np.clip(1.0 - d / (1.0 - np.cos(radius)), 0.0, 1.0)
                rr = 1.0 - radius * 0.5 * (b * b * (2.0 - b))
                x = x * rr
                y = y * rr
                zz = zz * rr
            a = -0.48
            b = 0.315
            side = y * np.cos(b) - zz * np.sin(b)
            vertical = y * np.sin(b) + zz * np.cos(b)
            X = x * np.cos(a) + vertical * np.sin(a)
            Z = vertical * np.cos(a) - x * np.sin(a)
            pos = np.stack((X, side, Z + 1.219), -1)
            lat = np.arctan2(z, r)
            u = np.broadcast_to(0.5 + t / (2 * np.pi) * 3, x.shape)
            v = np.broadcast_to(0.5 + lat / (2 * np.pi) * 3, x.shape)
            u = np.where(lat > 0.882, 0.5 + x * 0.485, u)
            v = np.where(lat > 0.882, 0.5 + y * 0.485, v)
        else:
            pos = np.stack((x, y, zz), -1)
            dr = np.gradient(r[:, 0])
            dz = np.gradient(z[:, 0])
            u = np.broadcast_to(0.5 + t / (2 * np.pi) * 3, x.shape)
            v = np.broadcast_to(
                0.52 + 0.6 * (np.cumsum(np.hypot(dr, dz))[:, None] - 0.5), x.shape
            )
            top = (z > 0.259) & (r <= 0.865)
            u = np.where(top, 0.5 + 0.525 * x, u)
            v = np.where(top, 0.5 + 0.525 * y, v)
        ind = np.arange(x.size, dtype="i4").reshape(x.shape)[:-1, :-1].ravel() + base
        faces.append(np.stack([ind, ind + 1, ind + s + 2, ind + s + 1], 1))
        vertices.append(pos.reshape(-1, 3))
        tex.append(np.stack((u, v), 2).reshape(-1, 2))
        base += x.size

    def meridian(a):
        # bias the sampling toward the thin witness rings and broad channel
        blend = lambda t: np.clip(t, 0, 1) ** 2 * (3.0 - 2.0 * np.clip(t, 0, 1))
        r = np.ones_like(a)
        for k, w, h, b in [
            (0.119, 0.037, 0.048, 0.012),
            (0.046, 0.006, 0.012, 0.0055),
            (0.879, 0.023, 0.036, 0.011),
            (0.815, 0.006, 0.010, 0.005),
        ]:
            r -= h * blend((w + b - abs(a - k)) / (b * 2.0))
        return r

    n = 2 if hi else 1
    vals = np.unique(
        np.round(
            np.r_[
                np.linspace(-1.36, 1.57069, 180 * n),
                np.linspace(0.029, 0.179, 56 * n),
                np.linspace(0.794, 0.928, 53 * n),
                np.linspace(0.336, 0.601, 55 * n),
            ],
            6,
        )
    )
    a = vals[:, None]
    r = meridian(a)
    ring(np.cos(a) * r, np.sin(a) * r, 384 * n, "ball")
    profile = np.array(
        [
            [0.001, 0.004],
            [0.748, 0.004],
            [0.767, 0.007],
            [0.776, 0.017],
            [0.776, 0.035],
            [0.782, 0.04],
            [0.889, 0.04],
            [0.902, 0.044],
            [0.913, 0.052],
            [0.919, 0.064],
            [0.92, 0.077],
            [0.92, 0.095],
            [0.916, 0.101],
            [0.894, 0.106],
            [0.893, 0.116],
            [0.918, 0.119],
            [0.921, 0.126],
            [0.921, 0.173],
            [0.918, 0.193],
            [0.91, 0.207],
            [0.89, 0.226],
            [0.858, 0.247],
            [0.838, 0.255],
            [0.811, 0.259],
            [0.779, 0.259],
            [0.77, 0.249],
            [0.765, 0.237],
            [0.75, 0.237],
            [0.747, 0.25],
            [0.735, 0.261],
            [0.707, 0.26],
            [0.56, 0.263],
            [0.542, 0.268],
            [0.531, 0.278],
            [0.525, 0.296],
            [0.503, 0.326],
            [0.475, 0.342],
            [0.412, 0.351],
            [0.25, 0.351],
            [0.001, 0.351],
        ]
    )
    ring(profile[:, 0:1], profile[:, 1:2], 256 * n, "base")
    v = np.concatenate(vertices).astype("f4")
    f = np.concatenate(faces)
    uv = np.concatenate(tex).astype("f4")
    # Bake a separate UV per loop at the hidden boundaries on the cap and foot.
    corners = uv[f].copy()
    jumps = np.ptp(corners, axis=1).max(1) > 0.13
    for j in np.flatnonzero(jumps):
        corners[j, 2:] = corners[j, [1, 0]] + [0.0, 0.004]
    return v, f, corners, uv


for hi in (False, True):
    v, f, uv, vertsuv = mesh(hi)
    np.savez(
        root / "cache" / ("form-hi.npz" if hi else "form.npz"),
        vertices=v,
        faces=f,
        uv=uv,
    )
    if not hi:
        # Per-vertex normals averaged on the duplicated texture seam
        a, b, c, d = v[f].transpose(1, 0, 2)
        normal = np.cross(c - a, d - b)
        normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1.0e-14)
        _, ind, inverse = np.unique(
            np.round(v, 5), axis=0, return_index=True, return_inverse=True
        )
        smooth = np.zeros_like(v)
        np.add.at(smooth, inverse[f.ravel()], np.repeat(normal, 4, axis=0))
        N = smooth[inverse]
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1.0e-12)
        # Split texture seams when a face requests a different limit
        mismatch = np.any(abs(uv - vertsuv[f]) > 1e-6, 2)
        indices = f.copy()
        extras = f[mismatch]
        indices[mismatch] = np.arange(len(extras)) + len(v)
        pack = np.column_stack(
            [
                np.vstack([v, v[extras]]),
                np.vstack([N, N[extras]]),
                np.vstack([vertsuv, uv[mismatch]]),
            ]
        )
        tri = indices[:, [0, 1, 2, 0, 2, 3]].astype("<u4")
        with open(root / "web/shape.bin", "wb") as h:
            h.write(np.array([len(pack), tri.size], "<u4").tobytes())
            h.write(pack.astype("<f4").tobytes())
            h.write(tri.tobytes())
    print(hi, v.shape, f.shape)
