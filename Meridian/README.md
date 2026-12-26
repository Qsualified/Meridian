# Meridian V14 制作说明

[返回项目首页](../README.md) · [下载工程与成片](https://github.com/Qsualified/Meridian/releases/tag/v14)

## 文件

| 路径 | 内容 |
| --- | --- |
| `Meridian.blend` | 从发布页下载的可编辑场景，22 张贴图已打包 |
| `Source/` | 建模、布光、相机、材质和几何校验脚本，附建场所用数据 |
| `Render.cmd`、`render.py`、`worker.py`、`develop.py` | Windows 渲染入口、分帧渲染、续渲与时域去闪烁 |
| `Notebooks/` | Colab 三帧试渲、全片渲染和编码 |
| `Sound/flight.csv` | 从 [航线](Source/flight.py) 提取的 60 Hz 位置、姿态和速度数据 |
| `Sound/Field/` | 设备录音、[来源清单](Sound/Field/Sources.md) 与 [混音脚本](Sound/Field/field_mix.py) |

## Windows 渲染

在本目录打开 PowerShell。渲染入口使用 Blender 5.3.1、NVIDIA OptiX 和 Python 3.13，依赖列在 [requirements.txt](../requirements.txt)。可以将 Blender 可执行文件加入 PATH，或设置环境变量 `BLENDER_EXE` 指向实际安装位置。

```powershell
python -m pip install -r ..\requirements.txt
.\Render.cmd --dry-run
.\Render.cmd --stills 1 216 1428 3600 --output Render\Stills
.\Render.cmd
```

完整渲染默认在 `Render/V14` 生成 3,600 张 PNG 和无声 MP4。设置为 96 次采样、自适应阈值 0.020、最少 48 次采样、CPU OpenImageDenoise。封装时使用相邻帧估计时间离群值，保留原始 PNG 和 60 fps。

中断后使用相同参数和输出目录，可接着渲染缺失或损坏的帧。更换工程或采样数时换用新的 `--output` 目录。发布版把贴图路径改成了相对路径，文件校验值与早期本地副本不同。

## Colab

把发布版工程放到 Google 云端硬盘的 `MyDrive/Meridian/Meridian.blend`。在 Colab 选择 GPU 运行时，检查笔记本内容后挂载云端硬盘。

- [试渲笔记本](Notebooks/Meridian_Colab.ipynb) 默认只渲染第 1 至 3 帧。
- [完整笔记本](Notebooks/Meridian_Full.ipynb) 默认渲染 1 至 3,600 帧并编码 MP4。

笔记本使用 Blender 5.3.0 Linux 版，启动前校验工程的 SHA-256。一次只运行一个渲染会话。

## 重新混音与封装

`Sound/Field/field_mix.py` 从同目录的实录素材和上一级的航线表生成 48 kHz、24 位立体声 WAV。也可以从发布页下载母带，放在 `Sound/Field/` 并跳过第一条命令。以下操作使用独立文件名，保留原视频流。

```powershell
python Sound\Field\field_mix.py
$ffmpeg = python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"
& $ffmpeg -n -i Render\V14\Meridian_0001-3600.mp4 -i Sound\Field\Meridian_Field.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -ar 48000 -movflags +faststart Meridian_0001-3600_SFX_Realistic.mp4
```

## 从源码建场

若要从零重建，可在本目录下将 `DEST` 设为新的输出路径，运行 [build.py](Source/build.py)。示例使用临时目录，避免覆盖已有工程。请先按本机安装位置设置 `BLENDER_EXE`。

```powershell
$build = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ("Meridian-" + [guid]::NewGuid()))
$previous = $env:DEST
$previousReport = $env:REPORT
try {
    $env:DEST = Join-Path $build.FullName "Meridian.blend"
    $env:REPORT = Join-Path $build.FullName "Scene.json"
    & $env:BLENDER_EXE --background --factory-startup --python-exit-code 1 --python Source\build.py
    if ($LASTEXITCODE -ne 0) { throw "Scene build failed" }
    & $env:BLENDER_EXE --background --factory-startup --python-exit-code 1 --python Source\identity.py
    if ($LASTEXITCODE -ne 0) { throw "Scene validation failed" }
} finally {
    $env:DEST = $previous
    $env:REPORT = $previousReport
}
```

[校验记录](../docs/Scene.json) 中的 `fingerprint` 用于比较场景内容。`file_sha256` 对应发布的工程文件本身。保存路径、Blender 版本和文件头都可能影响文件校验值。
