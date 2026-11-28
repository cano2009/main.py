#!/usr/bin/env python3
"""
Friends System screens (design mockups) in the Canopy panel style.
Placeholder example data only. -> out/friends.png, friends_requests.png, friends_search.png
Tabs: FRIENDS (list + actions) / REQUESTS (incoming+outgoing) / SEARCH.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from make_textures import (F, BG, PANEL, PANEL2, LINE, LINE_HOT, GREEN, GREEN_DK,
                           AMBER, MUTE, TEXT, SEL_FILL, SEL_EDGE, text, finish)
from PIL import Image, ImageDraw

OUT=os.path.join(os.path.dirname(__file__),"out")
RED=(226,96,72); BLUE=(86,150,214); PINK=(206,96,150); GREY=(120,124,134)
W,H=1280,1360

def rr(d,box,r=12,fill=PANEL2,edge=LINE,w=2): d.rounded_rectangle(box,radius=r,fill=fill,outline=edge,width=w)
def shell(title):
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rounded_rectangle((18,18,W-18,H-18),radius=16,fill=PANEL,outline=LINE_HOT,width=3)
    text(d,(52,44),"FRIENDS",F(52,True),fill=TEXT,ls=1)
    text(d,(W-72,60),"14 ONLINE",F(24,True),fill=GREEN,anchor="ra",ls=2)
    return img,d
def tabs(d, active):
    names=[("FRIENDS",None),("REQUESTS","2"),("SEARCH",None)]; tx=52
    for i,(n,badge) in enumerate(names):
        tw=230; box=(tx,118,tx+tw,178)
        on=(i==active)
        rr(d,box,r=10,fill=(SEL_FILL if on else PANEL2),edge=(SEL_EDGE if on else LINE),w=(3 if on else 2))
        text(d,(box[0]+28,(box[1]+box[3])//2),n,F(26,True),fill=(GREEN if on else MUTE),anchor="lm",ls=1)
        if badge:
            d.ellipse((box[2]-52,box[1]+14,box[2]-18,box[1]+48),fill=AMBER)
            text(d,(box[2]-35,box[1]+31),badge,F(22,True),fill=(20,20,16),anchor="mm")
        tx+=tw+14
    d.line([(52,196),(W-52,196)],fill=LINE,width=2)

def status_col(s): return GREEN if s=="ONLINE" else (AMBER if s in("IN RIDGE","IN LOBBY","AFK") else GREY)

def make_friends():
    img,d=shell("FRIENDS"); tabs(d,0)
    friends=[("MOSSFOOT",(108,240,154),"IN RIDGE",True),
             ("VINEWHIP",(255,183,71),"ONLINE",True),
             ("BARKBITE",(86,150,214),"IN LOBBY",True),
             ("SAPLING",(206,96,150),"ONLINE",False),
             ("LEAFLORD",(150,214,140),"AFK",False),
             ("RIDGERUNNER",(170,120,230),"OFFLINE 1h",False),
             ("CANOPYKID",(226,96,72),"OFFLINE 1d",False)]
    y=214; rowh=108
    for i,(name,col,st,join) in enumerate(friends):
        box=(52,y,W-52,y+rowh-12); sel=(i==0)
        rr(d,box,r=12,fill=(SEL_FILL if sel else PANEL2),edge=(SEL_EDGE if sel else LINE),w=(3 if sel else 2))
        d.rounded_rectangle((box[0]+20,box[1]+18,box[0]+76,box[1]+74),radius=12,fill=col,outline=LINE,width=2)
        text(d,(box[0]+100,box[1]+20),name,F(32,True),fill=TEXT,ls=1)
        d.ellipse((box[0]+100,box[1]+66,box[0]+116,box[1]+82),fill=status_col(st))
        text(d,(box[0]+128,box[1]+62),st,F(23,True),fill=status_col(st),ls=1)
        if join:
            jb=(box[2]-150,box[1]+24,box[2]-24,box[1]+72)
            d.rounded_rectangle(jb,radius=10,fill=tuple(int(c*0.22) for c in GREEN),outline=GREEN,width=2)
            text(d,((jb[0]+jb[2])//2,(jb[1]+jb[3])//2),"JOIN",F(26,True),fill=GREEN,anchor="mm",ls=1)
        y+=rowh
    # selected friend action bar
    d.line([(52,H-250),(W-52,H-250)],fill=LINE,width=2)
    text(d,(52,H-232),"MOSSFOOT  —  selected",F(24,True),fill=MUTE,ls=1)
    acts=[("VIEW PROFILE",BLUE),("JOIN",GREEN),("INVITE",AMBER),("REMOVE",RED)]
    n=len(acts); gap=16; aw=(W-104-gap*(n-1))//n; ay0=H-196; ay1=H-40
    for i,(name,col) in enumerate(acts):
        ax0=52+i*(aw+gap); box=(ax0,ay0,ax0+aw,ay1)
        d.rounded_rectangle(box,radius=14,fill=tuple(int(c*0.22) for c in col),outline=col,width=3)
        text(d,((box[0]+box[2])//2,(box[1]+box[3])//2),name,F(26,True),fill=TEXT,anchor="mm",ls=1)
    return finish(img)

def make_requests():
    img,d=shell("FRIENDS"); tabs(d,1)
    text(d,(52,224),"INCOMING",F(30,True),fill=GREEN,ls=3)
    inc=[("THORNTAIL",(255,183,71),"via fist-bump"),("PEBBLE",(86,150,214),"by player ID"),("DUSTMOTE",(206,96,150),"via fist-bump")]
    y=270
    for name,col,how in inc:
        box=(52,y,W-52,y+104); rr(d,box,r=12)
        d.rounded_rectangle((box[0]+20,box[1]+18,box[0]+72,box[1]+70),radius=12,fill=col,outline=LINE,width=2)
        text(d,(box[0]+96,box[1]+18),name,F(30,True),fill=TEXT,ls=1)
        text(d,(box[0]+96,box[1]+60),how,F(22,True),fill=MUTE,ls=1)
        # accept / decline
        ab=(box[2]-230,box[1]+24,box[2]-130,box[1]+80); db=(box[2]-114,box[1]+24,box[2]-20,box[1]+80)
        d.rounded_rectangle(ab,radius=10,fill=tuple(int(c*0.22) for c in GREEN),outline=GREEN,width=2)
        text(d,((ab[0]+ab[2])//2,(ab[1]+ab[3])//2),"✓",F(34,True),fill=GREEN,anchor="mm")
        d.rounded_rectangle(db,radius=10,fill=tuple(int(c*0.22) for c in RED),outline=RED,width=2)
        text(d,((db[0]+db[2])//2,(db[1]+db[3])//2),"✕",F(30,True),fill=RED,anchor="mm")
        y+=120
    y+=20; d.line([(52,y),(W-52,y)],fill=LINE,width=2); y+=24
    text(d,(52,y),"OUTGOING",F(30,True),fill=GREEN,ls=3); y+=52
    out=[("GLIDEWING",(150,214,140)),("ROOTKNOT",(170,120,230))]
    for name,col in out:
        box=(52,y,W-52,y+104); rr(d,box,r=12)
        d.rounded_rectangle((box[0]+20,box[1]+18,box[0]+72,box[1]+70),radius=12,fill=col,outline=LINE,width=2)
        text(d,(box[0]+96,box[1]+30),name,F(30,True),fill=TEXT,ls=1)
        text(d,(box[2]-360,box[1]+36),"PENDING",F(24,True),fill=AMBER,ls=2)
        cb=(box[2]-190,box[1]+24,box[2]-20,box[1]+80)
        d.rounded_rectangle(cb,radius=10,fill=tuple(int(c*0.22) for c in MUTE),outline=MUTE,width=2)
        text(d,((cb[0]+cb[2])//2,(cb[1]+cb[3])//2),"CANCEL",F(24,True),fill=TEXT,anchor="mm",ls=1)
        y+=120
    return finish(img)

def make_search():
    img,d=shell("FRIENDS"); tabs(d,2)
    # search field
    fb=(52,224,W-52,308); rr(d,fb,r=14,fill=(12,16,14),edge=LINE_HOT,w=2)
    text(d,(fb[0]+28,fb[1]+24),"●",F(24,True),fill=GREEN_DK)
    text(d,(fb[0]+70,fb[1]+22),"mossf",F(36,True),fill=TEXT,ls=1)
    d.line([(fb[0]+70+118,fb[1]+20),(fb[0]+70+118,fb[1]+64)],fill=GREEN,width=3)  # cursor
    text(d,(fb[2]-30,fb[1]+30),"NAME / ID",F(22,True),fill=MUTE,anchor="ra",ls=2)
    text(d,(52,330),"RESULTS",F(26,True),fill=GREEN,ls=3)
    # results with different states (prevent duplicates)
    res=[("MOSSFOOT","#A1B2-7F3C",(108,240,154),"ONLINE","FRIENDS"),
         ("MOSSFIRE","#C4D9-1180",(255,183,71),"ONLINE","ADD"),
         ("MOSSYLOG","#7E21-0455",(86,150,214),"OFFLINE","REQUESTED"),
         ("MOSS_KING","#2B99-6610",(206,96,150),"ONLINE","ADD")]
    y=376
    for name,pid,col,st,state in res:
        box=(52,y,W-52,y+108); rr(d,box,r=12)
        d.rounded_rectangle((box[0]+20,box[1]+20,box[0]+72,box[1]+72),radius=12,fill=col,outline=LINE,width=2)
        text(d,(box[0]+96,box[1]+18),name,F(30,True),fill=TEXT,ls=1)
        text(d,(box[0]+96,box[1]+60),pid+"   "+st,F(22,True),fill=MUTE,ls=1)
        bb=(box[2]-210,box[1]+26,box[2]-24,box[1]+82)
        if state=="ADD": col2=GREEN
        elif state=="REQUESTED": col2=AMBER
        else: col2=MUTE
        d.rounded_rectangle(bb,radius=10,fill=tuple(int(c*0.22) for c in col2),outline=col2,width=2)
        text(d,((bb[0]+bb[2])//2,(bb[1]+bb[3])//2),state,F(24,True),fill=(TEXT if state=="ADD" else col2),anchor="mm",ls=1)
        y+=124
    text(d,(52,y+10),"Already-friends and pending players can't be re-requested.",F(22,True),fill=(90,110,100),ls=0)
    return finish(img)

if __name__=="__main__":
    make_friends().save(os.path.join(OUT,"friends.png"))
    make_requests().save(os.path.join(OUT,"friends_requests.png"))
    make_search().save(os.path.join(OUT,"friends_search.png"))
    print("wrote friends / requests / search")
