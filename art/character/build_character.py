#!/usr/bin/env python3
"""
Canopy climber — legless ape player model (Blender / bpy), matched to the user's
reference: blue felt/fur body with white speckles, large white fuzzy belly, grey
face mask + big black eyes, long thick horizontal arms, small tapered 3-finger
hands, no legs (floats). Renders front/3-4/side/face + exports GLB.

Run: python3 art/character/build_character.py   (FULL=1 for all angles)
"""
import bpy, os, math
from mathutils import Vector, Euler

HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,"out")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.device='CPU'; scene.cycles.samples=140
scene.cycles.use_denoising=True
scene.render.resolution_x=1600; scene.render.resolution_y=1000
scene.view_settings.view_transform='Standard'; scene.view_settings.exposure=-0.55

# ------------------------------------------------------------------ materials
def principled(name, base, rough=0.8, fuzz=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*base,1); b.inputs['Roughness'].default_value=rough
    if fuzz>0:
        t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=60; t.inputs['Detail'].default_value=5
        bm=nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=fuzz
        nt.links.new(t.outputs['Fac'],bm.inputs['Height']); nt.links.new(bm.outputs['Normal'],b.inputs['Normal'])
    return m

def felt(name, base, fleck, rough=0.95, bump=0.45):
    """Heathered felt/fur look: speckled colour + fine fuzzy bump."""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    # speckle colour
    nc=nt.nodes.new('ShaderNodeTexNoise'); nc.inputs['Scale'].default_value=160; nc.inputs['Detail'].default_value=2
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=0.58; ramp.color_ramp.elements[1].position=0.74  # sparse flecks
    nt.links.new(nc.outputs['Fac'], ramp.inputs['Fac'])
    mix=nt.nodes.new('ShaderNodeMixRGB')
    mix.inputs['Color1'].default_value=(*base,1); mix.inputs['Color2'].default_value=(*fleck,1)
    nt.links.new(ramp.outputs['Color'], mix.inputs['Fac'])
    nt.links.new(mix.outputs['Color'], b.inputs['Base Color'])
    # fine fuzz bump
    nf=nt.nodes.new('ShaderNodeTexNoise'); nf.inputs['Scale'].default_value=450; nf.inputs['Detail'].default_value=4
    bmp=nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value=bump
    nt.links.new(nf.outputs['Fac'], bmp.inputs['Height']); nt.links.new(bmp.outputs['Normal'], b.inputs['Normal'])
    return m

FUR   = felt("Fur",  (0.24,0.34,0.76),(0.55,0.64,0.90))     # saturated blue + light-blue flecks
BELLYM= felt("Belly",(0.88,0.90,0.94),(0.72,0.75,0.82), bump=0.32)  # white/grey belly
FACEM = principled("Face",(0.74,0.74,0.76), rough=0.55, fuzz=0.06)  # smoother grey mask
EYE   = principled("Eye", (0.02,0.03,0.03), rough=0.16)
NOSE  = principled("Nose",(0.30,0.30,0.32), rough=0.55)
HILITE= bpy.data.materials.new("Hi"); HILITE.use_nodes=True
_e=HILITE.node_tree.nodes.new('ShaderNodeEmission'); _e.inputs['Strength'].default_value=1.1
HILITE.node_tree.links.new(_e.outputs[0], HILITE.node_tree.nodes['Material Output'].inputs['Surface'])

def setmat(o,m): o.data.materials.clear(); o.data.materials.append(m)
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True

# ------------------------------------------------------------------ body (metaballs), legless, long thick arms
mb=bpy.data.metaballs.new("ApeMeta"); mb.resolution=0.055; mb.render_resolution=0.04; mb.threshold=0.55
body=bpy.data.objects.new("Climber", mb); scene.collection.objects.link(body)
def ball(co,r): e=mb.elements.new(type='BALL'); e.co=Vector(co); e.radius=r
def ellip(co,r,sx,sy,sz):
    e=mb.elements.new(type='ELLIPSOID'); e.co=Vector(co); e.radius=r; e.size_x=sx; e.size_y=sy; e.size_z=sz
def chain(a,b,r0,r1,n):
    a,b=Vector(a),Vector(b)
    for i in range(n): t=i/(n-1); ball(a.lerp(b,t), r0+(r1-r0)*t)

ellip((0,0.05,1.52),0.9,0.46,0.44,0.44)          # head (not oversized)
ball((0,0.18,1.46),0.14)                          # subtle muzzle (flat face)
ball((0,0.02,1.18),0.32)                          # neck
ellip((0,0,0.86),0.9,0.54,0.44,0.42)              # SMALL rounded torso
ball((0,0,0.60),0.42); ball((0,0,0.42),0.32)      # short rounded bottom (floats)
ball((-0.50,0,1.14),0.30); ball((0.50,0,1.14),0.30)                   # shoulders
for s in (-1,1):                                  # long, thick, ~horizontal arms
    chain((s*0.52,0.02,1.13),(s*1.42,0.02,1.12),0.25,0.22,6)
    chain((s*1.42,0.02,1.12),(s*2.00,0.03,1.10),0.22,0.18,5)

