# -*- coding: utf-8 -*-
# voice_lab.py —— 妹妹声音实验室：男声怪兽呻吟 → 女声化处理；合成倒吸气/发抖呼气/爬墙呼吸；kit WAV 加响；生成试听页
import numpy as np, wave, os, urllib.parse
SR=22050
def rd(p):
    w=wave.open(p,'rb'); n=w.getnframes(); sr=w.getframerate(); a=np.frombuffer(w.readframes(n),dtype='<i2').astype(np.float32)/32768
    if w.getnchannels()>1: a=a.reshape(-1,w.getnchannels()).mean(1)
    w.close(); return a,sr
def wr(p,x,sr=SR):
    x=np.clip(x,-1,1); x=np.where(x<0,x*32768,x*32767).astype('<i2')
    w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(x.tobytes()); w.close()
def resample(x,sr,to):
    if sr==to: return x
    n=int(len(x)*to/sr); return np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x).astype(np.float32)
def fftfilt(x,sr,hp=None,bell=None,lp=None):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr); m=np.ones_like(f)
    if hp: m*=1/(1+(hp/np.maximum(f,1))**4)
    if lp: m*=1/(1+(f/lp)**4)
    if bell: f0,a,wd=bell; m*=1+a*np.exp(-((np.log(np.maximum(f,1)/f0))/wd)**2)
    return np.fft.irfft(F*m,n=len(x)).astype(np.float32)
def env(x,sr,ms=60):
    k=int(sr*ms/1000); w=np.hanning(k); w/=w.sum(); return np.convolve(np.abs(x),w,mode='same').astype(np.float32)
def reverb(x,sr):
    y=x.copy()
    for d,g in ((0.031,.35),(0.072,.22),(0.131,.12),(0.23,.07)): di=int(d*sr); y[di:]+=g*x[:-di]
    return y
def norm(x,db=-1.0):
    p=np.abs(x).max()+1e-9; return x*(10**(db/20)/p)
def breath_noise(n,sr,lo,hi,rng):
    z=rng.standard_normal(n).astype(np.float32); return fftfilt(z,sr,hp=lo,lp=hi)
os.makedirs('sfx/pro',exist_ok=True); rng=np.random.default_rng(7)
def feminize(src,k,hp,bell,breath_db=-14,out=None,max_s=None):
    x,sr=rd(src); x=resample(x,sr,SR)
    n=int(len(x)/k); y=np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x).astype(np.float32)
    y=fftfilt(y,SR,hp=hp,bell=bell)
    e=env(y,SR,80); e=e/(e.max()+1e-9)
    b=breath_noise(len(y),SR,900,3200,rng)*e*10**(breath_db/20)
    y=y+b*0.9; y=reverb(y,SR); y=norm(y)
    if max_s: y=y[:int(max_s*SR)]
    if out: wr(out,y)
    return y
feminize('sfx/wav/qubodup-GhostMoan03.wav',2.0,350,(1700,1.6,.55),-13,'sfx/pro/sis_moanA.wav')
feminize('sfx/wav/qubodup-GhostMoan01.wav',1.7,300,(1500,1.2,.5),-15,'sfx/pro/sis_moanB.wav')
feminize('sfx/wav/qubodup-GhostMoan05.wav',2.3,420,(2100,1.8,.5),-12,'sfx/pro/sis_moanC.wav')
def inhale(dur=.46,intensity=1.0):
    n=int(dur*SR); t=np.arange(n)/SR
    lo=breath_noise(n,SR,450,1300,rng); hi=breath_noise(n,SR,1500,3800,rng)
    e_lo=np.exp(-((t-.11)/.09)**2); e_hi=np.exp(-((t-.26)/.13)**2)
    x=lo*e_lo*.7+hi*e_hi*1.0
    gate=np.clip(t/.04,0,1)*np.clip((dur-t)/.14,0,1)
    x=x*gate; x*=1-.35*np.exp(-((t-.19)/.012)**2)
    return norm(x*intensity)
def exhale(dur=1.6,tremble=22,intensity=1.0):
    n=int(dur*SR); t=np.arange(n)/SR
    x=breath_noise(n,SR,380,1900,rng)*.8+breath_noise(n,SR,1900,3600,rng)*.25
    e=np.sin(np.pi*np.clip(t/dur,0,1))**1.6*(1+.28*np.sin(2*np.pi*tremble*t))
    return norm(x*e*intensity)
wr('sfx/pro/sis_gaspA.wav',inhale(.46))
wr('sfx/pro/sis_exhaleB.wav',exhale(1.6))
pair=np.concatenate([inhale(.36,.9),np.zeros(int(.08*SR)),exhale(.95,24,.8)]); wr('sfx/pro/sis_breathPair.wav',norm(pair))
clim=[]; gaps=[.95,.8,.68,.56,.45,.36]
for i,gp in enumerate(gaps):
    b=np.concatenate([inhale(.3+.05*(1-i/5),.7+.06*i),np.zeros(int(.05*SR)),exhale(.55+.05*i,20+3*i,.6+.07*i)])
    clim.append(b); clim.append(np.zeros(int(gp*SR)))
