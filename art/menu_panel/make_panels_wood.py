#!/usr/bin/env python3
"""
Natural wood + twig FRAME around each Canopy screen, with selectable colour
themes (the in-game "panel colour" option). Inspired by cartoon wooden-UI kits
without copying them.

For each (panel, theme) writes:
  out/wood/frame_<panel>_<theme>.png    RGBA frame (transparent window) for Blender
  out/wood/preview_<panel>_<theme>.png  frame composited over the screen (for viewing)
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE=os.path.dirname(__file__); OUT=os.path.join(HERE,"out"); WOOD=os.path.join(OUT,"wood")
os.makedirs(WOOD, exist_ok=True)

# ---- themes: (wood_light, wood_dark, leaf, leaf_dark, accent/metal) ----------
THEMES={
 "oakwood":   ((158,102,52),(96,56,26),(96,158,66),(54,104,44),(226,170,80)),
 "goldenpine":((178,126,58),(112,74,30),(126,172,78),(70,116,52),(240,196,92)),
 "mossbark":  ((120,108,64),(68,62,36),(96,168,76),(52,110,52),(150,214,140)),
 "plumwood":  ((126,84,108),(74,46,68),(168,130,186),(104,74,120),(214,140,222)),
 "ashstone":  ((150,150,160),(86,88,98),(126,170,128),(74,110,82),(130,206,226)),
}
SCREENS={"center":"screen_center.png","left":"screen_left.png","right":"screen_right.png"}
B=86  # frame border thickness

def smooth_noise(W,H,scale,seed):
    rng=np.random.default_rng(seed)
    small=Image.fromarray((rng.random((max(2,H//scale),max(2,W//scale)))*255).astype('uint8'))
    return np.asarray(small.resize((W,H),Image.BICUBIC)).astype(float)/255.0

def wood_array(W,H,light,dark,seed=0):
    light=np.array(light,float); dark=np.array(dark,float)
    yy,xx=np.mgrid[0:H,0:W].astype(float)
    warp=(smooth_noise(W,H,40,seed)-0.5)*7      # gentle, low-amplitude -> directional grain
    longstreak=(smooth_noise(W,H,90,seed+2)-0.5)  # slow colour variation along the plank
    # fine horizontal grain lines (plank length runs along X)
    grain=np.sin(yy*0.5 + warp + np.sin(xx*0.004)*1.5)*0.5+0.5
    grain=grain**1.6                             # sharpen the dark lines
    t=np.clip(grain*0.55 + (longstreak+0.5)*0.25 + 0.1, 0, 1)
    col=light[None,None,:]*(1-t)[...,None] + dark[None,None,:]*t[...,None]
    # distinct planks with darker seams
    plank=150
    seam=((yy % plank) < 6)
    col[seam]*=0.55
    band=((yy//plank).astype(int))               # per-plank brightness variation
    rng=np.random.default_rng(seed+9)
    shades={b: 0.88+0.18*rng.random() for b in np.unique(band)}
    bshade=np.vectorize(lambda b: shades[b])(band)
    col*=bshade[...,None]
    # a few knots
    for _ in range(3):
        kx,ky=rng.integers(40,W-40),rng.integers(40,H-40)
        r=np.sqrt((xx-kx)**2+(yy-ky)**2)
        ring=(np.sin(r*0.4)*0.5+0.5)*np.exp(-r/50)
        col*=(1-0.45*ring[...,None])
    return np.clip(col,0,255).astype('uint8')

def rounded_mask(W,H,rad):
    m=Image.new("L",(W,H),0); d=ImageDraw.Draw(m)
    d.rounded_rectangle((0,0,W-1,H-1),radius=rad,fill=255)
    return m

def draw_twig(d, pts, col, w0):
    # quadratic bezier through 3 control pts, tapering width, as overlapping blobs
    (x0,y0),(x1,y1),(x2,y2)=pts
    N=46
    for i in range(N):
        t=i/(N-1)
        x=(1-t)**2*x0+2*(1-t)*t*x1+t**2*x2
        y=(1-t)**2*y0+2*(1-t)*t*y1+t**2*y2
        w=max(1, w0*(1-0.7*t))
        d.ellipse((x-w,y-w,x+w,y+w), fill=col)
    # a darker core line for definition
    pts2=[]
    for i in range(N):
        t=i/(N-1)
        x=(1-t)**2*x0+2*(1-t)*t*x1+t**2*x2
        y=(1-t)**2*y0+2*(1-t)*t*y1+t**2*y2
        pts2.append((x,y))
    dk=tuple(int(c*0.6) for c in col[:3])+(col[3] if len(col)>3 else 255,)
    d.line(pts2, fill=dk, width=max(1,int(w0*0.35)))

def draw_leaf(img, cx, cy, ang, L, Wd, col, dark):
    leaf=Image.new("RGBA",(int(L*2+8),int(Wd*2+8)),(0,0,0,0))
    ld=ImageDraw.Draw(leaf)
    ox,oy=leaf.size[0]//2,leaf.size[1]//2
    poly=[]
    steps=24
    for i in range(steps+1):     # top edge (parabola)
        t=i/steps; x=-L+2*L*t; y=-Wd*math.sin(math.pi*t)
        poly.append((ox+x,oy+y))
    for i in range(steps+1):     # bottom edge
        t=1-i/steps; x=-L+2*L*t; y=Wd*math.sin(math.pi*t)
        poly.append((ox+x,oy+y))
    ld.polygon(poly, fill=col, outline=dark)
    ld.line([(ox-L*0.8,oy),(ox+L*0.8,oy)], fill=dark, width=2)   # midrib
    leaf=leaf.rotate(-math.degrees(ang), expand=True, resample=Image.BICUBIC)
    img.alpha_composite(leaf, (int(cx-leaf.size[0]/2), int(cy-leaf.size[1]/2)))

def leaf_cluster(img, x, y, base_ang, theme, n=4, size=1.0):
    leaf,leafd=theme[2],theme[3]
    for i in range(n):
        a=base_ang + (i-(n-1)/2)*0.5 + random.uniform(-0.1,0.1)
        L=random.uniform(26,40)*size; W=random.uniform(12,18)*size
        dx=math.cos(a)*18*i*0.0; dy=0
        draw_leaf(img, x+math.cos(a)*10*i, y+math.sin(a)*10*i, a, L, W, leaf+(255,), leafd+(255,))

def make_frame(panel, theme_name):
    random.seed(hash((panel,theme_name))&0xffff)
    light,dark,leaf,leafd,accent=THEMES[theme_name]
    themed=os.path.join(WOOD,f"screen_{panel}_{theme_name}.png")   # themed accent if available
    scr=Image.open(themed if os.path.exists(themed) else os.path.join(OUT,SCREENS[panel])).convert("RGBA")
    sw,sh=scr.size
    W,H=sw+2*B, sh+2*B
    # wood base
    wood=Image.fromarray(wood_array(W,H,light,dark,seed=hash(theme_name)&0xff)).convert("RGBA")
    # outer rounded shape
    outer=rounded_mask(W,H,60)
    # window (where the screen shows) — slightly smaller than screen so wood overlaps its edge
    win=(B+10, B+10, W-B-10, H-B-10)
    frame=wood.copy()
    fd=ImageDraw.Draw(frame)
    # carve the window: cut a hole + accent groove + inner shadow
    hole=Image.new("L",(W,H),0); hd=ImageDraw.Draw(hole)
    hd.rounded_rectangle(win, radius=34, fill=255)
    # inner shadow ring (darken wood just outside the window)
    shade=Image.new("L",(W,H),0); sd=ImageDraw.Draw(shade)
    sd.rounded_rectangle((win[0]-16,win[1]-16,win[2]+16,win[3]+16),radius=46,outline=255,width=24)
    shade=shade.filter(ImageFilter.GaussianBlur(10))
    frame=Image.composite(Image.new("RGBA",(W,H),(0,0,0,255)), frame, shade.point(lambda v:int(v*0.5)))
    # accent groove (metal/colored bead) around window
    fd=ImageDraw.Draw(frame)
    fd.rounded_rectangle((win[0]-8,win[1]-8,win[2]+8,win[3]+8),radius=40,outline=accent+(255,),width=7)
    fd.rounded_rectangle((win[0]-8,win[1]-8,win[2]+8,win[3]+8),radius=40,
                         outline=tuple(int(c*0.6) for c in accent)+(255,),width=2)
    # bevels: light top-left, dark bottom-right on the OUTER edge
    bev=Image.new("RGBA",(W,H),(0,0,0,0)); bd=ImageDraw.Draw(bev)
    bd.rounded_rectangle((3,3,W-4,H-4),radius=58,outline=(255,255,255,70),width=6)
    bd.rounded_rectangle((7,7,W-6,H-6),radius=56,outline=(0,0,0,90),width=3)
    frame.alpha_composite(bev)
    # punch the window transparent and clip to rounded outer
    a=np.array(frame)
    a[...,3]=np.minimum(a[...,3], np.array(outer))          # outer round
    a[...,3]=np.where(np.array(hole)>128, 0, a[...,3])       # window hole
    frame=Image.fromarray(a)
    # ---- organic twig + leaf ornaments at ALL FOUR corners (overhang the wood) ----
    orn=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(orn)
    twig=tuple(int(c*0.75) for c in dark)+(255,)
    def corner(cx, cy, sx, sy):
        # sx,sy = +/-1 direction the spray grows (into the frame)
        draw_twig(od, [(cx, cy+58*sy),(cx+34*sx, cy+10*sy),(cx+150*sx, cy+6*sy)], twig, 12)
        draw_twig(od, [(cx+10*sx, cy),(cx+22*sx, cy+40*sy),(cx+14*sx, cy+120*sy)], twig, 10)
        leaf_cluster(orn, cx+130*sx, cy+6*sy, (0 if sx>0 else math.pi)- (0.5*sy), THEMES[theme_name], n=4, size=1.15)
        leaf_cluster(orn, cx+18*sx, cy+104*sy, (math.pi/2*sy)+(0.3 if sx>0 else -0.3), THEMES[theme_name], n=3, size=0.95)
    corner(52, 52, 1, 1)         # top-left
    corner(W-52, 52, -1, 1)      # top-right
    corner(52, H-52, 1, -1)      # bottom-left
    corner(W-52, H-52, -1, -1)   # bottom-right
    frame.alpha_composite(orn)
    frame.save(os.path.join(WOOD, f"frame_{panel}_{theme_name}.png"))
    # ---- preview: screen behind frame ----
    prev=Image.new("RGBA",(W,H),(0,0,0,0))
    prev.alpha_composite(scr,(B,B))
    prev.alpha_composite(frame)
    bg=Image.new("RGBA",(W,H),(10,12,14,255)); bg.alpha_composite(prev)
    bg.convert("RGB").save(os.path.join(WOOD, f"preview_{panel}_{theme_name}.png"))
    return W,H

if __name__=="__main__":
    for p in SCREENS:
        for th in THEMES:
            make_frame(p, th)
    print("wrote wood frames + previews ->", WOOD)
