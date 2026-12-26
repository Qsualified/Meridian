"""Project the actual work surfaces with the baked camera. Test occluders before glass, not the reflected image."""
from pathlib import Path
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
import os
import json
import csv
import bpy
import bmesh
import numpy as np

root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/os.getenv("DEST","Meridian.blend")))
output=root/os.getenv("REPORT","Review/V14/Visibility.json")
scene=bpy.context.scene
cam=scene.camera

def track(block,path,frames):
    anim=block.animation_data
    curves=anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves
    channels=sorted((c for c in curves if c.data_path==path),key=lambda c:c.array_index)
    assert channels and all(k.interpolation=='LINEAR' for c in channels for k in c.keyframe_points)
    return np.asarray([[c.evaluate(int(f)) for c in channels] for f in frames])

def selected_faces(prefix,material):
    ob=next(o for o in scene.objects if o.name.startswith(prefix) and material in o.data.materials
            and ('RELAY' not in prefix or o.location.z<4))
    faces=[]
    for polygon in ob.data.polygons:
        if ob.data.materials[polygon.material_index].name==material:
            coords=[list(ob.matrix_world@ob.data.vertices[i].co) for i in polygon.vertices]
            faces.append((polygon.area,np.array(coords)))
    return ob.name,faces

# The visor is assessed together with its carrier and side lamp assemblies.
# Extract its actual coated surface, without including the service lead.
helm,faces=selected_faces('M03 | EMU','M03 | Visor   /   sputtered gold')
v=np.concatenate([p for _,p in faces])
low,high=v.min(0),v.max(0)
normal=np.array([-.764,-.645,0.])
centre=(low+high)/2-.047*normal
right=np.cross([0.,0.,1.],normal)
helmet_box=np.asarray([centre+right*x+[0,0,z] for x in (-.21,.21) for z in (-.173,.216)])
# Use surface points on the visor so even obstructions from the same
# assembly (brow, headlamp casing, retaining straps) are counted.
across=(v-centre)@right
vertical=v[:,2]-centre[2]
helmet_pts=np.array([v[np.argmin((across-x)**2+(vertical-z)**2)]
                     for x in (-.102,0,.102) for z in (-.045,.047)])

cell,faces=selected_faces('M03 | Research   /   SEALED','M03 | Glovebox silica')
glass=min([p for area,p in sorted(faces,key=lambda pair:-pair[0])[:2]],key=lambda p:p[:,1].mean())
glass_check=glass.mean(0)+.89*(glass-glass.mean(0))
cell_box=np.vstack([glass,glass-[0,0,.463]])
window_tangent=(glass[np.argmax(glass[:,0])]-glass[np.argmin(glass[:,0])])
window_tangent[2]=0
window_tangent/=np.linalg.norm(window_tangent)
window_front=np.cross([0,0,-1],window_tangent)
ports=[glass.mean(0)+.106*window_front+offset*window_tangent-[0,0,.475]
       for offset in (-.782,-.263,.256,.775)]
# Keep the original four projected coordinates. With fitted gloves, the
# surface at each central port is ahead of the old virtual target plane.
# Project along the panel normal once. The ordinary camera rays still
# test all physical objects, including the glove surface itself.
liners=bpy.data.objects['M03 | ISO 02   /   turned-out gauntlet liners']
rubber=bpy.data.materials['M03 | Chlorobutyl   /   amber liners']
skin=BVHTree.FromPolygons([liners.matrix_world@v.co for v in liners.data.vertices],
    [p.vertices[:] for p in liners.data.polygons if liners.data.materials[p.material_index]==rubber],
    all_triangles=True)
surface_offsets=[]
for index in (1,2):
    plane=ports[index]
    q=skin.ray_cast(plane+.55*window_front,-window_front,.70)[0]
    assert q is not None,('Missed gauntlet',index,plane)
    depth=float((np.array(q)-plane)@window_front)
    assert 0<depth<.36
    surface_offsets.append(round(depth,5))
    ports[index]=np.array(q)
del skin
cell_pts=np.vstack([glass_check,glass.mean(0),ports])

controls,faces=selected_faces('M03 | Operations   /   RELAY','M03 | LCD optical stack')
screens=[pts for _,pts in faces]
assert len(screens)==2
consoles=np.concatenate(screens)
control_pts=np.vstack([p.mean(0)+.95*(p-p.mean(0)) for p in screens]+[p.mean(0) for p in screens])
port,faces=selected_faces('M03 | M03-5  |  glazed','M03 | Solar-control optical flats')
north=[p for area,p in faces if area>13 and 30.69<p[:,1].mean()<30.78 and np.ptp(p[:,1])<.001]
panes=sorted(north,key=lambda p:p[:,0].mean())
assert len(panes)==5
window=np.vstack(panes[3:])
window_pts=np.vstack([p.mean(0)+[x,0,z] for p in panes[3:] for x in (-1.,0,1) for z in (-1.55,-.7,.24,1.5)])
subjects=[
    ('helmet',1171,1395,helm,helmet_box,helmet_pts,84,.83),
    ('sample',1241,1500,cell,cell_box,cell_pts,320,1.0),
    ('console',1391,1640,controls,consoles,control_pts,320,1.0),
    ('observation',1581,1920,port,window,window_pts,310,.35)]
