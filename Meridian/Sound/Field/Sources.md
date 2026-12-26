# Meridian 写实音效版的录音来源

`Meridian_0001-3600_SFX_Realistic.mp4` 使用原片的 3,600 帧画面，音轨为 48 kHz 立体声。

机外镜头以机载录音设备为听音位置，转向和减速时可以听到机身振动。进入实验区时，声音逐渐切换到靠近各设备的拾音位置。画面里的舱门敞开，因此没有加开关门或气闸加压的动作。机身与工位的声音均由地面设备实录剪辑和混合而成。

以下 15 段录音取自 Freesound。下载时逐条核对了原页面的 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 标注。混音使用了截取、变速、均衡、增益和立体声定位处理。

| 在片中用于 | 原录音 | 录音者 | 素材编号 |
| --- | --- | --- | --- |
| 云台调整 | [Super 8 Camera Zoom Motor (GAF ST-802).aif](https://freesound.org/people/MegaPenguin13/sounds/118210/) | MegaPenguin13 | 118210 |
| 机身传来的低频振动 | [Fanblade mecanism vibration (contact microphone)](https://freesound.org/people/felix.blume/sounds/188377/) | felix.blume | 188377 |
| 舱段和设备旁的环境音 | [Utility room front](https://freesound.org/people/blaukreuz/sounds/212781/) | blaukreuz | 212781 |
| 机载锁扣和电气触点 | [A relay switch being activated.](https://freesound.org/people/bassmosphere/sounds/384698/) | bassmosphere | 384698 |
| 循环泵和高处平台 | [field recording small compressor](https://freesound.org/people/Garuda1982/sounds/448624/) | Garuda1982 | 448624 |
| 继电器与工位动作 | [High Speed Mechanical Relay](https://freesound.org/people/Janosch-JR/sounds/479418/) | Janosch-JR | 479418 |
| 传动机构和样品柜 | [Mechanical Piston.wav](https://freesound.org/people/elzbth.ep/sounds/623275/) | elzbth.ep | 623275 |
| 接收器的微弱电磁干扰 | [Electro_Wifi](https://freesound.org/people/Anilan/sounds/679385/) | Anilan | 679385 |
| 支架的受力和回落 | [metallic door contact mic](https://freesound.org/people/bruno.auzet/sounds/718386/) | bruno.auzet | 718386 |
| 机内调姿装置的短脉冲 | [Compressed Air-Short-10](https://freesound.org/people/wavecal22/sounds/753127/) | wavecal22 | 753127 |
| 阀件与微量气流 | [Compressed air spray](https://freesound.org/people/mono832/sounds/825617/) | mono832 | 825617 |
| 电子设备与接收器 | [Electromagnetic Field Recording of HP laptop](https://freesound.org/people/bassimat/sounds/833624/) | bassimat | 833624 |
| 记录设备和实验间的底噪 | [ATMO Bram Meindersma Airco, Server, Computer, Roomtone](https://freesound.org/people/bashrambali/sounds/841383/) | bashrambali | 841383 |
| 终端读写和通信信号 | [western digital mybook saving ID3 winamp_pickup coil](https://freesound.org/people/kb7clx/sounds/843757/) | kb7clx | 843757 |
| 电机与样品柜抽气装置 | [Electric Motor 1](https://freesound.org/people/onursamli/sounds/846904/) | onursamli | 846904 |

[发布页](https://github.com/Qsualified/Meridian/releases/tag/v14)提供 24 位母带。混音脚本 [field_mix.py](field_mix.py) 按上表的编号读取同目录下的 MP3。脚本读取上一级目录的 `flight.csv`，使用 Python、NumPy、SciPy 和 imageio-ffmpeg。
