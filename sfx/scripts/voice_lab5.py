# -*- coding: utf-8 -*-
# voice_lab5.py —— 最终 8 个音效：处理成 22.05k 单声道 WAV（sfx/final/src/），再由 Chrome+lamejs 转 MP3
import numpy as np, wave, os
SR=22050
def rd(p):
    w=wave.open(p,'rb'); n=w.getnframes(); sr=w.getframerate(); a=np.frombuffer(w.readframes(n),dtype='<i2').astype(np.float32)/32768
    if w.getnchannels()>1: a=a.reshape(-1,w.getnchannels()).mean(1)
    w.close()
    if sr!=SR: a=np.interp(np.linspace(0,len(a)-1,int(len(a)*SR/sr)),np.arange(len(a)),a).astype(np.float32)
    return a
def wr(p,x):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    x=np.clip(x,-1,1); x=np.where(x<0,x*32768,x*32767).astype('<i2')
    w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes()); w.close()
def fftfilt(x,hp=None,lp=None):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); m=np.ones_like(f)
    if hp: m*=1/(1+(hp/np.maximum(f,1))**4)
    if lp: m*=1/(1+(f/lp)**4)
    return np.fft.irfft(F*m,n=len(x)).astype(np.float32)
def reverb(x):
    y=x.copy()
    for d,g in ((0.023,.35),(0.061,.22),(0.118,.12)): di=int(d*SR); y[di:]+=g*x[:-di]
    return y
def norm(x,db=-1.0): p=np.abs(x).max()+1e-9; return x*(10**(db/20)/p)
def rmsnorm(x,db=-20.0): r=np.sqrt(np.mean(x*x))+1e-9; return x*(10**(db/20)/r)
def shift(x,k):
    n=int(len(x)/k); return np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x).astype(np.float32)
def loopable(x,xf=1.2):
    """把结尾 xf 秒交叉淡化接回开头，得到无缝循环"""
    n=int(xf*SR); body=x[:-n]; head=x[:n]; tail=x[-n:]
    w=np.linspace(0,1,n).astype(np.float32)
    return np.concatenate([body,(1-w)*tail+w*head]).astype(np.float32)
D='sfx/final/src/'
# 1 敲门（原样，-1dB）
wr(D+'knock.wav',norm(rd('sfx/wm_wood_slam_01.opus.wav')))
# 2 399 结局屏幕破裂
wr(D+'sp_break1.wav',norm(rd('sfx3/gl_sp_break1.opus.wav')))
# 3 399 开门
wr(D+'door_open.wav',norm(rd('sfx2/door_open01.m4a.wav')))
# 4 妹妹的声音：lock-heavy 降调 0.7 + 低通 3.2k + 混响，去刺耳
s=shift(rd('sfx/sel/kit_quiet_mechanical-lock-heavy.wav'),0.7); s=fftfilt(s,hp=120,lp=3200); s=reverb(s)
wr(D+'sis_call.wav',norm(s,-3.0))
# 5 背景氛围：atmosphere_2 低通 7k + 无缝循环（尾 2s 接开头）
a=rd('sfx/atmosphere_2.opus.wav'); a=fftfilt(a,hp=40,lp=7000); a=a[int(3.0*SR):int(16.5*SR)]; a=loopable(a,1.5); wr(D+'amb.wav',rmsnorm(a,-20))
# 6 破裂（血液留下时）：wood_crack01 取前 1.8s
c=rd('sfx2/wood_crack01-mp3.m4a.wav')[:int(1.8*SR)]; wr(D+'wood_crack.wav',norm(c))
# 7 二周目裂屏
wr(D+'glass_ng.wav',norm(rd('sfx/bf_glass_breaking_01.opus.wav')))
# 8 男主喘息：6 秒录音做成无缝循环
b=rd('sfx3/pro/player_breath_male_6s.wav'); b=loopable(b,0.8); wr(D+'breath_m.wav',rmsnorm(b,-20))
for f in sorted(os.listdir(D)): print('%-16s %6.1f KB  %.2fs'%(f,os.path.getsize(D+f)/1024,os.path.getsize(D+f)/44100-0.05))
