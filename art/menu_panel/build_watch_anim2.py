#!/usr/bin/env python3
"""
Menu open v2: a wood-framed panel that GHOST-FLICKERS into existence from the
wrist watch. No hologram beam. Panels are OPAQUE (not see-through) once solid;
the "ghostly" feel comes from the panel flickering on/off as it forms, plus a
subtle ongoing flicker once settled.

Theme: mossbark (green). Renders Cycles image sequence to out/anim/.
Run:  python3 art/menu_panel/build_watch_anim2.py
"""
import bpy, os, math, random
from mathutils import Vector, Euler
from PIL import Image as _Img

HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,"out")
WOOD=os.path.join(OUT,"wood"); ANIM=os.path.join(OUT,"anim")
os.makedirs(ANIM,exist_ok=True); random.seed(11)
THEME="mossbark"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'; scene.cycles.device='CPU'; scene.cycles.samples=52
scene.cycles.use_denoising=True
scene.render.resolution_x=1024; scene.render.resolution_y=640; scene.render.fps=30
scene.frame_start=1; scene.frame_end=58
scene.view_settings.view_transform='Standard'; scene.view_settings.exposure=-0.05
scene.render.image_settings.file_format='PNG'

def imsize(p): w,h=_Img.open(p).size; return w,h

# ---------- materials ----------
def mat_solid(name,base,rough,metal=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*base,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    return m,b

def mat_emit(name,img=None,color=(0.2,1,0.5),strength=1.6):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value=strength
    if img:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); t.image.colorspace_settings.name='sRGB'
        nt.links.new(t.outputs['Color'],em.inputs['Color'])
    else: em.inputs['Color'].default_value=(*color,1)
    nt.links.new(em.outputs['Emission'],out.inputs['Surface'])
    return m,em

SLEEVE,_=mat_solid("Sleeve",(0.035,0.042,0.05),0.8)
STRAP,_=mat_solid("Strap",(0.03,0.035,0.032),0.6)
METAL,_=mat_solid("Metal",(0.06,0.07,0.08),0.35,0.8)

vis_nodes=[]; flick_nodes=[]

def screen_mat(name,img):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); t.image.colorspace_settings.name='sRGB'
    em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(t.outputs['Color'],em.inputs['Color'])
    flk=nt.nodes.new('ShaderNodeValue'); flk.label='Flk'; flk.outputs[0].default_value=1.0
    es=nt.nodes.new('ShaderNodeMath'); es.operation='MULTIPLY'; es.inputs[1].default_value=1.6
    nt.links.new(flk.outputs[0],es.inputs[0]); nt.links.new(es.outputs[0],em.inputs['Strength'])
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader')
    vis=nt.nodes.new('ShaderNodeValue'); vis.label='Vis'; vis.outputs[0].default_value=0.0
    nt.links.new(vis.outputs[0],mx.inputs['Fac'])
    nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2])
    nt.links.new(mx.outputs[0],out.inputs['Surface'])
    vis_nodes.append(vis); flick_nodes.append(flk)
    return m

def frame_mat(name,img):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=0.62
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); t.image.colorspace_settings.name='sRGB'
    nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
    vis=nt.nodes.new('ShaderNodeValue'); vis.label='Vis'; vis.outputs[0].default_value=0.0
    am=nt.nodes.new('ShaderNodeMath'); am.operation='MULTIPLY'
    nt.links.new(t.outputs['Alpha'],am.inputs[0]); nt.links.new(vis.outputs[0],am.inputs[1])
    nt.links.new(am.outputs[0],b.inputs['Alpha'])
    vis_nodes.append(vis)
    return m

def body_mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(0.02,0.025,0.022,1); b.inputs['Roughness'].default_value=0.6
    vis=m.node_tree.nodes.new('ShaderNodeValue'); vis.label='Vis'; vis.outputs[0].default_value=0.0
    m.node_tree.links.new(vis.outputs[0],b.inputs['Alpha'])
    vis_nodes.append(vis)
    return m

