# -*- coding: utf-8 -*-
# voice_lab3.py —— 第三批：玻璃多处碎裂组合、血液冒泡、女声喘息处理、已选 kit 调小版；并重建试听页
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
def shift(x,k):  # 变调（重采样）
    n=int(len(x)/k); return np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x).astype(np.float32)
def place(canvas,x,at,gain=1.0):
    i=int(at*SR); j=min(len(canvas),i+len(x)); canvas[i:j]+=x[:j-i]*gain
def s(x): return len(x)/SR
os.makedirs('sfx3/pro',exist_ok=True); os.makedirs('sfx/sel',exist_ok=True)
W='sfx3/wav/'
# ---------- 玻璃：多处碎裂 ----------
big=rd(W+'gl_crystalfalls.wav'); big=big[:int(2.6*SR)]
c=np.zeros(int(4.2*SR)); place(c,big,0,1.0); place(c,rd(W+'gl_sp_break1.wav'),1.25,.8); place(c,rd(W+'gl_bfh_hit01.wav'),1.9,.7); place(c,rd(W+'gl_bfh_fall01.wav'),2.3,.9); place(c,rd(W+'gl_bfh_hit02.wav'),2.9,.6); place(c,rd(W+'gl_ken_light000.wav'),3.3,.5)
wr('sfx3/pro/glass_multi_A.wav',norm(reverb(c)))
c=np.zeros(int(3.6*SR)); place(c,rd(W+'gl_sp_break2.wav'),0,1.0); place(c,rd(W+'gl_bfh_hit02.wav'),0.45,.75); place(c,rd(W+'gl_v2_03.wav'),0.95,.7); place(c,rd(W+'gl_bfh_fall02.wav'),1.3,.9); place(c,rd(W+'gl_ken_if004.wav'),1.9,.6); place(c,rd(W+'gl_bfh_hit01.wav'),2.6,.5)
wr('sfx3/pro/glass_multi_B.wav',norm(reverb(c)))
c=np.zeros(int(2.2*SR)); place(c,rd(W+'gl_bfh_break06.wav'),0,.9); place(c,rd(W+'gl_bfh_hit01.wav'),0.9,.6); place(c,rd(W+'gl_bfh_fall01.wav'),1.2,.8); place(c,rd(W+'gl_bfh_hit02.wav'),1.7,.5)
wr('sfx3/pro/glass_multi_C.wav',norm(reverb(c)))
# ---------- 血液：粘稠冒泡 ----------
m=rd(W+'bub_muck.wav'); m=shift(m,0.72); wr('sfx3/pro/blood_A.wav',norm(filt:=fftfilt(m,lp=1500,hp=60)))
sw=rd(W+'bub_swamp1.wav')[:int(6*SR)]; sw=shift(sw,0.8); b=np.array(fftfilt(sw,lp=1200,hp=50))
for at,g in ((0.6,.9),(1.4,.7),(2.3,.8),(3.1,.6),(3.9,.9),(4.7,.7)): place(b,shift(rd(W+'bub_rpg%d.wav'%((int(at*10)%3)+1)),0.55),at,g*.8)
wr('sfx3/pro/blood_B.wav',norm(reverb(b)))
c=np.zeros(int(3.2*SR))
for i,(at,k) in enumerate(((0.0,.6),(0.35,.5),(0.7,.65),(1.1,.5),(1.5,.6),(1.9,.55),(2.3,.5),(2.7,.62))): place(c,shift(rd(W+'bub_rpg%d.wav'%((i%3)+1)),k),at,.9-i*.06)
place(c,shift(rd(W+'bub_mud17.wav'),0.7),1.3,.6); place(c,shift(rd(W+'bub_mud03.wav'),0.65),2.5,.6)
wr('sfx3/pro/blood_C.wav',norm(reverb(fftfilt(c,lp=4000))))
# ---------- 女声喘息 / 玩家喘息 ----------
bf=rd(W+'hum_breath-female.wav'); bf=norm(bf)
wr('sfx3/pro/sis3_breathfemale_full.wav',norm(reverb(fftfilt(bf,hp=120,lp=6500))))
seg=bf[int(5.0*SR):int(9.0*SR)]; wr('sfx3/pro/sis3_breathfemale_4s.wav',norm(reverb(fftfilt(seg,hp=120,lp=6500))))
seg2=shift(bf[int(2.0*SR):int(6.0*SR)],0.85); wr('sfx3/pro/sis3_breathfemale_low.wav',norm(reverb(fftfilt(seg2,hp=100,lp=5000))))
sc=norm(rd(W+'hum_scared-breathing.wav')); wr('sfx3/pro/player_scared_breathing.wav',norm(fftfilt(sc,hp=100,lp=7000)))
wr('sfx3/pro/player_scared_6s.wav',norm(fftfilt(sc[int(4*SR):int(10*SR)],hp=100,lp=7000)))
g=norm(rd(W+'hum_gasp1.wav')); wr('sfx3/pro/sis3_gasp.wav',norm(reverb(fftfilt(g,hp=150,lp=7000))))
fr=norm(rd(W+'hum_freakedbreath.wav')); wr('sfx3/pro/sis3_freaked.wav',norm(reverb(fftfilt(fr,hp=120,lp=6500))))
sc2=norm(rd(W+'hum_SCREAM.wav')); sc2l=shift(sc2,0.8); wr('sfx3/pro/sis3_scream_low.wav',norm(reverb(fftfilt(sc2l,hp=150,lp=6500))))
wr('sfx3/pro/sis3_scream_raw.wav',norm(reverb(fftfilt(sc2,hp=150,lp=7000))))
for nm in ('01','03','07'):
    h=rd(W+'cre2_human-%s.wav'%nm); wr('sfx3/pro/cre2_human%s_rev.wav'%nm,norm(reverb(fftfilt(h,hp=150,lp=6500))))