wr('sfx/pro/sis_climbBreath.wav',norm(np.concatenate(clim)))
for f in os.listdir('sfx'):
    if f.startswith('kit_') and f.endswith('.wav') and 'boost' not in f:
        x,sr=rd('sfx/'+f); wr('sfx/kit_boost_'+f[4:],norm(x,-1.0),sr)
NEW2=("🆕 第二批（另一个 CC0 聚合库）：真人女声耳语 / 女声呼气 / 真实门 / 真实键盘 / 脚步 / 木板",[
 ("sfx2/pro/sis2_whisper_long.wav","3.4s","★ 三条真人女声耳语拼成一段长耳语（拉伸不变调+电话感+混响）→ 耳后低语"),("sfx2/pro/sis2_whisper_raw.wav","0.5s","对照：单条原始女声耳语（基频 308Hz）"),("sfx2/pro/sis2_earCombo.wav","3.4s","合成倒吸气 + 长耳语叠在一起 → 贴耳那一刻"),
 ("sfx2/pro/sis2_sigh.wav","1.0s","女声长呼气（降调慢放）→ 她盯着你时"),("sfx2/pro/sis2_uh.wav","0.35s","女声短促的「呃」→ 抬头那一下"),("sfx2/pro/sis2_breath.wav","0.67s","一条 387Hz 的喘息（creature/breath）"),("sfx2/pro/sis2_hurt.wav","0.46s","269Hz 的一声闷哼（hurt-03）"),
 ("sfx2/dlg_whisper-1.m4a","0.27s","原始：耳语1"),("sfx2/dlg_whisper-2.m4a","0.24s","原始：耳语2"),("sfx2/dlg_whisper-3.m4a","0.21s","原始：耳语3"),("sfx2/dlg_female-light-2.m4a","0.23s","原始：女声轻音（294Hz）"),("sfx2/dlg_female-standard-4.m4a","0.26s","原始：女声标准音（256Hz）"),
 ("sfx2/fem_healed1.m4a","0.67s","原始：女声长音1"),("sfx2/fem_healed2.m4a","0.8s","原始：女声长音2"),("sfx2/fem_damaged1.m4a","0.29s","原始：女声「呃」（374Hz）"),("sfx2/fem_jump2.m4a","0.31s","原始：女声发力（248Hz）"),
 ("sfx2/door_open01.m4a","1s","真实开门 1"),("sfx2/door_open03.m4a","1s","真实开门 3"),("sfx2/door_open05.m4a","1s","真实开门 5"),("sfx2/door_open08.m4a","1s","真实开门 8"),("sfx2/door_close01.m4a","1s","真实关门 1"),("sfx2/door_close03.m4a","1s","真实关门 3"),("sfx2/door_close05.m4a","1s","真实关门 5"),("sfx2/door_close08.m4a","1s","真实关门 8"),
 ("sfx2/key_001.m4a","0.25s","真实键盘敲击 1"),("sfx2/key_003.m4a","0.25s","真实键盘敲击 2"),("sfx2/key_009.m4a","0.25s","真实键盘敲击 3"),
 ("sfx2/step_step-cloth1.m4a","0.25s","布料脚步（很轻）"),("sfx2/step_step-lth1.m4a","0.25s","皮革脚步（很轻）"),
 ("sfx2/wood_crack01-mp3.m4a","2.1s","木板开裂"),("sfx2/wood_impactwood05-mp3.m4a","4.2s","重物砸木板")])
