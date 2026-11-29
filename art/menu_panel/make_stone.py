#!/usr/bin/env python3
"""Generate seamless, lit grey-stone textures for the Canopy VR menu panel.

Builds a periodic height field in the frequency domain (so it tiles with no
seams), then shades it with Lambert + specular light from the upper left to
produce real-looking carved rock relief. Fully procedural and original — no
game assets are used. Outputs a light panel stone and a darker "well" stone.
"""
import numpy as np
from PIL import Image

N = 512
rng = np.random.default_rng(20261129)

fy = np.fft.fftfreq(N)[:, None]
fx = np.fft.fftfreq(N)[None, :]
freq = np.sqrt(fx * fx + fy * fy)
freq[0, 0] = 1e-6

height = np.zeros((N, N))
for beta, w in ((2.2, 1.0), (1.4, 0.5), (0.9, 0.25)):   # lumps -> fine grain
    amp = 1.0 / (freq ** beta)
    amp[0, 0] = 0.0
    phase = np.exp(2j * np.pi * rng.random((N, N)))
    layer = np.fft.ifft2(amp * phase).real
    layer /= layer.std()
    height += w * layer

height += 0.12 * rng.standard_normal((N, N))            # fine pitting
height = (height - height.min()) / (height.max() - height.min())
height = np.clip(height, 0, 1) ** 1.15                  # mostly mid-grey + darker cracks

gy, gx = np.gradient(height * 26.0)                     # surfaceScale
nl = np.sqrt(gx * gx + gy * gy + 1.0)
nx, ny, nz = -gx / nl, -gy / nl, 1.0 / nl

L = np.array([-0.55, -0.62, 0.56]); L /= np.linalg.norm(L)
diffuse = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
H = np.array([L[0], L[1], L[2] + 1.0]); H /= np.linalg.norm(H)
spec = np.clip(nx * H[0] + ny * H[1] + nz * H[2], 0, 1) ** 22

shade = 0.34 + 0.62 * diffuse + 0.30 * spec
shade += (height - 0.5) * 0.18
shade = np.clip(shade, 0, 1)[..., None]

def tint(lo, base, hi, out):
    rgb = np.where(shade < 0.5, lo + (base - lo) * (shade / 0.5),
                                base + (hi - base) * ((shade - 0.5) / 0.5))
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").save(out, optimize=True)
    print("wrote", out)

tint(np.array([96, 92, 85]),  np.array([156,151,142]), np.array([216,212,203]),
     "art/menu_panel/stone_tile.png")
tint(np.array([64, 61, 56]),  np.array([104,100, 93]), np.array([150,146,137]),
     "art/menu_panel/stone_dark.png")
