"""Angular size at the base origin, with a 1:1000 geocentric distance and radius. Day and cloud maps, Solar System Scope CC BY 4.0."""
import bpy, math
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene
g=bpy.data.collections.new('01   /   Earth · lunar sky')
s.collection.children.link(g)
az,el=map(math.radians,[8,10])
direction=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))

def order_globe_faces(mesh):
    """Keep Blender's seam UVs and winding while fixing parallel face insertion order."""
    vertices = [tuple(vertex.co) for vertex in mesh.vertices]
    uv = mesh.uv_layers.active
    layer_name = uv.name
    ordered = []
    for face in mesh.polygons:
        corners = [(mesh.loops[i].vertex_index, tuple(uv.data[i].uv)) for i in face.loop_indices]
        start = min(range(len(corners)), key=lambda i: corners[i][0])
        ordered.append(corners[start:] + corners[:start])
    ordered.sort()
    mesh.clear_geometry()
    mesh.from_pydata(vertices, [], [[corner[0] for corner in face] for face in ordered])
    dest = mesh.uv_layers.get(layer_name) or mesh.uv_layers.new(name=layer_name)
    dest.data.foreach_set('uv', [x for face in ordered for _, coords in face for x in coords])
    mesh.update()


bpy.ops.mesh.primitive_uv_sphere_add(segments=160,ring_count=96,radius=1)
earth=bpy.context.object
order_globe_faces(earth.data)
earth.name='Terra   /   384.4 km   /   1:1000'
earth.location=direction*384400
earth.scale=(6378.137,6378.137,6356.752)
earth["Distance model"]="1:1000, fixed in world space. Base geometry remains 1:1."
earth.rotation_euler=(.28,.31,1.15)
for col in list(earth.users_collection):
    col.objects.unlink(earth)
g.objects.link(earth)
for f in earth.data.polygons:
    f.use_smooth=True
m=bpy.data.materials.new('True colour · surface, cloud cover, atmospheric limb')
m.use_nodes=True
t=m.node_tree
bs=t.nodes['Principled BSDF']
bs.inputs['Roughness'].default_value=.68
bs.inputs['Specular IOR Level'].default_value=.085
for name,y in [('day',350),('clouds',-30)]:
    tex=t.nodes.new('ShaderNodeTexImage')
    tex.location=(-1300,y)
    tex.image=bpy.data.images.load(str(Path(__file__).parent/'maps'/(name+'.jpg')))
    tex.image.pack()
    if name=='day':
        day=tex
    else:
        clouds=tex
        clouds.image.colorspace_settings.name='sRGB'
tint=t.nodes.new('ShaderNodeMixRGB')
tint.location=(-951,320)
tint.blend_type='SCREEN'
tint.inputs[0].default_value=.79
tint.inputs[2].default_value=(.015,.057,.151,1)
t.links.new(day.outputs[0],tint.inputs[1])
mix=t.nodes.new('ShaderNodeMixRGB')
mix.location=(-712,250)
mix.inputs[2].default_value=(.875,.902,.923,1)
t.links.new(tint.outputs[0],mix.inputs[1])
t.links.new(clouds.outputs[0],mix.inputs[0])
layer=t.nodes.new('ShaderNodeLayerWeight')
layer.location=(-715,-80)
layer.inputs[0].default_value=.158
rim=t.nodes.new('ShaderNodeMixRGB')
rim.location=(-430,203)
rim.inputs[2].default_value=(.182,.39,.73,1)
t.links.new(layer.outputs['Facing'],rim.inputs[0])
t.links.new(mix.outputs[0],rim.inputs[1])
t.links.new(rim.outputs[0],bs.inputs['Base Color'])
earth.data.materials.append(m)
bounce=bpy.data.lights.new('Earthshine','SUN')
bounce.energy=.127
bounce.angle=math.radians(1.9)
ob=bpy.data.objects.new('Earthshine',bounce)
g.objects.link(ob)
ob.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
ob.location=(3,8,27)
s.camera.data.clip_end=500000
