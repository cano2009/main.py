#!/usr/bin/env python3
"""
Synthesize the menu OPEN sound effect (no external assets).
A soft rising whoosh + holographic shimmer + a lock 'click' + a two-note
confirm chord. Writes out/open_menu.wav (48kHz stereo).
Also writes out/close_menu.wav (a shorter reverse-ish variant).
"""
import os, numpy as np, wave, struct

OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT, exist_ok=True)
SR = 48000

def env(n, a, d, s_len, r, sustain=0.7):
    a=int(a*SR); d=int(d*SR); r=int(r*SR); s=max(0,n-a-d-r)
    e=np.concatenate([
        np.linspace(0,1,a,endpoint=False) if a else np.array([]),
        np.linspace(1,sustain,d,endpoint=False) if d else np.array([]),
        np.full(s, sustain),
        np.linspace(sustain,0,r) if r else np.array([]),
    ])
    if len(e)<n: e=np.concatenate([e,np.zeros(n-len(e))])
    return e[:n]

def sine(f,n,phase=0):
    t=np.arange(n)/SR; return np.sin(2*np.pi*f*t+phase)

def sweep(f0,f1,n):
    t=np.arange(n)/SR; k=(f1/f0)**(1/(n/SR));
    phase=2*np.pi*f0*((k**t-1)/np.log(k)); return np.sin(phase)

def noise(n): return np.random.uniform(-1,1,n)

def onepole_lp(x, cutoff):
    # simple 1-pole lowpass
    a=np.exp(-2*np.pi*cutoff/SR); y=np.zeros_like(x); p=0.0
    for i in range(len(x)):
        p=(1-a)*x[i]+a*p; y[i]=p
    return y

def open_sfx():
    dur=1.25; n=int(dur*SR); out=np.zeros(n)
    # 1) rising airy whoosh (filtered noise swelling then opening up)
    wh=noise(n)
    cutoff=np.linspace(400, 6500, n)          # filter opens up = "expanding"
    # cheap time-varying filter via blend of two lp versions
    lo=onepole_lp(wh, 500); hi=onepole_lp(wh, 7000)
    blend=(cutoff-500)/(7000-500); blend=np.clip(blend,0,1)
    wh=lo*(1-blend)+hi*blend
    wh*=env(n, 0.18, 0.1, 0, 0.55, 0.5)*0.22
    out+=wh
    # 2) holographic shimmer: rising sweep + a shimmer harmonic
    sw=sweep(180, 720, int(0.55*SR))
    swf=np.zeros(n); swf[:len(sw)]=sw*env(len(sw),0.05,0.1,0,0.25,0.6)
    out+=0.16*swf
    sh=(sine(1400,n)+0.5*sine(2100,n))*env(n,0.25,0.2,0,0.5,0.3)*0.05
    out+=sh
    # 3) lock 'click' at ~0.52s (panels snap into the arc)
    ci=int(0.52*SR); clk=noise(int(0.03*SR))*np.exp(-np.linspace(0,8,int(0.03*SR)))
    out[ci:ci+len(clk)]+=clk*0.5
    # a tick body
    tick=sine(900,int(0.03*SR))*np.exp(-np.linspace(0,10,int(0.03*SR)))
    out[ci:ci+len(tick)]+=tick*0.25
    # 4) confirm two-note (fifth) near the end
    ni=int(0.6*SR); seg=n-ni
    c=(sine(523.25,seg)+sine(784,seg)*0.8)*env(seg,0.02,0.15,0,0.6,0.35)*0.14
    out[ni:]+=c
    return out

def close_sfx():
    dur=0.6; n=int(dur*SR); out=np.zeros(n)
    sw=sweep(620,160,int(0.4*SR)); swf=np.zeros(n); swf[:len(sw)]=sw*env(len(sw),0.02,0.05,0,0.3,0.5)
    out+=0.16*swf
    wh=onepole_lp(noise(n),1800)*env(n,0.02,0.1,0,0.4,0.4)*0.14
    out+=wh
    return out

def write_wav(path, mono):
    mono=mono/ (np.max(np.abs(mono))+1e-9) * 0.9
    # gentle stereo widening
    left=mono; right=np.roll(mono, int(0.004*SR))
    data=np.stack([left,right],axis=1)
    pcm=(data*32767).astype(np.int16)
    with wave.open(path,'w') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", path, "%.2fs"%(len(mono)/SR))

if __name__=="__main__":
    np.random.seed(7)
    write_wav(os.path.join(OUT,"open_menu.wav"), open_sfx())
    write_wav(os.path.join(OUT,"close_menu.wav"), close_sfx())
