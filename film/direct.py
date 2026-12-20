"""Caldera release film. Real-time OpenGL composition and physically shaded geometry."""

import os, sys, math, subprocess as sp, json, time
from pathlib import Path
from functools import lru_cache
import numpy as np, cv2 as cv, moderngl as gl
from PIL import Image, ImageDraw, ImageFont

cv.setNumThreads(2)
D = Path(__file__).resolve().parent
R = D.parent
os.chdir(R)
Path("cache").mkdir(exist_ok=True)
Path("qa").mkdir(exist_ok=True)
env = os.environ
S = float(env.get("RES", "1"))
W, H = int(S * 1920), int(S * 1080)
fps = int(env.get("FPS", "30"))
duration = 36
rows = json.loads(Path("source/catalog.json").read_text())
ctx = gl.create_standalone_context(require=330)
resolved = ctx.texture((W, H), 4)
dst = ctx.framebuffer([resolved])
accum = ctx.framebuffer([ctx.texture((W, H), 4, dtype="f2")])
fbo = ctx.simple_framebuffer((W, H), components=4, samples=int(env.get("AA", "2")))
fbo.use()
ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
ctx.front_face = "cw"


def program(name):
    return ctx.program(
        vertex_shader=(D / (name + ".vert")).read_text(),
        fragment_shader=(D / (name + ".frag")).read_text(),
    )


quad = program("quad")
qmesh = ctx.vertex_array(quad, [])
form = program("form")
binary = Path("web/shape.bin").read_bytes()
N, F = np.frombuffer(binary, "<u4", count=2)
verts = ctx.buffer(binary[8 : 8 + int(N) * 32])
faces = ctx.buffer(binary[8 + int(N) * 32 :])
mesh = ctx.vertex_array(form, [(verts, "3f 3f 2f", "P", "N", "T")], index_buffer=faces)
del binary


def read(p, width=0, flip=False):
    img = cv.imread(str(p))
    assert img is not None, p
    if width and width < img.shape[1]:
        img = cv.resize(
            img,
            (width, round(width * img.shape[0] / img.shape[1])),
            interpolation=cv.INTER_AREA,
        )
    if flip:
        img = img[::-1]
    tex = ctx.texture((img.shape[1], img.shape[0]), 3, img[:, :, ::-1].tobytes())
    tex.build_mipmaps()
    tex.anisotropy = 4.0
    tex.repeat_x = tex.repeat_y = flip
    return tex


if not Path("cache/scene.jpg").exists():
    if Path("source/Caldera.png").exists():
        sp.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                "source/Caldera.png",
                "-vf",
                "scale=6400:-2:flags=lanczos",
                "-q:v",
                "1",
                "cache/scene.jpg",
            ],
            check=True,
        )
scene = read(
    "cache/scene.jpg" if Path("cache/scene.jpg").exists() else "example/scene.jpg"
)
white = (1.0, 1.0, 1.0)
cream = (0.987, 0.965, 0.923)
gold = (0.892, 0.755, 0.569)
ink = (0.039, 0.043, 0.047)


def draw(
    x,
    y,
    w,
    h,
    color=cream,
    a=1.0,
    mode=0,
    tex=None,
    src=(0.0, 0.0, 1.0, 1.0),
    feather=0.0,
):
    if a <= 0 or w <= 0 or h <= 0:
        return
    ctx.enable_only(gl.BLEND)
    quad["frame"].value = (x, y, w, h)
    quad["mode"].value = mode
    quad["source"].value = src
    quad["tint"].value = (*color, a)
    quad["feather"].value = feather
    (tex or scene).use(0)
    qmesh.render(gl.TRIANGLE_STRIP, vertices=4)


def photo(tex, x, y, w, h, a=1.0, src=(0.0, 0.0, 1.0, 1.0), feather=0.0):
    draw(x, y, w, h, white, a, 1, tex, src, feather)


def dark(alpha):
    draw(0, 0, 1920, 1080, (0.013, 0.017, 0.019), alpha)


