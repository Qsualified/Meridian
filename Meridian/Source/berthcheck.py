"""Check the swept S1 slot, physical scale, pad contacts and finite shadow throw."""
from pathlib import Path
import os, json, math, bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/os.getenv("DEST","Meridian.blend")))
s=bpy.context.scene
cam=s.camera
s.frame_set(273)
deps=bpy.context.evaluated_depsgraph_get()
data=cam.animation_data
curves=data.action.layers[0].strips[0].channelbag(data.action_slot).fcurves
xyz=sorted([c for c in curves if c.data_path=='location'],key=lambda f:f.array_index)
frames=np.linspace(206,334,128*8+1)
positions=np.array([[fc.evaluate(float(f)) for fc in xyz] for f in frames])
half_step=np.linalg.norm(np.diff(positions,axis=0),axis=1).max()*.5
report={}
meshes=['M50   /   304L','M50   /   six landing','M50   /   seven cold','M50   /   RCS',
        'M50   /   pressure locks','K-1   /   triangulated','K-1   /   hinged','K-1   /   vacuum jackets',
        'M50   /   weld surveys','M50   /   regenerator','K-1   /   flying leads','K-1   /   transfer bottle',
        'K-1   /   red obstruction lamp', 'K-1   /   stairs', 'S1   /   LT-17 drawbar', 'LT-17   /   ']
candidates=[o for o in deps.objects if o.type in {'MESH','FONT','CURVE'} and not o.hide_render
            and (o.name.startswith(tuple(meshes)) or
                 (o.parent and o.parent.name.startswith(('M50   /   Arrivals','K-1   /   ','S1   /   LT-17'))))]
for prefix in meshes:
    assert any(o.name.startswith(prefix) for o in candidates),prefix
for ob in candidates:
    mesh=ob.to_mesh()
    mesh.transform(ob.matrix_world)
    if not mesh.polygons:
        ob.to_mesh_clear()
        continue
    tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
    distances=[tree.find_nearest(p)[3] for p in positions]
    i=int(np.argmin(distances))
    report[ob.name]=dict(timestamp_frame=frames[i],eye=positions[i].round(4).tolist(),
                         distance_m=round(distances[i],4),lower_bound_m=round(distances[i]-half_step,4),
                         closest_surface_m=[round(v,4) for v in tree.find_nearest(positions[i])[0]])
    print(ob.name,frames[i],report[ob.name]['lower_bound_m'],flush=True)
    ob.to_mesh_clear()
    del tree
assert min(m['lower_bound_m'] for m in report.values())>.55
center=next(o for o in s.objects if o.name.startswith("M50   /   Arrivals")).matrix_world.translation.copy()
s1=next(o for o in deps.objects if o.name.startswith("S1  /  Sintered"))
gaps=[]
for leg in range(6):
    a=leg*math.tau/6
    foot=center+10.6*Vector((math.cos(a),math.sin(a),0))
    points=[]
    for k in range(16):
        b=k*math.tau/16
        p=foot+1.226*Vector((math.cos(b),math.sin(b),0))
        hit,q,n,f=s1.ray_cast(s1.matrix_world.inverted()@(p+Vector((0,0,1))), (0,0,-1))
        if hit:
            points.append(round(p.z-.027-(s1.matrix_world@q).z,5))
    gaps.append((len(points),min(points),max(points)))
    assert len(points)==16 and max(points)<=0
sun=s.objects['Sol']
direction=(sun.matrix_world.to_quaternion()@Vector((0,0,-1))).normalized()
# Measure from the actual pad datum and hull vertices, including the tip.
hull=next(o for o in s.objects if o.name.startswith('M50   /   304L hull'))
verts=np.empty((len(hull.data.vertices),3),'f')
hull.data.vertices.foreach_get('co',verts.ravel())
height=float(verts[:,2].max())
ring=verts[np.abs(verts[:,2]-13.469)<.0001,:2]
diameter=2*float(np.median(np.linalg.norm(ring,axis=1)))
assert 70<=height<=85 and 8<=diameter<=9
tip=center+Vector((0,0,height))
lamp=next(o for o in s.objects if o.name.startswith('K-1   /   red obstruction'))
tower_top=max((lamp.matrix_world@v.co).z for v in lamp.data.vertices)-center.z
assert height<=tower_top<height+8, (height,tower_top)
anim=bpy.data.materials['OPS  /  K-1   /   occulting red beacon'].node_tree.animation_data
curves=anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves
pulse=next(c for c in curves if 'inputs[1]' in c.data_path)
energy=np.array([pulse.evaluate(i) for i in range(1,3601)])
assert np.ptp(energy)>900 and np.max(np.abs(energy[126:]-energy[:-126]))<.1
report['scale_and_beacon']=dict(height_m=round(height,3),barrel_diameter_m=round(diameter,3),
                                tower_m=round(tower_top,3),period_s=126/s.render.fps,
                                camera_emission_range=[float(energy.min()),float(energy.max())])
print('Scale',report['scale_and_beacon'],flush=True)
ok,hit,n,idx,ob,m=s.ray_cast(deps,tip+.23*direction,direction,distance=500)
assert ok
throw=math.hypot(hit.x-tip.x,hit.y-tip.y)
report['shadow']=dict(origin=list(tip),sun_elevation_deg=round(math.degrees(math.asin(-direction.z)),3),
                      flat_ground_m=round(height*math.hypot(direction.x,direction.y)/-direction.z,3),
                      length_to_first_hit_m=round(throw,3),first_hit=ob.name,point=list(hit))
report['feet_sample_count_min_max_m']=gaps
report['interval']=[206,334]
report['substeps']=8
report['max_half_step_m']=float(half_step)
print('S1 feet',gaps,'shadow',report['shadow'])
(root/os.getenv('REPORT','Review/V14/Berth.json')).write_text(json.dumps(report,indent=2),encoding='utf8')
