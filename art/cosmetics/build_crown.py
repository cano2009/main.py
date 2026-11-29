#!/usr/bin/env python3
"""Canopy — 'Ridge Crown' legendary cosmetic (royal coronet).

An original, classic royal-crown form built procedurally: a scalloped gold
band whose top edge rises into rounded ball-tipped points, beaded top/bottom
rims, decorative moldings, and ruby cabochons set in gold bezels around the
band. Rendered as clean white studio product shots + a transparent game icon,
and exported as a GLB for Unity.

Headless Blender (bpy 5.x), Cycles-CPU. Original geometry, no copied assets.
Run:  python3 art/cosmetics/build_crown.py
"""
import math, os
import bpy, bmesh
from mathutils import Vector

OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------- materials
def mat(name, color, metallic=0.0, rough=0.3, transmission=0.0, emission=None, emis_str=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    def setv(keys, val):
        for k in keys:
            if k in b.inputs: b.inputs[k].default_value = val; return
    setv(["Base Color"], (*color, 1.0)); setv(["Metallic"], metallic); setv(["Roughness"], rough)
    setv(["Transmission Weight", "Transmission"], transmission); setv(["IOR"], 1.77)
    setv(["Coat Weight", "Coat"], coat)
    if emission is not None:
        setv(["Emission Color", "Emission"], (*emission, 1.0)); setv(["Emission Strength"], emis_str)
    return m

GOLD   = mat("Gold",   (0.96, 0.62, 0.12), metallic=1.0, rough=0.28)
GOLD_B = mat("GoldBright",(1.0, 0.70, 0.18), metallic=1.0, rough=0.20)
RUBY   = mat("Ruby",   (0.42, 0.012, 0.028), metallic=0.0, rough=0.26, transmission=0.0, coat=0.12)

parts = []
def take(material, smooth=True):
    o = bpy.context.active_object
    o.data.materials.append(material)
    if smooth: bpy.ops.object.shade_smooth()
    parts.append(o); return o

# ---------------------------------------------------------------- crown wall
R      = 1.00      # radius
Z0     = 0.0       # bottom
VALLEY = 0.55      # height of the band top edge between points
# alternating points: 5 tall + 5 short, each with a ball tip
TALL, SHORT = 5, 5
peaks = []
for k in range(TALL):
    peaks.append((k/TALL*math.tau, 0.74, 0.075))                 # (angle, amp, ball r)
for k in range(SHORT):
    peaks.append((k/SHORT*math.tau + math.tau/(2*TALL), 0.46, 0.06))

def adiff(a, b):
    d = abs((a - b) % math.tau)
    return min(d, math.tau - d)

W = 0.28
def profile(theta):
    h = 0.0
    for (c, amp, _r) in peaks:
        h = max(h, amp * math.exp(-(adiff(theta, c) / W) ** 2))
    return VALLEY + h

SEG = 220
me = bpy.data.meshes.new("CrownWall"); verts = []; faces = []
for i in range(SEG):
    th = i / SEG * math.tau
    rr = R * (1.0 - 0.015 * math.cos(0))      # keep cylindrical
    verts.append((math.cos(th)*rr, math.sin(th)*rr, profile(th)))   # top edge (scalloped)
for i in range(SEG):
    th = i / SEG * math.tau
    verts.append((math.cos(th)*R, math.sin(th)*R, Z0))              # bottom edge
for i in range(SEG):
    ni = (i + 1) % SEG
    faces.append((i, ni, SEG + ni, SEG + i))
me.from_pydata(verts, [], faces); me.update()
wall = bpy.data.objects.new("CrownWall", me); scene.collection.objects.link(wall)
bpy.context.view_layer.objects.active = wall; wall.select_set(True)
# smooth + thickness
for p in me.polygons: p.use_smooth = True
sol = wall.modifiers.new("sol", 'SOLIDIFY'); sol.thickness = 0.055; sol.offset = 0.0
bpy.ops.object.modifier_apply(modifier="sol")
me.materials.append(GOLD)          # <-- assign gold to the band + points
parts.append(wall)

# ---------------------------------------------------------------- point ball tips
for (c, amp, br) in peaks:
    x, y = math.cos(c)*R, math.sin(c)*R
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=br,
                                         location=(x, y, VALLEY + amp + br*0.5))
    take(GOLD_B)

# ---------------------------------------------------------------- moldings (rims)
for zz, mr in ((Z0 + 0.05, 0.055), (VALLEY - 0.02, 0.045)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=mr,
                                     major_segments=96, minor_segments=18, location=(0, 0, zz))
    take(GOLD)

