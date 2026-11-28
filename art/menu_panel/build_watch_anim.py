#!/usr/bin/env python3
"""
Animate the Canopy menu as a HOLOGRAM PROJECTING UP from the wrist watch.

Press -> a projection beam fires from the watch; the three panels rise out of
it and materialize bottom-to-top with a scan-line wipe, staying slightly
translucent and flickering like a hologram, then settle into the arc.
Renders a Cycles image sequence to out/anim/ (EEVEE needs a GPU this box lacks).

Run:  python3 art/menu_panel/build_watch_anim.py
"""
import bpy, os, math, random
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(HERE, "out")
ANIM = os.path.join(OUT, "anim")
os.makedirs(ANIM, exist_ok=True)
random.seed(5)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 56
scene.cycles.use_denoising = True
scene.render.resolution_x = 1024
scene.render.resolution_y = 640
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 56
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = -0.05
scene.render.image_settings.file_format = 'PNG'

# ---------------------------------------------------------------- basic materials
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
    emis = nt.nodes.new('ShaderNodeEmission'); emis.inputs['Strength'].default_value = strength
    if img:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(img); tex.image.colorspace_settings.name='sRGB'
        nt.links.new(tex.outputs['Color'], emis.inputs['Color'])
    else:
        emis.inputs['Color'].default_value=(*color,1)
    nt.links.new(emis.outputs['Emission'], out.inputs['Surface'])
    return m, emis

BODY = mat_solid("Body",  (0.021,0.028,0.024),0.42,0.15)
STRAP= mat_solid("Strap", (0.03,0.035,0.032),0.6,0.0)
SLEEVE=mat_solid("Sleeve",(0.035,0.042,0.05),0.8,0.0)
METAL= mat_solid("Metal", (0.06,0.07,0.08),0.35,0.8)

# ---------------------------------------------------------------- holographic screen material (scan-reveal + flicker + translucent)
def holo_screen(name, img):
    m = bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    tex=nt.nodes.new('ShaderNodeTexImage'); tex.image=bpy.data.images.load(img); tex.image.colorspace_settings.name='sRGB'
    tc=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs['Vector'])
    thr=nt.nodes.new('ShaderNodeValue'); thr.label='Thresh'; thr.outputs[0].default_value=-0.35
    op =nt.nodes.new('ShaderNodeValue'); op.label='Op';     op.outputs[0].default_value=0.0
    flk=nt.nodes.new('ShaderNodeValue'); flk.label='Flk';   flk.outputs[0].default_value=1.0
    # reveal mask: show where localZ < thresh (fills bottom -> top as thresh rises)
    mask=nt.nodes.new('ShaderNodeMath'); mask.operation='LESS_THAN'
    nt.links.new(sep.outputs['Z'], mask.inputs[0]); nt.links.new(thr.outputs[0], mask.inputs[1])
    # scan edge band just under the threshold (bright cyan line)
    tmw=nt.nodes.new('ShaderNodeMath'); tmw.operation='SUBTRACT'; tmw.inputs[1].default_value=0.035
    nt.links.new(thr.outputs[0], tmw.inputs[0])
    gt=nt.nodes.new('ShaderNodeMath'); gt.operation='GREATER_THAN'
    nt.links.new(sep.outputs['Z'], gt.inputs[0]); nt.links.new(tmw.outputs[0], gt.inputs[1])
    edge=nt.nodes.new('ShaderNodeMath'); edge.operation='MULTIPLY'
    nt.links.new(mask.outputs[0], edge.inputs[0]); nt.links.new(gt.outputs[0], edge.inputs[1])
    # emission colour = UI + cyan scan line at the edge
    mixc=nt.nodes.new('ShaderNodeMixRGB'); mixc.blend_type='ADD'
    nt.links.new(tex.outputs['Color'], mixc.inputs['Color1'])
    mixc.inputs['Color2'].default_value=(0.4,1.0,0.9,1)
    nt.links.new(edge.outputs[0], mixc.inputs['Fac'])
    emis=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(mixc.outputs['Color'], emis.inputs['Color'])
    estr=nt.nodes.new('ShaderNodeMath'); estr.operation='MULTIPLY'; estr.inputs[1].default_value=1.7
    nt.links.new(flk.outputs[0], estr.inputs[0]); nt.links.new(estr.outputs[0], emis.inputs['Strength'])
    # alpha = mask * opacity * flicker  (slightly translucent hologram)
    a1=nt.nodes.new('ShaderNodeMath'); a1.operation='MULTIPLY'
    nt.links.new(mask.outputs[0], a1.inputs[0]); nt.links.new(op.outputs[0], a1.inputs[1])
    a2=nt.nodes.new('ShaderNodeMath'); a2.operation='MULTIPLY'
    nt.links.new(a1.outputs[0], a2.inputs[0]); nt.links.new(flk.outputs[0], a2.inputs[1])
    transp=nt.nodes.new('ShaderNodeBsdfTransparent')
    mix=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(a2.outputs[0], mix.inputs['Fac'])
    nt.links.new(transp.outputs[0], mix.inputs[1]); nt.links.new(emis.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m, {'thr':thr,'op':op,'flk':flk}

def holo_trim(name):
    m,emis = mat_emit(name, color=(0.3,1,0.7), strength=0.0)
    return m, emis

# ---------------------------------------------------------------- geo helpers
def box(name,w,h,d,mat,bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=2)
    o=bpy.context.active_object; o.name=name
    o.scale=(w/2,d/2,h/2); bpy.ops.object.transform_apply(scale=True)
    mo=o.modifiers.new('bv','BEVEL'); mo.width=bevel; mo.segments=3
    bpy.ops.object.shade_flat(); o.data.materials.append(mat); return o

def quad(name,w,h,rot_x=math.pi/2):
    bpy.ops.mesh.primitive_plane_add(size=2)
    o=bpy.context.active_object; o.name=name
    o.scale=(w/2,h/2,1); bpy.ops.object.transform_apply(scale=True)
    o.rotation_euler=Euler((rot_x,0,0)); bpy.ops.object.transform_apply(rotation=True)
    return o

def parent_to(c,p): c.parent=p

# ---------------------------------------------------------------- forearm + watch
arm=bpy.data.objects.new("ArmRoot",None); scene.collection.objects.link(arm)
arm.location=(-0.4,-0.1,-0.36); arm.rotation_euler=Euler((math.radians(-8),math.radians(10),math.radians(26)))
bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=0.055,radius2=0.047,depth=0.46)
fa=bpy.context.active_object; fa.name="Forearm"; bpy.ops.object.shade_smooth(); fa.data.materials.append(SLEEVE)
parent_to(fa,arm); fa.location=(0,0,-0.05)
bpy.ops.mesh.primitive_torus_add(major_radius=0.056,minor_radius=0.01)
cuff=bpy.context.active_object; cuff.name="Cuff"; bpy.ops.object.shade_smooth(); cuff.data.materials.append(STRAP)
parent_to(cuff,arm); cuff.location=(0,0,0.14)
for i,zz in enumerate((0.065,-0.065)):
    b=box(f"Strap{i}",0.11,0.028,0.10,STRAP,0.006); parent_to(b,arm); b.location=(0,-0.045,zz)
