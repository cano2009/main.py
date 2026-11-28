#!/usr/bin/env python3
"""
Shop screens (design mockups) in the Canopy panel style, with rarity-coloured
frames (direction from the reference glove-shop; original art/data).
-> out/shop.png (grid), out/shop_preview.png (item detail / buy flow)
Placeholder data only.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from make_textures import (F, BG, PANEL, PANEL2, LINE, LINE_HOT, GREEN, GREEN_DK,
                           AMBER, MUTE, TEXT, SEL_FILL, SEL_EDGE, text, finish)
from make_profile import avatar, rr
from make_custom_screens import icon
from PIL import Image, ImageDraw

OUT=os.path.join(os.path.dirname(__file__),"out")
RED=(226,96,72); BLUE=(86,150,214); PURPLE=(170,120,230); GOLD=(240,196,92); GREY=(120,124,134)
RARITY={"COMMON":GREEN,"RARE":BLUE,"EPIC":PURPLE,"LEGENDARY":GOLD}
W,H=1280,1360

def shell(title,bal=True):
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rounded_rectangle((18,18,W-18,H-18),radius=16,fill=PANEL,outline=LINE_HOT,width=3)
    text(d,(52,44),title,F(52,True),fill=TEXT,ls=1)
    if bal:
        def chip(x,ic,val,col):
            b=(x,52,x+230,116); rr(d,b,r=14,fill=PANEL2,edge=col,w=2)
            d.rounded_rectangle((b[0]+14,b[1]+14,b[0]+50,b[3]-14),radius=8,fill=(20,30,22),outline=col,width=2)
            text(d,(b[0]+32,(b[1]+b[3])//2),ic,F(26,True),fill=col,anchor="mm")
            text(d,(b[0]+66,(b[1]+b[3])//2),val,F(30,True),fill=col,anchor="lm",ls=1)
        chip(W-494,"◈","3,510",AMBER); chip(W-252,"◆","128",GREEN)
    return img,d

def tabs(d, names, active):
    tx=52
    for i,n in enumerate(names):
        tw=int(len(n)*17+44); box=(tx,126,tx+tw,182); on=(i==active)
        rr(d,box,r=10,fill=(SEL_FILL if on else PANEL2),edge=(SEL_EDGE if on else LINE),w=(3 if on else 2))
        text(d,((box[0]+box[2])//2,(box[1]+box[3])//2),n,F(24,True),fill=(GREEN if on else MUTE),anchor="mm",ls=1)
        tx+=tw+12
    d.line([(52,200),(W-52,200)],fill=LINE,width=2)

def make_shop():
    img,d=shell("SHOP"); tabs(d,["FEATURED","HEADWEAR","FACE","BACK","BODY","SPECIAL"],0)
    # name, icon-kind, rarity, state ('equipped'/'owned'/price-string)
    items=[("LEAF CREST","cap","COMMON","equipped"),
           ("GRIP GLOVES","orb","RARE","350 SAP"),
           ("GLIDER WINGS","wings","EPIC","800 SAP"),
           ("BARK GOGGLES","goggles","COMMON","owned"),
           ("VINE SCARF","scarf","COMMON","120 SAP"),
           ("SPORE HALO","halo","EPIC","900 SAP"),
           ("BUG ANTENNA","antenna","RARE","300 SAP"),
           ("MOSS CAPE","cape","RARE","250 SAP"),
           ("RIDGE CROWN","crown","LEGENDARY","60 ◈")]
    gx0,gy0=52,220; cols=3; gap=20; cw=(W-104-2*gap)//cols; ch=316
    for i,(name,kind,rar,state) in enumerate(items):
        r_,c_=divmod(i,cols); x0=gx0+c_*(cw+gap); y0=gy0+r_*(ch+gap); box=(x0,y0,x0+cw,y0+ch)
        col=RARITY[rar]
        # rarity frame (double neon)
        d.rounded_rectangle(box,radius=14,fill=(10,13,12),outline=col,width=4)
        d.rounded_rectangle((box[0]+6,box[1]+6,box[2]-6,box[3]-6),radius=11,outline=tuple(int(c*0.5) for c in col),width=2)
        # preview thumb
        ib=(x0+24,y0+20,x0+cw-24,y0+150); icon(d,ib,kind,col)
        text(d,((box[0]+box[2])//2,y0+176),name,F(26,True),fill=TEXT,anchor="mm",ls=0)
        # rarity label bar
        rb=(x0+20,y0+210,x0+cw-20,y0+250); d.rounded_rectangle(rb,radius=8,fill=tuple(int(c*0.22) for c in col),outline=col,width=2)
        text(d,((rb[0]+rb[2])//2,(rb[1]+rb[3])//2),rar,F(22,True),fill=col,anchor="mm",ls=2)
        # state / price
        sb=(x0+20,y0+260,x0+cw-20,y0+300)
        if state=="equipped":
            d.rounded_rectangle(sb,radius=8,fill=SEL_FILL,outline=SEL_EDGE,width=2); text(d,((sb[0]+sb[2])//2,(sb[1]+sb[3])//2),"✓ EQUIPPED",F(22,True),fill=GREEN,anchor="mm",ls=1)
        elif state=="owned":
            d.rounded_rectangle(sb,radius=8,fill=PANEL2,outline=LINE,width=2); text(d,((sb[0]+sb[2])//2,(sb[1]+sb[3])//2),"OWNED",F(22,True),fill=MUTE,anchor="mm",ls=1)
        else:
            cur=AMBER if "◈" in state else GREEN
            d.rounded_rectangle(sb,radius=8,fill=tuple(int(c*0.2) for c in cur),outline=cur,width=2)
            text(d,((sb[0]+sb[2])//2,(sb[1]+sb[3])//2),state,F(24,True),fill=cur,anchor="mm",ls=1)
    return finish(img)

def make_preview(afford=True):
    img,d=shell("SHOP");
    text(d,(52,126),"‹ BACK",F(26,True),fill=MUTE,ls=2)
    d.line([(52,176),(W-52,176)],fill=LINE,width=2)
    rar="EPIC"; col=RARITY[rar]; price="800 SAP"
    # preview (left) with rarity glow frame
    pv=(52,200,604,980); d.rounded_rectangle(pv,radius=16,fill=(10,13,12),outline=col,width=4)
    text(d,(pv[0]+22,pv[1]+18),"PREVIEW",F(26,True),fill=col,ls=3)
    avatar(d,(pv[0]+pv[2])//2,(pv[1]+pv[3])//2+10,0.95,body=GREEN)
    # wings behind (simple)
    cx=(pv[0]+pv[2])//2; cy=(pv[1]+pv[3])//2
    for sgn in(-1,1): d.polygon([(cx+sgn*40,cy-120),(cx+sgn*210,cy-180),(cx+sgn*150,cy+40)],outline=col,width=4)
    text(d,((pv[0]+pv[2])//2,pv[3]-54),"⟲  DRAG TO ROTATE",F(24,True),fill=MUTE,anchor="mm",ls=2)
    # detail (right)
    dx=(632,200,W-52,700); rr(d,dx,r=14)
    text(d,(dx[0]+24,dx[1]+24),"GLIDER WINGS",F(44,True),fill=TEXT,ls=1)
    rb=(dx[0]+24,dx[1]+90,dx[0]+230,dx[1]+134); d.rounded_rectangle(rb,radius=8,fill=tuple(int(c*0.22) for c in col),outline=col,width=2)
    text(d,((rb[0]+rb[2])//2,(rb[1]+rb[3])//2),rar+"  ·  BACK",F(22,True),fill=col,anchor="mm",ls=1)
    for j,ln in enumerate(["Membranous canopy wings.","Catch the wind on long","swings for extra float."]):
        text(d,(dx[0]+24,dx[1]+160+j*38),ln,F(25,True),fill=MUTE,ls=0)
    text(d,(dx[0]+24,dx[1]+300),"PRICE",F(22,True),fill=MUTE,ls=2)
    text(d,(dx[0]+24,dx[1]+332),"◆ 800 SAP",F(44,True),fill=GREEN,ls=1)
    text(d,(dx[2]-24,dx[1]+340),"balance 3,510",F(24,True),fill=MUTE,anchor="ra",ls=1)
    # buy confirm box
    cb=(632,724,W-52,980); d.rounded_rectangle(cb,radius=14,fill=(14,20,16),outline=LINE_HOT,width=2)
    text(d,((cb[0]+cb[2])//2,cb[1]+30),"CONFIRM PURCHASE",F(26,True),fill=GREEN,anchor="mm",ls=2)
    text(d,((cb[0]+cb[2])//2,cb[1]+78),"Buy GLIDER WINGS for 800 SAP?",F(26,True),fill=TEXT,anchor="mm",ls=0)
    def btn(box,label,colr,on=True):
        d.rounded_rectangle(box,radius=14,fill=(tuple(int(c*0.22) for c in colr) if on else (20,22,24)),outline=(colr if on else GREY),width=3)
        text(d,((box[0]+box[2])//2,(box[1]+box[3])//2),label,F(28,True),fill=(TEXT if on else GREY),anchor="mm",ls=1)
    btn((cb[0]+24,cb[3]-96,(cb[0]+cb[2])//2-10,cb[3]-24),"CANCEL",MUTE)
    btn(((cb[0]+cb[2])//2+10,cb[3]-96,cb[2]-24,cb[3]-24),("CONFIRM" if afford else "NOT ENOUGH"),(GREEN if afford else GREY),on=afford)
    # actions bottom
    def abtn(box,label,colr):
        d.rounded_rectangle(box,radius=14,fill=tuple(int(c*0.22) for c in colr),outline=colr,width=3)
        text(d,((box[0]+box[2])//2,(box[1]+box[3])//2),label,F(32,True),fill=TEXT,anchor="mm",ls=1)
    abtn((52,1030,620,1320),"‹ BACK TO SHOP",MUTE)
    abtn((660,1030,W-52,1320),"BUY  ·  800 SAP",GREEN)
    return finish(img)

if __name__=="__main__":
    make_shop().save(os.path.join(OUT,"shop.png"))
    make_preview().save(os.path.join(OUT,"shop_preview.png"))
    print("wrote shop + shop_preview")