# ---------------------------------------------------------------- beaded rims
def bead_ring(z, count, rad, br):
    for j in range(count):
        a = j / count * math.tau
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=br,
                                             location=(math.cos(a)*rad, math.sin(a)*rad, z))
        take(GOLD_B)
bead_ring(Z0 + 0.02, 72, R + 0.03, 0.028)       # bottom beading
bead_ring(VALLEY + 0.01, 72, R + 0.015, 0.024)  # beading along the band top

# ---------------------------------------------------------------- ruby cabochons
NGEM = 10
for i in range(NGEM):
    a = (i + 0.5) / NGEM * math.tau
    nx, ny = math.cos(a), math.sin(a)
    gx, gy, gz = nx * (R + 0.015), ny * (R + 0.015), 0.30
    # gold bezel
    bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.03,
                                     major_segments=20, minor_segments=10, location=(gx, gy, gz))
    bz = bpy.context.active_object
    bz.rotation_euler = (math.radians(90), 0, a + math.radians(90)); take(GOLD)
    # domed cabochon
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=0.085,
                                         location=(gx, gy, gz))
    g = bpy.context.active_object
    g.scale = (1.0, 1.0, 0.55)
    g.rotation_euler = (math.radians(90), 0, a + math.radians(90))
    g.location = (gx + nx*0.02, gy + ny*0.02, gz)
    take(RUBY)

# ---------------------------------------------------------------- join
bpy.ops.object.select_all(action='DESELECT')
for p in parts: p.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
crown = bpy.context.active_object; crown.name = "RidgeCrown"
bpy.ops.object.shade_smooth()

# ---------------------------------------------------------------- export GLB
glb = os.path.join(OUT, "ridge_crown.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True)
print("exported", glb)

# ---------------------------------------------------------------- studio set
# Even mid-grey world so the gold metal reflects its own tint (reads as gold,
# not white); bright softbox lights supply the highlights and form.
world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.42, 0.43, 0.46, 1); bg.inputs[1].default_value = 1.0

# large bright softbox panels (emissive) for crisp gold highlights
EMIT = mat("Softbox", (1, 1, 1), emission=(1, 1, 1), emis_str=6.0)
def softbox(loc, rot, size=4.0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc)
    pl = bpy.context.active_object; pl.rotation_euler = rot
    pl.data.materials.append(EMIT)
    pl.visible_camera = False     # don't show the panels in frame
softbox((2.6, -3.0, 3.4), (math.radians(55), 0, math.radians(35)))
softbox((-3.2, -1.4, 2.4), (math.radians(60), 0, math.radians(-50)))
softbox((0.2, 3.6, 3.0), (math.radians(-60), 0, 0))

# floor as a shadow catcher (soft contact shadow, no white reflection on metal)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0.0))
floor = bpy.context.active_object
floor.is_shadow_catcher = True

aim = bpy.data.objects.new("Aim", None); aim.location = (0, 0, 0.45); scene.collection.objects.link(aim)
def area(name, loc, energy, size):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size
    ob = bpy.data.objects.new(name, ld); ob.location = loc; scene.collection.objects.link(ob)
    c = ob.constraints.new('TRACK_TO'); c.target = aim; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
    return ob
area("Key",  (3.2, -3.0, 3.8), 600, 6)
area("Fill", (-3.6, -1.8, 2.2), 250, 7)
area("Rim",  (0.5, 4.2, 3.2), 450, 5)

cam_d = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_d)
scene.collection.objects.link(cam); scene.camera = cam; cam_d.lens = 80

scene.render.engine = 'CYCLES'
try: scene.cycles.device = 'CPU'
except Exception: pass
scene.cycles.samples = 180
scene.cycles.use_denoising = True
scene.render.resolution_x = 1200; scene.render.resolution_y = 1200
scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGBA'

def look(az, el, dist, tz=0.45):
    t = Vector((0, 0, tz)); az, el = math.radians(az), math.radians(el)
    cam.location = t + Vector((math.cos(az)*math.cos(el), math.sin(az)*math.cos(el), math.sin(el)))*dist
    cam.rotation_euler = (t - cam.location).normalized().to_track_quat('-Z','Y').to_euler()

# studio shots (graded background)
scene.render.film_transparent = False
for nm, az, el in (("hero", -62, 15), ("front", -90, 10)):
    look(az, el, 5.3, tz=0.5); scene.render.filepath = os.path.join(OUT, f"crown_{nm}.png")
    bpy.ops.render.render(write_still=True); print("rendered", nm)

# transparent game icon
scene.render.film_transparent = True
look(-62, 18, 5.2, tz=0.5); scene.render.filepath = os.path.join(OUT, "crown_icon.png")
bpy.ops.render.render(write_still=True); print("rendered icon")
print("DONE")
