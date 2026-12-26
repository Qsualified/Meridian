"""Find vertical supports, pedestal boxes or surface blocks within a compact mover's route."""
from pathlib import Path
import math,json,os
import numpy as np
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/os.getenv("DEST","Meridian.blend")))
s=bpy.context.scene
deps=bpy.context.evaluated_depsgraph_get()
terrain=next(o for o in deps.objects if o.name.startswith("Lunar highlands"))
roads=json.loads(s['Haul roads'])
paths=[]
for path in roads:
    p=np.array(path,dtype=float)
    points=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        u,v=a-b,c-b
        lu,lv=np.linalg.norm(u),np.linalg.norm(v)
        radius=min(6.,.32*lu,.32*lv)
        for t in (0,.25,.5,.75,1):
            points.append(b+radius*((1-t)**2*u/lu+t*t*v/lv))
    paths.append(np.array([*points,p[-1]]))
paths.append(np.array(s['Ridge waypoints']).reshape((-1,3))[:,:2])
# Roads are graded into the common terrain. Verify the two shoulders against
# the evaluated triangles at each station, not just the route's centreline.
surface=terrain.data
assert len(surface.materials)==1 and surface.materials[0]
crossfall=dict(material=surface.materials[0].name,attributes={},offsets_m=[-8,-6,-4,-2,2,4,6,8],
               stations=0,samples=0,missing=0,wrong_material=0)
for name in ('disturbance','reflectance'):
    attr=surface.attributes[name]
    assert attr.domain=='POINT' and len(attr.data)==len(surface.vertices)
    values=np.empty(len(attr.data),dtype='f')
    attr.data.foreach_get('value',values)
    assert np.isfinite(values).all() and np.ptp(values)>0
    crossfall['attributes'][name]=dict(vertices=len(values),minimum=float(values.min()),maximum=float(values.max()))
    del values
points=[]
route=[]
checkpoints=[]
for i,path in enumerate(paths):
    start=len(points)
    dist=0
    for a,b in zip(path,path[1:]):
        segment=np.linalg.norm(b-a)
        for x,y in np.linspace(a,b,num=math.ceil(segment/.72),endpoint=False):
            hit,p,n,f=terrain.ray_cast((x,y,231),(0,0,-1))
            assert hit
            points.append((x,y,p[2]+1.34))
            route.append(i)
        dist+=segment
    samples=np.array(points[start:])
    tangent=np.gradient(samples[:,:2],axis=0)
    lateral=tangent[:,::-1]*[-1.,1.]
    magnitude=np.linalg.norm(lateral,axis=1)
    assert np.all(magnitude>0)
    lateral/=magnitude[:,None]
    crossfall['stations']+=len(samples)
    for offset in crossfall['offsets_m']:
        for x,y in samples[:,:2]+lateral*offset:
            ok,p,n,idx=terrain.ray_cast((x,y,231),(0,0,-1))
            crossfall['samples']+=1
            if not ok:
                crossfall['missing']+=1
            elif surface.polygons[idx].material_index!=0:
                crossfall['wrong_material']+=1
    delta=np.diff(samples,axis=0)
    grade=np.abs(delta[:,2])/np.linalg.norm(delta[:,:2],axis=1)
    checkpoints.append(dict(route=i,length=round(dist,2),max_sample_grade=round(float(grade.max()),4),
        grade_position=samples[grade.argmax(),:2].round(2).tolist()))
positions=np.asarray(points)
nearest=np.full(len(positions),1.61)
what=np.full(len(positions),'clear',dtype='object')
hits={}
print("Road samples",len(positions),flush=True)
highest=positions[:,2].max()+1.61
lowest=positions[:,2].min()-1.61
for ob in deps.objects:
    if ob.hide_render or ob.type not in {"MESH","CURVE","FONT"} or ob.name==terrain.name:
        continue
    bounds=np.array([tuple(ob.matrix_world@Vector(v)) for v in ob.bound_box])
    if bounds[:,2].min()>highest or bounds[:,2].max()<lowest:
        continue
    delta=np.linalg.norm(positions-np.clip(positions,bounds.min(axis=0),bounds.max(axis=0)),axis=1)
    which=np.flatnonzero(delta<1.61)
    if not len(which):
        continue
    mesh=ob.to_mesh()
    mesh.transform(ob.matrix_world)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    ob.to_mesh_clear()
    tree=BVHTree.FromBMesh(bm)
    bm.free()
    for j in which:
        q,n,f,dist=tree.find_nearest(positions[j],1.611)
        if dist is None:
            continue
        if dist<nearest[j]:
            nearest[j]=dist
            what[j]=ob.name
        if dist>=1.16:
            continue
        key=(route[j],ob.name.split(' | ')[0].split('.')[0])
        if key not in hits or dist<hits[key]['distance']:
            hits[key]={'road':route[j],'object':ob.name,'distance':round(dist,3),
                       'center':positions[j].round(2).tolist(),'point':list(map(lambda x:round(x,2),q))}
    del tree
for row in checkpoints:
    i=np.flatnonzero(np.array(route)==row['route'])
    k=i[nearest[i].argmin()]
    row.update(clearance=round(float(nearest[k]),3),location=positions[k].round(2).tolist(),obj=what[k])
wheel_contact=[]
for u,v,z,yaw,name in json.loads(s["Drum poses"]):
    for fore in [-.98,.98]:
        for side in [-1.156,1.156]:
            x=u+math.cos(yaw)*fore-math.sin(yaw)*side
            y=v+math.sin(yaw)*fore+math.cos(yaw)*side
            ok,point,normal,f=terrain.ray_cast((x,y,5),(0,0,-1))
            assert ok
            # The lowest articulated cleat is 10 mm below the vehicle datum.
            wheel_contact.append(dict(vehicle=name,x=round(x,3),y=round(y,3),
                                      gap_m=round(z-.01-point.z,5)))
print("Tyre contact",min(v['gap_m'] for v in wheel_contact),max(v['gap_m'] for v in wheel_contact))
summary=dict(roads=checkpoints,shoulders=crossfall,wheel_contact=wheel_contact,count=len(positions),violations=sorted(hits.values(),key=lambda h:[h['distance'],h['road']]))
(root/os.getenv("REPORT","Review/V14/Roads.json")).write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf8")
print("Proximity groups",len(hits))
for item in summary['violations'][:20]:
    print(item['road'],item['distance'],item['center'],item['object'])


assert not hits, 'Road clearance below 1.16 m'
assert crossfall['stations']==len(positions)
assert crossfall['samples']==len(positions)*len(crossfall['offsets_m'])
assert crossfall['missing']==crossfall['wrong_material']==0


assert all(-.035<item['gap_m']<=.0 for item in wheel_contact), 'Check miner suspension'