# ---------- geo helpers ----------
def quad(name,w,h):
    bpy.ops.mesh.primitive_plane_add(size=2); o=bpy.context.active_object; o.name=name
    o.scale=(w/2,h/2,1); bpy.ops.object.transform_apply(scale=True)
    o.rotation_euler=Euler((math.pi/2,0,0)); bpy.ops.object.transform_apply(rotation=True)
    return o
def boxm(name,w,h,d,mat,bevel=0.008):
    bpy.ops.mesh.primitive_cube_add(size=2); o=bpy.context.active_object; o.name=name
    o.scale=(w/2,d/2,h/2); bpy.ops.object.transform_apply(scale=True)
    mo=o.modifiers.new('bv','BEVEL'); mo.width=bevel; mo.segments=3; bpy.ops.object.shade_flat()
    o.data.materials.append(mat); return o
def par(c,p): c.parent=p

# ---------- forearm + watch ----------
arm=bpy.data.objects.new("ArmRoot",None); scene.collection.objects.link(arm)
arm.location=(-0.4,-0.1,-0.4); arm.rotation_euler=Euler((math.radians(-8),math.radians(10),math.radians(26)))
bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=0.055,radius2=0.047,depth=0.46)
fa=bpy.context.active_object; fa.name="Forearm"; bpy.ops.object.shade_smooth(); fa.data.materials.append(SLEEVE); par(fa,arm); fa.location=(0,0,-0.05)
bpy.ops.mesh.primitive_torus_add(major_radius=0.056,minor_radius=0.01)
cuff=bpy.context.active_object; cuff.name="Cuff"; bpy.ops.object.shade_smooth(); cuff.data.materials.append(STRAP); par(cuff,arm); cuff.location=(0,0,0.14)
for i,zz in enumerate((0.065,-0.065)):
    b=boxm(f"Strap{i}",0.11,0.10,0.028,STRAP,0.006); par(b,arm); b.location=(0,-0.045,zz)
wb=boxm("WatchBody",0.1,0.085,0.028,METAL,0.008); par(wb,arm); wb.location=(0,-0.062,0)
wf=quad("WatchFace",0.084,0.07); wfm,wfe=mat_emit("WatchFace_m",img=os.path.join(OUT,"watch_face.png"),strength=1.6)
wf.data.materials.append(wfm); par(wf,arm); wf.location=(0,-0.078,0)
bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=0.008,depth=0.012)
cr=bpy.context.active_object; cr.name="Crown"; cr.rotation_euler=Euler((0,math.pi/2,0)); bpy.ops.object.shade_smooth()
crm,_=mat_emit("Crown_m",color=(0.2,1,0.5),strength=0.4); cr.data.materials.append(crm); par(cr,arm); cr.location=(0.052,-0.06,0.02)

# ---------- wood-framed panels ----------
pivot=bpy.data.objects.new("MenuPivot",None); scene.collection.objects.link(pivot)
PH=0.52; D=0.03
def panel(name, which):
    fimg=os.path.join(WOOD,f"frame_{which}_{THEME}.png")
    simg=os.path.join(WOOD,f"screen_{which}_{THEME}.png")
    fw,fh=imsize(fimg); sw,sh=imsize(os.path.join(OUT,{'center':'screen_center.png','left':'screen_left.png','right':'screen_right.png'}[which]))
    frameW=PH*fw/fh; scrH=PH*sh/fh; scrW=PH*sw/fh
    body=boxm(name+"_body", frameW*0.98, PH*0.98, D, body_mat(name+"_bm"))
    scr=quad(name+"_scr", scrW, scrH); scr.data.materials.append(screen_mat(name+"_sm", simg))
    par(scr,body); scr.location=(0,-(D/2+0.001),0)
    fr=quad(name+"_frame", frameW, PH); fr.data.materials.append(frame_mat(name+"_fm", fimg))
    par(fr,body); fr.location=(0,-(D/2+0.004),0)
    par(body,pivot); return body,frameW
