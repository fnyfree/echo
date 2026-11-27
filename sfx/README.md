# 回声ECHO · 实录音效素材（全部 CC0 1.0 公共领域）

v3/index.html 里的 `VOX.src` 字典内嵌了 10 个实录音效（base64 MP3，22.05 kHz 单声道）。
这里是它们的独立文件、来源与许可证，以及从原料重新生成的脚本。可商用、无需署名。

## 文件 ↔ 来源 ↔ 用途

| 文件 | VOX 键 | 来源库 / 包 / 作者 | 原始文件 | 用途（用户标签） |
|---|---|---|---|---|
| final/knock.mp3 | knock | EternityForest/Free-SFX · rubberduck/WoodMetal（OpenGameArt「100 CC0 metal and wood SFX」） | wm_wood_slam_01.opus | 说完晚安后一下一下越来越快的敲门滚奏（与合成低频叠加） |
| final/sp_break1.mp3 | sp_break1 | EternityForest/Free-SFX · Superpowers/western-fps-2d（OpenGameArt Superpowers assets） | glass-breaking-1.opus | 399 结局：进来那一刻屏幕破裂 |
| final/door_open.mp3 | door_open | novincode/atomcut-library · opengameart-door-open-door-close-set · qubodup | qubodup-door-open01.m4a | 399 进门音效（与合成的门轴吱呀叠加） |
| final/sis_call.mp3 | sis_call | wyzowl/sfx-kit（CC0 1.0） | mechanical-lock-heavy.wav | 妹妹的声音：楼下抬头那一下（轻）+ 贴脸那一瞬（重） |
| final/amb.mp3 | amb | EternityForest/Free-SFX · LokiF/Swamp | atmosphere_2.opus | 背景氛围循环，替换原白噪声源（hush 停/起逻辑不变） |
| final/wood_crack.mp3 | wood_crack | novincode/atomcut-library · opengameart-35-wooden-crackshitsdestructions · qubodup | crack01-mp3.m4a | 399 结局：血留在屏幕上时的木板破裂（与 sp_break1 相隔 0.26 s） |
| final/glass_ng.mp3 | glass_ng | EternityForest/Free-SFX · rubberduck/BreakingFalling | bfh1_glass_breaking_01.opus | 二周目聊天屏幕裂开 |
| final/breath_m.mp3 | breath_m | EternityForest/Free-SFX · Owlish/Sound Effects Pack/Human | breath-male.opus | 男主喘息（无缝循环），startBreath/stopBreath 沿用 |
| final/zap.mp3 | zap | wyzowl/sfx-kit（CC0 1.0） | sounds/mechanical/mechanical-lock-light.wav | 【电流】门灯滋啦 / 灯泡炸灭（与合成的锯齿波叠加） |
| final/tv_buzz.mp3 | tv_buzz | wyzowl/sfx-kit（CC0 1.0） | sounds/notifications/notification-failure-knock.wav | 【老式电视机电流】明显的雪花声里叠一下，最多 3 秒一次 |
| final/murmur.mp3 | murmur | Freesound 701052 Oniric Voices · IENBA（CC0） | sfx/fs/701052.mp3 | 【背景】含糊的碎碎念，29.8 s 无缝循环，替换原来的 amb，开停时机不变（加载失败时退回 amb） |
| final/bh_wh.mp3 | bh_wh | Freesound 377743 indistinctwhispering · BlueSiren（CC0） | sfx/fs/377743.mp3 | 【别回头】取 1.67 s 一口耳语，偏左；原来的 TTS「别回头」压到很小垫在下面 |
| final/sis_scream.mp3 | sis_scream | Freesound 705194 cut-off scream · doctorsex（CC0） | sfx/fs/705194.mp3 | 【妹妹】贴脸撞窗那一下的尖叫，取 1.57 s，降一点调、低通 4.6 kHz 去刺耳 |
| final/witch_a.mp3 | witch_a | Freesound 347346 wicked witch battle sounds · mvVoiceActing（CC0） | sfx/fs/347346.mp3 | 【END 02 傻瓜】取 0–7.5 s，字幕「傻瓜，怎么真听妹妹的话呀。」跟着它出，替换 TTS |
| final/witch_b.mp3 | witch_b | 同上 | sfx/fs/347346.mp3 | 【END 02】取 15.2–16.6 s，屏幕黑下去那一下先来这一声 |
| final/laugh.mp3 | laugh | Freesound 779213 Creepy woman laughter with echo · Feveryfox（CC0） | sfx/fs/779213.mp3 | 【假死机黑屏】打完「……还有你身后那个。」停 0.9 s，从左后方很轻地笑，取前 6.2 s 带回声尾 |

## 处理（voice_lab5.py）
- 全部：归一化，22.05 kHz 单声道，MP3 48 kbps（breath_m 32 kbps，amb 64 kbps 源→48 kbps）
- sis_call：降调 0.7×（重采样慢放）+ 低通 3.2 kHz + 短混响（去掉刺耳）
- amb：低通 7 kHz，取 13.5 s 做尾首交叉淡化成无缝循环
- wood_crack：取前 1.8 s
- breath_m：取 6 s，0.8 s 交叉淡化成无缝循环。游戏里平时切成单口按呼吸节奏放（稍慢、稍轻），只有看楼下慌的时候整段循环
- zap / tv_buzz：48 kHz 原件 → 22.05 kHz 单声道，峰值 -8 dB（同你试听时的调小版），ffmpeg 转 MP3 48 kbps

## 电脑来电（v3）
- 铃声是代码合成的电子音（1046 Hz + 1318 Hz 双音，「嘟嘟——」左右各一下，另一侧晚 14 ms 再来一遍，铺满两边），不用音频文件；响之前先静 2.6 秒
- 一周目接通：改成代码合成的空线路（380–3300 Hz 的沙沙声 + 随机噼啪 + 很淡的 50 Hz 谐波电流嗡）+ 一下 zap；不再用 amb（低频像火车）。仓库里没有没用过的电流/电视杂音文件
- 二周目接通：final/laugh.mp3（779213）过电话音色、放慢一点、两耳都有。仓库里只有这一段笑声，所以和黑屏打字那段共用，处理方式不同
- 三周目起接通：final/breath_m.mp3 过电话音色，放慢到 0.72 倍；三周目的铃声每声拉长到 0.52 s、音高低一点、尾音往下掉，两轮之间隔 2.9 s
- 测试入口：网址后面加 #call1 / #call2 / #call3

## 本轮（v3）其他调整
- 妹妹在楼下喊时，男主慌乱喘气临时压到 0.12，2.2 s 后回到 0.42；sis_call 音量 1.6（原来被喘气盖住）

## 重新生成
脚本链：voice_lab.py → voice_lab2/3/4.py（候选实验与试听页）→ voice_lab5.py（最终 8 个 WAV）→ Chrome + lamejs 转 MP3。
原料需要先从上面的两个 GitHub 库下载到 sfx/、sfx2/、sfx3/（见各脚本内的文件名）。
sfx_selected.json 是用户试听后的入选清单与标签。