wbody=box("WatchBody",0.1,0.085,0.028,METAL,0.008); parent_to(wbody,arm); wbody.location=(0,-0.062,0)
wface=quad("WatchFace",0.084,0.07); wfmat,wfemis=mat_emit("WatchFace_m",img=os.path.join(OUT,"watch_face.png"),strength=1.6)
wface.data.materials.append(wfmat); parent_to(wface,arm); wface.location=(0,-0.078,0)
bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=0.008,depth=0.012)
crown=bpy.context.active_object; crown.name="Crown"; crown.rotation_euler=Euler((0,math.pi/2,0))
bpy.ops.object.shade_smooth(); cm,_=mat_emit("Crown_m",color=(0.2,1,0.5),strength=0.4); crown.data.materials.append(cm)
parent_to(crown,arm); crown.location=(0.052,-0.06,0.02)

# emitter nub on top of the watch where the beam originates
bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=0.012,depth=0.006)
emit=bpy.context.active_object; emit.name="Emitter"; em_m,em_emis=mat_emit("Emit_m",color=(0.5,1,0.9),strength=0.0)
bpy.ops.object.shade_smooth(); emit.data.materials.append(em_m); parent_to(emit,arm); emit.location=(0,-0.08,0.04)
emit_world = arm.matrix_world @ Vector((0,-0.085,0.05))