groups=[NEW2,("🚪 敲门 / 砸门 / 门锁 / 开门",[
 ("wm_wood_slam_01.opus","0.38s","木头闷砸"),("wm_wood_slam_03.opus","0.44s","木头闷砸，更响"),("wood_hammer_01.opus","0.31s","锤子敲木"),("wood_hit_06.opus","0.28s","木棒敲击"),("wood_cracking_01.opus","0.18s","木头开裂"),
 ("kit_boost_impact-heavy-hard.wav","0.30s","80% 低频的撞击（已加大 12dB）"),("kit_boost_impact-medium-firm.wav","0.17s","中等撞击"),("kit_boost_notification-failure-knock.wav","0.32s","两下敲门"),
 ("wm_lock_open_01.opus","0.74s","金属锁扣拧开"),("wm_keys_01.opus","0.41s","钥匙串"),("wm_keys_03.opus","0.48s","钥匙串，更亮"),("kit_boost_mechanical-lock-heavy.wav","0.46s","沉重的机械锁扣"),("kit_boost_mechanical-lock-light.wav","0.29s","轻的锁扣"),
 ("wm_door_open_01.opus","0.43s","门扣弹开"),("wm_wood_squeak_01.opus","0.48s","木头吱呀"),("wm_metal_slam_01.opus","0.57s","金属门摔上"),("kit_boost_mechanical-switch-heavy.wav","0.10s","重开关"),("kit_boost_mechanical-switch-light.wav","0.03s","轻开关")]),
 ("🧪 妹妹声音实验 A：把怪兽呻吟「变成她」(升调+去低频+气声)",[
 ("pro/sis_moanA.wav","2.9s","GhostMoan03 升 2.0 倍 → 一声较长的女声化呻吟"),("pro/sis_moanB.wav","1.8s","GhostMoan01 升 1.7 倍 → 短一声"),("pro/sis_moanC.wav","0.75s","GhostMoan05 升 2.3 倍 → 极短的一声「呃」")]),
 ("🧪 妹妹声音实验 B：纯合成的「呼吸」(没有任何素材)",[
 ("pro/sis_gaspA.wav","0.46s","倒吸一口气（妹妹抬头那一下）"),("pro/sis_exhaleB.wav","1.6s","发抖的长呼气"),("pro/sis_breathPair.wav","1.4s","一次完整的呼吸：急吸 + 抖着呼"),("pro/sis_climbBreath.wav","5.9s","爬墙：6 次呼吸越来越急越来越响")]),
 ("🌫 氛围 / 循环（铺底用）",[
 ("557188__julien-matthey__jm_natural-elements_wind-01-tornado-inside-a-metalic-squeaking-building.opus","46s","风声 + 金属吱嘎的老建筑"),("513329__shelbyshark__horrorsting4.opus","27s","低频恐怖 sting"),
 ("ambient_01.opus","8.2s","极轻房间底噪，无缝"),("ambient_02.opus","3.2s","偏亮气流"),("ambient_03.opus","7.0s","中等空气感"),("atmosphere_1.opus","15s","沼泽夜虫鸣"),("atmosphere_2.opus","22s","虫鸣，很亮"),
 ("noise_01.opus","7.2s","高频电流噪声"),("noise_02.opus","3.9s","更亮更细"),("noise_03.opus","2.7s","电流噪声，无缝")]),
 ("💥 玻璃 / 碎裂（结尾贴窗）",[("bf_glass_breaking_01.opus","0.76s","玻璃碎"),("bf_glass_breaking_03.opus","0.78s","玻璃碎，更脆"),("bf_glass_hit_01.opus","0.30s","玻璃被敲一下"),("kit_boost_foley-glass-touch.wav","0.47s","手指碰玻璃"),("bf_wood_breaking_01.opus","0.30s","木框断裂")]),
 ("🧪 怪声 / 故障音",[("kit_boost_digital-glitch-clear.wav","0.24s","数字故障音"),("weird_12.opus","1.2s","峰值爆表的怪声"),("weird_22.opus","1.3s","中频怪音"),("weird_01.opus","1.2s","高频怪声"),("weird_02.opus","2.3s","嘶嘶怪声"),("weird_03.opus","0.7s","短促怪声"),("kit_boost_foley-wood-touch.wav","0.13s","木头轻触")]),
 ("🗑 已淘汰（留着对照）",[("qubodup-GhostMoan01.opus","3.0s","男声怪兽——粗犷"),("beast_2.opus","15s","野兽低吼——不像人"),("machine_08.opus","4.5s","机械律动——不喜欢"),("bang_01.opus","1.03s","像炮仗"),("pro/sis_breathA.wav","6s","野兽硬拗成女声——像放屁")])]
rows=""; n=0
for title,items in groups:
    rows+="<h2>"+title+"</h2>"
    for f,d,c in items:
        n+=1; path=f if f.startswith('sfx2/') else 'sfx/'+f; rows+='<div class="row"><div class="meta"><b>'+f+'</b><span>'+d+' · '+c+'</span></div><audio controls preload="none" src="'+urllib.parse.quote(path)+'"></audio></div>'
css="body{background:#0b0a10;color:#ddd6e0;font-family:system-ui,'Microsoft YaHei',sans-serif;margin:0;padding:28px 32px 60px;max-width:1100px}h1{font-size:22px;margin:0 0 6px;color:#ff475e}h2{font-size:16px;margin:30px 0 10px;padding-bottom:6px;border-bottom:1px solid #2a2436;color:#e8c9d3}.row{display:flex;align-items:center;gap:18px;padding:9px 12px;border-bottom:1px solid #17141f}.meta{flex:1;min-width:0}.meta b{display:block;font-size:13px;color:#fff;word-break:break-all}.meta span{font-size:12px;color:#8f879c}audio{width:360px;max-width:45vw;filter:invert(.92) hue-rotate(180deg)}.note{font-size:13px;color:#9a92a8;line-height:1.8;margin-top:14px}.tag{display:inline-block;background:#2a1620;color:#ff8aa0;font-size:12px;padding:2px 8px;border-radius:3px;margin-left:8px}"
html=('<!doctype html><meta charset="utf-8"><title>回声ECHO · 音效试听 v2</title><style>'+css+'</style><h1>回声ECHO · 音效试听 v2 <span class="tag">'+str(n)+' 个</span></h1>'
 '<div class="note">重点听第 2、3 组：妹妹的声音往哪个方向走。<b>A 组</b>=把怪兽呻吟处理成女声；<b>B 组</b>=纯合成的呼吸。第 1 组的 kit 文件已加大 12dB。</div>'+rows)
open('sfx_preview.html','w',encoding='utf-8').write(html)
print('rows',n)
