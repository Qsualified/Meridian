# Meridian · 月面基地

一条长约 2.8 公里的连续航线，从南港的太阳翼与火箭塔架之间穿过，进入 M03 实验舱，再越过光伏场和山脊，回望地球下的基地。

**[下载成片 MP4](https://github.com/Qsualified/Meridian/releases/download/v14/Meridian_0001-3600_SFX_Realistic.mp4)**　·　[Blender 工程](https://github.com/Qsualified/Meridian/releases/download/v14/Meridian.blend)　·　[立体声母带 WAV](https://github.com/Qsualified/Meridian/releases/download/v14/Meridian_Field.wav)　·　[发布页](https://github.com/Qsualified/Meridian/releases/tag/v14)

![南港的 M50-L 飞船与 K-1 塔架](docs/approach.jpg)

全片 60 秒，1280 × 720，60 fps。3,600 帧由 Blender Cycles 渲染，音轨为 48 kHz 立体声。下面的画面均取自成片。

| M03 样品操作台 | 越过山脊后回望南港 |
| --- | --- |
| ![手套箱与样品工作台](docs/laboratory.jpg) | ![月面基地与地球](docs/meridian.jpg) |

## 航线

| 时间 | 沿途景物 |
| --- | --- |
| 00–10 秒 | 太阳翼、南港塔架、摆臂和卸货平台 |
| 10–19 秒 | 转运带、南门广场、车轮和踏步 |
| 19–34 秒 | 头盔、样品手套箱、双屏台、主厅和东出口 |
| 34–48 秒 | 双罐、热控设备、货场、制氧设施和光伏场 |
| 48–60 秒 | 中继站、山脊、南港和地球 |

## 打开工程

从 [V14 发布页](https://github.com/Qsualified/Meridian/releases/tag/v14) 单独下载 `Meridian.blend`，用 Blender 5.3.1 打开，按小键盘 0 切换相机视角。工程已内嵌贴图，包含主相机和 59 个检查机位。成片音效单独混制，带声音的版本请直接下载 MP4。

要重新渲染，把工程放到仓库的 `Meridian/` 目录，与 `Render.cmd` 同级。GitHub 自动生成的源码压缩包只包含源码、素材和文档。各附件的 SHA-256 见 [校验清单](SHA256SUMS.txt)。

## 制作资料

- [渲染、重建与音画合成](Meridian/README.md) 记录 Windows 和 Colab 的运行方式。
- [场景源码](Meridian/Source/) 包含月面地形、建筑、实验舱、材质、照明和相机航线。[场景校验记录](docs/Scene.json) 提供几何、动画和贴图指纹。
- [声音工程](Meridian/Sound/Field/) 使用 15 段设备与电磁拾音实录。舱外以机身传导的振动为听觉视角，穿过敞开的实验舱时切入设备旁的拾音。镜头航线决定转向、减速和声音方位。

## 素材与署名

Meridian 是虚构的月面站。地形数据来自 LROC，岩样参考 NASA Astromaterials 3D。地球使用 [Solar System Scope](https://www.solarsystemscope.com/textures/) 的 Earth Daymap 和 Earth Clouds，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 署名。着色器合成地表与云层，调整色调和边缘反射。

[场景素材与处理记录](docs/Materials.md) 列出原始数据和使用说明。[录音来源](Meridian/Sound/Field/Sources.md) 逐条列出录音者和授权链接。