deps=bpy.context.evaluated_depsgraph_get()
report={}
rows=[]
for name,start,end,owner,box,points,min_width,target in subjects:
    frames=np.arange(start,end+1)
    position=track(cam,'location',frames)
    att=track(cam,'rotation_quaternion',frames)
    rotation=np.asarray([np.array(Quaternion(q).normalized().to_matrix()) for q in att])
    focal=track(cam.data,'lens',frames)[:,0]*1280/cam.data.sensor_width
    relative=(box-position[:,None,:])@rotation
    width=np.maximum(.001,-relative[:,:,2])
    u=640+focal[:,None]*relative[:,:,0]/width
    v=360-focal[:,None]*relative[:,:,1]/width
    pixels=np.ptp(u,axis=1)
    if name=='observation':
        framed=(u.mean(1)>64)&(u.mean(1)<1216)&(v.mean(1)>40)&(v.mean(1)<680)
    else:
        framed=(u.min(1)>=64)&(u.max(1)<=1216)&(v.min(1)>=33)&(v.max(1)<=687)
    framed &= (pixels>=min_width)&(relative[:,:,2].max(1)<-.05)
    # First reject ray segments which cannot intersect an object's bounds.
    origin=position[framed].repeat(len(points),axis=0)
    destination=np.tile(points,(int(framed.sum()),1))
    direction=destination-origin
    length=np.linalg.norm(direction,axis=1)
    direction/=length[:,None]
    hit=length.copy()
    which=np.full(len(hit),'',dtype=object)
    safe_direction=np.where(abs(direction)<1e-10,1e-10,direction)
    for ob in deps.objects:
        if ob.hide_render or ob.type not in {'MESH','CURVE','FONT'}:
            continue
        bounds=np.asarray([tuple(ob.matrix_world@Vector(p)) for p in ob.bound_box])
        lower,upper=bounds.min(0),bounds.max(0)
        if (upper[2]<1 or lower[2]>10.3 or lower[0]>9.5 or upper[0]<-1.3 or
            upper[1]<1 or lower[1]>31.5 or lower[2]<-30):
            continue
        if ob.name.startswith('Lunar highlands'):
            continue
        d0=(lower-origin)/safe_direction
        d1=(upper-origin)/safe_direction
        near=np.maximum(np.minimum(d0,d1).max(1),.001)
        far=np.minimum(np.maximum(d0,d1).min(1),hit-.026)
        candidates=np.flatnonzero(near<=far)
        if not len(candidates):
            continue
        mesh=ob.to_mesh()
        mesh.transform(ob.matrix_world)
        bm=bmesh.new()
        bm.from_mesh(mesh)
        ob.to_mesh_clear()
        tree=BVHTree.FromBMesh(bm)
        bm.free()
        for j in candidates:
            distance=tree.ray_cast(origin[j],direction[j],float(hit[j]-.026))[3]
            if distance is not None:
                hit[j]=distance
                which[j]=ob.name
        del tree
    visible=np.zeros(len(frames))
    visible[framed]=(which=='').reshape(-1,len(points)).mean(1)
    pass_mask=framed&(visible>=target)
    changes=np.diff(np.r_[0,pass_mask.astype(int),0])
    runs=[(int(frames[a]),int(frames[b-1])) for a,b in zip(np.where(changes==1)[0],np.where(changes==-1)[0])]
    blockers,counts=np.unique(which[which!=''],return_counts=True)
    duration=max((b-a+1 for a,b in runs),default=0)
    report[name]=dict(object=owner,minimum_pixels=min_width,clear_fraction=target,
                      intervals=runs,continuous_seconds=round(duration/60,4),
                      rejected_ray_counts=dict(zip(blockers.tolist(),counts.tolist())))
    if name=='sample':
        report[name]['gauntlet_depths_m']=surface_offsets
    if duration>1:
        f0,f1=max(runs,key=lambda pair:pair[1]-pair[0])
        window_slice=slice(f0-start,f1-start+1)
        centres=np.stack([u.mean(1),v.mean(1)],axis=-1)[window_slice]
        shift=np.linalg.norm(np.diff(centres,axis=0),axis=1)
        report[name]['frame_center_speed_median_p95_max_px']=np.percentile(shift,[50,95,100]).round(3).tolist()
        report[name]['width_min_median_max_px']=np.percentile(pixels[window_slice],[0,50,100]).round(2).tolist()
    print(name,report[name],flush=True)
    for i,f in enumerate(frames):
        rows.append([name,int(f),round((f-1)/60,6),round(focal[i]*36/1280,3),round(pixels[i],1),
                     round(u[i].mean(),1),round(v[i].mean(),1),int(framed[i]),
                     round(visible[i],4) if framed[i] else '',int(pass_mask[i])])
output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
with output.with_suffix('.csv').open('w',encoding='utf-8-sig',newline='') as fp:
    w=csv.writer(fp)
    w.writerow(['subject','frame','seconds','mm','width_px','center_x','center_y','framed','visible_if_framed','qualifies'])
    w.writerows(rows)
for name,subject in report.items():
    assert subject["continuous_seconds"]>=2,(name,subject["intervals"])
