"""Blender 5 studio preview. Run inside Blender from a self-contained Caldera root."""

import bpy, math, os, sys, json, time, numpy as np
from pathlib import Path
from mathutils import Vector

base = Path(__file__).resolve().parents[1]
rows = json.loads((base / "source/catalog.json").read_text())
env = os.environ
size = int(env.get("PX", "900"))
samples = int(env.get("SPP", "16"))
export = env.get("LIB", "") == "1"
hi = env.get("HI", "1") == "1"
ids = [int(x) for x in env.get("IDS", "").split(",") if x.strip()] or list(range(1, 25))
folder = base / env.get("DST", "renders")
folder.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
pref = bpy.context.preferences.addons["cycles"].preferences
try:
    pref.compute_device_type = "METAL"
    pref.get_devices()
    for d in pref.devices:
        d.use = d.type == "METAL"
except Exception as e:
    print(e)
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU" if any(d.use for d in pref.devices) else "CPU"
scene.cycles.samples = samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 10
scene.cycles.transmission_bounces = 9
scene.cycles.glossy_bounces = 5
scene.cycles.diffuse_bounces = 3
scene.cycles.sample_clamp_indirect = 5.0
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.018 if samples > 32 else 0.06
scene.render.use_persistent_data = True
scene.render.resolution_x = size
scene.render.resolution_y = size
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "16" if size >= 1400 else "8"
scene.render.image_settings.compression = 29
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Medium High Contrast"
except:
    pass
scene.view_settings.exposure = -0.15
world = scene.world = bpy.data.worlds.new("Studio grey")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.128, 0.146, 0.174, 1.0)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.48


def aim(obj, pt):
    obj.rotation_euler = (Vector(pt) - obj.location).to_track_quat("-Z", "Y").to_euler()


def area(name, xyz, target, w, h, energy, col):
    light = bpy.data.lights.new(name, "AREA")
    light.shape = "RECTANGLE"
    light.size = w
    light.size_y = h
    light.energy = energy
    light.color = col
    obj = bpy.data.objects.new(name, light)
    scene.collection.objects.link(obj)
    obj.location = xyz
    aim(obj, target)
    return obj


area(
    "01   •   Silk", (-3.6, -3.8, 5.6), (0, 0, 1.15), 3.2, 4.2, 490, (1.0, 0.883, 0.73)
)
area("02   •   Edge", (2.9, 1.6, 3.63), (0, 0, 1.32), 1.05, 4.4, 420, (0.75, 0.88, 1.0))
area(
    "03   •   Strip", (-2.6, 2.1, 2.63), (0, 0, 1.0), 0.51, 3.56, 174, (1.0, 0.82, 0.64)
)
area("04   •   Sky", (0, 1.5, 5.6), (0, 0, 1.03), 3.8, 1.38, 148, (0.88, 0.96, 1.0))
area(
    "05   •   Bounce", (3.95, -4.4, 2.65), (0, 0, 1.0), 2.25, 3.2, 91, (0.82, 0.89, 1.0)
)
camdata = bpy.data.cameras.new("100 mm | close focus")
cam = scene.camera = bpy.data.objects.new("Portrait", camdata)
scene.collection.objects.link(cam)
az = math.radians(float(env.get("AZ", "0")))
cam.location = (math.sin(az) * 7.3, -math.cos(az) * 7.3, 3.58)
aim(cam, (0, 0, 0.965))
camdata.lens = 96
bpy.ops.mesh.primitive_plane_add(size=300)
ground = bpy.context.object
ground.name = "Graphite cyclorama"
floor = bpy.data.materials.new("Stage")
floor.use_nodes = True
bs = floor.node_tree.nodes.get("Principled BSDF")
bs.inputs["Base Color"].default_value = (0.038, 0.042, 0.05, 1)
bs.inputs["Roughness"].default_value = 0.71
ground.data.materials.append(floor)


def form():
    buf = np.load(base / "cache" / ("form-hi.npz" if hi else "form.npz"))
    v = buf["vertices"]
    f = buf["faces"]
    uv = buf["uv"]
    mesh = bpy.data.meshes.new("Witness rings • 60° cap")
    mesh.vertices.add(len(v))
    mesh.vertices.foreach_set("co", v.ravel())
    mesh.loops.add(f.size)
    mesh.loops.foreach_set("vertex_index", f.ravel())
    mesh.polygons.add(len(f))
    mesh.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype="i"))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(f), np.bool_))
    mesh.update()
    mesh.uv_layers.new(name="Material").data.foreach_set("uv", uv.ravel())
    obj = bpy.data.objects.new("Caldera • Shader ball", mesh)
    scene.collection.objects.link(obj)
    mod = obj.modifiers.new("Join rear seam", "WELD")
    mod.merge_threshold = 0.000012
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    return obj


