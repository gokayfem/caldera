"""Compile one material per GPU program and write repeatable PBR maps. OpenGL tangent convention."""

import os, sys, json, time
from pathlib import Path
import numpy as np, cv2 as cv, moderngl as gl
from concurrent.futures import ThreadPoolExecutor

S = Path(__file__).resolve().parent
ROOT = S.parent
cv.setNumThreads(3)
N = int(os.getenv("SIZE", "2048"))
out = ROOT / ("materials" if N == 2048 else "draft")
out.mkdir(exist_ok=True)
cat = json.loads((ROOT / "source/catalog.json").read_text())


def read(f):
    return (S / f).read_text()


forms = {
    v.splitlines()[0]: v.split("\n", 1)[1]
    for v in read("forms.glsl").split("// @surface ")[1:]
}
common = "#version 330\nconst float TAU=6.283185307179586;\n" + "".join(
    read(x + ".glsl") + "\n" for x in ["hash", "lattice", "color", "core"]
)
vertex = """#version 330
void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(p*2.-1.,0.,1.); }"""
entry = """
void main(){
  vec2 uv=gl_FragCoord.xy/widthPx;
  beginSurface(uv);
  Surface m=surface(uv);
  outputMaterial(m);
}"""


def write(path, name, data):
    arr = data[::-1]
    if arr.ndim == 3:
        arr = arr[:, :, ::-1]
    assert cv.imwrite(str(path / (name + ".png")), arr, [cv.IMWRITE_PNG_COMPRESSION, 3])


def save(path, A, B, C):
    A = np.frombuffer(A, "u1").reshape(N, N, 4)
    B = np.frombuffer(B, "f4").reshape(N, N, 2)
    C = np.frombuffer(C, "f4").reshape(N, N, 4)
    if not np.all(np.isfinite(C)) or not np.all(np.isfinite(B)):
        raise ValueError(path)
    for name, d in [
        ("BaseColor", A[:, :, :3]),
        ("Roughness", A[:, :, 3]),
        ("Height", np.rint(B[:, :, 0] * 65535).astype("uint16")),
        ("Metallic", np.rint(B[:, :, 1] * 255).astype("uint8")),
        ("Normal", np.rint(C[:, :, :3] * 65535).astype("uint16")),
        ("AO", np.rint(C[:, :, 3] * 255).astype("uint8")),
    ]:
        write(path, name, d)
    q = np.round(
        [
            B[:, :, 0].std(),
            B[:, :, 1].mean(),
            A[:, :, 3].mean() / 255,
            C[:, :, 3].mean(),
            np.mean(2 * C[:, :, 2] - 1),
        ],
        3,
    )
    print(path.name, "Hstd M R AO Nz", *q, flush=True)


def bake(ids):
    c = gl.create_standalone_context(require=330)
    print(c.info["GL_RENDERER"], N, flush=True)

    def stage(f):
        prog = c.program(vertex_shader=vertex, fragment_shader=f)
        return prog, c.vertex_array(prog, [])

    a = c.texture((N, N), 4, dtype="f1")
    b = c.texture((N, N), 2, dtype="f4")
    b.repeat_x = b.repeat_y = True
    d = c.texture((N, N), 4, dtype="f4")
    fb = c.framebuffer([a, b])
    dst = c.framebuffer([d])
    norm, ns = stage(read("relief.frag"))
    norm["field"].value = 1
    norm["pixels"].value = N
    pool = ThreadPoolExecutor(max_workers=3)
    pending = []
    for row in cat:
        if row["id"] not in ids or row["tag"] not in forms:
            continue
        path = out / row["slug"]
        path.mkdir(exist_ok=True)
        code = common + forms[row["tag"]] + entry
        (path / "material.frag").write_text(code)
        p, v = stage(code)
        arr = cv.imread(str(ROOT / "source/chips" / (row["slug"] + ".png")))
        source = c.texture(
            (arr.shape[1], arr.shape[0]), 3, arr[::-1, :, ::-1].tobytes()
        )
        source.build_mipmaps()
        source.use(0)
        if "patchRGB" in p:
            p["patchRGB"].value = 0
        p["widthPx"].value = N
        if "measured" in p:
            p["measured"].value = tuple(np.array(row["swatches"][1]) / 255.0)
        fb.use()
        v.render(vertices=3)
        b.build_mipmaps()
        b.use(1)
        norm["amplitude"].value = row["depth"]
        dst.use()
        ns.render(vertices=3)
        A = a.read()
        B = b.read()
        C = d.read()
        pending.append(pool.submit(save, path, A, B, C))
        if len(pending) > 4:
            pending.pop(0).result()
        v.release()
        p.release()
        source.release()
    for f in pending:
        f.result()
    pool.shutdown()


if __name__ == "__main__":
    bake(set(map(int, sys.argv[1:])) or set(range(1, 25)))
