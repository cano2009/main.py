#!/usr/bin/env python3
"""
Canopy climber — original 3D player character (Blender / bpy).
Organic body built from metaballs (torso+head+arms+legs blend into ONE smooth
surface, not glued primitives), with properly shaped hands, feet, eyes and a
leaf sprout. Stylized cartoon game-character proportions: big head, long
brachiation arms, grippy hands. Renders front/3-4/side/back + exports GLB.

Run: python3 art/character/build_character.py
"""
import bpy, os, math
from mathutils import Vector, Euler

HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,"out")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.device='CPU'; scene.cycles.samples=140
scene.cycles.use_denoising=True
scene.render.resolution_x=1100; scene.render.resolution_y=1400
scene.view_settings.view_transform='Standard'

# ------------------------------------------------------------------ materials
def principled(name, base, rough=0.75, fuzz=0.0, metal=0.0, subsurf=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*base,1)
    b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    if 'Subsurface Weight' in b.inputs and subsurf>0:
        b.inputs['Subsurface Weight'].default_value=subsurf
        if 'Subsurface Radius' in b.inputs: b.inputs['Subsurface Radius'].default_value=(base[0],base[1],base[2])
    if fuzz>0:   # subtle organic bump so the skin isn't glossy plastic
        tex=nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value=55.0; tex.inputs['Detail'].default_value=6.0
        bump=nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=fuzz
        nt.links.new(tex.outputs['Fac'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m

BODY   = principled("Body",  (0.33,0.78,0.42), rough=0.85, fuzz=0.25, subsurf=0.15)
BELLY  = principled("Belly", (0.62,0.90,0.60), rough=0.85, fuzz=0.2)
LIMB   = principled("Limb",  (0.26,0.62,0.36), rough=0.85, fuzz=0.25)   # hands/feet a touch darker
PALM   = principled("Palm",  (0.86,0.78,0.52), rough=0.8,  fuzz=0.1)    # tan grip pads
SCLERA = principled("Sclera",(0.96,0.98,0.96), rough=0.25)
IRIS   = principled("Iris",  (0.08,0.16,0.12), rough=0.15)
STEM   = principled("Stem",  (0.45,0.34,0.20), rough=0.8,  fuzz=0.15)
LEAF   = principled("Leaf",  (0.40,0.80,0.36), rough=0.6)
MOUTH  = principled("Mouth", (0.18,0.10,0.12), rough=0.6)
HILITE = bpy.data.materials.new("Hi"); HILITE.use_nodes=True
_e=HILITE.node_tree.nodes.new('ShaderNodeEmission'); _e.inputs['Strength'].default_value=1.4
HILITE.node_tree.links.new(_e.outputs[0], HILITE.node_tree.nodes['Material Output'].inputs['Surface'])

def setmat(o,m): o.data.materials.clear(); o.data.materials.append(m)
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True

# ------------------------------------------------------------------ body (metaballs -> one skin)
mb=bpy.data.metaballs.new("ClimberMeta"); mb.resolution=0.06; mb.render_resolution=0.045; mb.threshold=0.55
body=bpy.data.objects.new("Climber", mb); scene.collection.objects.link(body)
def ball(co,r,stiff=2.0):
    e=mb.elements.new(type='BALL'); e.co=Vector(co); e.radius=r; e.stiffness=stiff
def ellip(co,r,sx,sy,sz):
    e=mb.elements.new(type='ELLIPSOID'); e.co=Vector(co); e.radius=r; e.size_x=sx; e.size_y=sy; e.size_z=sz
def chain(a,b,r0,r1,n):
    a,b=Vector(a),Vector(b)
    for i in range(n):
        t=i/(n-1); ball(a.lerp(b,t), r0+(r1-r0)*t)

# torso (pear) + hips + chest
ellip((0,0,0.92),0.9,0.50,0.42,0.60)
ball((0,0,0.62),0.46)
ball((0,0.03,1.16),0.36)              # upper chest
ball((0,0.03,1.34),0.32)              # neck bridge (head <-> torso solid)
# head (big, slightly forward)
ellip((0,0.06,1.60),0.9,0.46,0.44,0.44)
ball((0,0.24,1.54),0.26)              # muzzle/cheek fill
# shoulders (big, overlap torso so arms blend in)
ball((-0.40,0.0,1.22),0.30); ball((0.40,0.0,1.22),0.30)
# arms hang down close to the body (brachiation reach), blended to shoulders
for s in (-1,1):
    chain((s*0.44,0.04,1.18),(s*0.52,0.06,0.72),0.20,0.16,7)
    chain((s*0.52,0.06,0.72),(s*0.50,0.12,0.26),0.16,0.13,7)
# short sturdy legs
for s in (-1,1):
    chain((s*0.23,0.0,0.50),(s*0.25,0.04,0.12),0.20,0.17,5)

bpy.context.view_layer.objects.active=body; body.select_set(True)
bpy.ops.object.convert(target='MESH')
body=bpy.context.active_object
sub=body.modifiers.new('sub','SUBSURF'); sub.levels=2; sub.render_levels=2
smooth(body); setmat(body,BODY)

# ------------------------------------------------------------------ helper mesh prims (shaped parts)
def uvsphere(name,loc,r,seg=24,ring=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=ring,radius=r,location=loc)
    o=bpy.context.active_object; o.name=name; smooth(o); return o
def ellipsoid(name,loc,sx,sy,sz,rot=(0,0,0)):
    o=uvsphere(name,loc,1.0); o.scale=(sx,sy,sz); o.rotation_euler=Euler(rot)
    bpy.ops.object.transform_apply(scale=True,rotation=True); return o
def capsule(name,p0,p1,r):
    p0,p1=Vector(p0),Vector(p1); d=p1-p0; L=d.length
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=L,location=(p0+p1)/2)
    o=bpy.context.active_object; o.name=name
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); bpy.ops.object.transform_apply(rotation=True)
    smooth(o)
    for cap in (p0,p1): uvsphere(name+"_c",cap,r)
    return o