# ---------------------------------------------------------------- projection glow (one soft camera-facing wash from the watch)
# A solid cone / thin rays both misread; a single faint camera-facing gradient
# quad reads as the projector's glow without looking like an object.
ray_ops=[]
glow_m=bpy.data.materials.new("Glow"); glow_m.use_nodes=True
gnt=glow_m.node_tree; gnt.nodes.clear(); gout=gnt.nodes.new('ShaderNodeOutputMaterial')
gem=gnt.nodes.new('ShaderNodeEmission'); gem.inputs['Color'].default_value=(0.4,1.0,0.9,1); gem.inputs['Strength'].default_value=1.4
gtr=gnt.nodes.new('ShaderNodeBsdfTransparent'); gmx=gnt.nodes.new('ShaderNodeMixShader')
gop=gnt.nodes.new('ShaderNodeValue'); gop.label='Gop'; gop.outputs[0].default_value=0.0
gtc=gnt.nodes.new('ShaderNodeTexCoord'); gsp=gnt.nodes.new('ShaderNodeSeparateXYZ')
gnt.links.new(gtc.outputs['Generated'], gsp.inputs['Vector'])
# radial-ish falloff: fade toward edges (x) and toward the top (y)
gdx=gnt.nodes.new('ShaderNodeMath'); gdx.operation='SUBTRACT'; gdx.inputs[1].default_value=0.5
gnt.links.new(gsp.outputs['X'], gdx.inputs[0])
gax=gnt.nodes.new('ShaderNodeMath'); gax.operation='ABSOLUTE'; gnt.links.new(gdx.outputs[0], gax.inputs[0])
gfx=gnt.nodes.new('ShaderNodeMapRange'); gfx.inputs['From Min'].default_value=0.0; gfx.inputs['From Max'].default_value=0.5
gfx.inputs['To Min'].default_value=1.0; gfx.inputs['To Max'].default_value=0.0; gnt.links.new(gax.outputs[0], gfx.inputs['Value'])
gfy=gnt.nodes.new('ShaderNodeMapRange'); gfy.inputs['From Min'].default_value=0.0; gfy.inputs['From Max'].default_value=1.0
gfy.inputs['To Min'].default_value=0.9; gfy.inputs['To Max'].default_value=0.0; gnt.links.new(gsp.outputs['Y'], gfy.inputs['Value'])
gm1=gnt.nodes.new('ShaderNodeMath'); gm1.operation='MULTIPLY'; gnt.links.new(gfx.outputs[0], gm1.inputs[0]); gnt.links.new(gfy.outputs[0], gm1.inputs[1])
gm2=gnt.nodes.new('ShaderNodeMath'); gm2.operation='MULTIPLY'; gnt.links.new(gm1.outputs[0], gm2.inputs[0]); gnt.links.new(gop.outputs[0], gm2.inputs[1])
gnt.links.new(gm2.outputs[0], gmx.inputs['Fac'])
gnt.links.new(gtr.outputs[0], gmx.inputs[1]); gnt.links.new(gem.outputs[0], gmx.inputs[2])
gnt.links.new(gmx.outputs[0], gout.inputs['Surface'])
bpy.ops.mesh.primitive_plane_add(size=1)
glow=bpy.context.active_object; glow.name="Glow"; glow.scale=(0.5,0.62,1); bpy.ops.object.transform_apply(scale=True)
glow.data.materials.append(glow_m)
glow.rotation_euler=Euler((math.radians(90),0,0))                 # face the camera (-Y)
glow.location=(0.02, emit_world.y+0.12, emit_world.z+0.26)        # behind the panels, rising from the watch
ray_ops=[gop]

# ---------------------------------------------------------------- the holographic menu panels (parented to a pivot)
pivot=bpy.data.objects.new("MenuPivot",None); scene.collection.objects.link(pivot)
from PIL import Image as _Img
def aspect(fn): w,h=_Img.open(os.path.join(OUT,fn)).size; return w/h
LH=0.46; PAD=0.022; D=0.028
holo_refs=[]; trim_emis=[]
def panel(name,img_file):
    img=os.path.join(OUT,img_file)
    sh=LH-2*PAD; sw=sh*aspect(img_file); w=sw+2*PAD
    body=box(name+"_body",w,LH,D,BODY,0.012)
    scr=quad(name+"_screen",sw,sh); sm,refs=holo_screen(name+"_sm",img); scr.data.materials.append(sm)
    parent_to(scr,body); scr.location=(0,-(D/2+0.001),0); holo_refs.append(refs)
    fr=quad(name+"_trim",sw+PAD*0.7,sh+PAD*0.7); tm,te=holo_trim(name+"_tm")
    wf=fr.modifiers.new('w','WIREFRAME'); wf.thickness=0.005; wf.use_replace=True
    fr.data.materials.append(tm); parent_to(fr,body); fr.location=(0,-(D/2+0.0006),0); trim_emis.append(te)
    parent_to(body,pivot); return body,w
center,Cw=panel("Center","screen_center.png")
left,Lw  =panel("Left","screen_left.png")
right,Rw =panel("Right","screen_right.png")

arc=math.radians(16); GAP=0.012
center.location=(0,0,0)
left.location =(-(Cw/2+GAP+Lw/2*math.cos(arc)), -Lw/2*math.sin(arc),0); left.rotation_euler=Euler((0,0,arc))
right.location=( (Cw/2+GAP+Rw/2*math.cos(arc)), -Rw/2*math.sin(arc),0); right.rotation_euler=Euler((0,0,-arc))

