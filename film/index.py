"""Print plate assembled by the same GLSL compositor as the release film."""

import os

os.environ.update(RES="2.5", AA="0")
from direct import *

# 6-by-4 material matrix. Keep the studio lighting unchanged.
height = round(1512 * S)
canvas = ctx.simple_framebuffer((W, height), components=4)
canvas.use()
ctx.clear(*ink, 1.0)
# Use a 1920 × 1512 print space in place of the film aspect.
quad = ctx.program(
    vertex_shader=(D / "quad.vert").read_text().replace("960.,540.", "960.,756."),
    fragment_shader=(D / "quad.frag").read_text(),
)
import direct

direct.quad = quad
direct.qmesh = ctx.vertex_array(quad, [])
label("Caldera", 55, 74, 73, 1.0, "serif")
label("A BATHHOUSE IN 24 MATERIALS", 1656, 76, 17, 1.0, "mono", 2.3, gold, True)
draw(56, 132, 1808, 1, cream, 0.4)
for j, r in enumerate(rows):
    x = 56 + (j % 6) * 304
    y = 167 + (j // 6) * 330
    photo(studio(j + 1), x, y, 288, 288)
    label("%02d" % (j + 1), x + 1, y + 305, 13, 1.0, "mono", 0.35, gold)
    label(r["name"], x + 30, y + 304, 20, 1.0, "serif")
raw = canvas.read(components=3)
cv.imwrite(
    "Caldera-Index.jpg",
    np.frombuffer(raw, "u1").reshape(height, W, 3)[:, :, ::-1],
    [cv.IMWRITE_JPEG_QUALITY, 97],
)
