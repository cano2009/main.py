#!/usr/bin/env python3
"""
Lobby System screens (design mockups) in the Canopy panel style.
Placeholder data only. -> out/lobby.png, lobby_create.png, lobby_friends.png
Tabs: JOIN (code + public browser) / CREATE (public/private, name, limit, code,
settings) / FRIENDS (friends in lobbies).
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from make_textures import (F, BG, PANEL, PANEL2, LINE, LINE_HOT, GREEN, GREEN_DK,
                           AMBER, MUTE, TEXT, SEL_FILL, SEL_EDGE, text, finish)
from PIL import Image, ImageDraw

OUT=os.path.join(os.path.dirname(__file__),"out")
RED=(226,96,72); BLUE=(86,150,214); GREY=(120,124,134)
W,H=1280,1360
def rr(d,box,r=12,fill=PANEL2,edge=LINE,w=2): d.rounded_rectangle(box,radius=r,fill=fill,outline=edge,width=w)
def shell():
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rounded_rectangle((18,18,W-18,H-18),radius=16,fill=PANEL,outline=LINE_HOT,width=3)
    text(d,(52,44),"LOBBY",F(52,True),fill=TEXT,ls=1)
    text(d,(W-72,60),"NA-WEST  42ms",F(24,True),fill=GREEN,anchor="ra",ls=2)
    return img,d
def tabs(d,active):
    for i,n in enumerate(["JOIN","CREATE","FRIENDS"]):
        tw=230; box=(52+i*(tw+14),118,52+i*(tw+14)+tw,178); on=(i==active)
        rr(d,box,r=10,fill=(SEL_FILL if on else PANEL2),edge=(SEL_EDGE if on else LINE),w=(3 if on else 2))
        text(d,((box[0]+box[2])//2,(box[1]+box[3])//2),n,F(26,True),fill=(GREEN if on else MUTE),anchor="mm",ls=1)
    d.line([(52,196),(W-52,196)],fill=LINE,width=2)
def btn(d,box,label,col,fill=True):
    d.rounded_rectangle(box,radius=14,fill=(tuple(int(c*0.22) for c in col) if fill else PANEL2),outline=col,width=3)
    text(d,((box[0]+box[2])//2,(box[1]+box[3])//2),label,F(30,True),fill=TEXT,anchor="mm",ls=1)

def make_join():
    img,d=shell(); tabs(d,0)
    # code entry
    text(d,(52,222),"ENTER LOBBY CODE",F(26,True),fill=GREEN,ls=2)
    code="7K2-9QX"; cx=52
    for ch in code:
        if ch=="-":
            text(d,(cx+14,286),"-",F(48,True),fill=MUTE); cx+=46; continue
        box=(cx,262,cx+78,350); rr(d,box,r=10,fill=(12,16,14),edge=LINE_HOT,w=2)
        text(d,((box[0]+box[2])//2,(box[1]+box[3])//2),ch,F(44,True),fill=TEXT,anchor="mm"); cx+=92
    btn(d,(cx+10,262,W-52,350),"JOIN",GREEN)
    d.line([(52,384),(W-52,384)],fill=LINE,width=2)
    # public browser
    text(d,(52,404),"PUBLIC LOBBIES",F(28,True),fill=GREEN,ls=2)
    text(d,(W-72,410),"⟲ REFRESH",F(24,True),fill=MUTE,anchor="ra",ls=1)
    lobbies=[("CANOPY RIDGE","7K2-9QX",11,16,"PUBLIC"),("SWINGERS CLUB","J4M-2P0",6,8,"PUBLIC"),
             ("CHILL BRANCH","QX9-7LT",16,16,"PUBLIC"),("NIGHT CLIMB","B2F-5RK",3,12,"PUBLIC")]
    y=452; rowh=132
    for name,code,cur,cap,vis in lobbies:
        box=(52,y,W-52,y+rowh-16); full=(cur>=cap)
        rr(d,box,r=12)
        text(d,(box[0]+24,box[1]+18),name,F(32,True),fill=TEXT,ls=1)
        text(d,(box[0]+24,box[1]+62),f"CODE {code}",F(23,True),fill=MUTE,ls=1)
        text(d,(box[0]+320,box[1]+62),"◉ PUBLIC",F(23,True),fill=GREEN,ls=1)
        # player count
        text(d,(box[2]-330,box[1]+30),f"{cur}/{cap}",F(34,True),fill=(RED if full else TEXT),anchor="ra",ls=1)
        jb=(box[2]-230,box[1]+58,box[2]-24,box[1]+104)
        if full:
            d.rounded_rectangle(jb,radius=10,fill=PANEL2,outline=GREY,width=2)
            text(d,((jb[0]+jb[2])//2,(jb[1]+jb[3])//2),"FULL",F(26,True),fill=GREY,anchor="mm",ls=1)
        else:
            d.rounded_rectangle(jb,radius=10,fill=tuple(int(c*0.22) for c in GREEN),outline=GREEN,width=2)
            text(d,((jb[0]+jb[2])//2,(jb[1]+jb[3])//2),"JOIN",F(26,True),fill=GREEN,anchor="mm",ls=1)
        y+=rowh
    return finish(img)

def make_create():
    img,d=shell(); tabs(d,1)
    # visibility segmented
    text(d,(52,224),"VISIBILITY",F(26,True),fill=GREEN,ls=2)
    seg=(52,262,W-52,340)
    rr(d,seg,r=12)
    half=(seg[0]+seg[2])//2
    d.rounded_rectangle((seg[0]+6,seg[1]+6,half-6,seg[3]-6),radius=10,fill=SEL_FILL,outline=SEL_EDGE,width=3)
    text(d,((seg[0]+half)//2,(seg[1]+seg[3])//2),"◉ PUBLIC",F(28,True),fill=GREEN,anchor="mm",ls=1)
    text(d,((half+seg[2])//2,(seg[1]+seg[3])//2),"■ PRIVATE",F(28,True),fill=MUTE,anchor="mm",ls=1)
    # name field
    text(d,(52,366),"LOBBY NAME",F(26,True),fill=GREEN,ls=2)
    nf=(52,404,W-52,480); rr(d,nf,r=12,fill=(12,16,14),edge=LINE_HOT,w=2)
    text(d,(nf[0]+24,nf[1]+22),"Canopy Ridge",F(34,True),fill=TEXT,ls=1)
    d.line([(nf[0]+24+248,nf[1]+18),(nf[0]+24+248,nf[1]+58)],fill=GREEN,width=3)
    # player limit stepper
    text(d,(52,506),"PLAYER LIMIT",F(26,True),fill=GREEN,ls=2)
    sb=(52,544,560,620); rr(d,sb,r=12)
    d.rounded_rectangle((sb[0]+8,sb[1]+8,sb[0]+76,sb[3]-8),radius=10,fill=PANEL2,outline=GREEN,width=2)
    text(d,(sb[0]+42,(sb[1]+sb[3])//2),"–",F(44,True),fill=GREEN,anchor="mm")
    text(d,((sb[0]+sb[2])//2,(sb[1]+sb[3])//2),"16",F(40,True),fill=TEXT,anchor="mm",ls=1)
    d.rounded_rectangle((sb[2]-76,sb[1]+8,sb[2]-8,sb[3]-8),radius=10,fill=PANEL2,outline=GREEN,width=2)
    text(d,(sb[2]-42,(sb[1]+sb[3])//2),"+",F(40,True),fill=GREEN,anchor="mm")
    # generated code (private)
    cb=(588,544,W-52,620); rr(d,cb,r=12)
    text(d,(cb[0]+22,cb[1]+16),"CODE",F(20,True),fill=MUTE,ls=2)
    text(d,(cb[0]+22,cb[1]+38),"7K2-9QX",F(36,True),fill=AMBER,ls=2)
    text(d,(cb[2]-26,(cb[1]+cb[3])//2),"⟲",F(36,True),fill=GREEN,anchor="mm")
    # host settings
    text(d,(52,648),"HOST SETTINGS",F(26,True),fill=GREEN,ls=2)
    opts=[("Allow friends to join",True),("Join in progress",True),("Voice chat",True),("Spectators",False)]
    y=690
    for name,on in opts:
        box=(52,y,W-52,y+78); rr(d,box,r=12)
        text(d,(box[0]+24,(box[1]+box[3])//2),name,F(28,True),fill=TEXT,anchor="lm",ls=1)
        tog=(box[2]-120,box[1]+18,box[2]-24,box[1]+60)
        d.rounded_rectangle(tog,radius=21,fill=(tuple(int(c*0.3) for c in GREEN) if on else PANEL2),outline=(GREEN if on else LINE),width=2)
        kx=tog[2]-22 if on else tog[0]+22
        d.ellipse((kx-17,(tog[1]+tog[3])//2-17,kx+17,(tog[1]+tog[3])//2+17),fill=(GREEN if on else GREY))
        y+=94
    btn(d,(52,H-120,W-52,H-40),"CREATE LOBBY",GREEN)
    return finish(img)

def make_friends_in_lobby():
    img,d=shell(); tabs(d,2)
    text(d,(52,224),"FRIENDS IN LOBBIES",F(28,True),fill=GREEN,ls=2)
    rows=[("MOSSFOOT",(108,240,154),"CANOPY RIDGE",11,16,"join"),
          ("VINEWHIP",(255,183,71),"SWINGERS CLUB",6,8,"join"),
          ("BARKBITE",(86,150,214),"CHILL BRANCH",16,16,"full"),
          ("SAPLING",(206,96,150),"private lobby","","","private"),
          ("LEAFLORD",(150,214,140),"not in a lobby","","","away")]
    y=272; rowh=150
    for name,col,lob,cur,cap,state in rows:
        box=(52,y,W-52,y+rowh-18); rr(d,box,r=12)
        d.rounded_rectangle((box[0]+22,box[1]+20,box[0]+86,box[1]+84),radius=12,fill=col,outline=LINE,width=2)
        text(d,(box[0]+112,box[1]+22),name,F(32,True),fill=TEXT,ls=1)
        sub=f"{lob}   {cur}/{cap}" if cur!="" else lob
        text(d,(box[0]+112,box[1]+66),sub,F(24,True),fill=MUTE,ls=1)
        bb=(box[2]-250,box[1]+40,box[2]-24,box[1]+96)
        if state=="join":
            d.rounded_rectangle(bb,radius=10,fill=tuple(int(c*0.22) for c in GREEN),outline=GREEN,width=2)
            text(d,((bb[0]+bb[2])//2,(bb[1]+bb[3])//2),"JOIN",F(28,True),fill=GREEN,anchor="mm",ls=1)
        else:
            lbl={"full":"FULL","private":"PRIVATE","away":"UNAVAILABLE"}[state]
            d.rounded_rectangle(bb,radius=10,fill=PANEL2,outline=GREY,width=2)
            text(d,((bb[0]+bb[2])//2,(bb[1]+bb[3])//2),lbl,F(24,True),fill=GREY,anchor="mm",ls=1)
        y+=rowh
    return finish(img)

if __name__=="__main__":
    make_join().save(os.path.join(OUT,"lobby.png"))
    make_create().save(os.path.join(OUT,"lobby_create.png"))
    make_friends_in_lobby().save(os.path.join(OUT,"lobby_friends.png"))
    print("wrote lobby / create / friends")
