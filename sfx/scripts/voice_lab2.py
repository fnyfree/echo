# -*- coding: utf-8 -*-
# voice_lab2.py —— 用第二批 CC0 素材做「妹妹声音 v2」样本（写入 sfx2/pro）
import numpy as np, wave, os
SR=22050
def rd(p):
    w=wave.open(p,'rb'); n=w.getnframes(); sr=w.getframerate(); a=np.frombuffer(w.readframes(n),dtype='<i2').astype(np.float32)/32768; w.close()
    if sr!=SR: a=np.interp(np.linspace(0,len(a)-1,int(len(a)*SR/sr)),np.arange(len(a)),a).astype(np.float32)
    return a
def wr(p,x):
    x=np.clip(x,-1,1); x=np.where(x<0,x*32768,x*32767).astype('<i2')
    w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes()); w.close()
def fftfilt(x,hp=None,lp=None,bell=None):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); m=np.ones_like(f)
    if hp: m*=1/(1+(hp/np.maximum(f,1))**4)
    if lp: m*=1/(1+(f/lp)**4)
    if bell: f0,a,wd=bell; m*=1+a*np.exp(-((np.log(np.maximum(f,1)/f0))/wd)**2)
    return np.fft.irfft(F*m,n=len(x)).astype(np.float32)
def reverb(x):
    y=x.copy()
    for d,g in ((0.023,.4),(0.057,.28),(0.109,.17),(0.19,.1),(0.31,.06)): di=int(d*SR); y[di:]+=g*x[:-di]
    return y
def norm(x,db=-1.0): p=np.abs(x).max()+1e-9; return x*(10**(db/20)/p)
def granular(x,stretch,grain=0.03,overlap=0.5):
    """颗粒拉伸：音高不变、时长变长"""
    g=int(grain*SR); hop=int(g*(1-overlap)); n_out=int(len(x)*stretch); out=np.zeros(n_out+g); w=np.hanning(g)
    pos_in=0; pos_out=0
    while pos_in+g<len(x) and pos_out+g<len(out):
        out[pos_out:pos_out+g]+=x[pos_in:pos_in+g]*w; pos_in+=hop; pos_out+=int(hop*stretch)
    return out[:n_out]
os.makedirs('sfx2/pro',exist_ok=True)
# 1) 长耳语：三条女声耳语拼接 → 颗粒拉伸 2.6 倍 → 电话感低通 → 混响
parts=[rd('sfx2/wav/dlg_whisper-%d.wav'%i) for i in (1,2,3)]
cat=np.concatenate([parts[0],np.zeros(int(.12*SR)),parts[1],np.zeros(int(.1*SR)),parts[2],np.zeros(int(.3*SR))])
wh=granular(cat,2.6); wh=fftfilt(wh,hp=250,lp=5200); wh=reverb(wh); wr('sfx2/pro/sis2_whisper_long.wav',norm(wh))
# 2) 单条耳语原样（给你对照）
wr('sfx2/pro/sis2_whisper_raw.wav',norm(reverb(fftfilt(parts[0],hp=250,lp=5200))))
# 3) 长呼气：female healed2 降调 0.8（慢放 1.25 倍）+ 混响
h=rd('sfx2/wav/fem_healed2.wav'); h=np.interp(np.linspace(0,len(h)-1,int(len(h)*1.25)),np.arange(len(h)),h)
wr('sfx2/pro/sis2_sigh.wav',norm(reverb(fftfilt(h,hp=120,lp=6000))))
# 4) 短促的「呃」：female damaged1 降调 0.85 + 混响
d=rd('sfx2/wav/fem_damaged1.wav'); d=np.interp(np.linspace(0,len(d)-1,int(len(d)*1.18)),np.arange(len(d)),d)
wr('sfx2/pro/sis2_uh.wav',norm(reverb(fftfilt(d,hp=150,lp=6500))))
# 5) creature breath（基频 387Hz 的喘息）放大 + 混响
b=rd('sfx2/wav/cre_breath.wav'); wr('sfx2/pro/sis2_breath.wav',norm(reverb(fftfilt(b,hp=300,lp=7000))))
# 6) hurt-03（269Hz 的一声）
u=rd('sfx2/wav/cre_hurt-03.wav'); wr('sfx2/pro/sis2_hurt.wav',norm(reverb(fftfilt(u,hp=200,lp=7000))))
# 7) 耳朵边上的一段：gaspA(合成) + whisper_long 叠在一起
import wave as _w
def rdx(p):
    w=_w.open(p,'rb'); a=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32)/32768; w.close(); return a
g=rdx('sfx/pro/sis_gaspA.wav'); L=max(len(g),len(wh)); mix=np.zeros(L); mix[:len(g)]+=g*.8; mix[:len(wh)]+=wh*.9
wr('sfx2/pro/sis2_earCombo.wav',norm(mix))
for f in sorted(os.listdir('sfx2/pro')): print('%-24s %5.1f KB'%(f,os.path.getsize('sfx2/pro/'+f)/1024))