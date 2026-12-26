"""Audit both sides of the open toe of each pad, after the terrain and road passes."""
from pathlib import Path
import os, json, bpy
import numpy as np
from mathutils import Vector

root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/os.getenv('DEST','Meridian.blend')))
scene=bpy.context.scene
bpy.context.view_layer.update()
soil=next(o for o in scene.objects if o.name.startswith("Lunar highlands"))
down=Vector((0,0,-1))
report={'edges':{},'aggregate_faces':{},'bearing':{}}
for name in ('LT04 and lock porches   /   disturbed pebbles',
             'Q1   /   talus from three working benches','Q2   /   talus from three working benches'):
    mesh=scene.objects[name].data
    slot=mesh.materials.find("OPS  /  Regolith aggregate")
    assert slot>=0
    ids=np.empty(len(mesh.polygons),dtype='i')
    mesh.polygons.foreach_get('material_index',ids)
    count=int((ids==slot).sum())
    assert count>0
    report['aggregate_faces'][name]=count
for tag in ('S0','S1','S2'):
    bank=next(o for o in scene.objects if o.name.startswith(tag+'   /   Rammed berm'))
    skirt=next(o for o in scene.objects if o.name.startswith(tag+'   /   displaced spoil'))
    for ob in (bank,skirt):
        assert np.array_equal(np.asarray(ob.matrix_world),np.eye(4))
        mesh=ob.data
        assert mesh.materials[0]==soil.data.materials[0]
        for channel in ('disturbance','reflectance'):
            assert len(mesh.attributes[channel].data)==len(mesh.vertices)
        refs=np.empty(len(mesh.loops),dtype='i')
        mesh.loops.foreach_get('edge_index',refs)
        edges=np.empty((len(mesh.edges),2),dtype='i')
        mesh.edges.foreach_get('vertices',edges.ravel())
        boundary=edges[np.bincount(refs,minlength=len(edges))==1]
        coords=np.empty((len(mesh.vertices),3),dtype='f')
        mesh.vertices.foreach_get('co',coords.ravel())
        a,b=coords[boundary].transpose(1,0,2)
        maximum=-1e6
        exposed=0
        for t in np.linspace(0.,1.,9):
            for x,y,z in a+(b-a)*t:
                eye=(x,y,160.)
                ok,p,n,face=soil.ray_cast(eye,down)
                assert ok
                support=p.z
                if ob==skirt:
                    ok,p,n,face=bank.ray_cast(eye,down)
                    if ok:
                        support=max(support,p.z)
                gap=float(z-support)
                if gap>maximum:
                    maximum=gap
                    peak=[round(float(c),4) for c in (x,y,z)]
                exposed+=int(gap>0)
        result=dict(segments=len(boundary),samples=len(boundary)*9,positive=exposed,
                    highest_gap_m=round(maximum,6),at_xyz=peak)
        report['edges'][ob.name]=result
        print(ob.name,result,flush=True)
    if tag=='S0':
        continue
    pad=next(o for o in scene.objects if o.name.startswith(tag+'  /  Sintered courses'))
    legs,offset,height=(6,10.6,.153) if tag=='S1' else (4,5.942*1.93,.161)
    gaps=[]
    missed=0
    for k in range(legs):
        angle=2*np.pi*k/legs
        for r in (.36,.841,1.222):
            for u in np.arange(24)*np.pi/12:
                hit,p,n,face=pad.ray_cast((offset*np.cos(angle)+r*np.cos(u),
                                           offset*np.sin(angle)+r*np.sin(u),1.),down)
                if hit:
                    gaps.append(height-p.z)
                else:
                    missed+=1
    report['bearing'][tag]=dict(samples=len(gaps)+missed,missing=missed,highest_gap_m=round(max(gaps),6),
                                lowest_gap_m=round(min(gaps),6),positive=sum(g>0 for g in gaps))
    print(tag,report['bearing'][tag],flush=True)
out=root/os.getenv('REPORT','Review/V14/Berms.json')
out.write_text(json.dumps(report,indent=2),encoding='utf8')
assert all(r['missing']==0 for r in report['bearing'].values()), 'No supporting face below foot'
assert all(r['positive']==0 for d in ('edges','bearing') for r in report[d].values()), 'Inspect exposed contacts'
