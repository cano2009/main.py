#!/usr/bin/env python3
"""
Fist-Bump Friendship flow — 3-stage design mockup (approach -> HOLD STILL (5s,
green glow) -> YOU ARE NOW FRIENDS). Original art. -> out/fistbump.png
This illustrates the in-VR effect & states; the real logic is server-validated
(see docs/briefs/friends.md). No engine code exists yet.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from make_textures import F, GREEN, AMBER, MUTE, TEXT, text, finish
from PIL import Image, ImageDraw, ImageFilter

OUT=os.path.join(os.path.dirname(__file__),"out")
BG=(9,12,10)
def draw_climber(d, cx, cy, s, body, facing):
    bd=tuple(int(c*0.8) for c in body); dk=tuple(int(c*0.5) for c in body)
    # back arm (down)
    d.line([(cx-facing*30*s,cy+20*s),(cx-facing*70*s,cy+120*s)],fill=bd,width=int(34*s))
    # body
    d.ellipse((cx-110*s,cy-110*s,cx+110*s,cy+150*s),fill=body,outline=dk,width=int(4*s))
    d.ellipse((cx-64*s,cy-6*s,cx+64*s,cy+124*s),fill=bd)
    # eyes toward facing
    for off in (40,96):
        ex=cx+facing*off*s
        d.ellipse((ex-30*s,cy-72*s,ex+30*s,cy-12*s),fill=(240,248,244))
        d.ellipse((ex+facing*6*s-12*s,cy-56*s,ex+facing*6*s+12*s,cy-32*s),fill=(18,26,22))
    # extended bump arm + fist toward centre
    sx,sy=cx+facing*70*s,cy+10*s; fx,fy=cx+facing*190*s,cy-10*s
    d.line([(sx,sy),(fx,fy)],fill=body,width=int(40*s))
    d.ellipse((fx-46*s,fy-46*s,fx+46*s,fy+46*s),fill=body,outline=dk,width=int(4*s))
    return (fx,fy)

def glow(size, cx, cy, r, color, rings=16):
    ov=Image.new("RGBA",size,(0,0,0,0)); od=ImageDraw.Draw(ov)
    for i in range(rings,0,-1):
        rr=r*i/rings; a=int(120*(1-i/rings)**1.6)
        od.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=(*color,a))
    return ov.filter(ImageFilter.GaussianBlur(10))

def burst(size, cx, cy, color):
    ov=Image.new("RGBA",size,(0,0,0,0)); od=ImageDraw.Draw(ov)
    for k in range(20):
        a=k/20*2*math.pi; r0,r1=70,230
        x0,y0=cx+math.cos(a)*r0,cy+math.sin(a)*r0; x1,y1=cx+math.cos(a)*r1,cy+math.sin(a)*r1
        od.line([(x0,y0),(x1,y1)],fill=(*color,200),width=10)
    od.ellipse((cx-90,cy-90,cx+90,cy+90),fill=(*color,160))
    return ov.filter(ImageFilter.GaussianBlur(6))

def timer_ring(d, cx, cy, r, frac, color, w=14):
    d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(92,98,106),width=w)        # grey base
    d.arc((cx-r,cy-r,cx+r,cy+r),-90,-90+360*frac,fill=color,width=w)    # green sweep 0->360

def make():
    CW,CH=820,1000; pad=20; W=pad+(CW+pad)*3; H=CH+pad*2
    img=Image.new("RGBA",(W,H),(*BG,255)); d=ImageDraw.Draw(img)
    cols=[pad+ (CW+pad)*i for i in range(3)]
    # frames
    for i,x in enumerate(cols):
        d.rounded_rectangle((x,pad,x+CW,pad+CH),radius=20,fill=(14,18,15),outline=(40,60,48),width=3)
    L=(108,240,154); Rc=(86,150,214)
    cy=pad+CH//2-40
    # --- Stage 1: approach ---
    x=cols[0]; mid=x+CW//2
    draw_climber(d, mid-230, cy, 1.0, L, +1); draw_climber(d, mid+230, cy, 1.0, Rc, -1)
    text(d,(mid,pad+70),"1  ·  APPROACH",F(30,True),fill=MUTE,anchor="mm",ls=3)
    text(d,(mid,pad+CH-120),"BUMP FISTS TO",F(40,True),fill=TEXT,anchor="mm",ls=1)
    text(d,(mid,pad+CH-66),"ADD A FRIEND",F(40,True),fill=TEXT,anchor="mm",ls=1)
    # --- Stage 2: HOLD STILL (glow + timer) ---
    x=cols[1]; mid=x+CW//2
    img.alpha_composite(glow(img.size, mid, cy-10, 180, (90,255,150)))
    d=ImageDraw.Draw(img)
    f1=draw_climber(d, mid-210, cy, 1.0, L, +1); f2=draw_climber(d, mid+210, cy, 1.0, Rc, -1)
    # ring ENCIRCLES BOTH FISTS: grey base, green line sweeps 360 until full
    timer_ring(d, mid, cy-10, 250, 0.6, GREEN, w=16)
    text(d,(mid,pad+70),"2  ·  HOLD",F(30,True),fill=GREEN,anchor="mm",ls=3)
    text(d,(mid,pad+150),"HOLD STILL…",F(52,True),fill=GREEN,anchor="mm",ls=2)
    text(d,(mid,cy-10+250+34),"3.0s",F(34,True),fill=GREEN,anchor="mm",ls=1)
    text(d,(mid-210,pad+CH-70),"CLIMBER_041",F(26,True),fill=TEXT,anchor="mm",ls=1)
    text(d,(mid+210,pad+CH-70),"MOSSFOOT",F(26,True),fill=TEXT,anchor="mm",ls=1)
    # --- Stage 3: friends! ---
    x=cols[2]; mid=x+CW//2
    img.alpha_composite(burst(img.size, mid, cy-10, (120,255,170)))
    d=ImageDraw.Draw(img)
    draw_climber(d, mid-210, cy, 1.0, L, +1); draw_climber(d, mid+210, cy, 1.0, Rc, -1)
    d.ellipse((mid-60,cy-70,mid+60,cy+50),fill=GREEN)
    text(d,(mid,cy-10),"✓",F(80,True),fill=(10,24,16),anchor="mm")
    text(d,(mid,pad+70),"3  ·  CONFIRMED",F(30,True),fill=GREEN,anchor="mm",ls=3)
    text(d,(mid,pad+CH-150),"YOU ARE NOW",F(46,True),fill=GREEN,anchor="mm",ls=1)
    text(d,(mid,pad+CH-96),"FRIENDS!",F(56,True),fill=GREEN,anchor="mm",ls=2)
    text(d,(mid,pad+CH-46),"saved to both friend lists",F(24,True),fill=MUTE,anchor="mm",ls=1)
    out=finish(img.convert("RGB"))
    out.save(os.path.join(OUT,"fistbump.png")); print("wrote fistbump.png", out.size)

if __name__=="__main__":
    make()
