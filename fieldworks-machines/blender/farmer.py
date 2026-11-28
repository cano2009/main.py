# Fieldworks farmer (original design, mid-poly): straw hat with a band, rolled-sleeve shirt, denim overalls with buckles,
# a bib pocket and stitched seams, work gloves, boots. About 1.75 m tall. Nodes the game animates, each with its pivot at
# the joint: hips (whole body bob), torso, head, armL / armR (shoulders), legL / legR (hips); 'hand' (right hand socket).
# Held tools, each its own model with the grip at the origin: tool_hoe, tool_seed, tool_water, tool_sickle.
# Game coordinates (x right, y up, z forward = the way the farmer faces). Usage: blender -b --python farmer.py -- <models dir> [preview]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import factory_parts as F
from power_yard import *
from implements import mk_node

SKIN = '#e2a57a'; SKIND = '#c98a60'; SHIRT = '#c84a3a'; SHIRTD = '#a63a2c'; DENIM = '#3d5f8f'; DENIMD = '#2f4a70'; STITCH = '#e8b45a'
HAT = '#e3c27a'; HATD = '#c9a45a'; BAND = '#7a3a2a'; BOOT = '#5a3c26'; BOOTD = '#3f2a1a'; GLOVE = '#b8864e'; HAIR = '#5a3a22'; EYE = '#1e2124'
F.ROLE.update({SKIN: (0.7, 0.0), SKIND: (0.7, 0.0), SHIRT: (0.8, 0.0), SHIRTD: (0.8, 0.0), DENIM: (0.85, 0.0), DENIMD: (0.85, 0.0), STITCH: (0.7, 0.0),
               HAT: (0.9, 0.0), HATD: (0.9, 0.0), BAND: (0.8, 0.0), BOOT: (0.55, 0.0), BOOTD: (0.6, 0.0), GLOVE: (0.75, 0.0), HAIR: (0.85, 0.0), EYE: (0.3, 0.0)})

HIP = 0.92; SH = 1.42

def leg(s):
    def build():
        gb(0.19, 0.44, 0.2, 0, -0.22, 0, DENIM, 0.05)                       # thigh
        gb(0.18, 0.4, 0.19, 0, -0.6, 0, DENIM, 0.05)                        # shin
        gb(0.012, 0.8, 0.012, s * 0.095, -0.42, 0, STITCH, 0.0)              # outer seam
        gb(0.2, 0.06, 0.21, 0, -0.76, 0, DENIMD, 0.02)                      # rolled cuff
        gb(0.2, 0.14, 0.3, 0, -0.85, 0.04, BOOT, 0.04)                      # boot
        gb(0.21, 0.04, 0.31, 0, -0.91, 0.04, BOOTD, 0.015)                  # sole
        gb(0.18, 0.05, 0.08, 0, -0.8, 0.17, BOOTD, 0.02)                    # toe cap
    mk_node('legL' if s < 0 else 'legR', (s * 0.11, HIP, 0), build)

def arm(s):
    def build():
        gb(0.16, 0.3, 0.17, 0, -0.14, 0, SHIRT, 0.05)                       # upper arm, sleeve
        gb(0.17, 0.06, 0.18, 0, -0.3, 0, SHIRTD, 0.02)                      # rolled cuff
        gb(0.13, 0.26, 0.14, 0, -0.45, 0, SKIN, 0.045)                      # forearm
        gb(0.15, 0.14, 0.15, 0, -0.64, 0.01, GLOVE, 0.04)                   # gloved hand
        gb(0.155, 0.04, 0.155, 0, -0.57, 0.01, SKIND, 0.01)                 # glove cuff
    mk_node('armL' if s < 0 else 'armR', (s * 0.27, SH, 0), build)

