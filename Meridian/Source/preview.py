import bpy,os
from pathlib import Path
base=Path(__file__).resolve().parent
import sys
sys.path.insert(0,str(base.parent))
from cooling import watch_frame,before_frame
if not bpy.data.filepath:
    bpy.ops.wm.open_mainfile(filepath=str(base.parent/os.getenv('DEST','Meridian.blend')))
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type="OPTIX"
p.refresh_devices()
for dev in p.devices:
    dev.use=dev.type=='OPTIX'
assert any(d.use for d in p.devices)
s=bpy.context.scene
s.cycles.device='GPU'
s.cycles.samples=int(os.getenv('SPP','5'))
s.cycles.adaptive_threshold=0
s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.denoising_use_gpu=False
s.render.resolution_percentage=int(os.getenv('SIZE','50'))
s.render.use_persistent_data=True
s.render.threads_mode="AUTO"
s.render.image_settings.file_format=os.getenv('FORMAT','JPEG')
s.render.image_settings.quality=int(os.getenv('QUALITY','75'))
folder=base.parent/os.getenv('OUT','work/pre')
folder.mkdir(parents=True,exist_ok=True)
if os.getenv("SURVEY"):
    exec((base/"survey.py").read_text(encoding='utf-8-sig'))
    s.camera.animation_data_clear()
    s.camera.data.animation_data_clear()
    s.camera.data.dof.use_dof=False
    s.animation_data_clear()
    s.render.use_motion_blur=False
for index,f in enumerate(os.environ["FRAMES"].split()):
    before_frame(index,2,15)
    s.frame_set(int(f))
    if os.getenv("SURVEY"):
        eye,target,ev=survey[int(f)]
        s.camera.data.lens=float(os.environ['LENS']) if 'LENS' in os.environ else named[int(f)][1]
        s.view_settings.exposure=ev
        s.camera.location=eye
        s.camera.rotation_quaternion=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y')
    s.render.filepath=str(folder/(f'{int(f):04}'+s.render.file_extension))
    print('FRAME',f,s.camera.location,s.view_settings.exposure,flush=True)
    with watch_frame():
        bpy.ops.render.render(write_still=True)

