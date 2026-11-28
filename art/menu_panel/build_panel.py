#!/usr/bin/env python3
"""
Build the Canopy VR menu panel as a 3D object in Blender (headless bpy).

Three connected, beveled panels wrapped in a gentle concave arc (comfortable
to read in VR), inset emissive screens textured with the generated UI, a
cluster of physical side buttons, and a mounting spine. Renders hero shots
and exports a .glb for the Unity project.

Run:  python3 art/menu_panel/build_panel.py
"""
import bpy, os, math
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- reset scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 160
scene.cycles.use_denoising = True
# try GPU, fall back to CPU
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'CUDA'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = 'GPU'
except Exception:
    scene.cycles.device = 'CPU'

scene.render.resolution_x = 1600
scene.render.resolution_y = 1100
scene.render.film_transparent = False
# Standard transform keeps the screen UI true (Filmic desaturates the greens
# and lifts the blacks to grey).
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = -0.15

# ---------------------------------------------------------------- helpers
def mat_bezel(name, base, rough, metal=0.0, clearcoat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    for key in ('Coat Weight', 'Clearcoat', 'Clearcoat Weight'):
        if key in b.inputs:
            b.inputs[key].default_value = clearcoat
            break
    return m

def mat_screen(name, img_path):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    emis = nt.nodes.new('ShaderNodeEmission')
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(img_path)
    tex.image.colorspace_settings.name = 'sRGB'
    emis.inputs['Strength'].default_value = 1.35
    nt.links.new(tex.outputs['Color'], emis.inputs['Color'])
    nt.links.new(emis.outputs['Emission'], out.inputs['Surface'])
    return m

def rounded_panel(name, w, h, d, bevel=0.012, bseg=4):
    """A box with beveled edges; origin centered."""
    bpy.ops.mesh.primitive_cube_add(size=2)   # size=2 -> spans 2 units, so scale(w/2..) gives true w,d,h
    o = bpy.context.active_object; o.name = name
    o.scale = (w/2, d/2, h/2)
    bpy.ops.object.transform_apply(scale=True)
    m = o.modifiers.new('bevel', 'BEVEL'); m.width = bevel; m.segments = bseg
    m.harden_normals = True
    bpy.ops.object.shade_flat()   # flat faces, beveled edges read crisp
    return o

def screen_plane(name, w, h, img, z_off):
    """A plane sitting slightly proud of a panel face (-Y), UV-mapped to the texture."""
    bpy.ops.mesh.primitive_plane_add(size=2)   # size=2 -> spans 2 units
    o = bpy.context.active_object; o.name = name
    # scale flat in XY FIRST (W x H), THEN rotate so Y maps to Z. Doing both in
    # one apply would bake scale before rotation and lose the height.
    o.scale = (w/2, h/2, 1)
    bpy.ops.object.transform_apply(scale=True)
    o.rotation_euler = Euler((math.pi/2, 0, 0))     # face -Y
    bpy.ops.object.transform_apply(rotation=True)
    o.location = (0, -z_off, 0)
    o.data.materials.append(mat_screen(name + "_mat", img))
    return o

def set_parent(child, parent):
    # Plain local parenting: child.location / rotation are interpreted in the
    # parent's local space (identity parent-inverse).
    child.parent = parent

# ---------------------------------------------------------------- materials
BODY   = mat_bezel("Body",   (0.021, 0.028, 0.024), 0.42, 0.15, 0.25)  # dark mossy shell
RAIL   = mat_bezel("Rail",   (0.015, 0.02, 0.017),  0.5,  0.6,  0.1)   # metal spine
BTN_G  = mat_bezel("BtnG",   (0.08, 0.5, 0.25),     0.35)              # green button
BTN_A  = mat_bezel("BtnA",   (0.6, 0.33, 0.07),     0.35)              # amber button
TRIM   = mat_bezel("Trim",   (0.10, 0.5, 0.28),     0.3,  0.0, 0.0)    # glow trim

def emissive(mat, color, strength):
    b = mat.node_tree.nodes['Principled BSDF']
    for k in ('Emission Color', 'Emission'):
        if k in b.inputs:
            b.inputs[k].default_value = (*color, 1); break
    if 'Emission Strength' in b.inputs:
        b.inputs['Emission Strength'].default_value = strength
emissive(TRIM, (0.25, 1.0, 0.5), 3.0)
emissive(BTN_G, (0.2, 1.0, 0.5), 0.22)   # physical buttons: matte with only a faint glow
emissive(BTN_A, (1.0, 0.55, 0.12), 0.22)

# ---------------------------------------------------------------- root rig (the arc)
root = bpy.data.objects.new("CanopyMenu", None)
scene.collection.objects.link(root)

# panel sizes (metres) — sized for arm's-length VR reading.
# Each panel's width is derived from its texture aspect so the UI is NOT stretched.
from PIL import Image as _Img
def _aspect(fn):
    w, h = _Img.open(os.path.join(OUT, fn)).size
    return w / h

LH  = 0.46                     # common panel height
PAD = 0.022                    # bezel margin around the screen
D   = 0.03                     # panel depth
GAP = 0.012
arc = math.radians(16)         # yaw of side panels toward the viewer (concave)

def make_module(name, img_file, screen_pad=PAD):
    img = os.path.join(OUT, img_file)
    screen_h = LH - 2*screen_pad
    screen_w = screen_h * _aspect(img_file)   # match texture aspect exactly
    w = screen_w + 2*screen_pad               # panel width follows the screen
    body = rounded_panel(name + "_body", w, LH, D)
    body.data.materials.append(BODY)
    scr = screen_plane(name + "_screen", screen_w, screen_h, img, D/2 + 0.001)
    set_parent(scr, body)
    # glow trim frame just outside the screen (thin neon border)
    bpy.ops.mesh.primitive_plane_add(size=2)
    fr = bpy.context.active_object; fr.name = name + "_trim"
    fr.scale = ((screen_w + screen_pad*0.7)/2, (screen_h + screen_pad*0.7)/2, 1)
    bpy.ops.object.transform_apply(scale=True)
    fr.rotation_euler = Euler((math.pi/2, 0, 0))
    bpy.ops.object.transform_apply(rotation=True)
    fr.location = (0, -(D/2 + 0.0005), 0)
    wf = fr.modifiers.new('wire', 'WIREFRAME'); wf.thickness = 0.005; wf.use_replace = True
    fr.data.materials.append(TRIM)
    set_parent(fr, body)
    return body, w

center, Cw = make_module("Center", "screen_center.png")
set_parent(center, root); center.location = (0, 0, 0)

left, Lw = make_module("Left", "screen_left.png")
set_parent(left, root)
left.location = (-(Cw/2 + GAP + Lw/2*math.cos(arc)), -Lw/2*math.sin(arc), 0)
left.rotation_euler = Euler((0, 0,  arc))

right, Rw = make_module("Right", "screen_right.png")
set_parent(right, root)
right.location = ( (Cw/2 + GAP + Rw/2*math.cos(arc)), -Rw/2*math.sin(arc), 0)
right.rotation_euler = Euler((0, 0, -arc))

# ---------------------------------------------------------------- physical side buttons on the OUTER right edge (axis along X, protruding sideways)
def side_button(name, parent, local_pos, mat, r=0.012, depth=0.016):
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=r, depth=depth)
    b = bpy.context.active_object; b.name = name
    b.rotation_euler = Euler((0, math.pi/2, 0))   # axis along X -> protrudes out the side
    bpy.ops.object.transform_apply(rotation=True)
    bpy.ops.object.shade_smooth()
    bev = b.modifiers.new('bv', 'BEVEL'); bev.width = 0.002; bev.segments = 3
    b.data.materials.append(mat)
    set_parent(b, parent)
    b.location = local_pos
    return b