center,Cw=panel("Center","center")
left,Lw  =panel("Left","left")
right,Rw =panel("Right","right")
arc=math.radians(15); GAP=0.016
center.location=(0,0,0)
left.location=(-(Cw/2+GAP+Lw/2*math.cos(arc)),-Lw/2*math.sin(arc),0); left.rotation_euler=Euler((0,0,arc))
right.location=((Cw/2+GAP+Rw/2*math.cos(arc)),-Rw/2*math.sin(arc),0); right.rotation_euler=Euler((0,0,-arc))

# ---------- animation ----------
def key(o,f,loc=None,scale=None):
    if loc is not None:o.location=loc;o.keyframe_insert('location',frame=f)
    if scale is not None:o.scale=scale;o.keyframe_insert('scale',frame=f)
def vk(node,f,val): node.outputs[0].default_value=val; node.outputs[0].keyframe_insert('default_value',frame=f)
def ik(em,f,val): em.inputs['Strength'].default_value=val; em.inputs['Strength'].keyframe_insert('default_value',frame=f)

watch_pos=arm.matrix_world@Vector((0,-0.09,0.02)); menu_pos=Vector((0.02,-0.12,0.10))
F=10
key(pivot,1,loc=watch_pos,scale=(0.3,0.3,0.3))
key(pivot,F,loc=watch_pos,scale=(0.34,0.34,0.34))
key(pivot,32,loc=menu_pos,scale=(1.03,1.03,1.03))
key(pivot,40,loc=menu_pos,scale=(1.0,1.0,1.0))

# ghostly flicker: opaque on/off while forming, then solid with subtle idle dips
vis_seq=[(1,0.0),(F,0.0)]
for f in range(F+1,31):
    p=(f-(F+1))/19.0
    on = random.random() < (0.25+0.75*p)
    vis_seq.append((f, 1.0 if on else 0.0))
vis_seq += [(31,1.0),(33,1.0),(43,1.0),(44,0.25),(45,1.0),(50,1.0),(51,0.35),(52,1.0),(58,1.0)]
for vis in vis_nodes:
    for f,v in vis_seq: vk(vis,f,v)
# screen emission flicker (brightness jitter), stronger while forming
for flk in flick_nodes:
    for f in range(1,59,1):
        if f<F: val=1.0
        elif f<32: val=random.choice([0.4,1.9,1.3,0.7,1.6])
        else: val=1.0 if (f%7) else 1.4
        if f%1==0 and (f<32 or f%3==0): vk(flk,f,val)
# watch face pulse + flash
ik(wfe,1,1.4); ik(wfe,5,2.2); ik(wfe,9,1.5); ik(wfe,F,4.5); ik(wfe,F+4,1.2); ik(wfe,48,1.0)

# ---------- lights / world / camera ----------
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.012,0.015,0.016,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.15
def area(name,loc,rot,energy,size,color=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.energy=energy; l.size=size; l.color=color
    o=bpy.data.objects.new(name,l); scene.collection.objects.link(o); o.location=loc; o.rotation_euler=Euler(rot)
area("Key",(-0.9,-1.1,0.7),(math.radians(55),0,math.radians(-38)),110,1.1,(0.85,0.95,1.0))
area("Fill",(1.0,-1.0,0.1),(math.radians(80),0,math.radians(40)),45,1.4,(1.0,0.9,0.7))
area("Rim",(0.2,1.0,0.9),(math.radians(120),0,math.radians(10)),70,1.0,(0.5,1.0,0.7))

cam_data=bpy.data.cameras.new("Cam"); cam_data.lens=30
cam=bpy.data.objects.new("Cam",cam_data); scene.collection.objects.link(cam); scene.camera=cam
cam.location=(0.0,-1.62,-0.02); look=Vector((0.0,0,-0.05))
cam.rotation_euler=(look-cam.location).to_track_quat('-Z','Y').to_euler()

scene.render.filepath=os.path.join(ANIM,"f")
bpy.ops.render.render(animation=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"canopy_watch_anim2.blend"))
print("DONE wood ghost-flicker anim ->",ANIM)
