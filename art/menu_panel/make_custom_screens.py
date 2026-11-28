#!/usr/bin/env python3
"""
Colours and Cosmetics customization sub-screens (design mockups) in the Canopy
panel style. Placeholder example data only. -> out/colors.png, out/cosmetics.png
Colour system decision: FREE colour picker (wheel + sliders); unlockable named
presets can layer on top later via the shop.
"""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from make_textures import (F, BG, PANEL, PANEL2, LINE, LINE_HOT, GREEN, GREEN_DK,
                           AMBER, MUTE, TEXT, SEL_FILL, SEL_EDGE, text, dashed_rect, finish)
from make_profile import avatar, rr
from PIL import Image, ImageDraw

OUT=os.path.join(os.path.dirname(__file__),"out")
RED=(226,96,72); BLUE=(86,150,214); PINK=(206,96,150); LOCK=(120,120,130)

def hsv2rgb(h,s,v):
    i=np.floor(h*6).astype(int)%6; f=h*6-np.floor(h*6)
    p=v*(1-s); q=v*(1-f*s); t=v*(1-(1-f)*s)
    r=np.choose(i,[v,q,p,p,t,v]); g=np.choose(i,[t,v,v,q,p,p]); b=np.choose(i,[p,p,t,v,v,q])
    return r,g,b

def color_wheel(size, val=1.0):
    r=size/2; yy,xx=np.mgrid[0:size,0:size].astype(float)
    dx=xx-r; dy=yy-r; dist=np.sqrt(dx*dx+dy*dy); ang=np.arctan2(dy,dx)
    h=(ang/(2*math.pi))%1.0; s=np.clip(dist/r,0,1)
    rr_,gg,bb=hsv2rgb(h,s,np.full_like(h,val))
    rgb=np.stack([rr_,gg,bb],2)*255
    a=np.where(dist<=r,255,0)
    out=np.dstack([rgb,a]).astype('uint8')
    return Image.fromarray(out,"RGBA")