# ---------------------------------------------------------------- animation (project UP)
def key(o,f,loc=None,scale=None):
    if loc is not None: o.location=loc; o.keyframe_insert('location',frame=f)
    if scale is not None: o.scale=scale; o.keyframe_insert('scale',frame=f)
def vkey(node,f,val): node.outputs[0].default_value=val; node.outputs[0].keyframe_insert('default_value',frame=f)
def ikey(emis,f,val): emis.inputs['Strength'].default_value=val; emis.inputs['Strength'].keyframe_insert('default_value',frame=f)

watch_pos=arm.matrix_world@Vector((0,-0.09,0.02))
menu_pos =Vector((0.02,-0.12,0.10))   # above the watch

F_PRESS=10
# pivot rises out of the watch (dominant vertical motion) with a soft overshoot
key(pivot,1,       loc=watch_pos, scale=(0.08,0.08,0.08))
key(pivot,F_PRESS, loc=watch_pos, scale=(0.12,0.12,0.12))
key(pivot,34,      loc=menu_pos,  scale=(1.03,1.03,1.03))
key(pivot,40,      loc=menu_pos,  scale=(1.0,1.0,1.0))

# per-panel scan-reveal (staggered: center, then sides) + opacity fade-in
stagger=[('C',12),('L',15),('R',15)]
for (lbl,start),refs in zip(stagger, holo_refs):
    thr,op,flk=refs['thr'],refs['op'],refs['flk']
    vkey(thr,start,-0.35); vkey(thr,start+22,0.30)                      # scan wipe bottom->top
    vkey(op,start,0.0);    vkey(op,start+6,0.92); vkey(op,start+22,0.9) # fade in to translucent
# trim borders fade in with their panel
for (lbl,start),te in zip(stagger, trim_emis):
    ikey(te,start,0.0); ikey(te,start+10,3.0)

# holographic flicker on every panel (emission+alpha jitter), stronger during build, subtle idle
for refs in holo_refs:
    flk=refs['flk']
    for f in range(1,57,2):
        base=1.0 if f>42 else (0.85 if f<F_PRESS else 1.0)
        amp =0.05 if f>42 else 0.16
        vkey(flk,f, max(0.4, base+random.uniform(-amp,amp)))

# projection rays: snap on at press, bright while projecting, fade as menu solidifies, with flicker
for rop in ray_ops:
    vkey(rop,1,0.0); vkey(rop,F_PRESS,0.0); vkey(rop,F_PRESS+2,0.55); vkey(rop,30,0.32); vkey(rop,46,0.1); vkey(rop,54,0.04)
    for f in range(F_PRESS,52,2):
        vkey(rop,f, max(0.0, (0.5 if f<30 else 0.22)+random.uniform(-0.12,0.12)))
# emitter nub glows on press
ikey(em_emis,1,0.0); ikey(em_emis,F_PRESS,0.0); ikey(em_emis,F_PRESS+2,6.0); ikey(em_emis,20,2.0); ikey(em_emis,48,1.2)
# watch face: idle pulse then flash on press, dim while projecting
ikey(wfemis,1,1.4); ikey(wfemis,5,2.2); ikey(wfemis,9,1.5); ikey(wfemis,F_PRESS,4.5); ikey(wfemis,F_PRESS+4,1.1); ikey(wfemis,48,1.0)

# ---------------------------------------------------------------- lights, world, camera
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.01,0.013,0.015,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.08
def area(name,loc,rot,energy,size,color=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.energy=energy; l.size=size; l.color=color
    o=bpy.data.objects.new(name,l); scene.collection.objects.link(o); o.location=loc; o.rotation_euler=Euler(rot)
area("Key",(-0.9,-1.1,0.7),(math.radians(55),0,math.radians(-38)),90,1.1,(0.75,0.9,1.0))
area("Fill",(1.0,-1.0,0.1),(math.radians(80),0,math.radians(40)),30,1.4,(0.8,0.95,1.0))
area("Rim",(0.2,1.0,0.9),(math.radians(120),0,math.radians(10)),70,1.0,(0.4,1.0,0.75))

cam_data=bpy.data.cameras.new("Cam"); cam_data.lens=30
cam=bpy.data.objects.new("Cam",cam_data); scene.collection.objects.link(cam); scene.camera=cam
cam.location=(0.0,-1.5,-0.02); look=Vector((0.0,0,-0.05))
cam.rotation_euler=(look-cam.location).to_track_quat('-Z','Y').to_euler()

scene.render.filepath=os.path.join(ANIM,"f")
bpy.ops.render.render(animation=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"canopy_watch_anim.blend"))
print("DONE holo anim ->", ANIM)