# ---------- 已选 kit 调小版 ----------
for nm in ('mechanical-lock-light','mechanical-lock-heavy','notification-failure-knock'):
    x=rd('sfx/kit_boost_'+nm+'.wav'); wr('sfx/sel/kit_quiet_'+nm+'.wav',norm(x,-8.0))
# ---------- 重建试听页 ----------
exec(open('voice_lab.py',encoding='utf-8').read())
SEL=[("sfx2/wood_crack01-mp3.m4a","2.1s","【标签：破裂】"),("sfx2/door_open01.m4a","1s","【标签：开门】"),
 ("sfx/sel/kit_quiet_mechanical-lock-light.wav","0.29s","【标签：电流】已调小 -8dB"),("sfx/sel/kit_quiet_mechanical-lock-heavy.wav","0.46s","【标签：类似妹妹叫】已调小 -8dB"),
 ("sfx/sel/kit_quiet_notification-failure-knock.wav","0.32s","【标签：老式电视机电流】已调小 -8dB"),("sfx/wm_wood_slam_01.opus","0.38s","【标签：敲门声】"),
 ("sfx/atmosphere_2.opus","22s","【标签：背景】"),("sfx/bf_glass_breaking_01.opus","0.76s","【标签：二周目聊天屏幕破裂声音】")]
GLASS=[("sfx3/pro/glass_multi_A.wav","4.2s","★ 大坍塌 + 中碎 + 两下小撞 + 碎片掉落：不止碎了一处"),("sfx3/pro/glass_multi_B.wav","3.6s","★ 一声大 + 三处小碎 + 碎片落"),("sfx3/pro/glass_multi_C.wav","2.2s","小碎 + 碎片落（二周目聊天屏用）"),
 ("sfx3/gl_crystalfalls.m4a","6.7s","原料：一声大的坍塌"),("sfx3/gl_sp_break2.opus","0.84s","原料：大碎"),("sfx3/gl_sp_break1.opus","0.59s","原料：中碎"),("sfx3/gl_o100_05.m4a","1.0s","原料：碎裂"),("sfx3/gl_bfh_break06.opus","0.92s","原料：碎裂"),("sfx3/gl_ken_if004.m4a","0.69s","原料：脆碎"),("sfx3/gl_v2_03.opus","0.61s","原料：中碎"),("sfx3/gl_ken_heavy004.m4a","0.4s","原料：重击"),("sfx3/gl_ken_med000.m4a","0.54s","原料：中击"),("sfx3/gl_ken_light000.m4a","0.23s","原料：轻击（一声小）"),("sfx3/gl_bfh_hit01.opus","0.3s","原料：小撞"),("sfx3/gl_bfh_hit02.opus","0.33s","原料：小撞"),("sfx3/gl_bfh_fall01.opus","0.43s","原料：碎片掉落"),("sfx3/gl_bfh_fall02.opus","0.82s","原料：碎片掉落")]
BLOOD=[("sfx3/pro/blood_A.wav","3.1s","★ 淤泥冒泡放慢压暗：粘稠的大泡"),("sfx3/pro/blood_B.wav","6s","★ 沼泽气 + 低沉 bloop：持续冒泡"),("sfx3/pro/blood_C.wav","3.2s","★ 一串低沉 bloop + 两下泥浆：漏液蔓延"),
 ("sfx3/bub_muck.m4a","4.3s","原料：淤泥冒泡"),("sfx3/bub_swamp1.opus","6.9s","原料：沼泽气"),("sfx3/bub_swamp2.opus","13.7s","原料：沼泽气（长）"),("sfx3/bub_metal.m4a","3.8s","原料：金属泡泡"),("sfx3/bub_loop1.opus","4.4s","原料：泡泡循环"),("sfx3/bub_rpg1.m4a","0.46s","原料：bloop"),("sfx3/bub_rpg2.m4a","0.44s","原料：bloop"),("sfx3/bub_rpg3.m4a","0.73s","原料：bloop"),("sfx3/bub_mud03.m4a","0.73s","原料：泥浆"),("sfx3/bub_mud17.m4a","0.79s","原料：泥浆"),("sfx3/bub_watslime01.m4a","0.47s","原料：黏液")]