def body():
    # hips: the overalls seat, belt line and pockets
    gb(0.42, 0.22, 0.26, 0, HIP + 0.04, 0, DENIM, 0.06)
    for s in (-1, 1): gb(0.12, 0.1, 0.012, s * 0.1, HIP + 0.05, -0.132, DENIMD, 0.006)      # back pockets
    T = HIP - (HIP + 0.15); T2 = SH - (HIP + 0.15)   # heights relative to the torso pivot
    def torso():
        gb(0.44, 0.44, 0.27, 0, T + 0.36, 0, SHIRT, 0.07)               # shirt
        gb(0.36, 0.3, 0.02, 0, T + 0.3, 0.14, DENIM, 0.01)              # overall bib
        gb(0.16, 0.1, 0.012, 0, T + 0.33, 0.152, DENIMD, 0.004)         # bib pocket
        gb(0.03, 0.02, 0.006, -0.04, T + 0.39, 0.156, '#e8e2d0', 0.0)  # a pencil in the pocket
        for s in (-1, 1):
            gbar((s * 0.13, T + 0.45, 0.148), (s * 0.13, T + 0.58, 0.1), 0.055, 0.016, DENIM)    # strap up the chest
            gbar((s * 0.13, T + 0.58, 0.1), (s * 0.13, T + 0.6, -0.1), 0.055, 0.016, DENIM)     # over the shoulder
            gbar((s * 0.13, T + 0.6, -0.1), (s * 0.12, T + 0.3, -0.148), 0.055, 0.016, DENIM)   # down the back
            fcyl('+z', (s * 0.13, T + 0.44, 0.15), 0, 0, 0.0, 0.025, 0.012, STITCH, verts=8)    # buckles
        gb(0.38, 0.012, 0.012, 0, T + 0.16, 0.148, STITCH, 0.0)          # stitched waist seam
        gb(0.2, 0.06, 0.2, 0, T2 + 0.02, 0, SHIRT, 0.02)                    # collar
        gb(0.1, 0.06, 0.1, 0, T2 + 0.07, 0, SKIN, 0.02)                     # neck
        def head():
            gb(0.27, 0.29, 0.26, 0, 0.16, 0, SKIN, 0.07)                   # head
            gb(0.28, 0.08, 0.27, 0, 0.27, -0.01, HAIR, 0.03)                # hair under the hat
            gb(0.28, 0.12, 0.06, 0, 0.17, -0.12, HAIR, 0.02)                # back of the hair
            for s in (-1, 1):
                gb(0.035, 0.05, 0.012, s * 0.06, 0.17, 0.131, EYE, 0.006)   # eyes
                gb(0.06, 0.015, 0.012, s * 0.06, 0.215, 0.131, HAIR, 0.0)   # brows
                gb(0.03, 0.06, 0.05, s * 0.142, 0.15, 0, SKIND, 0.01)       # ears
            gb(0.05, 0.05, 0.04, 0, 0.12, 0.14, SKIND, 0.015)               # nose
            gb(0.09, 0.02, 0.01, 0, 0.07, 0.131, '#9a4a3a', 0.0)            # smile
            gc(0.3, 0.025, 0, 0.3, 0, HAT, verts=24, bevel=0.01)            # hat brim
            gc(0.17, 0.15, 0, 0.38, 0, HAT, verts=20, bevel=0.03, r2=0.15)  # crown
            gc(0.172, 0.04, 0, 0.33, 0, BAND, verts=20, bevel=0.005)        # band
            for k in range(10): a = k / 10 * math.tau; gb(0.01, 0.008, 0.06, math.cos(a) * 0.25, 0.315, math.sin(a) * 0.25, HATD, 0.0).rotation_euler = (0, a, 0)   # weave marks
        mk_node('head', (0, T2 + 0.1, 0), head)
    mk_node('torso', (0, HIP + 0.15, 0), torso)

def farmer():
    def all_():
        body(); leg(-1); leg(1); arm(-1); arm(1)
    mk_node('hips', (0, 0, 0), all_)
    # the hand socket on the right arm, at the palm
    h = empty('hand', (0.27, -0.0, SH - 0.66)); bpy.context.view_layer.update()
    ar = bpy.data.objects['armR']; h.parent = ar; h.matrix_parent_inverse = ar.matrix_world.inverted()

def tool_hoe():
    gc(0.018, 1.2, 0, 0.35, 0, '#a07a50', verts=10)                      # handle (grip at the origin)
    gb(0.04, 0.05, 0.06, 0, 0.95, 0.03, GRAPH, 0.008)                    # collar
    g = gb(0.16, 0.02, 0.12, 0, 0.92, 0.1, '#9aa1a6', 0.004); g.rotation_euler = (0.4, 0, 0)   # blade
def tool_seed():
    gc(0.1, 0.18, 0, -0.06, 0.05, '#c9b48a', verts=12, bevel=0.03, r2=0.08)   # sack
    gc(0.06, 0.04, 0, 0.05, 0.05, '#a08a5a', verts=10)                    # tied neck
    fblock('+z', (0, -0.06, 0.145), 0, 0, 0.0, 0.08, 0.06, 0.006, '#3f8a4f', 0.0)   # sprout print
def tool_water():
    gc(0.09, 0.16, 0, -0.08, 0.1, '#5a9ad6', verts=16, bevel=0.01)       # can
    gbar((0, -0.05, 0.18), (0, 0.06, 0.36), 0.03, 0.03, '#4a86c0')       # spout
    gc(0.035, 0.03, 0, 0.07, 0.37, '#9aa1a6', axis='z', verts=10)         # rose
    gbar((0, 0.02, 0.02), (0, 0.06, 0.12), 0.025, 0.02, '#3f6fb0')       # handle
def tool_sickle():
    gc(0.02, 0.22, 0, -0.04, 0, '#8a6440', verts=10)                       # handle
    for k in range(7):                                                     # curved blade
        a0, a1 = k / 7 * math.pi * 0.9, (k + 1) / 7 * math.pi * 0.9
        gbar((0, 0.08 + math.sin(a0) * 0.14, 0.14 - math.cos(a0) * 0.14), (0, 0.08 + math.sin(a1) * 0.14, 0.14 - math.cos(a1) * 0.14), 0.006, 0.03, '#c9ced2')

MODELS = {'ch_farmer': farmer, 'ch_tool_hoe': tool_hoe, 'ch_tool_seed': tool_seed, 'ch_tool_water': tool_water, 'ch_tool_sickle': tool_sickle}

if __name__ == '__main__':
    out, prefix = args()
    for name, fn in MODELS.items():
        reset(); F.LEDS.clear(); fn(); export(os.path.join(out, name + '.glb')); print('exported', name)
        if prefix and name == 'ch_farmer': preview(f'{prefix}_{name}.png', cam_loc=(1.6, -2.6, 1.6), target=(0, 0, 0.95), lens=45, size=(700, 800))