def vignette(a):
    draw(0, 0, 1920, 1080, (0.016, 0.02, 0.02), a, 6)


def sat(x):
    return max(0.0, min(1.0, x))


def smooth(t, a, b):
    k = sat((t - a) / (b - a))
    return k * k * (3.0 - 2.0 * k)


def cubic(t, a, b):
    k = sat((t - a) / (b - a))
    return 4 * k**3 if k < 0.5 else 1.0 - 4 * (1.0 - k) ** 3


def out(t, a, b):
    return 1.0 - (1.0 - sat((t - a) / (b - a))) ** 3


def lerp(a, b, t):
    return a + (b - a) * t


def scale(x, y, w, h, p):
    return x - w * p / 2, y - h * p / 2, w * p, h * p


def dot(x, y, r, a, col=cream, mode=3):
    draw(x - r, y - r, 2 * r, 2 * r, col, a, mode)


def bracket(x, y, w, h, a, size=18.0, weight=2.5):
    if a <= 0:
        return
    u = min(size, w * 0.3, h * 0.3)
    for i in [0, 1]:
        for j in [0, 1]:
            draw(
                x - w * 0.5 + i * (w - u),
                y - h * 0.5 + j * (h - weight),
                u,
                weight,
                cream,
                a,
            )
            draw(
                x - w * 0.5 + i * (w - weight),
                y - h * 0.5 + j * (h - u),
                weight,
                u,
                cream,
                a,
            )


def fontPath(style):
    if style == "serif":
        return env.get("SERIF", "/System/Library/Fonts/Supplemental/Baskerville.ttc")
    return env.get("MONO", "/System/Library/Fonts/Menlo.ttc")


@lru_cache(None)
def textPlate(s, size, style, track):
    font = ImageFont.truetype(fontPath(style), round(size * 2.0))
    width = round(font.getlength(s)) + 12 + round((len(s) - 1) * track * 2)
    height = round(size * 3.4)
    plate = Image.new("L", (width, height))
    pen = ImageDraw.Draw(plate)
    y = round(height * 0.5)
    if track == 0:
        pen.text((6, y), s, font=font, fill=255, anchor="lm")
    else:
        x = 6
        for ch in s:
            pen.text((x, y), ch, font=font, fill=255, anchor="lm")
            x += font.getlength(ch) + 2 * track
    tex = ctx.texture(plate.size, 1, plate.tobytes())
    tex.build_mipmaps()
    tex.repeat_x = tex.repeat_y = False
    return tex, width / 2, height / 2


def label(
    s, x, y, size, a=1.0, style="mono", track=0.0, col=cream, center=False, zoom=1.0
):
    if a < 0.002:
        return
    tex, w, h = textPlate(s, size, style, track)
    w *= zoom
    h *= zoom
    draw(x - (w / 2 if center else 3), y - h / 2, w, h, col, a, 2, tex)


def shot(z, cx=960.0, cy=540.0, frame=(0.0, 0.0, 1920.0, 1080.0), alpha=1.0):
    l = max(0.0, min(1920.0 - 1920.0 / z, cx - 960.0 / z))
    t = max(0.0, min(1080.0 - 1080.0 / z, cy - 540.0 / z))
    x, y, w, h = frame
    photo(scene, x, y, w, h, alpha, (l / 1920, t / 1080, 1 / z, 1 / z))
    return lambda X, Y: (x + (X - l) * z * w / 1920, y + (Y - t) * z * h / 1080)


keys = ["BaseColor", "Normal", "Height", "Roughness", "Metallic", "AO"]
programNames = ["albedo", "normalMap", "heightMap", "roughMap", "metalMap", "aoMap"]
active = 0
maps = []


def load(k):
    global active, maps
    if k == active:
        return
    for t in maps:
        t.release()
    active = k
    maps = (
        [
            read(Path("materials") / rows[k - 1]["slug"] / (key + ".png"), 2048, True)
            for key in keys
        ]
        if k
        else []
    )


