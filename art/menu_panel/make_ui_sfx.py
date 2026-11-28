#!/usr/bin/env python3
"""
Synthesize UI sound effects (no external assets) -> out/sfx/*.wav
Woody / organic clicks to match the natural panel theme, plus slider ticks.
"""
import os, numpy as np, wave
OUT = os.path.join(os.path.dirname(__file__), "out", "sfx")
os.makedirs(OUT, exist_ok=True)
SR = 48000

def sine(f,n,ph=0): t=np.arange(n)/SR; return np.sin(2*np.pi*f*t+ph)
def noise(n): return np.random.uniform(-1,1,n)
def expdec(n,k): return np.exp(-np.linspace(0,k,n))
def write(path, mono):
    mono = mono/(np.max(np.abs(mono))+1e-9)*0.9
    st = np.stack([mono, np.roll(mono,int(0.0025*SR))],axis=1)
    pcm=(st*32767).astype(np.int16)
    with wave.open(path,'w') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

def click():                      # firm woody button click (knock)
    n=int(0.09*SR)
    body=(sine(220,n)+0.6*sine(440,n)+0.3*sine(880,n))*expdec(n,26)
    knock=noise(int(0.012*SR))*expdec(int(0.012*SR),10)
    out=body.copy(); out[:len(knock)]+=knock*0.8
    return out

def click_soft():                 # lighter tap for secondary buttons
    n=int(0.07*SR)
    return (sine(330,n)+0.5*sine(660,n))*expdec(n,30)

def toggle_on():                  # rising two-tone
    n=int(0.14*SR)
    a=sine(440,n//2)*expdec(n//2,8); b=sine(660,n-n//2)*expdec(n-n//2,8)
    return np.concatenate([a,b])
def toggle_off():                 # falling two-tone
    n=int(0.14*SR)
    a=sine(600,n//2)*expdec(n//2,8); b=sine(400,n-n//2)*expdec(n-n//2,8)
    return np.concatenate([a,b])

def slider_tick():                # tiny wooden tick as a slider passes a notch
    n=int(0.03*SR)
    return (sine(900,n)+0.4*sine(1600,n))*expdec(n,40) + noise(n)*expdec(n,30)*0.3

def slider_move(steps=10, up=True):   # a short run of ticks rising/falling in pitch
    seg=int(0.045*SR); out=np.zeros(seg*steps)
    for i in range(steps):
        f=700*(1.06**(i if up else steps-i))
        t=(sine(f,seg)+0.3*sine(f*1.8,seg))*expdec(seg,38)
        out[i*seg:(i+1)*seg]+=t*0.8
    return out

def hover():                      # subtle focus blip
    n=int(0.04*SR); return sine(1200,n)*expdec(n,45)*0.7
def confirm():                    # positive chime (third+fifth)
    n=int(0.5*SR)
    return (sine(523,n)+0.8*sine(659,n)+0.6*sine(784,n))*expdec(n,5)
def back():                       # soft negative / close
    n=int(0.18*SR); return (sine(300,n)+0.5*sine(200,n))*expdec(n,9)

if __name__=="__main__":
    np.random.seed(3)
    table={"click":click(),"click_soft":click_soft(),"toggle_on":toggle_on(),
           "toggle_off":toggle_off(),"slider_tick":slider_tick(),
           "slider_up":slider_move(10,True),"slider_down":slider_move(10,False),
           "hover":hover(),"confirm":confirm(),"back":back()}
    for name,buf in table.items():
        write(os.path.join(OUT,name+".wav"), buf)
    print("wrote", len(table), "UI sfx ->", OUT)
