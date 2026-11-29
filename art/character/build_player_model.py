#!/usr/bin/env python3
"""
Canopy player model v2 — a NEW original legless-ape character (not a copy of the
reference). Same style language (legless VR ape, long thick arms, compact body,
simple cartoon face, smooth fur) but a clearly DIFFERENT silhouette:

  * broad, slightly flat-topped head with a HEAVY BROW and a forward MUZZLE
  * puffy cheeks + a short top crest (sagittal ridge)
  * barrel chest tapering to a small floating bottom
  * muscular arms (forearm bulge) ending in big chunky 3-knuckle FISTS
  * warm brown fur + cream chest + warm-grey face  (own identity, not blue)

Same workflow as the existing model (Blender metaballs + mesh parts). Writes a
separate GLB so the previous asset / Unity scaffold are untouched.

Run: python3 art/character/build_player_model.py   (FULL=1 for all angles)
"""
import bpy, os, math
from mathutils import Vector, Euler

HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,"out")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.device='CPU'; scene.cycles.samples=150
scene.cycles.use_denoising=True
scene.render.resolution_x=1600; scene.render.resolution_y=1050
scene.view_settings.view_transform='Standard'; scene.view_settings.exposure=-0.45

# ---------------------------------------------------------------- materials
def principled(name, base, rough=0.75, fuzz=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*base,1); b.inputs['Roughness'].default_value=rough
    if fuzz>0:
        t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=70; t.inputs['Detail'].default_value=5
        bm=nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=fuzz
        nt.links.new(t.outputs['Fac'],bm.inputs['Height']); nt.links.new(bm.outputs['Normal'],b.inputs['Normal'])
    return m
def felt(name, base, fleck, rough=0.95, bump=0.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    nc=nt.nodes.new('ShaderNodeTexNoise'); nc.inputs['Scale'].default_value=170; nc.inputs['Detail'].default_value=2
    ramp=nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=0.56; ramp.color_ramp.elements[1].position=0.72
    nt.links.new(nc.outputs['Fac'], ramp.inputs['Fac'])
    mix=nt.nodes.new('ShaderNodeMixRGB'); mix.inputs['Color1'].default_value=(*base,1); mix.inputs['Color2'].default_value=(*fleck,1)
    nt.links.new(ramp.outputs['Color'], mix.inputs['Fac']); nt.links.new(mix.outputs['Color'], b.inputs['Base Color'])
    nf=nt.nodes.new('ShaderNodeTexNoise'); nf.inputs['Scale'].default_value=460; nf.inputs['Detail'].default_value=4
    bmp=nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value=bump
    nt.links.new(nf.outputs['Fac'], bmp.inputs['Height']); nt.links.new(bmp.outputs['Normal'], b.inputs['Normal'])
    return m

FUR   = felt("Fur",   (0.40,0.27,0.16),(0.56,0.42,0.28))     # warm brown
CHEST = felt("Chest", (0.80,0.70,0.54),(0.66,0.56,0.42), bump=0.4)  # cream chest/belly
FACE  = principled("Face",(0.60,0.55,0.50), rough=0.55, fuzz=0.08)  # warm-grey face skin
EYE   = principled("Eye",(0.03,0.03,0.04), rough=0.14)
NOSE  = principled("Nose",(0.10,0.09,0.09), rough=0.5)
HILITE= bpy.data.materials.new("Hi"); HILITE.use_nodes=True
_e=HILITE.node_tree.nodes.new('ShaderNodeEmission'); _e.inputs['Strength'].default_value=1.0
HILITE.node_tree.links.new(_e.outputs[0], HILITE.node_tree.nodes['Material Output'].inputs['Surface'])
def setmat(o,m): o.data.materials.clear(); o.data.materials.append(m)
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True

# ---------------------------------------------------------------- body (metaballs) — broad stocky ape
mb=bpy.data.metaballs.new("Ape2"); mb.resolution=0.05; mb.render_resolution=0.038; mb.threshold=0.6
body=bpy.data.objects.new("PlayerModel", mb); scene.collection.objects.link(body)
def ball(co,r): e=mb.elements.new(type='BALL'); e.co=Vector(co); e.radius=r
def ellip(co,r,sx,sy,sz):
    e=mb.elements.new(type='ELLIPSOID'); e.co=Vector(co); e.radius=r; e.size_x=sx; e.size_y=sy; e.size_z=sz
def chain(a,b,r0,r1,n):
    a,b=Vector(a),Vector(b)
    for i in range(n): t=i/(n-1); ball(a.lerp(b,t), r0+(r1-r0)*t)

# head: broad + flat top, heavy brow, forward muzzle, cheeks, top crest
ellip((0,0.00,1.58),0.9,0.58,0.44,0.40)      # wide cranium
ellip((0,0.40,1.62),0.9,0.42,0.16,0.10)      # heavy brow ridge (over eyes)
ellip((0,0.50,1.42),0.9,0.30,0.24,0.18)      # broad muzzle (projects forward)
ball((-0.30,0.33,1.46),0.17); ball((0.30,0.33,1.46),0.17)   # puffy cheeks
ellip((0,0.00,1.82),0.9,0.09,0.26,0.13)      # short top crest (sagittal ridge)
ball((0,0.02,1.28),0.33)                      # short neck
# barrel chest -> compact floating bottom
ellip((0,0,0.98),0.9,0.66,0.46,0.40)
ball((0,0,0.66),0.46); ball((0,0,0.44),0.34); ball((0,0,0.27),0.24)
# shoulders + muscular arms (upper arm, then forearm BULGE, ~horizontal)
ball((-0.62,0,1.14),0.33); ball((0.62,0,1.14),0.33)
for s in (-1,1):
    chain((s*0.64,0.02,1.12),(s*1.28,0.03,1.06),0.27,0.25,6)   # upper arm
    chain((s*1.28,0.03,1.06),(s*1.98,0.05,0.98),0.27,0.21,6)   # forearm (stays thick)

bpy.context.view_layer.objects.active=body; body.select_set(True)
bpy.ops.object.convert(target='MESH'); body=bpy.context.active_object
body.modifiers.new('sub','SUBSURF').render_levels=2; body.modifiers['sub'].levels=2
smooth(body); setmat(body,FUR)

# ---------------------------------------------------------------- shaped parts
def uvsphere(name,loc,r,seg=28,ring=18):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=ring,radius=r,location=loc)
    o=bpy.context.active_object; o.name=name; smooth(o); return o
