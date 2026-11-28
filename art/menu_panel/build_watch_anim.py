#!/usr/bin/env python3
"""
Animate the Canopy menu UNFOLDING from the player's wrist device.

Builds a left forearm + wrist watch (watch_face texture), then on the "menu
press" the three panels grow out of the watch and fan into a concave arc with
an ease-out overshoot. Renders an EEVEE image sequence to out/anim/.
Encode + mux audio happens afterwards with ffmpeg (see make_anim.sh).

Run:  python3 art/menu_panel/build_watch_anim.py
"""
import bpy, os, math
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(HERE, "out")
ANIM = os.path.join(OUT, "anim")
os.makedirs(ANIM, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
# EEVEE needs a GPU/EGL this headless box lacks; Cycles-CPU renders reliably here.
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.resolution_x = 1024
scene.render.resolution_y = 640
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 52
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = -0.1
scene.render.image_settings.file_format = 'PNG'

# ---------------------------------------------------------------- materials
def mat_solid(name, base, rough, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    return m

def mat_emit(name, img=None, color=(0.2,1,0.5), strength=1.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    emis = nt.nodes.new('ShaderNodeEmission')
    emis.inputs['Strength'].default_value = strength
    if img:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(img); tex.image.colorspace_settings.name = 'sRGB'
        nt.links.new(tex.outputs['Color'], emis.inputs['Color'])
    else:
        emis.inputs['Color'].default_value = (*color, 1)
    nt.links.new(emis.outputs['Emission'], out.inputs['Surface'])
    return m, m.node_tree.nodes['Emission']

BODY = mat_solid("Body", (0.021, 0.028, 0.024), 0.42, 0.15)
STRAP= mat_solid("Strap",(0.03, 0.035, 0.032), 0.6, 0.0)
SKIN = mat_solid("Sleeve",(0.05,0.06,0.07), 0.8, 0.0)   # jacket sleeve, not skin
METAL= mat_solid("Metal",(0.08,0.09,0.1), 0.35, 0.8)
TRIM,_ = mat_emit("Trim", color=(0.25,1,0.5), strength=3.0)
BTN_G,_= mat_emit("BtnG", color=(0.2,1,0.5), strength=0.3)
BTN_A,_= mat_emit("BtnA", color=(1,0.55,0.12), strength=0.3)

# ---------------------------------------------------------------- geo helpers
def box(name, w, h, d, mat, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=2)
    o = bpy.context.active_object; o.name = name
    o.scale = (w/2, d/2, h/2); bpy.ops.object.transform_apply(scale=True)
    m = o.modifiers.new('bv','BEVEL'); m.width=bevel; m.segments=3
    bpy.ops.object.shade_flat(); o.data.materials.append(mat)
    return o

def emis_quad(name, w, h, img, strength=1.5):
    mat, node = mat_emit(name+"_m", img=img, strength=strength)
    bpy.ops.mesh.primitive_plane_add(size=2)
    o = bpy.context.active_object; o.name = name
    o.scale = (w/2, h/2, 1); bpy.ops.object.transform_apply(scale=True)
    o.rotation_euler = Euler((math.pi/2,0,0)); bpy.ops.object.transform_apply(rotation=True)
    o.data.materials.append(mat)
    return o, node

def trim_frame(name, w, h, mat):
    bpy.ops.mesh.primitive_plane_add(size=2)
    o = bpy.context.active_object; o.name = name
    o.scale = (w/2, h/2, 1); bpy.ops.object.transform_apply(scale=True)
    o.rotation_euler = Euler((math.pi/2,0,0)); bpy.ops.object.transform_apply(rotation=True)
    wf = o.modifiers.new('w','WIREFRAME'); wf.thickness=0.005; wf.use_replace=True
    o.data.materials.append(mat)
    return o

def parent_to(child, parent):
    child.parent = parent

# ---------------------------------------------------------------- forearm + wrist watch (lower-left, raised)
arm_root = bpy.data.objects.new("ArmRoot", None); scene.collection.objects.link(arm_root)
arm_root.location = (-0.42, -0.1, -0.34)
arm_root.rotation_euler = Euler((math.radians(-8), math.radians(10), math.radians(26)))

# forearm sleeve (tapered cylinder along +Z local)
bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.055, radius2=0.047, depth=0.46)
arm = bpy.context.active_object; arm.name="Forearm"
bpy.ops.object.shade_smooth(); arm.data.materials.append(SKIN)
parent_to(arm, arm_root); arm.location=(0,0,-0.05)
# cuff ring
bpy.ops.mesh.primitive_torus_add(major_radius=0.056, minor_radius=0.01)
cuff=bpy.context.active_object; cuff.name="Cuff"; cuff.rotation_euler=Euler((0,0,0))
bpy.ops.object.shade_smooth(); cuff.data.materials.append(STRAP)
parent_to(cuff, arm_root); cuff.location=(0,0,0.14)

# watch straps (two bands hugging the top of the wrist)
for i,zz in enumerate((0.065,-0.065)):
    b=box(f"Strap{i}", 0.11, 0.028, 0.10, STRAP, bevel=0.006)
    parent_to(b, arm_root); b.location=(0,-0.045,zz)
# watch body
wbody = box("WatchBody", 0.1, 0.085, 0.028, METAL, bevel=0.008)
parent_to(wbody, arm_root); wbody.location=(0,-0.062,0)
# watch face (emissive) sitting on top (-Y toward viewer side of wrist)
wface, wface_node = emis_quad("WatchFace", 0.084, 0.07, os.path.join(OUT,"watch_face.png"), strength=1.6)
parent_to(wface, arm_root); wface.location=(0,-0.078,0)
# small crown button
bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.008, depth=0.012)
crown=bpy.context.active_object; crown.name="Crown"; crown.rotation_euler=Euler((0,math.pi/2,0))
bpy.ops.object.shade_smooth(); crown.data.materials.append(BTN_G)
parent_to(crown, arm_root); crown.location=(0.052,-0.06,0.02)

# ---------------------------------------------------------------- the menu (parented to a pivot that grows out of the watch)
pivot = bpy.data.objects.new("MenuPivot", None); scene.collection.objects.link(pivot)

from PIL import Image as _Img
def aspect(fn):
    w,h=_Img.open(os.path.join(OUT,fn)).size; return w/h

LH=0.46; PAD=0.022; D=0.028
def panel(name, img_file):
    img=os.path.join(OUT,img_file)
    sh=LH-2*PAD; sw=sh*aspect(img_file); w=sw+2*PAD
    body=box(name+"_body", w, LH, D, BODY, bevel=0.012)
    scr,_=emis_quad(name+"_screen", sw, sh, img, strength=1.5)
    parent_to(scr, body); scr.location=(0,-(D/2+0.001),0)
    fr=trim_frame(name+"_trim", sw+PAD*0.7, sh+PAD*0.7, TRIM)
    parent_to(fr, body); fr.location=(0,-(D/2+0.0006),0)
    parent_to(body, pivot)
    return body, w

center,Cw = panel("Center","screen_center.png")
left,Lw   = panel("Left","screen_left.png")
right,Rw  = panel("Right","screen_right.png")
# side buttons on right panel
for i,mat in enumerate((BTN_G,BTN_A,BTN_G)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.012, depth=0.016)
    b=bpy.context.active_object; b.name=f"Btn{i}"; b.rotation_euler=Euler((0,math.pi/2,0))
    bpy.ops.object.transform_apply(rotation=True); bpy.ops.object.shade_smooth()
    b.data.materials.append(mat); parent_to(b,right); b.location=(Rw/2+0.006,0,0.11-i*0.11)

arc=math.radians(16); GAP=0.012
# final local transforms (open)
cx_final=0.0
lx_final=-(Cw/2+GAP+Lw/2*math.cos(arc)); ly_final=-Lw/2*math.sin(arc)
rx_final= (Cw/2+GAP+Rw/2*math.cos(arc)); ry_final=-Rw/2*math.sin(arc)

# ---------------------------------------------------------------- keyframe the unfold
def key(obj, frame, loc=None, rot=None, scale=None):
    if loc is not None: obj.location=loc; obj.keyframe_insert('location', frame=frame)
    if rot is not None: obj.rotation_euler=Euler(rot); obj.keyframe_insert('rotation_euler', frame=frame)
    if scale is not None: obj.scale=scale; obj.keyframe_insert('scale', frame=frame)

watch_pos = arm_root.matrix_world @ Vector((0,-0.09,0))   # just above the watch face
menu_pos  = Vector((0.02, -0.12, 0.06))                   # in front of the player

F_PRESS=10; F_OPEN_A=12; F_SET=40; F_END=48
# pivot: tiny at watch -> full, in front
key(pivot, 1,        loc=watch_pos, scale=(0.02,0.02,0.02))
key(pivot, F_PRESS,  loc=watch_pos, scale=(0.05,0.05,0.05))
key(pivot, F_SET,    loc=menu_pos,  scale=(1.04,1.04,1.04))
key(pivot, F_END,    loc=menu_pos,  scale=(1.0,1.0,1.0))

# panels: folded (stacked at center, yawed closed) -> fanned open
def fold_open(obj, x_final, y_final, yaw_final):
    key(obj, F_PRESS, loc=(0,0,0),            rot=(0,0,math.copysign(math.radians(75),yaw_final) if yaw_final else 0))
    key(obj, F_SET,   loc=(x_final,y_final,0),rot=(0,0,yaw_final*1.08 if yaw_final else 0))
    key(obj, F_END,   loc=(x_final,y_final,0),rot=(0,0,yaw_final))
fold_open(center, 0,0,0)
fold_open(left,  lx_final, ly_final,  arc)
fold_open(right, rx_final, ry_final, -arc)

# Default Bezier interpolation gives a smooth ease; the overshoot is baked into
# the F_SET keys (scale 1.04 / yaw *1.08) that settle back to 1.0 at F_END.

# watch face emission: idle pulse, bright press flash, then dim while menu open
def ekey(frame, val): wface_node.inputs['Strength'].default_value=val; wface_node.inputs['Strength'].keyframe_insert('default_value', frame=frame)
ekey(1,1.4); ekey(5,2.2); ekey(9,1.5); ekey(F_PRESS,4.5); ekey(F_PRESS+4,1.1); ekey(F_END,1.0)

# ---------------------------------------------------------------- lights + world
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.012,0.015,0.016,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.1
def area(name,loc,rot,energy,size,color=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.energy=energy; l.size=size; l.color=color
    o=bpy.data.objects.new(name,l); scene.collection.objects.link(o); o.location=loc; o.rotation_euler=Euler(rot)
area("Key",(-0.9,-1.1,0.7),(math.radians(55),0,math.radians(-38)),120,1.1,(0.8,0.95,1.0))
area("Fill",(1.0,-1.0,0.1),(math.radians(80),0,math.radians(40)),40,1.4,(1.0,0.85,0.6))
area("Rim",(0.2,1.0,0.9),(math.radians(120),0,math.radians(10)),80,1.0,(0.4,1.0,0.65))

# (bloom/glare omitted — Blender 5 compositor API; emission carries the neon look)

# ---------------------------------------------------------------- camera + render sequence
cam_data=bpy.data.cameras.new("Cam"); cam_data.lens=30
cam=bpy.data.objects.new("Cam",cam_data); scene.collection.objects.link(cam); scene.camera=cam
cam.location=(0.0,-1.5,-0.02)
look=Vector((0.0,0,-0.06))
cam.rotation_euler=(look-cam.location).to_track_quat('-Z','Y').to_euler()

scene.render.filepath = os.path.join(ANIM, "f")
bpy.ops.render.render(animation=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"canopy_watch_anim.blend"))
print("DONE anim frames ->", ANIM)
