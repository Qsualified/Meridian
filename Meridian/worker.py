import bpy
from pathlib import Path
import json,os,struct,zlib

job=json.loads(os.environ["MOON_JOB"])
bpy.ops.wm.open_mainfile(filepath=job["scene"])
s=bpy.context.scene
r=s.render
assert (s.frame_start,s.frame_end,r.fps,r.fps_base)==(1,3600,60,1)
assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(1280,720,100)
assert r.engine=="CYCLES" and r.use_motion_blur and s.camera
assert s["Release"]=="V14" and s.camera.data.clip_end==500000
assert s.cycles.transmission_bounces==9 and s.cycles.max_bounces==11
assert s.cycles.samples==96 and s.cycles.denoiser=='OPENIMAGEDENOISE'
assert not s.cycles.denoising_use_gpu
assert all(img.packed_file for img in bpy.data.images if img.source=='FILE')
prefs=bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type="OPTIX"
prefs.refresh_devices()
for device in prefs.devices:
    device.use=device.type=="OPTIX"
print("Rendering with", [d.name for d in prefs.devices if d.use])
if not any(d.use for d in prefs.devices):
    raise RuntimeError("This render profile requires an OptiX device")
s.cycles.device="GPU"
s.cycles.samples=job["samples"]
assert s["Metered practicals"]>=1 and not s.cycles.use_animated_seed
assert s.cycles.use_adaptive_sampling and s.cycles.denoising_input_passes=="RGB_ALBEDO_NORMAL"
assert s.cycles.denoising_prefilter=="ACCURATE"
print("Adaptive min",s.cycles.adaptive_min_samples,"threshold",s.cycles.adaptive_threshold,
      "OIDN",s.cycles.denoising_input_passes,s.cycles.denoising_prefilter,
      "camera-only fixture materials",s["Metered practicals"],"native exposure PNGs",flush=True)
assert abs(s.cycles.adaptive_threshold-.020)<1e-6 and s.cycles.adaptive_min_samples==48
s.cycles.use_denoising=True
s.cycles.denoiser='OPENIMAGEDENOISE'
r.use_persistent_data=True
r.threads_mode="AUTO"
s.cycles.denoising_use_gpu=False
print("Blender threads",r.threads_mode,r.threads,"| CPU OpenImageDenoise | camera far",s.camera.data.clip_end,flush=True)
r.image_settings.file_format="PNG"
r.image_settings.color_mode="RGB"
r.image_settings.color_depth="8"
folder=Path(job["output"])
settings=folder/"settings.json"
signature={k:job[k] for k in ["sha256","samples"]}
if settings.exists():
    if json.loads(settings.read_text())!=signature:
        raise ValueError("Different blend file or sample count. Choose a separate --output folder.")
elif folder.exists() and any(folder.glob("*.png")):
    raise ValueError("Unidentified PNGs. Choose a separate --output directory.")

def complete(path):
    if not path.is_file():
        return False
    data=path.read_bytes()
    if len(data)<45 or data[8:16]!=b"\x00\x00\x00\x0dIHDR" or data[:8]!=b"\x89PNG\r\n\x1a\n" or data[16:24]!=struct.pack(">II",1280,720):
        return False
    pos=8
    has_pixels=False
    while pos+12<=len(data):
        size=int.from_bytes(data[pos:pos+4],"big")
        end=pos+8+size
        if end+4>len(data) or zlib.crc32(data[pos+4:end])!=int.from_bytes(data[end:end+4],"big"):
            return False
        if data[pos+4:pos+8]==b"IDAT" and size:
            has_pixels=True
        if data[pos+4:pos+8]==b"IEND":
            return has_pixels and size==0 and end+4==len(data)
        pos=end+4
    return False

frames=job["stills"] or range(job["start"],job["end"]+1)
pending=[i for i in frames if not complete(folder/f"{i:04d}.png")]
print(f'1280x720 60p | {len(frames)} planned, {len(frames)-len(pending)} cached, {len(pending)} remaining')
if job["dry_run"]:
    print("Scene",s["Release"],s.name,"|",len(bpy.data.objects),"objects |",len(bpy.data.materials),"materials")
    print("Earth proxy",round(next(o for o in s.objects if o.name.startswith("Terra   /")).location.length),
          "m | lens far",int(s.camera.data.clip_end),"m | bounces",s.cycles.max_bounces,"| transmission",s.cycles.transmission_bounces)
    print("Samples",s.cycles.samples,"| continuous rendering")
    for i in sorted({frames[0],frames[-1],1,42,183,265,308,441,463,601,802,947,997,
                     1081,1141,1231,1314,1388,1428,1447,1556,1692,1758,1783,1918,1942,2040,2041,2160,
                     2261,2364,2503,2650,2792,2881,3029,3211,3342,3600}):
        s.frame_set(i)
        print("Pose",i,tuple(round(x,3) for x in s.camera.location),round(s.view_settings.exposure,2),"EV | direct clamp",round(s.cycles.sample_clamp_direct,2),"|",round(s.camera.data.lens,1),"mm |",round(r.motion_blur_shutter*s.cycles.rolling_shutter_duration,3),"shutter | indirect clamp",round(s.cycles.sample_clamp_indirect,2),"glossy",round(s.cycles.blur_glossy,3))
    print("Dry run, no frames written.")
else:
    folder.mkdir(exist_ok=True,parents=True)
    if not settings.exists():
        settings.write_text(json.dumps(signature))
    for k,i in enumerate(pending,1):
        s.frame_set(i)
        tmp=folder/f"{i:04d}.partial.png"
        r.filepath=str(tmp)
        bpy.ops.render.render(write_still=True)
        if not complete(tmp):
            raise IOError(f"Invalid PNG for frame {i}")
        tmp.replace(folder/f"{i:04d}.png")
        print(f"Completed {i:04d} | {k}/{len(pending)}",flush=True)