def ellipsoid(name,loc,sx,sy,sz,rot=(0,0,0)):
    o=uvsphere(name,loc,1.0); o.scale=(sx,sy,sz); o.rotation_euler=Euler(rot)
    bpy.ops.object.transform_apply(scale=True,rotation=True); return o
def sub(o,lvl=1): o.modifiers.new('s','SUBSURF').levels=lvl; return o

# rounded ears, low on the sides
for s in (-1,1):
    ear=ellipsoid("Ear",(s*0.52,0.06,1.50),0.11,0.09,0.14); setmat(ear,FUR); sub(ear)
# cream chest/belly patch (broad)
belly=ellipsoid("Chest",(0,0.33,0.74),0.33,0.14,0.40); setmat(belly,CHEST); sub(belly)
# warm-grey face mask on the muzzle front (around eyes/nose/mouth)
mask=ellipsoid("FaceMask",(0,0.56,1.48),0.29,0.12,0.30); setmat(mask,FACE); sub(mask)
# eyes — medium, under the brow, set into the grey face
for s in (-1,1):
    e=ellipsoid("Eye",(s*0.16,0.64,1.55),0.10,0.055,0.115); setmat(e,EYE)
    uvsphere("Hi",(s*0.135,0.70,1.585),0.02).data.materials.append(HILITE)
# broad flat nose + nostrils on the muzzle
nz=ellipsoid("Nose",(0,0.72,1.44),0.10,0.07,0.065); setmat(nz,NOSE); sub(nz)
for s in (-1,1): ellipsoid("Nostril",(s*0.045,0.78,1.43),0.02,0.02,0.022).data.materials.append(NOSE)
# wide subtle mouth
ellipsoid("Mouth",(0,0.70,1.36),0.14,0.04,0.03).data.materials.append(NOSE)

# big chunky knuckle FISTS (3 knuckles + thumb) — bigger, different from the slim hands
def make_fist(side):
    wx,wy,wz=side*2.02,0.05,0.96
    fist=ellipsoid("Fist",(wx,wy,wz),0.23,0.21,0.22); setmat(fist,FUR); sub(fist)
    for dz in (0.1,0.0,-0.1):                                   # 3 big knuckles facing forward
        k=ellipsoid("Knuckle",(wx+side*0.02,wy+0.17,wz+dz),0.075,0.08,0.085); setmat(k,FUR); sub(k)
    th=ellipsoid("Thumb",(wx-side*0.12,wy+0.06,wz-0.12),0.09,0.1,0.095); setmat(th,FUR); sub(th)  # thumb
make_fist(-1); make_fist(1)

# ---------------------------------------------------------------- studio, lights, cameras
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.23,0.24,0.26,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.85
def area(name,loc,rot,energy,size,color=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.energy=energy; l.size=size; l.color=color
    o=bpy.data.objects.new(name,l); scene.collection.objects.link(o); o.location=loc; o.rotation_euler=Euler(rot)
area("Key",(-3.6,-4.6,4.0),(math.radians(52),0,math.radians(-36)),260,4.6,(1.0,0.97,0.92))
area("Fill",(4.2,-3.2,1.7),(math.radians(78),0,math.radians(50)),95,5.0,(0.88,0.93,1.0))
area("Rim",(0.9,4.6,3.6),(math.radians(125),0,math.radians(8)),210,3.4,(1.0,0.95,0.85))
cam_data=bpy.data.cameras.new("Cam")
cam=bpy.data.objects.new("Cam",cam_data); scene.collection.objects.link(cam); scene.camera=cam
def shoot(name, loc, look, lens):
    cam_data.lens=lens; cam.location=loc
    cam.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=os.path.join(OUT,name+".png"); bpy.ops.render.render(write_still=True)
shoot("pm_front",(0,9.0,1.05),(0,0,1.0),44)
if os.environ.get("FULL"):
    shoot("pm_three",(5.0,6.6,1.7),(0,0,1.05),52)
    shoot("pm_side",(7.6,0.2,1.2),(0,0,1.0),60)
    shoot("pm_face",(0,3.2,1.62),(0,0.4,1.55),80)
for o in bpy.data.objects:
    if o.type=='MESH': o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"canopy_player_v2.glb"),export_format='GLB',use_selection=True,export_apply=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"canopy_player_v2.blend"))
print("DONE player model v2 ->",OUT)
