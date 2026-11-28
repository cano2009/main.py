# Fieldworks market stall (original design, mid-poly): timber frame on a low deck, a striped canvas awning on a sloped
# rafter frame, a counter with produce crates, a seed-packet rack, a weighing scale, a chalkboard price board on a post and
# a hanging sign. About 3.2 m wide, 2.2 m deep; the counter faces game +z. The chalkboard face is left plain for the game.
# Usage: blender -b --python stall.py -- <models dir> [preview prefix]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import factory_parts as F
from power_yard import *

OAK = '#a07a50'; OAKD = '#7a5a3c'; PLANK = '#c49a62'; CANVAS = '#ece6d6'; STRIPE = '#3f8a4f'; CHALK = '#2b3a33'; CRATE = '#b88a52'
F.ROLE.update({OAK: (0.8, 0.0), OAKD: (0.82, 0.0), PLANK: (0.8, 0.0), CANVAS: (0.9, 0.0), STRIPE: (0.88, 0.0), CHALK: (0.95, 0.0), CRATE: (0.82, 0.0)})
W = 3.2; D = 2.2

def produce(x, z, kind):
    """A crate heaped with one kind of produce."""
    gb(0.62, 0.22, 0.42, x, 0.95, z, CRATE, 0.015)
    for s in (-1, 1): gb(0.64, 0.03, 0.03, x, 1.0, z + s * 0.2, OAKD, 0.0)
    cols = {'tomato': ('#d9402e', 0.065), 'carrot': ('#e8782a', 0.05), 'pumpkin': ('#e8892a', 0.11), 'cabbage': ('#8fca5a', 0.1), 'radish': ('#c8304e', 0.05), 'corn': ('#f0c43a', 0.06)}
    c, r = cols[kind]; n = 0
    for i in range(5):
        for j in range(3):
            px, pz = x - 0.24 + i * 0.12, z - 0.13 + j * 0.13
            if r > 0.09 and (i + j) % 2: continue
            gc(r, r * 1.6 if kind in ('carrot', 'corn') else r * 1.7, px, 1.1 + (i * 7 + j * 3) % 3 * 0.015, pz, c, verts=10, bevel=r * 0.4)
            if kind in ('tomato', 'pumpkin', 'radish'): gc(0.012, 0.03, px, 1.1 + r * 0.9, pz, '#3f7a28', verts=6, bevel=0)

