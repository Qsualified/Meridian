import bpy
s=bpy.context.scene
g=bpy.data.node_groups.new("Lens   /   wide field","CompositorNodeTree")
s.compositing_node_group=g
g.interface.new_socket(name="Image",in_out="OUTPUT",socket_type="NodeSocketColor")
source=g.nodes.new("CompositorNodeRLayers")
source.location=(-560,100)
glow=g.nodes.new("CompositorNodeGlare")
glow.location=(-300,100)
glow.inputs["Type"].default_value="Fog Glow"
glow.inputs["Quality"].default_value="High"
glow.inputs["Threshold"].default_value=95
glow.inputs["Strength"].default_value=.062
glow.inputs["Size"].default_value=.31
lens=g.nodes.new("CompositorNodeLensdist")
lens.location=(0,100)
lens.inputs["Distortion"].default_value=-.019
lens.inputs["Dispersion"].default_value=.0021
lens.inputs["Fit"].default_value=True
out=g.nodes.new("NodeGroupOutput")
out.location=(1470,100)
for a,b in [(source,glow),(glow,lens)]:
    g.links.new(a.outputs['Image'],b.inputs['Image'])
# Cosine falloff approximation for a corrected wide angle prime.
coords=g.nodes.new("CompositorNodeImageCoordinates")
coords.location=(-340,-480)
g.links.new(source.outputs["Image"],coords.inputs[0])
center=g.nodes.new("ShaderNodeVectorMath")
center.location=(-70,-480)
center.operation="SUBTRACT"
g.links.new(coords.outputs["Normalized"],center.inputs[0])
center.inputs[1].default_value=(.5,.5,0)
radial=g.nodes.new("ShaderNodeVectorMath")
radial.location=(170,-470)
radial.operation="MULTIPLY"
g.links.new(center.outputs[0],radial.inputs[0])
radial.inputs[1].default_value=(1,.5625,0)
radius2=g.nodes.new("ShaderNodeVectorMath")
radius2.location=(390,-440)
radius2.operation="DOT_PRODUCT"
for i in [0,1]:
    g.links.new(radial.outputs[0],radius2.inputs[i])
vignette=g.nodes.new("ShaderNodeMath")
vignette.location=(620,-430)
vignette.operation="MULTIPLY"
g.links.new(radius2.outputs["Value"],vignette.inputs[0])
vignette.inputs[1].default_value=-1.37
noise=g.nodes.new("ShaderNodeTexWhiteNoise")
noise.location=(166,-840)
noise.noise_dimensions='4D'
g.links.new(coords.outputs["Pixel"],noise.inputs["Vector"])
for f in [1,3600]:
    noise.inputs["W"].default_value=f
    noise.inputs["W"].keyframe_insert("default_value",frame=f)
grain=g.nodes.new("ShaderNodeMath")
grain.location=(620,-780)
grain.operation="MULTIPLY_ADD"
grain.inputs[1].default_value=.014
grain.inputs[2].default_value=-.007
g.links.new(noise.outputs[0],grain.inputs[0])
gain=g.nodes.new("ShaderNodeMath")
gain.location=(851,-357)
gain.operation="ADD"
g.links.new(vignette.outputs[0],gain.inputs[0])
g.links.new(grain.outputs[0],gain.inputs[1])
iris=g.nodes.new("CompositorNodeExposure")
iris.location=(1120,100)
g.links.new(lens.outputs["Image"],iris.inputs["Image"])
g.links.new(gain.outputs[0],iris.inputs["Exposure"])
g.links.new(iris.outputs[0],out.inputs[0])
s.camera.data.dof.use_dof=True
for f,stop in [(1,8),(1084,8),(1185,5.6),(1593,5.6),(1715,6.3),(2019,8),(3600,8)]:
    s.camera.data.dof.aperture_fstop=stop
    s.camera.data.dof.keyframe_insert('aperture_fstop',frame=f)
s.camera.data.dof.aperture_blades=9
for f,m in [(1,75),(66,38),(172,113),(209,76),(242,37),(259,15),(272,7.7),(281,12),(331,57),(388,58),(467,16),(524,27),(720,24),
            (888,14),(949,4.1),(977,2.53),(1030,3.5),(1141,3.15),(1208,4.3),(1240,3.5),
            (1290,2.42),(1326,1.82),(1372,3.95),(1432,2.56),(1441,2.31),
            (1477,4.67),(1509,3.78),(1545,2.82),(1578,1.92),
            (1657,5.3),(1744,8.3),(1860,5.6),(1940,3.34),(2014,4.62),
            (2091,12),(2175,5.01),(2234,18),(2382,32),(2612,22),(2725,28),
            (2990,45),(3175,138),(3600,316)]:
    s.camera.data.dof.focus_distance=m
    s.camera.data.dof.keyframe_insert('focus_distance',frame=f)

# Direction of the finite solar disk for free cameras. Lighting is sampled by Sol.
world=s.world.node_tree
incoming=world.nodes.new('ShaderNodeNewGeometry')
incoming.location=(-880,50)
dot=world.nodes.new('ShaderNodeVectorMath')
dot.operation='DOT_PRODUCT'
dot.location=(-639,23)
world.links.new(incoming.outputs["Incoming"],dot.inputs[0])
from mathutils import Vector
from math import cos,radians
dot.inputs[1].default_value=Vector((.602,.799,-.36)).normalized()
disk=world.nodes.new("ShaderNodeMath")
disk.operation='GREATER_THAN'
disk.location=(-437,18)
world.links.new(dot.outputs['Value'],disk.inputs[0])
disk.inputs[1].default_value=cos(radians(.533/2))
path=world.nodes.new("ShaderNodeLightPath")
path.location=(-675,-286)
visible=world.nodes.new("ShaderNodeMath")
visible.location=(-209,0)
visible.operation='MULTIPLY'
world.links.new(path.outputs["Is Camera Ray"],visible.inputs[0])
world.links.new(disk.outputs[0],visible.inputs[1])
bg=world.nodes['Background']
bg.inputs['Color'].default_value=(34500,33000,31000,1)
world.links.new(visible.outputs[0],bg.inputs['Strength'])

