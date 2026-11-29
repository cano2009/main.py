#!/usr/bin/env python3
"""
Canopy climber — legless ape player model (Blender / bpy).
Spec: rounded ape body, large head + big expressive eyes, long arms, large hands,
NO legs/feet (body floats during locomotion), smooth stylized cartoon.
Organic body from metaballs (head+torso+arms blend into one skin). Renders a wide
T/A-pose plus a 3-4 and a face close-up, and exports GLB.

Run: python3 art/character/build_character.py   (FULL=1 for all angles)
"""
import bpy, os, math
from mathutils import Vector, Euler

HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,"out")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.device='CPU'; scene.cycles.samples=130
scene.cycles.use_denoising=True
scene.render.resolution_x=1500; scene.render.resolution_y=1000
scene.view_settings.view_transform='Standard'; scene.view_settings.exposure=-0.3

# ------------------------------------------------------------------ materials
def principled(name, base, rough=0.8, fuzz=0.0, metal=0.0, subsurf=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*base,1)
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if 'Subsurface Weight' in b.inputs and subsurf>0:
        b.inputs['Subsurface Weight'].default_value=subsurf
    if fuzz>0:
        tex=nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value=60.0; tex.inputs['Detail'].default_value=6.0
        bump=nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=fuzz
        nt.links.new(tex.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m

BODY  = principled("Body",  (0.33,0.78,0.42), rough=0.88, fuzz=0.35, subsurf=0.12)
FACE  = principled("Face",  (0.82,0.80,0.66), rough=0.85, fuzz=0.15)   # cream muzzle/face patch
HAND  = principled("Hand",  (0.27,0.64,0.37), rough=0.85, fuzz=0.3)
EYE   = principled("Eye",   (0.02,0.03,0.03), rough=0.18)              # big dark ape eyes
NOSE  = principled("Nose",  (0.12,0.10,0.10), rough=0.6)
HILITE= bpy.data.materials.new("Hi"); HILITE.use_nodes=True
_e=HILITE.node_tree.nodes.new('ShaderNodeEmission'); _e.inputs['Strength'].default_value=1.2
HILITE.node_tree.links.new(_e.outputs[0], HILITE.node_tree.nodes['Material Output'].inputs['Surface'])

def setmat(o,m): o.data.materials.clear(); o.data.materials.append(m)
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True

# ------------------------------------------------------------------ body (metaballs -> one skin), LEGLESS
mb=bpy.data.metaballs.new("ApeMeta"); mb.resolution=0.055; mb.render_resolution=0.04; mb.threshold=0.55
body=bpy.data.objects.new("Climber", mb); scene.collection.objects.link(body)
def ball(co,r): e=mb.elements.new(type='BALL'); e.co=Vector(co); e.radius=r
def ellip(co,r,sx,sy,sz):
    e=mb.elements.new(type='ELLIPSOID'); e.co=Vector(co); e.radius=r; e.size_x=sx; e.size_y=sy; e.size_z=sz
def chain(a,b,r0,r1,n):
    a,b=Vector(a),Vector(b)
    for i in range(n): t=i/(n-1); ball(a.lerp(b,t), r0+(r1-r0)*t)

# large head
ellip((0,0.05,1.58),0.9,0.52,0.48,0.48)
ball((0,0.30,1.52),0.26)                 # muzzle/brow forward
# neck bridge
ball((0,0.02,1.22),0.34)
# rounded ape torso, tapering to a floating rounded bottom (NO legs)
ellip((0,0,0.95),0.9,0.60,0.44,0.52)
ball((0,0,0.64),0.46)
ball((0,0,0.40),0.34)
ball((0,0,0.22),0.24)                    # rounded base tip (floats)
# shoulders
ball((-0.52,0,1.18),0.30); ball((0.52,0,1.18),0.30)
# long arms, slight A-pose, blending to shoulders, ending big
for s in (-1,1):
    chain((s*0.54,0.02,1.18),(s*1.25,0.03,1.02),0.23,0.17,7)
    chain((s*1.25,0.03,1.02),(s*1.78,0.05,0.90),0.17,0.14,6)

bpy.context.view_layer.objects.active=body; body.select_set(True)
bpy.ops.object.convert(target='MESH'); body=bpy.context.active_object
sub=body.modifiers.new('sub','SUBSURF'); sub.levels=2; sub.render_levels=2
smooth(body); setmat(body,BODY)

# ------------------------------------------------------------------ shaped mesh parts
def uvsphere(name,loc,r,seg=28,ring=18):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=ring,radius=r,location=loc)
    o=bpy.context.active_object; o.name=name; smooth(o); return o