bpy.context.view_layer.objects.active=body; body.select_set(True)
bpy.ops.object.convert(target='MESH'); body=bpy.context.active_object
sub=body.modifiers.new('sub','SUBSURF'); sub.levels=2; sub.render_levels=2
smooth(body); setmat(body,FUR)

# ------------------------------------------------------------------ shaped parts
def uvsphere(name,loc,r,seg=28,ring=18):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=ring,radius=r,location=loc)
    o=bpy.context.active_object; o.name=name; smooth(o); return o
def ellipsoid(name,loc,sx,sy,sz,rot=(0,0,0)):
    o=uvsphere(name,loc,1.0); o.scale=(sx,sy,sz); o.rotation_euler=Euler(rot)
    bpy.ops.object.transform_apply(scale=True,rotation=True); return o

# ears (flush, blue)
for s in (-1,1):
    ear=ellipsoid("Ear",(s*0.34,0.04,1.52),0.09,0.08,0.12); setmat(ear,FUR)
    ear.modifiers.new('s','SUBSURF').levels=1
# large white belly patch
belly=ellipsoid("Belly",(0,0.30,0.72),0.27,0.13,0.29); setmat(belly,BELLYM)
belly.modifiers.new('s','SUBSURF').levels=1
# grey face mask — smaller/centered so blue fur frames forehead + cheeks
patch=ellipsoid("FaceMask",(0,0.38,1.49),0.25,0.09,0.32); setmat(patch,FACEM)
patch.modifiers.new('s','SUBSURF').levels=1
# big black eyes + highlight
for s in (-1,1):
    e=ellipsoid("Eye",(s*0.135,0.46,1.54),0.105,0.055,0.135); setmat(e,EYE)   # flat oval, set in
    uvsphere("Hi",(s*0.115,0.50,1.585),0.022).data.materials.append(HILITE)
nose=ellipsoid("Nose",(0,0.47,1.46),0.055,0.05,0.05); setmat(nose,FACEM)
nose.modifiers.new("s","SUBSURF").levels=1
# nostrils + mouth
for s in (-1,1):
    ellipsoid("Nostril",(s*0.03,0.49,1.44),0.015,0.014,0.02).data.materials.append(NOSE)
ellipsoid("Mouth",(0,0.47,1.37),0.085,0.03,0.024).data.materials.append(NOSE)

# small tapered 3-finger hands (blue felt)
def make_hand(side):
    wx,wy,wz=side*1.98,0.04,1.10
    palm=ellipsoid("Palm",(wx,wy,wz),0.17,0.11,0.21); setmat(palm,FUR)
    palm.modifiers.new('s','SUBSURF').levels=1
    for dz in (0.13,0.0,-0.13):
        f=ellipsoid("Fin",(wx+side*0.17,wy,wz+dz),0.06,0.06,0.075); setmat(f,FUR)
        f.modifiers.new('s','SUBSURF').levels=1
make_hand(-1); make_hand(1)

# ------------------------------------------------------------------ grey studio, lights, cameras
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.24,0.25,0.27,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.9
def area(name,loc,rot,energy,size,color=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.energy=energy; l.size=size; l.color=color
    o=bpy.data.objects.new(name,l); scene.collection.objects.link(o); o.location=loc; o.rotation_euler=Euler(rot)
area("Key",(-3.4,-4.4,3.8),(math.radians(52),0,math.radians(-36)),220,4.5,(1.0,0.98,0.95))
area("Fill",(4.0,-3.2,1.6),(math.radians(78),0,math.radians(50)),80,5.0,(0.9,0.94,1.0))
area("Rim",(0.8,4.4,3.4),(math.radians(125),0,math.radians(8)),150,3.2,(0.9,0.95,1.0))

cam_data=bpy.data.cameras.new("Cam")
cam=bpy.data.objects.new("Cam",cam_data); scene.collection.objects.link(cam); scene.camera=cam
def shoot(name, cam_loc, look, lens):
    cam_data.lens=lens; cam.location=cam_loc
    cam.rotation_euler=(Vector(look)-Vector(cam_loc)).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=os.path.join(OUT,name+".png"); bpy.ops.render.render(write_still=True)

shoot("char_front",(0,8.8,1.05),(0,0,1.0),44)
if os.environ.get("FULL"):
    shoot("char_three",(4.8,6.4,1.6),(0,0,1.05),52)
    shoot("char_side",(7.4,0.2,1.2),(0,0,1.0),60)
    shoot("char_face",(0,3.0,1.58),(0,0.3,1.55),85)

for o in bpy.data.objects:
    if o.type=='MESH': o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"canopy_climber.glb"),export_format='GLB',use_selection=True,export_apply=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"canopy_climber.blend"))
print("DONE ape v3 ->",OUT)
