"""Record repeatable scene properties independently of Blender's file header and paths."""
from pathlib import Path
import hashlib
import json
import os

import bpy
import numpy as np

root=Path(__file__).resolve().parents[1]
source=root/os.getenv('DEST','Meridian.blend')
report=root/os.getenv('REPORT','Review/V14/Identity.json')
bpy.ops.wm.open_mainfile(filepath=str(source))
scene=bpy.context.scene
scene.frame_set(3600)
render=scene.render
cycles=scene.cycles

def record(digest,values):
    digest.update(json.dumps(values,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode('utf8'))
    digest.update(b'\n')

def array_digest(digest,items,key,width,dtype):
    if len(items):
        values=np.empty(len(items)*width,dtype=dtype)
        items.foreach_get(key,values)
        digest.update(memoryview(values))

def fingerprint_meshes():
    digest=hashlib.sha256()
    for mesh in sorted(bpy.data.meshes,key=lambda m:m.name):
        record(digest,[mesh.name,len(mesh.vertices),len(mesh.loops),len(mesh.polygons),
                       [m.name if m else None for m in mesh.materials]])
        array_digest(digest,mesh.vertices,'co',3,np.float32)
        array_digest(digest,mesh.loops,'vertex_index',1,np.int32)
        array_digest(digest,mesh.polygons,'loop_total',1,np.int32)
        array_digest(digest,mesh.polygons,'material_index',1,np.int32)
        array_digest(digest,mesh.polygons,'use_smooth',1,np.bool_)
        for uv in mesh.uv_layers:
            record(digest,uv.name)
            array_digest(digest,uv.uv,'vector',2,np.float32)
        for attr in sorted(mesh.attributes,key=lambda a:a.name):
            if attr.data_type=='FLOAT' and not attr.name.startswith('.'):
                record(digest,[attr.name,attr.domain,len(attr.data)])
                array_digest(digest,attr.data,'value',1,np.float32)
    return digest.hexdigest()

def fingerprint_objects():
    digest=hashlib.sha256()
    for obj in sorted(scene.objects,key=lambda o:o.name):
        record(digest,[obj.name,obj.type,obj.parent.name if obj.parent else None,
                       obj.data.name if obj.data else None,obj.hide_render,
                       [list(row) for row in obj.matrix_world]])
        if obj.type=='FONT':
            record(digest,[obj.data.body,obj.data.size,obj.data.extrude])
        if obj.type=='CURVE':
            for spline in obj.data.splines:
                record(digest,[spline.type,spline.use_cyclic_u,spline.order_u,len(spline.points),
                               len(spline.bezier_points),obj.data.bevel_depth])
                array_digest(digest,spline.points,'co',4,np.float32)
                for key in ('co','handle_left','handle_right'):
                    array_digest(digest,spline.bezier_points,key,3,np.float32)
    return digest.hexdigest()

def fingerprint_materials():
    digest=hashlib.sha256()
    for mat in sorted(bpy.data.materials,key=lambda m:m.name):
        record(digest,[mat.name,list(mat.diffuse_color)])
        graph=mat.node_tree
        if graph is None:
            continue
        for node in sorted(graph.nodes,key=lambda n:n.name):
            record(digest,[node.name,node.type,getattr(node,'operation',''),getattr(node,'blend_type',''),
                           node.image.name if getattr(node,'image',None) else None])
            for socket in (*node.inputs,*node.outputs):
                value=getattr(socket,'default_value',None)
                if isinstance(value,bpy.types.ID):
                    value=value.name
                elif value is not None and not isinstance(value,(float,int,str,bool)):
                    value=list(value)
                record(digest,[socket.identifier,value])
            if hasattr(node,'color_ramp'):
                for stop in node.color_ramp.elements:
                    record(digest,[stop.position,list(stop.color)])
        record(digest,sorted((link.from_node.name,link.from_socket.identifier,
                              link.to_node.name,link.to_socket.identifier) for link in graph.links))
    return digest.hexdigest()

def fingerprint_animation():
    digest=hashlib.sha256()
    for action in sorted(bpy.data.actions,key=lambda a:a.name):
        record(digest,action.name)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        record(digest,[curve.data_path,curve.array_index,len(curve.keyframe_points)])
                        for key in ('co','handle_left','handle_right'):
                            array_digest(digest,curve.keyframe_points,key,2,np.float32)
    return digest.hexdigest()

def check_liners():
    from mathutils.bvhtree import BVHTree
    obj=scene.objects['M03 | ISO 02   /   turned-out gauntlet liners']
    mesh=obj.data
    slots={i for i,m in enumerate(mesh.materials) if m.name.startswith('M03 | Chlorobutyl')}
    faces=[tuple(p.vertices) for p in mesh.polygons if p.material_index in slots]
    # The two settled moulds each have 8960 triangles. The earlier bead was
    # a separate extrusion that also used the palm finish.
    faces=[f for f in faces if len(f)==3]
    assert len(faces)==17920,len(faces)
    points=[v.co for v in mesh.vertices]
    results=[]
    trees=[]
    for number in range(2):
        tris=faces[number*8960:(number+1)*8960]
        vertices=set().union(*tris)
        assert len(vertices)==4482
        tree=BVHTree.FromPolygons(points,tris,all_triangles=True)
        pairs=[(i,k) for i,k in tree.overlap(tree) if i<k and not set(tris[i]).intersection(tris[k])]
        results.append(dict(vertices=len(vertices),triangles=len(tris),self_intersections=len(pairs)))
        trees.append(tree)
    print('Glove surfaces',results,flush=True)
    assert not trees[0].overlap(trees[1])
    assert all(r['self_intersections']==0 for r in results)
    return results

files={img.name:hashlib.sha256(img.packed_file.data).hexdigest()
       for img in bpy.data.images if img.source=='FILE'}
assert files and scene['Release']=='V14'
settings=dict(frame_range=[scene.frame_start,scene.frame_end],fps=render.fps/render.fps_base,
              pixels=[render.resolution_x,render.resolution_y,render.resolution_percentage],
              samples=cycles.samples,min_samples=cycles.adaptive_min_samples,
              adaptive=cycles.use_adaptive_sampling,threshold=round(cycles.adaptive_threshold,5),
              bounces=[cycles.max_bounces,cycles.transmission_bounces],denoiser=cycles.denoiser,
              denoising=cycles.use_denoising,denoising_gpu=cycles.denoising_use_gpu,
              passes=cycles.denoising_input_passes,prefilter=cycles.denoising_prefilter,
              film_filter=round(render.filter_size,4),animated_seed=cycles.use_animated_seed,
              motion_blur=render.use_motion_blur,view=scene.view_settings.view_transform)
assert settings['frame_range']==[1,3600] and settings['pixels']==[1280,720,100] and settings['fps']==60
assert settings['adaptive'] and settings['samples']==96 and settings['min_samples']==48
assert settings['threshold']==.020 and settings['bounces']==[11,9]
assert settings['denoising'] and not settings['denoising_gpu'] and settings['denoiser']=='OPENIMAGEDENOISE'
assert settings['passes']=='RGB_ALBEDO_NORMAL' and settings['prefilter']=='ACCURATE'
assert not settings['animated_seed'] and settings['motion_blur']
cam=scene.camera
pose=dict(matrix=[list(row) for row in cam.matrix_world],lens=cam.data.lens,width=cam.data.sensor_width,
          exposure=scene.view_settings.exposure,shutter=render.motion_blur_shutter)
result=dict(release=scene['Release'],blender=bpy.app.version_string,settings=settings,
            closing=pose,liners=check_liners(),objects=len(scene.objects),materials=len(bpy.data.materials),
            meshes=len(bpy.data.meshes),vertices=sum(len(m.vertices) for m in bpy.data.meshes),
            polygons=sum(len(m.polygons) for m in bpy.data.meshes),packed=files)
for name,test in [('geometry',fingerprint_meshes),('placement',fingerprint_objects),
                  ('shading',fingerprint_materials),('actions',fingerprint_animation)]:
    result[name]=test()
    print(name,result[name],flush=True)
digest=hashlib.sha256()
record(digest,result)
result['fingerprint']=digest.hexdigest()
with source.open('rb') as stream:
    result['file_sha256']=hashlib.file_digest(stream,'sha256').hexdigest()
report.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('Scene',result['fingerprint'],'file',result['file_sha256'],flush=True)