# belly patch (lighter), slightly proud of the torso front
belly=ellipsoid("Belly",(0,0.30,0.92),0.34,0.16,0.44); setmat(belly,BELLY)
sb=belly.modifiers.new('s','SUBSURF'); sb.levels=1

# ------------------------------------------------------------------ eyes
eyes=[]
for s in (-1,1):
    sc=uvsphere("Eye",(s*0.18,0.44,1.60),0.16); setmat(sc,SCLERA); eyes.append(sc)
    ir=uvsphere("Iris",(s*0.19,0.57,1.585),0.08); setmat(ir,IRIS); eyes.append(ir)
    hi=uvsphere("Hi",(s*0.16,0.61,1.625),0.032); setmat(hi,HILITE); eyes.append(hi)
# mouth (subtle)
mouth=ellipsoid("Mouth",(0,0.50,1.38),0.12,0.05,0.045); setmat(mouth,MOUTH)
m2=mouth.modifiers.new('s','SUBSURF'); m2.levels=1

# ------------------------------------------------------------------ hands (palm mitt + 3 fingers + thumb), grippy
hand_parts=[]
def make_hand(side):
    wx,wy,wz=side*0.50,0.12,0.22
    palm=ellipsoid("Palm",(wx,wy+0.02,wz-0.05),0.17,0.12,0.19); setmat(palm,LIMB)
    pad=ellipsoid("Pad",(wx,wy+0.12,wz-0.05),0.12,0.05,0.14); setmat(pad,PALM)
    parts=[palm,pad]
    for i,fx in enumerate((-0.09,0,0.09)):   # three fingers curling forward/down
        base=Vector((wx+fx,wy+0.12,wz-0.16)); tip=Vector((wx+fx*1.1,wy+0.20,wz-0.30))
        f=capsule("Fin",base,tip,0.045); setmat(f,LIMB); parts.append(f)
    # thumb to the inside
    tb=Vector((wx-side*0.12,wy+0.06,wz-0.05)); tt=Vector((wx-side*0.16,wy+0.16,wz-0.14))
    th=capsule("Thumb",tb,tt,0.05); setmat(th,LIMB); parts.append(th)
    return parts
hand_parts+=make_hand(-1)+make_hand(1)

# ------------------------------------------------------------------ feet (rounded, toes forward)
feet=[]
for s in (-1,1):
    f=ellipsoid("Foot",(s*0.28,0.12,0.06),0.17,0.26,0.12); setmat(f,LIMB); feet.append(f)
    sf=f.modifiers.new('s','SUBSURF'); sf.levels=1

# ------------------------------------------------------------------ sprout on top of head (canopy theme)
stem=capsule("Stem",(0,0.04,1.80),(0,0.02,1.99),0.03); setmat(stem,STEM)
def leaf(loc,rot,scale):
    o=ellipsoid("Leaf",loc,0.07,0.014,0.12,rot); o.scale=(scale,scale,scale)
    bpy.ops.object.transform_apply(scale=True); setmat(o,LEAF); return o
leaf((0.0,0.05,2.05),(0.45,0,0.0),1.0)
leaf((-0.07,0.05,2.01),(0.5,0,1.1),0.8)
leaf((0.07,0.05,2.01),(0.5,0,-1.1),0.8)

# ------------------------------------------------------------------ studio floor + grey world + lights + camera
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,0)); floor=bpy.context.active_object
setmat(floor, principled("Floor",(0.17,0.18,0.20),rough=0.95))
# uniform grey studio background (like a turntable), no blocking geometry
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.20,0.21,0.23,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.7
scene.view_settings.exposure=-0.4
def area(name,loc,rot,energy,size,color=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.energy=energy; l.size=size; l.color=color
    o=bpy.data.objects.new(name,l); scene.collection.objects.link(o); o.location=loc; o.rotation_euler=Euler(rot)
area("Key",(-2.4,-3.2,3.4),(math.radians(52),0,math.radians(-36)),160,3.0,(1.0,0.97,0.92))
area("Fill",(3.0,-2.4,1.6),(math.radians(75),0,math.radians(50)),55,3.5,(0.85,0.92,1.0))
area("Rim",(0.6,3.4,3.2),(math.radians(125),0,math.radians(8)),130,2.5,(0.7,1.0,0.8))

target=Vector((0,0,1.0))
cam_data=bpy.data.cameras.new("Cam"); cam_data.lens=70
cam=bpy.data.objects.new("Cam",cam_data); scene.collection.objects.link(cam); scene.camera=cam
def render_angle(name, ang_deg, dist=6.2, height=1.15):
    a=math.radians(ang_deg)
    # +Y is the character's FRONT (face side), so angle 0 looks at the face
    cam.location=(math.sin(a)*dist, math.cos(a)*dist, height)
    cam.rotation_euler=(target-Vector(cam.location)).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=os.path.join(OUT,name+".png"); bpy.ops.render.render(write_still=True)

render_angle("char_front",0)
if os.environ.get("FULL"):
    render_angle("char_three",35)
    render_angle("char_side",90)
    render_angle("char_back",180)

# export + save
for o in bpy.data.objects:
    if o.type=='MESH': o.select_set(True)
floor.select_set(False)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"canopy_climber.glb"),export_format='GLB',use_selection=True,export_apply=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"canopy_climber.blend"))
print("DONE character ->",OUT)
