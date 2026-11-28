#!/usr/bin/env python3
"""
Re-tint the green screen UI to each panel-colour theme's accent, so changing
the panel colour shifts the whole panel (frame + on-screen accent), not just
the wood. Keeps amber values and white/greys. -> out/wood/screen_<panel>_<theme>.png
"""
import os, colorsys, numpy as np
from PIL import Image

HERE=os.path.dirname(__file__); OUT=os.path.join(HERE,"out"); WOOD=os.path.join(OUT,"wood")
os.makedirs(WOOD, exist_ok=True)
SCREENS={"center":"screen_center.png","left":"screen_left.png","right":"screen_right.png"}
# target accent hue (deg) per theme for the on-screen UI green
THEME_HUE={"oakwood":42,"goldenpine":45,"mossbark":142,"plumwood":300,"ashstone":188}

def recolor(img, target_hue_deg):
    a=np.asarray(img.convert("RGB")).astype(float)/255.0
    r,g,b=a[...,0],a[...,1],a[...,2]
    mx=np.max(a,2); mn=np.min(a,2); df=mx-mn
    # hue
    hue=np.zeros_like(mx)
    mask=df>1e-6
    # compute hue per standard formula
    rc=(mx-r)/np.where(df==0,1,df); gc=(mx-g)/np.where(df==0,1,df); bc=(mx-b)/np.where(df==0,1,df)
    h=np.where(mx==r, bc-gc, np.where(mx==g, 2+rc-bc, 4+gc-rc))
    h=(h/6.0)%1.0
    s=np.where(mx==0,0,df/np.where(mx==0,1,mx)); v=mx
    # green pixels: hue ~ 0.33-0.47 (greens/teal), decent saturation
    hdeg=h*360
    greenish=(hdeg>95)&(hdeg<180)&(s>0.25)
    newh=np.where(greenish, (target_hue_deg/360.0), h)
    # recombine HSV->RGB
    i=np.floor(newh*6).astype(int)%6
    f=newh*6-np.floor(newh*6)
    p=v*(1-s); q=v*(1-f*s); t=v*(1-(1-f)*s)
    out=np.zeros_like(a)
    for idx,(rr,gg,bb) in enumerate([(v,t,p),(q,v,p),(p,v,t),(p,q,v),(t,p,v),(v,p,q)]):
        m=(i==idx); out[...,0]=np.where(m,rr,out[...,0]); out[...,1]=np.where(m,gg,out[...,1]); out[...,2]=np.where(m,bb,out[...,2])
    return Image.fromarray(np.clip(out*255,0,255).astype('uint8'))

if __name__=="__main__":
    for p,fn in SCREENS.items():
        base=Image.open(os.path.join(OUT,fn))
        for th,hue in THEME_HUE.items():
            recolor(base,hue).save(os.path.join(WOOD,f"screen_{p}_{th}.png"))
    print("wrote themed screens ->", WOOD)
