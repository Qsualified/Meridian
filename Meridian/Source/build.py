from pathlib import Path
import os, bpy, time
from mathutils import Vector
from math import radians

base=Path(__file__).resolve().parent
os.chdir(base)
def run(name):
    path=base/(name+'.py')
    start=time.perf_counter()
    scope={"__file__":str(path),"__name__":name}
    exec(compile(path.read_text(encoding="utf-8-sig"),str(path),"exec"),scope)
    extensions={"terrain":["ridge","specimens","north"],"exterior":["field","campus","utility","process","airlock","publicworks","vault","arrays","mining","freight","assembly","southworks","overhaul","northworks","backbone","railshop","coring","gridworks","settlement","crown","observatory","cryo","quarry","optical_link"],
                "interior":["filterbay","annex","hall","gallery","integration","labservice","assay","lockfinish","stowage","saddles","eva"],"vehicles":["port","harbor","outport","heavy","servicestand","offload","padfinish","rollout","apron","receiver","welds","thermalbank","quarryfinish","freightbay","upperworks","calorimeter","foilfold","bankwork","ridgeline","facilities","plinth"],"geology":["contact","escarpment"]}
    for module in extensions.get(name,[]):
        code=base/(module+".py")
        exec(compile(code.read_text(encoding="utf-8-sig"),str(code),"exec"),scope)
    print(name,round(time.perf_counter()-start,2),flush=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name="MERIDIAN   /   Kepler Basin"
scene["Release"]="V14"
scene.unit_settings.system="METRIC"
scene.unit_settings.scale_length=1.0
scene.world=bpy.data.worlds.new("Vacuum")
scene.world.color=(0,0,0)
scene.world.use_nodes=True
scene.world.node_tree.nodes.get("Background").inputs["Strength"].default_value=0
sun=bpy.data.lights.new("Sol   /   0.533°","SUN")
sun.energy=1000
sun.angle=radians(.533)
lamp=bpy.data.objects.new("Sol",sun)
scene.collection.objects.link(lamp)
lamp.location=(-18,-20,33)
lamp.rotation_euler=Vector((.602,.799,-.36)).to_track_quat('-Z','Y').to_euler()
lens=bpy.data.cameras.new("35mm format   /   14.49 - 27.40 mm")
cam=bpy.data.objects.new("FPV   /   60p",lens)
scene.collection.objects.link(cam)
scene.camera=cam
lens.lens=17
lens.sensor_width=36
lens.clip_start=.026
lens.clip_end=500000
lens.passepartout_alpha=1
scene.render.engine="CYCLES"
scene.render.threads_mode="AUTO"
scene.cycles.denoising_use_gpu=False
scene.cycles.device='GPU'
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.cycles.samples=96
scene.cycles.adaptive_threshold=.020
scene.cycles.use_denoising=True
# Three separate solar-control panes need six transmitted interfaces,
# then at least one lighting bounce. Avoid early termination at the tint.
scene.cycles.max_bounces=11
scene.cycles.transmission_bounces=9
scene.cycles.min_light_bounces=7
scene.cycles.min_transparent_bounces=8
scene.cycles.blur_glossy=.46
scene.cycles.diffuse_bounces=3
scene.cycles.glossy_bounces=3
scene.cycles.sample_clamp_indirect=39
scene.render.use_motion_blur=True
scene.render.motion_blur_shutter=.395
scene.render.fps=60
scene.render.fps_base=1
scene.frame_start=1
scene.frame_end=3600
scene.render.resolution_percentage=100
scene.render.resolution_x=1280
scene.render.resolution_y=720
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.color_depth='8'
scene.render.filepath="//frames/"
scene.view_settings.view_transform='AgX'
for name in os.getenv("MODULES","terrain exterior vehicles interior earth").split():
    run(name)
run("refit")
run("geology")
run("grading")
run("handling")
run("flight")
run("optics")
run("luminaires")
run("specular")
run("cameras")
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.clip_start=.04
        space.clip_end=500000
        space.overlay.show_overlays=False
        space.region_3d.view_perspective='CAMERA'
        space.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
dest=base.parent/os.getenv("DEST","Meridian.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
print(len(bpy.data.objects),"objects",len(bpy.data.materials),"materials",flush=True)
if os.getenv('FRAMES'):
    run("preview")





