"""Off-route viewpoints, unbound from the flight timeline."""
import bpy, runpy
from mathutils import Vector
from pathlib import Path
config=runpy.run_path(str(Path(__file__).with_name("survey.py")))
s=bpy.context.scene
collection=bpy.data.collections.new("00   /   Survey cameras    ·    suggested exposure")
s.collection.children.link(collection)
for index,(name,mm) in config["named"].items():
    eye,target,ev=config["survey"][index]
    lens=bpy.data.cameras.new(name)
    lens.lens=mm
    lens.clip_start=.027
    lens.clip_end=500000
    lens.display_size=.35
    camera=bpy.data.objects.new(f"{index}  /  {name}  /  {ev:g} EV",lens)
    camera.location=eye
    camera.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    camera["Exposure"]=ev
    collection.objects.link(camera)