def ball(k, x, y, w, angle, sweep, passX=-2.0, ch=0):
    load(k)
    row = rows[k - 1]
    draw(x - w * 0.58, y + w * 0.301, w * 1.16, w * 0.332, (0.0, 0.0, 0.0), 0.84, 5)
    draw(x - w * 0.412, y + w * 0.38, w * 0.824, w * 0.121, (0.0, 0.0, 0.0), 0.76, 5)
    ctx.enable_only(gl.DEPTH_TEST | gl.CULL_FACE)
    for i, tex in enumerate(maps):
        tex.use(i + 1)
        form[programNames[i]].value = i + 1
    form["frame"].value = x, y, w, w
    form["dims"].value = 1920.0, 1080.0
    form["azimuth"].value = angle
    form["lightYaw"].value = sweep
    form["relief"].value = row["depth"] * 0.51
    form["coat"].value = 0.25 if k in [1, 4, 8, 10, 15, 17, 20] else 0.0
    form["sheen"].value = 0.17 if k in [11, 12, 13, 16, 18] else 0.0
    form["channel"].value = ch
    form["passX"].value = passX * S
    mesh.render()


@lru_cache(None)
def studio(i):
    return read("renders/" + rows[i - 1]["slug"] + ".png", 632)


# Neighbouring cards converge on nearby coordinates in the source photograph.
# Each value is a one-based catalogue id. Keep the full set visible on frame zero.
OPENING_GRID = (
    18,
    16,
    14,
    19,
    6,
    5,
    17,
    15,
    4,
    9,
    23,
    3,
    13,
    12,
    24,
    21,
    2,
    7,
    10,
    11,
    20,
    22,
    1,
    8,
)
assert sorted(OPENING_GRID) == list(range(1, len(rows) + 1))


def intro(t):
    # The first 2.8 seconds are an uninterrupted, edge-to-edge material plate.
    # The slow optical push is isotropic so none of the balls change aspect.
    push = 0.985 + 0.047 * smooth(t, -0.55, 3.20)
    at = shot(1.0 + 0.054 * (1.0 - smooth(t, 2.82, 4.8)), 960, 540)
    vignette(0.50)
    dark(1.0 - 0.91 * smooth(t, 2.85, 3.96) - 0.09 * smooth(t, 4.04, 4.73))
    pins = []
    for i, mid in enumerate(OPENING_GRID):
        col, row = i % 6, i // 6
        sx, sy = (col + 0.5) * 320.0, (row + 0.5) * 270.0
        tx, ty = at(*rows[mid - 1]["center"])
        # Contract before translating so adjacent samples do not cross.
        age = t - 2.80 - 0.052 * col - 0.022 * row
        shrink = smooth(age, 0.0, 0.94)
        fly = smooth(age, 0.35, 1.08)
        x, y = lerp(sx, tx, fly), lerp(sy, ty, fly)
        w = lerp(315.0, 15.0, shrink)
        h = lerp(265.0, 15.0, shrink)
        fade = smooth(age, 0.79, 0.99)
        if fade < 1.0:
            # Clamp the blank sides of each studio render to fill a 16:9 grid.
            u, v = w / h / push, 1.0 / push
            crop = (0.5 - 0.5 * u, 0.5 - 0.5 * v, u, v)
            photo(studio(mid), x - w / 2, y - h / 2, w, h, 1.0 - fade, crop)
        pins.append((x, y, fade, age))
    for x, y, fade, age in pins:
        a = fade * (1.0 - smooth(t, 4.39, 4.75))
        dot(x, y, 7.4, a)
        dot(
            x,
            y,
            11.0 + 22.0 * out(age, 0.93, 1.54),
            a * (1 - smooth(age, 1.10, 1.51)),
            gold,
            7,
        )