# =============================================================== COLOURS
def make_colors(sel=(108,240,154)):
    W,H=1280,1360
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rounded_rectangle((18,18,W-18,H-18),radius=16,fill=PANEL,outline=LINE_HOT,width=3)
    text(d,(52,44),"CUSTOMIZE",F(26,True),fill=GREEN_DK,ls=3)
    text(d,(300,44),"›  COLOURS",F(26,True),fill=GREEN,ls=3)
    text(d,(W-72,48),"‹ BACK",F(26,True),fill=MUTE,anchor="ra",ls=2)
    d.line([(52,96),(W-52,96)],fill=LINE,width=2)

    # preview (left) with the SELECTED colour applied live
    pv=(52,120,560,900); rr(d,pv,r=14,fill=(12,16,14),edge=LINE_HOT,w=2)
    text(d,(pv[0]+22,pv[1]+18),"PREVIEW",F(26,True),fill=GREEN,ls=3)
    avatar(d,(pv[0]+pv[2])//2,(pv[1]+pv[3])//2+10,0.95,body=sel)
    # current vs new swatches
    rr(d,(pv[0]+24,pv[3]-74,pv[0]+120,pv[3]-28),r=10,fill=(90,150,100),edge=LINE,w=2)
    text(d,(pv[0]+24,pv[3]-100),"CURRENT",F(20,True),fill=MUTE,ls=1)
    rr(d,(pv[0]+150,pv[3]-74,pv[0]+246,pv[3]-28),r=10,fill=sel,edge=SEL_EDGE,w=3)
    text(d,(pv[0]+150,pv[3]-100),"NEW",F(20,True),fill=GREEN,ls=1)

    # picker (right)
    px=(588,120,W-52,900); rr(d,px,r=14)
    text(d,(px[0]+22,px[1]+18),"PICK A COLOUR",F(26,True),fill=GREEN,ls=3)
    wheel=color_wheel(360,1.0); wx,wy=px[0]+70,px[1]+70
    img.paste(wheel,(wx,wy),wheel)
    # selection marker on wheel (place by hue/sat of sel)
    import colorsys
    hh,ss,vv=colorsys.rgb_to_hsv(sel[0]/255,sel[1]/255,sel[2]/255)
    ang=hh*2*math.pi; rad=ss*180
    mx=wx+180+math.cos(ang)*rad; my=wy+180+math.sin(ang)*rad
    d.ellipse((mx-16,my-16,mx+16,my+16),outline=(255,255,255),width=4)
    d.ellipse((mx-16,my-16,mx+16,my+16),outline=(0,0,0),width=1)
    # brightness slider
    by=px[1]+70; bx0=wx+400; bx1=px[2]-40
    for i in range(bx1-bx0):
        t=i/(bx1-bx0); c=int(t*255); d.line([(bx0+i,by),(bx0+i,by+360)],fill=(c,c,c))
    d.rectangle((bx0,by,bx1,by+360),outline=LINE,width=2)
    d.rectangle((bx0-6,by+40-6,bx1+6,by+40+6),outline=(255,255,255),width=3)
    text(d,(bx0,by+372),"BRIGHTNESS",F(20,True),fill=MUTE,ls=1)
    # RGB / HEX readout
    ry=px[1]+500
    for i,(lab,v,col) in enumerate([("R",sel[0],RED),("G",sel[1],GREEN),("B",sel[2],BLUE)]):
        yy=ry+i*54
        text(d,(px[0]+30,yy),lab,F(28,True),fill=col,ls=1)
        bar0,bar1=px[0]+80,px[0]+430
        d.rounded_rectangle((bar0,yy+6,bar1,yy+30),radius=10,fill=(14,20,16),outline=LINE,width=2)
        d.rounded_rectangle((bar0+2,yy+8,bar0+2+(bar1-bar0-4)*v/255,yy+28),radius=8,fill=col)
        text(d,(bar1+30,yy),str(v),F(26,True),fill=TEXT,ls=1)
    text(d,(px[0]+30,ry+170),f"HEX  #{sel[0]:02X}{sel[1]:02X}{sel[2]:02X}",F(28,True),fill=TEXT,ls=1)
    # quick presets
    text(d,(px[0]+30,ry+220),"PRESETS",F(22,True),fill=MUTE,ls=2)
    presets=[(108,240,154),(255,183,71),(86,150,214),(226,96,72),(206,96,150),
             (150,214,140),(170,120,230),(240,240,240)]
    for i,c in enumerate(presets):
        sx=px[0]+30+i*70; sy=ry+254
        d.rounded_rectangle((sx,sy,sx+54,sy+54),radius=10,fill=c,outline=LINE,width=2)

    # actions
    d.line([(52,936),(W-52,936)],fill=LINE,width=2)
    def btn(box,label,col):
        d.rounded_rectangle(box,radius=14,fill=tuple(int(c*0.22) for c in col),outline=col,width=3)
        text(d,((box[0]+box[2])//2,(box[1]+box[3])//2),label,F(34,True),fill=TEXT,anchor="mm",ls=1)
    btn((52,966,430,1320),"CANCEL",MUTE)
    btn((450,966,W-52,1320),"APPLY COLOUR",GREEN)
    return finish(img)

# =============================================================== COSMETICS
def icon(d, box, kind, col):
    cx,cy=(box[0]+box[2])//2,(box[1]+box[3])//2-10; s=min(box[2]-box[0],box[3]-box[1])//3
    if kind=="cap": d.pieslice((cx-s,cy-s//2,cx+s,cy+s),180,360,fill=col); d.rectangle((cx-s,cy+s//2-6,cx+s+14,cy+s//2+10),fill=col)
    elif kind=="goggles":
        for sgn in(-1,1): d.ellipse((cx+sgn*s//2-s//2,cy-s//3,cx+sgn*s//2+s//2,cy+s//2),outline=col,width=6)
        d.line([(cx-s,cy),(cx+s,cy)],fill=col,width=5)
    elif kind=="cape": d.polygon([(cx-s,cy-s),(cx+s,cy-s),(cx+s//2,cy+s),(cx-s//2,cy+s)],fill=col)
    elif kind=="wings":
        for sgn in(-1,1): d.polygon([(cx,cy-s),(cx+sgn*s,cy-s//2),(cx+sgn*s//2,cy+s//2)],fill=col)
    elif kind=="antenna":
        for sgn in(-1,1): d.line([(cx,cy+s),(cx+sgn*s//2,cy-s)],fill=col,width=5); d.ellipse((cx+sgn*s//2-10,cy-s-10,cx+sgn*s//2+10,cy-s+10),fill=col)
    elif kind=="scarf": d.rectangle((cx-s,cy-10,cx+s,cy+16),fill=col); d.polygon([(cx+s//2,cy+16),(cx+s,cy+s),(cx+s//4,cy+s-10)],fill=col)
    elif kind=="crown":
        d.polygon([(cx-s,cy+s//2),(cx-s,cy-s//2),(cx-s//2,cy),(cx,cy-s),(cx+s//2,cy),(cx+s,cy-s//2),(cx+s,cy+s//2)],fill=col)
    elif kind=="halo": d.ellipse((cx-s,cy-s//2,cx+s,cy+s//2),outline=col,width=8)
    else: d.ellipse((cx-s,cy-s,cx+s,cy+s),outline=col,width=6)

def make_cosmetics():
    W,H=1280,1360
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rounded_rectangle((18,18,W-18,H-18),radius=16,fill=PANEL,outline=LINE_HOT,width=3)
    text(d,(52,44),"CUSTOMIZE",F(26,True),fill=GREEN_DK,ls=3)
    text(d,(300,44),"›  COSMETICS",F(26,True),fill=GREEN,ls=3)
    text(d,(W-72,48),"‹ BACK",F(26,True),fill=MUTE,anchor="ra",ls=2)
    # category tabs
    tabs=["ALL","HEADWEAR","FACE","BACK","HANDS"]; tx=52
    for i,t in enumerate(tabs):
        tw=150 if i else 110; box=(tx,92,tx+tw,150)
        rr(d,box,r=10,fill=(SEL_FILL if i==1 else PANEL2),edge=(SEL_EDGE if i==1 else LINE),w=(3 if i==1 else 2))
        text(d,((box[0]+box[2])//2,(box[1]+box[3])//2),t,F(22,True),fill=(GREEN if i==1 else MUTE),anchor="mm",ls=1)
        tx+=tw+12
    d.line([(52,172),(W-52,172)],fill=LINE,width=2)

    # preview (left)
    pv=(52,192,500,860); rr(d,pv,r=14,fill=(12,16,14),edge=LINE_HOT,w=2)
    text(d,(pv[0]+22,pv[1]+16),"PREVIEW",F(24,True),fill=GREEN,ls=3)
    avatar(d,(pv[0]+pv[2])//2,(pv[1]+pv[3])//2+10,0.82,body=GREEN)
    # selected item detail under preview
    det=(52,884,500,1200); rr(d,det,r=12)
    text(d,(det[0]+20,det[1]+16),"LEAF CREST",F(32,True),fill=GREEN,ls=1)
    text(d,(det[0]+20,det[1]+58),"HEADWEAR · RARE",F(22,True),fill=AMBER,ls=2)
    for j,ln in enumerate(["A woven crown of canopy","leaves. Rustles when you","swing. Equipped."]):
        text(d,(det[0]+20,det[1]+104+j*34),ln,F(23,True),fill=MUTE,ls=0)

    # grid (right)
    items=[("LEAF CREST","cap",GREEN,"equipped"),("BARK GOGGLES","goggles",AMBER,"owned"),
           ("MOSS CAPE","cape",GREEN_DK,"owned"),("GLIDER WINGS","wings",BLUE,"owned"),
           ("BUG ANTENNA","antenna",PINK,"owned"),("VINE SCARF","scarf",GREEN,"owned"),
           ("RIDGE CROWN","crown",AMBER,"locked"),("SPORE HALO","halo",(170,120,230),"locked"),
           ("GRIP GLOVES","orb",BLUE,"locked")]
    gx0,gy0=540,192; cols=3; cw=(W-52-gx0-2*20)//cols; ch=218; gap=20
    for i,(name,kind,col,state) in enumerate(items):
        r_,c_=divmod(i,cols); x0=gx0+c_*(cw+gap); y0=gy0+r_*(ch+gap); box=(x0,y0,x0+cw,y0+ch)
        if state=="equipped": fill=SEL_FILL; edge=SEL_EDGE; ew=4
        elif state=="locked": fill=(16,18,20); edge=LINE; ew=2
        else: fill=PANEL2; edge=LINE; ew=2
        d.rounded_rectangle(box,radius=12,fill=fill,outline=edge,width=ew)
        ib=(x0+20,y0+16,x0+cw-20,y0+ch-70)
        icon(d,ib,kind,col if state!="locked" else LOCK)
        text(d,((box[0]+box[2])//2,y0+ch-46),name,F(22,True),fill=(TEXT if state!="locked" else LOCK),anchor="mm",ls=0)
        # state badge
        if state=="equipped":
            d.ellipse((box[2]-44,y0+12,box[2]-14,y0+42),fill=GREEN); text(d,(box[2]-29,y0+27),"✓",F(24,True),fill=(10,20,14),anchor="mm")
        elif state=="locked":
            text(d,(box[0]+16,y0+14),"■",F(22,True),fill=LOCK)  # lock glyph stand-in
            text(d,((box[0]+box[2])//2,y0+ch-20),"250 SAP",F(20,True),fill=AMBER,anchor="mm",ls=1)
    # actions
    d.line([(52,1232),(W-52,1232)],fill=LINE,width=2)
    def btn(box,label,col):
        d.rounded_rectangle(box,radius=14,fill=tuple(int(c*0.22) for c in col),outline=col,width=3)
        text(d,((box[0]+box[2])//2,(box[1]+box[3])//2),label,F(32,True),fill=TEXT,anchor="mm",ls=1)
    btn((52,1258,430,1320),"‹ BACK",MUTE)
    btn((450,1258,W-52,1320),"UNEQUIP",GREEN)
    return finish(img)

if __name__=="__main__":
    make_colors().save(os.path.join(OUT,"colors.png"))
    make_cosmetics().save(os.path.join(OUT,"cosmetics.png"))
    print("wrote colors.png + cosmetics.png")
