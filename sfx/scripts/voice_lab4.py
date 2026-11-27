# -*- coding: utf-8 -*-
# voice_lab4.py —— 男声喘息（主角）、飞溅→慢慢冒泡；并把试听页改为优先用 WAV 镜像
import numpy as np, wave, os, json, urllib.parse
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
    for d,g in ((0.021,.42),(0.049,.3),(0.097,.2),(0.171,.12),(0.29,.07)): di=int(d*SR); y[di:]+=g*x[:-di]
    return y
def norm(x,db=-1.0): p=np.abs(x).max()+1e-9; return x*(10**(db/20)/p)
def shift(x,k):
    n=int(len(x)/k); return np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x).astype(np.float32)
def place(c,x,at,g=1.0):
    i=int(at*SR)
    if i>=len(c): return
    j=min(len(c),i+len(x)); c[i:j]+=x[:j-i]*g
# ---------- 男声喘息（主角） ----------
bm=norm(rd('sfx3/hum_breath-male.opus.wav'))
wr('sfx3/pro/player_breath_male_full.wav',norm(fftfilt(bm,hp=80,lp=6500)))
L=len(bm); a=int(L*0.25); seg=bm[a:a+int(6*SR)]
wr('sfx3/pro/player_breath_male_6s.wav',norm(reverb(fftfilt(seg,hp=80,lp=6500))))
# 害怕版：把男声呼吸切成急促片段重排（吸-呼-吸-呼，间隔越来越短）
unit=bm[:int(1.6*SR)]
c=np.zeros(int(5.5*SR)); t=0.0
for i,gp in enumerate((0.75,0.62,0.5,0.4,0.32)):
    u=unit[:int((0.9+0.05*i)*SR)]; place(c,u,t,0.8+0.05*i); t+=len(u)/SR+gp
wr('sfx3/pro/player_scared_male.wav',norm(reverb(fftfilt(c,hp=80,lp=6500))))
# ---------- 飞溅 → 留下 → 慢慢冒泡（短） ----------
def bub(name,k): return shift(rd('sfx3/wav/'+name+'.wav'),k)
c=np.zeros(int(2.6*SR))
place(c,shift(rd('sfx3/spl_o40_11.m4a.wav'),0.78),0,1.0)          # 飞溅
place(c,bub('bub_rpg3',0.5),0.9,.55); place(c,bub('bub_rpg1',0.45),1.6,.45); place(c,bub('bub_rpg2',0.42),2.1,.4)
wr('sfx3/pro/blood_splat_A.wav',norm(reverb(fftfilt(c,lp=5000,hp=60))))
c=np.zeros(int(2.2*SR))
place(c,shift(rd('sfx3/spl_splash11.opus.wav'),0.7),0,1.0); place(c,shift(rd('sfx3/bub_mud17.m4a.wav'),0.8),0.12,.7)
place(c,bub('bub_rpg2',0.48),0.8,.6); place(c,bub('bub_rpg1',0.42),1.4,.5); place(c,bub('bub_rpg3',0.4),1.8,.45)
wr('sfx3/pro/blood_splat_B.wav',norm(reverb(fftfilt(c,lp=4500,hp=60))))
c=np.zeros(int(1.6*SR))
place(c,shift(rd('sfx3/spl_splash05.opus.wav'),0.75),0,1.0); place(c,bub('bub_rpg3',0.45),0.7,.55); place(c,bub('bub_rpg2',0.4),1.2,.5)
wr('sfx3/pro/blood_splat_C.wav',norm(reverb(fftfilt(c,lp=5000,hp=60))))
# ---------- 重建页面（voice_lab3 的分组 + WAV 镜像 + 新样本） ----------
exec(open('voice_lab3.py',encoding='utf-8').read())
SEL2=SEL+[("sfx3/gl_sp_break1.opus","0.59s","【标签：399进房间→屏幕破裂】"),("sfx3/pro/player_scared_male.wav","5.5s","【标签：主角喘息·男声】急促版"),("sfx3/pro/player_breath_male_6s.wav","6s","【标签：主角喘息·男声】原速版")]
BLOOD2=[("sfx3/pro/blood_splat_A.wav","2.6s","★ 飞溅 → 留下 → 三个慢泡"),("sfx3/pro/blood_splat_B.wav","2.2s","★ 飞溅+泥浆 → 慢泡"),("sfx3/pro/blood_splat_C.wav","1.6s","★ 更短的飞溅+两个泡"),("sfx3/spl_o40_11.m4a","0.3s","原料：飞溅"),("sfx3/spl_splash11.opus","0.3s","原料：飞溅"),("sfx3/spl_splash05.opus","0.3s","原料：飞溅"),("sfx3/bub_rpg1.m4a","0.46s","原料：bloop"),("sfx3/bub_rpg2.m4a","0.44s","原料：bloop"),("sfx3/bub_rpg3.m4a","0.73s","原料：bloop"),("sfx3/bub_mud17.m4a","0.79s","原料：泥浆")]+[x for x in BLOOD if x[0].endswith('.m4a') or x[0].endswith('.opus')]
BREATH2=[("sfx3/pro/player_breath_male_full.wav","15s","男声呼吸完整版"),("sfx3/hum_breath-male.opus","15s","原料：真人男声呼吸")]+[x for x in BREATH if 'player_scared' not in x[0]]
selset=set(os.path.basename(x[0]) for x in SEL2)
old=[it for g in groups for it in g[1] if os.path.basename(it[0]) not in selset]
def mirror(f):
    p=(f if f.startswith('sfx/') or f.startswith('sfx2/') or f.startswith('sfx3/') else 'sfx/'+f)
    if f.endswith('.wav'): return p
    return p+'.wav' if os.path.exists(p+'.wav') else p