BREATH=[("sfx3/pro/sis3_breathfemale_4s.wav","4s","★ 真人女声呼吸（288Hz）取 4 秒 + 混响"),("sfx3/pro/sis3_breathfemale_low.wav","4.7s","★ 同上降调慢放：更低更近"),("sfx3/pro/sis3_breathfemale_full.wav","16s","完整 16 秒"),("sfx3/pro/sis3_gasp.wav","5.2s","★ 女声倒吸气"),("sfx3/pro/sis3_freaked.wav","1.3s","惊恐的一口气"),("sfx3/pro/sis3_scream_low.wav","2.2s","女声尖叫降调慢放（贴窗）"),("sfx3/pro/sis3_scream_raw.wav","1.7s","女声尖叫原样"),
 ("sfx3/pro/player_scared_breathing.wav","15s","★ 玩家：害怕时的呼吸（看楼下那段的喘气）"),("sfx3/pro/player_scared_6s.wav","6s","同上取 6 秒"),
 ("sfx3/pro/cre2_human01_rev.wav","0.6s","人声 01 + 混响（345Hz）"),("sfx3/pro/cre2_human03_rev.wav","0.8s","人声 03 + 混响（306Hz）"),("sfx3/pro/cre2_human07_rev.wav","0.8s","人声 07 + 混响（241Hz）"),
 ("sfx3/hum_breath-female2.opus","4.3s","原料：女声呼吸 2"),("sfx3/hum_sniff.opus","1.0s","原料：吸鼻子"),("sfx3/cre2_human-02.m4a","0.75s","原料：人声 02"),("sfx3/cre2_human-04.m4a","0.66s","原料：人声 04"),("sfx3/cre2_human-05.m4a","0.62s","原料：人声 05"),("sfx3/cre2_human-06.m4a","0.75s","原料：人声 06"),("sfx3/cre2_human-08.m4a","0.66s","原料：人声 08")]
selset=set(x[0] for x in SEL)
old=[]
for g in groups:
    for it in g[1]:
        if it[0] not in selset: old.append(it)
page_groups=[("✅ 已选（带标签）",SEL),("🪟 玻璃：一声大一声小、不止碎了一处",GLASS),("🩸 粘稠液体冒泡（血液感）",BLOOD),("👻 女声喘息 / 玩家喘息 / 尖叫",BREATH)]
rows=""; n=0
def row(f,d,c):
    global n
    n+=1; path=f if f.startswith('sfx2/') or f.startswith('sfx3/') else 'sfx/'+f
    return '<div class="row"><div class="meta"><b>'+f+'</b><span>'+d+' · '+c+'</span></div><audio controls preload="none" src="'+urllib.parse.quote(path)+'"></audio></div>'
for title,items in page_groups:
    rows+="<h2>"+title+"</h2>"+"".join(row(*it) for it in items)
rows+='<details style="margin-top:34px"><summary style="cursor:pointer;font-size:16px;color:#8f879c">🗑 淘汰组（'+str(len(old))+' 个，点开对照）</summary>'+"<h2>🗑 淘汰</h2>"+"".join(row(*it) for it in old)+"</details>"
css="body{background:#0b0a10;color:#ddd6e0;font-family:system-ui,'Microsoft YaHei',sans-serif;margin:0;padding:28px 32px 60px;max-width:1100px}h1{font-size:22px;margin:0 0 6px;color:#ff475e}h2{font-size:16px;margin:30px 0 10px;padding-bottom:6px;border-bottom:1px solid #2a2436;color:#e8c9d3}.row{display:flex;align-items:center;gap:18px;padding:9px 12px;border-bottom:1px solid #17141f}.meta{flex:1;min-width:0}.meta b{display:block;font-size:13px;color:#fff;word-break:break-all}.meta span{font-size:12px;color:#8f879c}audio{width:360px;max-width:45vw;filter:invert(.92) hue-rotate(180deg)}.note{font-size:13px;color:#9a92a8;line-height:1.8;margin-top:14px}.tag{display:inline-block;background:#2a1620;color:#ff8aa0;font-size:12px;padding:2px 8px;border-radius:3px;margin-left:8px}"
html=('<!doctype html><meta charset="utf-8"><title>回声ECHO · 音效试听 v3</title><style>'+css+'</style><h1>回声ECHO · 音效试听 v3 <span class="tag">'+str(n)+' 个</span></h1>'
 '<div class="note">带 ★ 的是我拼好/处理好的样本，原料在后面。淘汰组已折叠在最底部。</div>'+rows)
open('sfx_preview.html','w',encoding='utf-8').write(html)
json.dump({"selected":[{"file":f,"tag":c} for f,d,c in SEL]},open('sfx_selected.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('rows',n,'| old',len(old))