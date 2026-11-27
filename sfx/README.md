# 回声ECHO · 实录音效素材（全部 CC0 1.0 公共领域）

v3/index.html 里的 `VOX.src` 字典内嵌了 8 个实录音效（base64 MP3，22.05 kHz 单声道）。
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

## 处理（voice_lab5.py）
- 全部：归一化，22.05 kHz 单声道，MP3 48 kbps（breath_m 32 kbps，amb 64 kbps 源→48 kbps）
- sis_call：降调 0.7×（重采样慢放）+ 低通 3.2 kHz + 短混响（去掉刺耳）
- amb：低通 7 kHz，取 13.5 s 做尾首交叉淡化成无缝循环
- wood_crack：取前 1.8 s
- breath_m：取 6 s，0.8 s 交叉淡化成无缝循环

## 重新生成
脚本链：voice_lab.py → voice_lab2/3/4.py（候选实验与试听页）→ voice_lab5.py（最终 8 个 WAV）→ Chrome + lamejs 转 MP3。
原料需要先从上面的两个 GitHub 库下载到 sfx/、sfx2/、sfx3/（见各脚本内的文件名）。
sfx_selected.json 是用户试听后的入选清单与标签。
