#!/usr/bin/env python3
"""
Player Profile screen DESIGN MOCKUP in the established Canopy panel style.
All numbers are clearly-labelled PLACEHOLDER examples — the game tracks no real
profile data yet (no engine project/player model exist). -> out/profile.png
Layout follows the brief: A Header, B Preview, C Info, D Customize nav, E Actions.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from make_textures import (F, BG, PANEL, PANEL2, LINE, LINE_HOT, GREEN, GREEN_DK,
                           AMBER, MUTE, TEXT, SEL_FILL, SEL_EDGE, text, dashed_rect, finish)
from PIL import Image, ImageDraw

OUT=os.path.join(os.path.dirname(__file__),"out")
RED=(226,96,72); BLUE=(86,150,214); PINK=(206,96,150)

def rr(d,box,r=12,fill=PANEL2,edge=LINE,w=2):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=edge,width=w)

def avatar(d, cx, cy, s, body=GREEN):
    # original Canopy mascot: round climber with long swing-arms + a cap (equipped headwear)
    bd=tuple(int(c*0.8) for c in body); dk=tuple(int(c*0.5) for c in body)
    # long arms reaching up (arm-swing locomotion)
    for sgn in (-1,1):
        pts=[(cx+sgn*40*s,cy+10*s),(cx+sgn*150*s,cy-70*s),(cx+sgn*120*s,cy-190*s)]
        for i in range(30):
            t=i/29; x=(1-t)**2*pts[0][0]+2*(1-t)*t*pts[1][0]+t**2*pts[2][0]
            y=(1-t)**2*pts[0][1]+2*(1-t)*t*pts[1][1]+t**2*pts[2][1]
            w=(26-14*t)*s
            d.ellipse((x-w,y-w,x+w,y+w),fill=bd)
        d.ellipse((pts[2][0]-30*s,pts[2][1]-30*s,pts[2][0]+30*s,pts[2][1]+30*s),fill=body)  # hand
    # body
    d.ellipse((cx-120*s,cy-110*s,cx+120*s,cy+150*s),fill=body,outline=dk,width=int(4*s))
    d.ellipse((cx-120*s,cy-110*s,cx+120*s,cy+150*s))
    # belly highlight
    d.ellipse((cx-70*s,cy-10*s,cx+70*s,cy+130*s),fill=bd)
    # eyes
    for sgn in (-1,1):
        d.ellipse((cx+sgn*58*s-34*s,cy-70*s,cx+sgn*58*s+34*s,cy-2*s),fill=(240,248,244))
        d.ellipse((cx+sgn*58*s-14*s,cy-52*s,cx+sgn*58*s+14*s,cy-18*s),fill=(20,28,24))
    # cap (equipped headwear example) in amber
    d.pieslice((cx-120*s,cy-210*s,cx+120*s,cy-70*s),180,360,fill=AMBER)
    d.rectangle((cx-10*s,cy-150*s,cx+150*s,cy-120*s),fill=AMBER)  # brim

def make_profile():
    W,H=1280,1360
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rounded_rectangle((18,18,W-18,H-18),radius=16,fill=PANEL,outline=LINE_HOT,width=3)

    # ---- A. HEADER ----
    text(d,(52,44),"PLAYER PROFILE",F(30,True),fill=GREEN,ls=4)
    text(d,(52,92),"CLIMBER_041",F(56,True),fill=TEXT,ls=1)
    text(d,(56,160),"ID  #A1B2-7F3C",F(24,True),fill=MUTE,ls=2)
    # online + rank (right)
    d.ellipse((W-210,66,W-192,84),fill=GREEN); text(d,(W-180,64),"ONLINE",F(24,True),fill=GREEN,ls=2)
    rr(d,(W-320,110,W-52,164),r=14,fill=SEL_FILL,edge=SEL_EDGE,w=2)
    text(d,((W-320+W-52)//2,137),"RANK  CANOPY SCOUT",F(22,True),fill=GREEN,anchor="mm",ls=1)
    # level + xp bar
    rr(d,(52,198,W-52,268),r=12)
    text(d,(72,214),"LEVEL 39",F(32,True),fill=GREEN,ls=1)
    text(d,(W-72,218),"1476 / 3900 XP",F(24,True),fill=MUTE,anchor="ra",ls=1)
    bx0,bx1,by0,by1=240,W-72,222,250
    d.rounded_rectangle((bx0,by0,bx1,by1),radius=14,fill=(14,20,16),outline=LINE,width=2)
    d.rounded_rectangle((bx0+3,by0+3,bx0+3+(bx1-bx0-6)*0.38,by1-3),radius=11,fill=GREEN)
    d.line([(52,292),(W-52,292)],fill=LINE,width=2)

    # ---- B. PREVIEW (left) ----
    pv=(52,312,604,1000)
    rr(d,pv,r=14,fill=(12,16,14),edge=LINE_HOT,w=2)
    text(d,(pv[0]+22,pv[1]+18),"PREVIEW",F(26,True),fill=GREEN,ls=3)
    avatar(d,(pv[0]+pv[2])//2,(pv[1]+pv[3])//2+20,1.05,body=GREEN)
    # rotate hint + body swatch + equipped tags
    text(d,((pv[0]+pv[2])//2,pv[3]-108),"⟲  DRAG TO ROTATE",F(24,True),fill=MUTE,anchor="mm",ls=2)
    rr(d,(pv[0]+22,pv[3]-70,pv[0]+62,pv[3]-30),r=8,fill=GREEN,edge=LINE,w=2)
    text(d,(pv[0]+76,pv[3]-64),"BODY: MOSS GREEN",F(22,True),fill=TEXT,ls=1)

    # ---- C. PROFILE INFO (right) ----
    inf=(632,312,W-52,648)
    rr(d,inf,r=14)
    text(d,(inf[0]+22,inf[1]+16),"PROFILE INFO",F(26,True),fill=GREEN,ls=3)
    rows=[("LEVEL","39",GREEN),("TOTAL XP","48,210",TEXT),("PLAYTIME","42h 10m",TEXT),
          ("BEST HEIGHT","1,204 M",TEXT),("SAP","3,510",AMBER),("AMBER","128",GREEN),
          ("JOINED","AUG 2026",MUTE)]
    y=inf[1]+66
    for lab,val,col in rows:
        text(d,(inf[0]+26,y),lab,F(24,True),fill=MUTE,ls=1)
        text(d,(inf[2]-26,y),val,F(26,True),fill=col,anchor="ra",ls=1)
        y+=38

    # ---- D. CUSTOMIZE NAV (right, under info) ----
    text(d,(632,676),"CUSTOMIZE",F(26,True),fill=GREEN,ls=3)
    cats=[("COLORS","◈"),("COSMETICS","■"),("HEADWEAR","⌂"),
          ("FACE","○"),("BACK","◆"),("HANDS","▲")]
    cw=(W-52-632-20)//2; ch=82
    for i,(name,ic) in enumerate(cats):
        cx0=632+(i%2)*(cw+20); cy0=716+(i//2)*(ch+16)
        box=(cx0,cy0,cx0+cw,cy0+ch)
        rr(d,box,r=10,fill=PANEL2,edge=(SEL_EDGE if i==0 else LINE),w=(3 if i==0 else 2))
        text(d,(box[0]+30,(box[1]+box[3])//2),ic,F(32,True),fill=(GREEN if i==0 else GREEN_DK),anchor="lm")
        text(d,(box[0]+76,(box[1]+box[3])//2),name,F(26,True),fill=TEXT,anchor="lm",ls=1)
        text(d,(box[2]-26,(box[1]+box[3])//2),"›",F(30,True),fill=LINE,anchor="mm")

    # ---- E. ACTIONS (full width bottom) ----
    d.line([(52,1036),(W-52,1036)],fill=LINE,width=2)
    actions=[("EDIT PROFILE",GREEN_DK),("CHANGE COLOR",GREEN),("CUSTOMIZE",BLUE),
             ("VIEW FRIENDS",PINK),("CLOSE",RED)]
    n=len(actions); gap=16; aw=(W-104-gap*(n-1))//n; ay0=1064; ay1=1320
    for i,(name,col) in enumerate(actions):
        ax0=52+i*(aw+gap); box=(ax0,ay0,ax0+aw,ay1)
        d.rounded_rectangle(box,radius=14,fill=tuple(int(c*0.22) for c in col),outline=col,width=3)
        # wrap label to two lines on the space
        parts=name.split(" ")
        if len(parts)==2:
            text(d,((box[0]+box[2])//2,(box[1]+box[3])//2-20),parts[0],F(26,True),fill=TEXT,anchor="mm",ls=1)
            text(d,((box[0]+box[2])//2,(box[1]+box[3])//2+20),parts[1],F(26,True),fill=TEXT,anchor="mm",ls=1)
        else:
            text(d,((box[0]+box[2])//2,(box[1]+box[3])//2),name,F(28,True),fill=TEXT,anchor="mm",ls=1)
    return finish(img)

if __name__=="__main__":
    make_profile().save(os.path.join(OUT,"profile.png"))
    print("wrote", os.path.join(OUT,"profile.png"))