def stall():
    gb(W + 0.3, 0.12, D + 0.2, 0, 0.06, 0, PLANK, 0.02)                     # deck
    for k in range(9): gb(0.012, 0.005, D + 0.2, -W / 2 + 0.1 + k * 0.38, 0.122, 0, OAKD, 0.0)
    for x in (-W / 2 + 0.08, W / 2 - 0.08):                                  # posts: taller at the front
        gb(0.12, 2.55, 0.12, x, 1.35, D / 2 - 0.1, OAK, 0.02)
        gb(0.12, 2.15, 0.12, x, 1.15, -D / 2 + 0.1, OAK, 0.02)
        gbar((x, 2.62, D / 2 - 0.1), (x, 2.22, -D / 2 + 0.1), 0.1, 0.1, OAKD)  # side rafter
    gb(W, 0.1, 0.1, 0, 2.62, D / 2 - 0.1, OAKD, 0.01); gb(W, 0.1, 0.1, 0, 2.22, -D / 2 + 0.1, OAKD, 0.01)
    # striped awning following the rafters, with a scalloped front valance
    n = 8; sw = (W + 0.3) / n
    for k in range(n):
        a = gbar((-W / 2 - 0.15 + (k + 0.5) * sw, 2.7, D / 2 + 0.25), (-W / 2 - 0.15 + (k + 0.5) * sw, 2.3, -D / 2 + 0.05), sw, 0.03, STRIPE if k % 2 == 0 else CANVAS)
        for v in range(1): gb(sw * 0.98, 0.22, 0.02, -W / 2 - 0.15 + (k + 0.5) * sw, 2.58, D / 2 + 0.26, STRIPE if k % 2 == 0 else CANVAS, 0.004)
        cx = -W / 2 - 0.15 + (k + 0.5) * sw; r = sw / 2 * 0.98
        fquad('+z', (cx, 2.47, D / 2 + 0.25), [(math.cos(a) * r, -math.sin(a) * r * 0.55) for a in [i / 10 * math.pi for i in range(11)]], 0, 0.02, STRIPE if k % 2 == 0 else CANVAS)   # scallop
    # counter: plank front with a shelf, produce crates on top
    gb(W - 0.3, 0.9, 0.5, 0, 0.57, D / 2 - 0.4, OAK, 0.02)
    for k in range(6): gb(0.012, 0.86, 0.012, -W / 2 + 0.4 + k * 0.48, 0.57, D / 2 - 0.145, OAKD, 0.0)
    gb(W - 0.2, 0.06, 0.6, 0, 1.04, D / 2 - 0.4, PLANK, 0.015)
    for x, kind in ((-1.1, 'tomato'), (-0.4, 'carrot'), (0.35, 'cabbage'), (1.1, 'radish')): produce(x, D / 2 - 0.4, kind)
    # weighing scale at one end of the counter
    gb(0.2, 0.06, 0.2, 1.38, 1.1, D / 2 - 0.6, '#9aa1a6', 0.01); gc(0.12, 0.02, 1.38, 1.25, D / 2 - 0.6, '#c9ced2', verts=16, bevel=0)
    gb(0.03, 0.12, 0.03, 1.38, 1.18, D / 2 - 0.6, GRAPH, 0.0)
    # back shelves: seed-packet rack in rows of colours, sacks and a big pumpkin on the deck
    gb(W - 0.4, 1.3, 0.12, 0, 0.9, -D / 2 + 0.2, OAKD, 0.01)
    pk = ['#d9402e', '#e8782a', '#f0c43a', '#3f8a4f', '#8fca5a', '#7a5ac8', '#c8304e', '#e8a0c0']
    for row in range(3):
        y = 0.55 + row * 0.38; gb(W - 0.5, 0.03, 0.2, 0, y - 0.13, -D / 2 + 0.3, PLANK, 0.004)
        for k in range(12):
            gb(0.12, 0.17, 0.02, -W / 2 + 0.45 + k * 0.21, y, -D / 2 + 0.28, pk[(k + row * 3) % len(pk)], 0.004)
            gb(0.08, 0.05, 0.022, -W / 2 + 0.45 + k * 0.21, y + 0.03, -D / 2 + 0.29, '#f5efe0', 0.0)   # packet label
    for x in (-1.2, -0.85): gc(0.18, 0.5, x, 0.37, -0.1, '#c9b48a', verts=12, bevel=0.06, r2=0.14)        # sacks
    gc(0.26, 0.3, 1.1, 0.28, -0.2, '#e8892a', verts=16, bevel=0.1)                                        # show pumpkin
    gc(0.02, 0.08, 1.1, 0.47, -0.2, '#4f6a2a', verts=6, bevel=0)
    # chalkboard on a post in front, and a hanging sign under the awning
    gb(0.08, 1.3, 0.08, -W / 2 - 0.35, 0.65, D / 2 + 0.25, OAK, 0.01)
    gb(0.7, 0.55, 0.05, -W / 2 - 0.35, 1.25, D / 2 + 0.25, OAKD, 0.015); gb(0.62, 0.47, 0.055, -W / 2 - 0.35, 1.25, D / 2 + 0.25, CHALK, 0.0)
    for k in range(4): gb(0.4 - k * 0.05, 0.02, 0.058, -W / 2 - 0.4, 1.38 - k * 0.09, D / 2 + 0.25, '#e8e6e0', 0.0)
    for x in (-0.5, 0.5): gc(0.006, 0.2, x, 2.36, D / 2 - 0.1, GRAPH, verts=4, bevel=0)
    gb(1.4, 0.3, 0.04, 0, 2.15, D / 2 - 0.1, PLANK, 0.015); gb(1.3, 0.2, 0.045, 0, 2.15, D / 2 - 0.1, STRIPE, 0.0)
    # the sign's lettering is drawn by the game on the green panel

MODELS = {'pr_stall': stall}

if __name__ == '__main__':
    out, prefix = args()
    reset(); F.LEDS.clear(); stall(); export(os.path.join(out, 'pr_stall.glb')); print('exported pr_stall')
    if prefix: preview(f'{prefix}_stall.png', cam_loc=(3.6, -5.2, 3.0), target=(0, 0, 1.2), lens=34, size=(800, 640))