n=0
def row(f,d,c):
    global n
    n+=1
    return '<div class="row"><div class="meta"><b>'+f+'</b><span>'+d+' · '+c+'</span></div><audio controls preload="none" src="'+urllib.parse.quote(mirror(f))+'"></audio></div>'
pg=[("✅ 已选（带标签）",SEL2),("🪟 玻璃：一声大一声小、不止碎了一处",GLASS),("🩸 飞溅 → 慢慢冒泡（短）",BLOOD2),("👻 女声喘息 / 男主角喘息 / 尖叫",BREATH2)]
rows=""
for title,items in pg: rows+="<h2>"+title+"</h2>"+"".join(row(*it) for it in items)
rows+='<details style="margin-top:34px"><summary style="cursor:pointer;font-size:16px;color:#8f879c">🗑 淘汰组（'+str(len(old))+' 个，点开对照）</summary><h2>🗑 淘汰</h2>'+"".join(row(*it) for it in old)+"</details>"
css="body{background:#0b0a10;color:#ddd6e0;font-family:system-ui,'Microsoft YaHei',sans-serif;margin:0;padding:28px 32px 60px;max-width:1100px}h1{font-size:22px;margin:0 0 6px;color:#ff475e}h2{font-size:16px;margin:30px 0 10px;padding-bottom:6px;border-bottom:1px solid #2a2436;color:#e8c9d3}.row{display:flex;align-items:center;gap:18px;padding:9px 12px;border-bottom:1px solid #17141f}.meta{flex:1;min-width:0}.meta b{display:block;font-size:13px;color:#fff;word-break:break-all}.meta span{font-size:12px;color:#8f879c}audio{width:360px;max-width:45vw;filter:invert(.92) hue-rotate(180deg)}.note{font-size:13px;color:#9a92a8;line-height:1.8;margin-top:14px}.tag{display:inline-block;background:#2a1620;color:#ff8aa0;font-size:12px;padding:2px 8px;border-radius:3px;margin-left:8px}"
html=('<!doctype html><meta charset="utf-8"><title>回声ECHO · 音效试听 v4</title><style>'+css+'</style><h1>回声ECHO · 音效试听 v4 <span class="tag">'+str(n)+' 个</span></h1><div class="note">全部已转成 WAV 镜像，任何浏览器都能放。带 ★ 的是拼好/处理好的样本。</div>'+rows)
open('sfx_preview.html','w',encoding='utf-8').write(html)
json.dump({"selected":[{"file":f,"tag":c} for f,d,c in SEL2]},open('sfx_selected.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('rows',n)