def detail(t, k):
    load(k)
    r = rows[k - 1]
    x, y = r["center"]
    zoom = {1: 3.24, 2: 3.17, 11: 3.54, 18: 3.57, 4: 4.12, 17: 4.18, 3: 3.39}.get(
        k, 3.7
    )
    push = cubic(t, 0.045, 1.10)
    settle = cubic(t, 0.82, 1.62)
    macro = smooth(t, 4.0, 4.694)
    z = 1.0 + (zoom - 1) * push + 0.124 * t
    draw(0, 0, 1920, 1080, white, 1, 4)
    if t > 0.72:
        az = -0.93 + 0.433 * (t - 0.89) + 0.18 * macro
        px = 923.0 + 992.0 * smooth(t, 1.63, 2.51)
        top = 1040.0 + 158.0 * (1.0 - out(t, 0.9, 2.5)) + 24.0 * (t - 2.6)
        w = lerp(top, 3130.0, macro)
        cx = lerp(1412.0 + 143.0 * (1.0 - settle), 1000.0, macro)
        cy = lerp(533.0, 1010.0, macro)
        ch = {1: 1, 2: 2, 11: 4, 18: 1, 4: 2}.get(k, 1)
        ball(
            k,
            cx,
            cy,
            w,
            az,
            -0.41 + (t - 1.3) * 0.182 + 0.14 * macro,
            px,
            ch if t < 2.51 else 0,
        )
        if 1.72 < t < 2.454:
            draw(
                px - 1.0,
                74,
                2.6,
                919,
                gold,
                0.88 * smooth(t, 1.72, 1.9) * (1.0 - smooth(t, 2.29, 2.454)),
            )
    fade = 1.0 - smooth(t, 3.976, 4.285)
    if fade > 0.001:
        card = (
            lerp(0, 94, settle) - 225.0 * macro,
            lerp(0, 264, settle),
            lerp(1920, 736, settle),
            lerp(1080, 414, settle),
        )
        at = shot(z, lerp(960, x, push), lerp(540, y, push), card, fade)
        a, b = at(x, y)
        w = r["region"][2] * card[2] / 10880.0 * z
        h = r["region"][3] * card[3] / 6120.0 * z
        pulse = 1.0 - smooth(t, 0.43, 1.16)
        bracket(
            a,
            b,
            w + 10 + 48 * pulse,
            h + 10 + 48 * pulse,
            fade * out(t, 0.07, 0.25),
            lerp(23, 12, settle),
            lerp(3.3, 2.2, settle),
        )
        dot(a, b, 4 + 2 * pulse, smooth(t, 0.03, 0.17) * fade)
        show = out(t, 1.155, 1.68) * fade
        label(
            "%02d   /   %s" % (k, r["kind"].upper()),
            94,
            95,
            21,
            show,
            "mono",
            2.7,
            gold,
        )
        label(r["name"], 94, 178 + 39 * (1.0 - out(t, 1.19, 1.95)), 83, show, "serif")
        line = out(t, 1.31, 2.16)
        draw(94, 727, 736 * line, 1.4, cream, show * 0.45)
        label("SOURCE", 94, 764, 17, show, "mono", 2.4)
        label("→", 194, 763, 28, show, "mono", 0.0, gold)
        label("PBR MAPS", 235, 764, 17, show, "mono", 2.4)
        title = ["COLOR", "NORMAL", "HEIGHT", "ROUGH", "METAL", "AO"]
        for j in range(6):
            dx = 94 + j * 124.0
            v = out(t, 1.272 + j * 0.072, 1.901 + j * 0.072)
            sy = 808 + (1.0 - v) * 74
            photo(maps[j], dx, sy, 115, 115, fade * v, (0.0, 1.0, 1.0, -1.0))
            label(
                title[j], dx + 57.5, sy + 149, 18, fade * v, "mono", 0.67, cream, True
            )
        draw(94, 1002, 736, 1.4, cream, 0.23 * show)
        draw(94, 1002, 736 * sat((t - 1.26) / 2.8), 1.9, gold, show)
    vignette(0.142)
    dark(0.45 * smooth(t, 4.644, 4.795))