# three buttons on the right panel's right edge
for i, mat in enumerate((BTN_G, BTN_A, BTN_G)):
    side_button(f"SideBtn{i}", right, (Rw/2 + 0.006, 0, 0.11 - i*0.11), mat)

# a chunky metal dial on the left panel's left edge
bpy.ops.mesh.primitive_cylinder_add(vertices=30, radius=0.02, depth=0.02)
dial = bpy.context.active_object; dial.name = "Dial"
dial.rotation_euler = Euler((0, math.pi/2, 0)); bpy.ops.object.transform_apply(rotation=True)
bpy.ops.object.shade_smooth()
db = dial.modifiers.new('bv', 'BEVEL'); db.width = 0.002; db.segments = 3
dial.data.materials.append(RAIL)
set_parent(dial, left); dial.location = (-Lw/2 - 0.006, 0, -LH/2 + 0.07)

# ---------------------------------------------------------------- mounting spine behind center
bpy.ops.mesh.primitive_cube_add(size=2)
spine = bpy.context.active_object; spine.name = "Spine"
spine.scale = (0.05, 0.02, LH*0.8/2 if False else 0.18)
bpy.ops.object.transform_apply(scale=True)
spine.location = (0, D/2 + 0.02, -0.02)
spine.data.materials.append(RAIL)
set_parent(spine, root)

# ---------------------------------------------------------------- lighting
world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.012, 0.015, 0.016, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.12

def area_light(name, loc, rot, energy, size, color=(1,1,1)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size
    l.color = color
    o = bpy.data.objects.new(name, l); scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = Euler(rot)
    return o
area_light("Key",  (-0.9, -1.1, 0.7), (math.radians(55), 0, math.radians(-38)), 42, 1.1, (0.8, 0.95, 1.0))
area_light("Fill", ( 1.0, -1.0, 0.1), (math.radians(80), 0, math.radians(40)),  14, 1.4, (1.0, 0.85, 0.6))
area_light("Rim",  ( 0.2,  1.0, 0.9), (math.radians(120),0, math.radians(10)),  34, 1.0, (0.4, 1.0, 0.65))

# ---------------------------------------------------------------- camera + render
def render_from(name, loc, look_at=Vector((0, 0, -0.01)), lens=42):
    cam_data = bpy.data.cameras.new(name); cam_data.lens = lens
    cam = bpy.data.objects.new(name, cam_data); scene.collection.objects.link(cam)
    cam.location = loc
    direction = (look_at - Vector(loc))
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    return cam

render_from("render_hero",  (-0.52, -1.5, 0.17), look_at=Vector((-0.03, 0, -0.03)), lens=35)
render_from("render_front", ( 0.0,  -1.62, 0.0), look_at=Vector((0, 0, -0.02)),    lens=34)
render_from("render_angle", ( 0.66, -1.4, 0.24), look_at=Vector((0.03, 0, -0.03)), lens=35)

# ---------------------------------------------------------------- export for Unity + save blend
for o in bpy.data.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=os.path.join(OUT, "canopy_menu_panel.glb"),
    export_format='GLB',
    use_selection=True,
    export_apply=True,
)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "canopy_menu_panel.blend"))
print("DONE: renders + glb + blend written to", OUT)