def ellipsoid(name,loc,sx,sy,sz,rot=(0,0,0)):
    o=uvsphere(name,loc,1.0); o.scale=(sx,sy,sz); o.rotation_euler=Euler(rot)
    bpy.ops.object.transform_apply(scale=True,rotation=True); return o
def capsule(name,p0,p1,r):
    p0,p1=Vector(p0),Vector(p1); d=p1-p0; L=max(d.length,1e-4)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=L,location=(p0+p1)/2)
    o=bpy.context.active_object; o.name=name
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); bpy.ops.object.transform_apply(rotation=True)
    smooth(o)
    for cap in (p0,p1): uvsphere(name+"_c",cap,r)
    return o

# ears (small, embedded into the head sides)
for s in (-1,1):
    ear=ellipsoid("Ear",(s*0.355,0.04,1.58),0.10,0.08,0.13); setmat(ear,BODY)
    se=ear.modifiers.new('s','SUBSURF'); se.levels=1

# face patch (cream), flattened onto the front of the head
patch=ellipsoid("FacePatch",(0,0.44,1.52),0.30,0.12,0.34); setmat(patch,FACE)
sp=patch.modifiers.new('s','SUBSURF'); sp.levels=1

# big expressive dark eyes (rounder, friendly), with a small highlight
for s in (-1,1):
    e=ellipsoid("Eye",(s*0.175,0.52,1.59),0.15,0.10,0.17); setmat(e,EYE)
    hi=uvsphere("Hi",(s*0.145,0.61,1.66),0.03); setmat(hi,HILITE)
# nostrils + mouth
for s in (-1,1):
    n=ellipsoid("Nostril",(s*0.05,0.60,1.45),0.025,0.02,0.03); setmat(n,NOSE)
mouth=ellipsoid("Mouth",(0,0.58,1.37),0.11,0.04,0.035); setmat(mouth,NOSE)

# ------------------------------------------------------------------ big ape hands (palm mitt + fingers + thumb)
def make_hand(side):
    # big chunky stylized mitt: one solid rounded palm + 4 fingertip bumps on the
    # outer edge + a thumb bump. No capsules (those made a swirl).
    wx,wy,wz=side*1.78,0.05,0.90
    palm=ellipsoid("Palm",(wx,wy,wz),0.22,0.15,0.26); setmat(palm,HAND)
    sp2=palm.modifiers.new('s','SUBSURF'); sp2.levels=1
    for dz in (0.17,0.06,-0.05,-0.16):                     # 4 fingertip bumps, outer edge, in a row
        f=ellipsoid("Fin",(wx+side*0.20,wy+0.02,wz+dz),0.075,0.075,0.085); setmat(f,HAND)
    th=ellipsoid("Thumb",(wx-side*0.02,wy+0.15,wz-0.08),0.085,0.09,0.075); setmat(th,HAND)  # thumb (forward)
make_hand(-1); make_hand(1)

# ------------------------------------------------------------------ grey studio world (floating, no floor), lights, cams
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.21,0.22,0.24,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.8
def area(name,loc,rot,energy,size,color=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.energy=energy; l.size=size; l.color=color
    o=bpy.data.objects.new(name,l); scene.collection.objects.link(o); o.location=loc; o.rotation_euler=Euler(rot)
area("Key",(-3.0,-4.0,3.6),(math.radians(52),0,math.radians(-36)),260,4.0,(1.0,0.97,0.92))
area("Fill",(3.6,-3.0,1.6),(math.radians(78),0,math.radians(50)),90,4.5,(0.85,0.92,1.0))
area("Rim",(0.8,4.0,3.4),(math.radians(125),0,math.radians(8)),200,3.0,(0.7,1.0,0.8))

cam_data=bpy.data.cameras.new("Cam"); cam_data.lens=55
cam=bpy.data.objects.new("Cam",cam_data); scene.collection.objects.link(cam); scene.camera=cam
def shoot(name, cam_loc, look, lens=55):
    cam_data.lens=lens; cam.location=cam_loc
    cam.rotation_euler=(Vector(look)-Vector(cam_loc)).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=os.path.join(OUT,name+".png"); bpy.ops.render.render(write_still=True)

shoot("char_front",(0,7.6,1.1),(0,0,1.0),lens=50)          # wide, whole wingspan
if os.environ.get("FULL"):
    shoot("char_three",(4.2,5.6,1.6),(0,0,1.05),lens=55)
    shoot("char_side",(6.6,0.2,1.2),(0,0,1.0),lens=60)
    shoot("char_face",(0,3.0,1.62),(0,0.3,1.58),lens=85)   # face close-up

# export (body + face parts; not lights)
for o in bpy.data.objects:
    if o.type=='MESH': o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"canopy_climber.glb"),export_format='GLB',use_selection=True,export_apply=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"canopy_climber.blend"))
print("DONE ape character ->",OUT)
