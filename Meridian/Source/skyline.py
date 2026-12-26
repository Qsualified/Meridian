"""Verify composition before optical distortion, with separate sight rays on the rendered meshes."""
from pathlib import Path
import os,csv,json,bpy
import numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/os.getenv("DEST","Meridian.blend")))
s=bpy.context.scene
camera=s.camera
terra=next(o for o in s.objects if o.name.startswith("Terra   /"))
hull=next(o for o in s.objects if o.name.startswith('M50   /   304L hull'))
lamp=next(o for o in s.objects if o.name.startswith('K-1   /   red obstruction'))
tip=max((hull.matrix_world@v.co for v in hull.data.vertices),key=lambda p:p.z)
base=hull.parent.matrix_world.translation.copy()
tower=max((lamp.matrix_world@v.co for v in lamp.data.vertices),key=lambda p:p.z)
barrel=base.lerp(tip,.55)
axis=Vector((0,14,9))
targets=[base,tip,barrel,tower,axis,terra.matrix_world.translation]
world=np.asarray(targets,dtype=np.float64)
# Project the outermost vertex for framing. Test visibility through the
# lens centre, away from the tangential 1 mm cap at the very top.
aim=targets.copy()
aim[3]=tower-Vector((0,0,.23))
rows=[]
for i in [*range(1,601),*range(2881,3601)]:
    s.frame_set(i)
    eye=camera.matrix_world.translation
    q=(world-np.asarray(eye))@np.asarray(camera.matrix_world.to_3x3())
    length=1280*camera.data.lens/camera.data.sensor_width
    xy=[640,360]-q[:,:2]*[length,-length]/q[:,2,None]
    margin=np.minimum.reduce([xy[:,0],xy[:,1],1280-xy[:,0],720-xy[:,1]])
    on=(margin>=0)&(q[:,2]<0)
    # Conservative apparent disc radius with off-axis magnification.
    earth_radius=length*terra.scale.x*np.linalg.norm(q[-1])/(abs(q[-1,2])-terra.scale.x)**2
    safe=margin.copy()
    safe[-1]-=earth_radius
    safe[0]-=length*12.2/max(abs(q[0,2])-12.2,1)
    safe[1]-=length*4.5/max(abs(q[1,2])-4.5,1)
    safe[3]-=length*3.5/max(abs(q[3,2])-3.5,1)
    values={'frame':i,'m50_full':int(on[0] and on[1]),'m50_mid':int(on[2]),
            'tower_top':int(on[3]),'earth':int(on[-1] and safe[-1]>0),
            'axis':int(on[4]),'safe_px':round(float(safe.min()),2) if on.all() else '',
            'extent_px':round(float(np.linalg.norm(xy[1]-xy[0])),3) if on[2] else ''}
    for n,pixel,valid in zip(['foot','tip','barrel','lamp','axis','earth'],xy,on):
        for column,v in zip(('u','v'),pixel):
            values[n+'_'+column]=round(float(v),2) if valid else ''
    for index,label in [(2,'M50'),(3,'K-1'),(5,'Terra')]:
        values[label+'_ray']=''
        if on[index] and (i>=3241 or i%30==0 or i in {1,216,265,272,306,3241,3541,3599}):
            direction=(aim[index]-eye).normalized()
            hit,p,n,tri,obj,m=s.ray_cast(bpy.context.evaluated_depsgraph_get(),eye,direction)
            values[label+'_ray']=obj.name if hit else 'sky'
    rows.append(values)
    if i in (1,216,265,3241,3420,3541,3600):
        print(i,values,flush=True)
out=root/os.getenv('REPORT','Review/V14/Skyline.json')
with out.with_suffix('.csv').open('w',newline='',encoding='utf-8') as fp:
    w=csv.DictWriter(fp,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
report={}
for a,b in [(1,600),(2881,3600),(3241,3600),(3541,3600)]:
    clip=[r for r in rows if a<=r['frame']<=b]
    size=[r['extent_px'] for r in clip if r['m50_full'] and r['m50_mid']]
    summary={t:sum(r[t] for r in clip) for t in ['m50_full','m50_mid','earth','tower_top','axis']}
    summary['simultaneous']=sum(r['m50_full'] and r['earth'] and r['tower_top'] and r['axis'] for r in clip)
    safe_pixels=[r['safe_px'] for r in clip if r['safe_px']!='']
    if safe_pixels:
        summary['minimum_margin_px']=min(safe_pixels)
    if size:
        summary['projected_height_min_max']=[min(size),max(size)]
    for label in ['M50','Terra','K-1']:
        hits=[r[label+'_ray'] for r in clip if r[label+'_ray']]
        summary[label+'_hits']=[sum(n.startswith(label) for n in hits),len(hits)]
    report[f'{a}-{b}']=summary
    print(a,b,summary,flush=True)
out.write_text(json.dumps(report,indent=2),encoding='utf-8')
closing=report['3241-3600']
assert closing['simultaneous']==360
assert closing['minimum_margin_px']>50
assert closing['projected_height_min_max'][0]>250

for label in ('M50','Terra','K-1'):
    assert closing[label+'_hits']==[360,360], (label,closing[label+'_hits'])