def finish(t):
    load(0)
    dark(1.0)
    if t < 4.8:
        for i in range(24):
            j, k = i % 6, i // 6
            enter = out(t, 0.044 * j + 0.072 * k, 0.84 + 0.044 * j + 0.072 * k)
            exit0 = cubic(t, 3.43 + 0.065 * j + 0.025 * k, 4.28 + 0.065 * j + 0.025 * k)
            factor = 0.84 + 0.124 * enter + 0.014 * t
            size = 251 * factor
            x = 960.0 + (j - 2.5) * 260 * factor
            y = 540.0 + (k - 1.5) * 260 * factor + 135 * (1.0 - enter) - 161 * exit0
            photo(studio(i + 1), *scale(x, y, size, size, 1.0), enter * (1.0 - exit0))
    if t > 3.62:
        alpha = smooth(t, 3.68, 4.78)
        shot(1.052 + 0.016 * (t - 4.0), 960, 540, alpha=alpha * 0.495)
        vignette(0.87)
        dark(0.245 * alpha)
        up = out(t, 4.04, 5.11)
        label(
            "Caldera", 960, 471 + 18.0 * (1.0 - up), 167, up, "serif", 0.0, cream, True
        )
        label(
            "OPEN SOURCE    /    24 GLSL MATERIALS",
            960,
            628,
            21,
            up,
            "mono",
            2.38,
            gold,
            True,
        )
        label(
            "github.com/gokayfem/caldera",
            960,
            941,
            26,
            smooth(t, 4.57, 5.04),
            "mono",
            0.85,
            cream,
            True,
        )
    dark(smooth(t, 6.56, 7.19))


def expose(t):
    fbo.use()
    ctx.clear(0.0, 0.0, 0.0, 1.0)
    if t < 4.8:
        intro(t)
    elif t < 28.8:
        i = min(4, int((t / 4.8) - 1.0 + 1e-6))
        detail(max(0.0, t - (i + 1) * 4.8), [2, 1, 11, 18, 4][i])
    else:
        finish(t - 28.8)
    ctx.copy_framebuffer(dst, fbo)


def frame(t):
    # Integrate the projected and lit mesh at real sub-frame positions.
    motion = int(env.get("SHUTTER", "0"))
    if not motion:
        expose(t)
        return dst.read(components=3)
    u = t % 4.8
    count = (
        (6 if u < 1.66 or u > 3.99 else (5 if u < 2.52 else 2))
        if 4.8 <= t < 28.8
        else 2
    )
    if 2.8 <= t < 4.28:
        count = 7
    if t < 2.7 or t > 33.55:
        count = 1
    accum.use()
    accum.clear()
    for j in range(count):
        expose(t + (j + 0.5) / count * 0.48 / fps)
        accum.use()
        ctx.blend_func = gl.SRC_ALPHA, gl.ONE
        photo(resolved, 0, 0, 1920, 1080, 1.0 / count)
        ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
    return accum.read(components=3, dtype="f1")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for k in sys.argv[1:]:
            raw = frame(float(k))
            a = np.frombuffer(raw, "u1").reshape(H, W, 3)
            cv.imwrite(
                "qa/frame-" + k + ".jpg", a[:, :, ::-1], [cv.IMWRITE_JPEG_QUALITY, 95]
            )
    else:
        target = env.get("OUT", "cache/picture.mp4")
        q = sp.Popen(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-s",
                f"{W}x{H}",
                "-r",
                str(fps),
                "-i",
                "pipe:0",
                "-an",
                "-vf",
                "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                "-c:v",
                "libx264",
                "-threads",
                "6",
                "-crf",
                env.get("CRF", "15"),
                "-preset",
                env.get("SPEED", "veryfast"),
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-colorspace",
                "bt709",
                "-movflags",
                "+faststart",
                target,
            ],
            stdin=sp.PIPE,
        )
        ts = time.time()
        for i in range(duration * fps):
            q.stdin.write(frame(i / fps))
            if i % fps == 0:
                print("Second", i // fps, round(time.time() - ts, 1), flush=True)
        q.stdin.close()
        assert q.wait() == 0