ball = form()


def material(row):
    tag = row["tag"]
    mid = row["id"]
    m = bpy.data.materials.new("%02d  %s" % (mid, row["name"]))
    m.use_nodes = True
    m.use_fake_user = True
    tree = m.node_tree
    nodes = tree.nodes
    link = tree.links.new
    nodes.clear()

    def make(t, x, y, label):
        node = nodes.new("ShaderNode" + t)
        node.location = (x, y)
        node.label = label
        return node

    uv = make("TexCoord", -1070, 20, "Surface coordinates")
    mapping = make("Mapping", -850, 10, "Tiling")
    link(uv.outputs["UV"], mapping.inputs["Vector"])
    tex = {}
    for j, key in enumerate(
        ["BaseColor", "AO", "Roughness", "Metallic", "Normal", "Height"]
    ):
        path = base / "materials" / row["slug"] / (key + ".png")
        t = tex[key] = make("TexImage", -565, 570 - j * 310, key)
        pic = t.image = bpy.data.images.load(str(path))
        pic.name = row["tag"] + " • " + key
        if key != "BaseColor":
            pic.colorspace_settings.name = "Non-Color"
        link(mapping.outputs[0], t.inputs[0])
    p = make("BsdfPrincipled", 160, 480, row["name"])
    out = make("OutputMaterial", 570, 420, "Surface")
    link(p.outputs[0], out.inputs["Surface"])
    a = make("MixRGB", -172, 535, "Cavity • restrained")
    a.blend_type = "MULTIPLY"
    a.inputs[0].default_value = 0.21
    link(tex["BaseColor"].outputs[0], a.inputs[1])
    link(tex["AO"].outputs[0], a.inputs[2])
    link(a.outputs[0], p.inputs["Base Color"])
    for k in ["Roughness", "Metallic"]:
        link(tex[k].outputs[0], p.inputs[k])
    n = make("NormalMap", -211, -613, "Tangent  +Y")
    n.inputs["Strength"].default_value = 0.94
    link(tex["Normal"].outputs[0], n.inputs["Color"])
    link(n.outputs[0], p.inputs["Normal"])
    disp = make("Displacement", 170, -820, "Physical relief • object units")
    disp.inputs["Scale"].default_value = row["depth"] * 0.51
    link(tex["Height"].outputs[0], disp.inputs["Height"])
    link(disp.outputs[0], out.inputs["Displacement"])
    if hasattr(m, "displacement_method"):
        m.displacement_method = "DISPLACEMENT"

    def val(k, x):
        p.inputs[k].default_value = x

    if tag in ["brass", "steel", "walnut"]:
        val("Anisotropic", 0.43 if tag == "brass" else 0.26)
    if tag in ["tile", "marble", "celadon", "walnut", "leaf", "wetrock", "slate"]:
        val("Coat Weight", 0.23 if tag != "wetrock" else 0.43)
        val("Coat Roughness", 0.155)
        link(n.outputs[0], p.inputs["Coat Normal"])
    if tag in ["linen", "basket", "terry", "moss", "fern"]:
        val("Sheen Weight", 0.33 if tag == "terry" else 0.17)
        val("Sheen Roughness", 0.67)
    if tag in ["glass", "water"]:
        val("Transmission Weight", 0.99)
        val("IOR", 1.333 if tag == "water" else 1.51)
    if export:
        m.asset_mark()
        m.asset_data.description = row["note"]
    return m


for mid in ids:
    row = rows[mid - 1]
    t0 = time.monotonic()
    mat = material(row)
    ball.data.materials.clear()
    ball.data.materials.append(mat)
    if not export:
        scene.render.filepath = str(folder / (row["slug"] + ".png"))
        bpy.ops.render.render(write_still=True)
        print("FINISH", row["slug"], round(time.monotonic() - t0, 2), flush=True)
        imgs = [n.image for n in mat.node_tree.nodes if n.type == "TEX_IMAGE"]
        ball.data.materials.clear()
        bpy.data.materials.remove(mat)
        for img in imgs:
            bpy.data.images.remove(img)
if export:
    ball.data.materials.clear()
    ball.data.materials.append(bpy.data.materials.get("01  Rosso breccia"))
    scene.render.filepath = "//renders/Caldera.png"
    scene.render.use_persistent_data = False
    for pic in bpy.data.images:
        if pic.source == "FILE" and pic.filepath:
            pic.filepath = "//" + Path(pic.filepath).relative_to(base).as_posix()
    bpy.ops.wm.save_as_mainfile(
        filepath=str(base / "Caldera.blend"), compress=True, relative_remap=False
    )
