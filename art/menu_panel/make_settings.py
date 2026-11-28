#!/usr/bin/env python3
"""
Settings screens (design mockups) in the Canopy panel style. Left category nav +
content. Categories: Audio, VR Comfort, Controls, Graphics, Privacy.
-> out/settings_audio.png, settings_comfort.png, settings_controls.png,
   settings_graphics.png, settings_privacy.png.  Placeholder values only.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from make_textures import (F, BG, PANEL, PANEL2, LINE, LINE_HOT, GREEN, GREEN_DK,
                           AMBER, MUTE, TEXT, SEL_FILL, SEL_EDGE, text, finish)
from PIL import Image, ImageDraw

OUT=os.path.join(os.path.dirname(__file__),"out")
RED=(226,96,72); BLUE=(86,150,214); GREY=(120,124,134)
W,H=1280,1360
CATS=[("AUDIO","◈"),("VR COMFORT","○"),("CONTROLS","■"),("GRAPHICS","◆"),("PRIVACY","●")]
CX0=372   # content left edge

def rr(d,b,r=12,fill=PANEL2,edge=LINE,w=2): d.rounded_rectangle(b,radius=r,fill=fill,outline=edge,width=w)
def shell(active):
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rounded_rectangle((18,18,W-18,H-18),radius=16,fill=PANEL,outline=LINE_HOT,width=3)
    text(d,(52,44),"SETTINGS",F(52,True),fill=TEXT,ls=1)
    d.ellipse((W-250,66,W-232,84),fill=GREEN); text(d,(W-222,64),"SAVED",F(24,True),fill=GREEN,ls=2)
    d.line([(52,116),(W-52,116)],fill=LINE,width=2)
    # left nav
    ny=140
    for i,(name,ic) in enumerate(CATS):
        box=(52,ny,340,ny+92); on=(i==active)
        rr(d,box,r=12,fill=(SEL_FILL if on else PANEL2),edge=(SEL_EDGE if on else LINE),w=(3 if on else 2))
        text(d,(box[0]+30,(box[1]+box[3])//2),ic,F(30,True),fill=(GREEN if on else GREEN_DK),anchor="lm")
        text(d,(box[0]+78,(box[1]+box[3])//2),name,F(25,True),fill=(TEXT if on else MUTE),anchor="lm",ls=1)
        ny+=104
    # reset footer
    rb=(52,H-120,340,H-44); d.rounded_rectangle(rb,radius=12,fill=tuple(int(c*0.2) for c in AMBER),outline=AMBER,width=3)
    text(d,((rb[0]+rb[2])//2,(rb[1]+rb[3])//2),"RESET DEFAULTS",F(22,True),fill=AMBER,anchor="mm",ls=1)
    d.line([(354,128),(354,H-44)],fill=LINE,width=2)
    return img,d

# ---- widgets (content column) ----
def title(d,t): text(d,(CX0,140),t,F(34,True),fill=GREEN,ls=2)
def label(d,y,t,sub=None):
    text(d,(CX0,y),t,F(28,True),fill=TEXT,ls=0)
    if sub: text(d,(CX0,y+34),sub,F(20,True),fill=MUTE,ls=0)
def slider(d,y,frac,valtext,col=GREEN):
    x0,x1=CX0+360,W-80; yc=y+16
    d.rounded_rectangle((x0,yc-10,x1,yc+10),radius=10,fill=(14,20,16),outline=LINE,width=2)
    d.rounded_rectangle((x0+2,yc-8,x0+2+(x1-x0-4)*frac,yc+8),radius=8,fill=col)
    kx=x0+2+(x1-x0-4)*frac; d.ellipse((kx-16,yc-16,kx+16,yc+16),fill=col,outline=(240,248,244),width=2)
    text(d,(W-52,y-2),valtext,F(24,True),fill=TEXT,anchor="ra",ls=1)
def toggle(d,y,on):
    x1=W-52; tb=(x1-96,y-2,x1,y+40)
    d.rounded_rectangle(tb,radius=21,fill=(tuple(int(c*0.3) for c in GREEN) if on else PANEL2),outline=(GREEN if on else LINE),width=2)
    kx=tb[2]-22 if on else tb[0]+22
    d.ellipse((kx-17,(tb[1]+tb[3])//2-17,kx+17,(tb[1]+tb[3])//2+17),fill=(GREEN if on else GREY))
def segmented(d,y,opts,active,x0=None):
    x0=x0 or (CX0+300); x1=W-52; seg=(x0,y-6,x1,y+44); rr(d,seg,r=12)
    n=len(opts); sw=(x1-x0)//n
    for i,o in enumerate(opts):
        cx0=x0+i*sw; on=(i==active)
        if on: d.rounded_rectangle((cx0+5,seg[1]+5,cx0+sw-5,seg[3]-5),radius=9,fill=SEL_FILL,outline=SEL_EDGE,width=2)
        text(d,(cx0+sw//2,(seg[1]+seg[3])//2),o,F(22,True),fill=(GREEN if on else MUTE),anchor="mm",ls=0)
def stepper(d,y,val):
    x1=W-52; sb=(x1-220,y-6,x1,y+44)
    d.rounded_rectangle((sb[0],sb[1],sb[0]+52,sb[3]),radius=10,fill=PANEL2,outline=GREEN,width=2); text(d,(sb[0]+26,(sb[1]+sb[3])//2),"–",F(34,True),fill=GREEN,anchor="mm")
    text(d,((sb[0]+sb[2])//2,(sb[1]+sb[3])//2),val,F(28,True),fill=TEXT,anchor="mm",ls=1)
    d.rounded_rectangle((sb[2]-52,sb[1],sb[2],sb[3]),radius=10,fill=PANEL2,outline=GREEN,width=2); text(d,(sb[2]-26,(sb[1]+sb[3])//2),"+",F(30,True),fill=GREEN,anchor="mm")
def actionbtn(d,y,t,col=MUTE):
    b=(CX0,y,W-52,y+68); d.rounded_rectangle(b,radius=12,fill=tuple(int(c*0.2) for c in col),outline=col,width=3)
    text(d,((b[0]+b[2])//2,(b[1]+b[3])//2),t,F(26,True),fill=(TEXT if col!=MUTE else TEXT),anchor="mm",ls=1)
def rows(d, items):
    y=210
    for it in items:
        label(d,y,it[0], it[1] if len(it)>2 and isinstance(it[1],str) and it[2]=="sub" else None)
        kind=it[-2]; val=it[-1]
        if kind=="slider": slider(d,y,val[0],val[1])
        elif kind=="toggle": toggle(d,y,val)
        elif kind=="seg": segmented(d,y,val[0],val[1])
        elif kind=="step": stepper(d,y,val)
        elif kind=="btn": actionbtn(d,y,val,AMBER)
        y+=108 if kind!="btn" else 100

def audio():
    img,d=shell(0); title(d,"AUDIO")
    rows(d,[("Master Volume","slider",(0.8,"80%")),("Music Volume","slider",(0.6,"60%")),
            ("Sound Effects","slider",(0.9,"90%")),("Voice Chat Volume","slider",(0.75,"75%")),
            ("Mute All","toggle",False),("Mute Voice Chat","toggle",False)])
    return finish(img)
def comfort():
    img,d=shell(1); title(d,"VR COMFORT")
    rows(d,[("Movement","seg",(["TELEPORT","SMOOTH"],1)),("Turning","seg",(["SNAP","SMOOTH"],0)),
            ("Snap Turn Angle","step","45°"),("Vignette Strength","slider",(0.5,"MEDIUM")),
            ("Seated Mode","toggle",False),("Dominant Hand","seg",(["LEFT","RIGHT"],1))])
    return finish(img)
def controls():
    img,d=shell(2); title(d,"CONTROLS")
    rows(d,[("Grab Type","seg",(["HOLD","TOGGLE"],0)),("Hand Input","seg",(["CONTROLLER","HAND TRACK"],0)),
            ("Menu Button Hand","seg",(["LEFT","RIGHT"],0)),("Haptics","toggle",True),
            ("Reset Controls","btn","RESET CONTROLS TO DEFAULT")])
    return finish(img)
def graphics():
    img,d=shell(3); title(d,"GRAPHICS")
    rows(d,[("Quality Preset","seg",(["LOW","MED","HIGH"],1)),("Render Scale","slider",(0.85,"85%")),
            ("Particle Effects","toggle",True),("Player Swing Trails","toggle",True),
            ("Max Visible Players","step","16")])
    return finish(img)
def privacy():
    img,d=shell(4); title(d,"PRIVACY")
    rows(d,[("Who Can Add Me","seg",(["ALL","FRIENDS+","NONE"],0)),("Who Can Join Me","seg",(["ALL","FRIENDS","INVITE"],1)),
            ("Voice Chat From","seg",(["ALL","FRIENDS","OFF"],1)),("Show Online Status","toggle",True),
            ("Blocked Players","btn","MANAGE BLOCKED PLAYERS")])
    return finish(img)

if __name__=="__main__":
    audio().save(os.path.join(OUT,"settings_audio.png"))
    comfort().save(os.path.join(OUT,"settings_comfort.png"))
    controls().save(os.path.join(OUT,"settings_controls.png"))
    graphics().save(os.path.join(OUT,"settings_graphics.png"))
    privacy().save(os.path.join(OUT,"settings_privacy.png"))
    print("wrote 5 settings screens")
