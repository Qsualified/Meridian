"""Check actual evaluated animation against the rendered scene geometry."""
from pathlib import Path
import bpy, numpy as np, json, os
from mathutils.bvhtree import BVHTree
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/os.getenv("DEST","Meridian.blend")))
s=bpy.context.scene
cam=s.camera
terra=next(o for o in s.objects if o.name.startswith("Terra   /"))
assert len(bpy.data.cameras)==60 and all(lens.clip_end==500000 for lens in bpy.data.cameras)
assert s.render.threads_mode=="AUTO" and not s.cycles.denoising_use_gpu
assert abs(terra.location.length-384400)<.1
assert np.allclose(tuple(terra.scale),(6378.137,6378.137,6356.752),rtol=1e-6)
centers=np.array([tuple(terra.location),np.array(tuple(terra.location))*1000])
earth_motion=[]
earth_composition=[]
mirror=next(ob for ob in s.objects if ob.name.startswith('M03 | Mirror cell'))
mirror_angles=[]
positions=[]
quats=[]
gain=[]
sun_frames=[]
sun=Vector((-.602,-.799,.36)).normalized()
for i in range(1,3601):
    s.frame_set(i)
    positions.append(tuple(cam.matrix_world.translation))
    quats.append(tuple(cam.matrix_world.to_quaternion()))
    mirror_angles.append(mirror.rotation_axis_angle[0])
    # Compare both distances on the same ideal sensor, before lens effects.
    v=(centers-positions[-1])@np.array(cam.matrix_world.to_3x3())
    if v[1,2]<0:
        px=-1280*cam.data.lens/cam.data.sensor_width*v[:,:2]/v[:,2:3]
        # Tangents to the scaled ellipsoid's circumscribed sphere. Include
        # edge magnification in this ideal, pre-distortion top margin.
        if abs(px[0,0])<=640 and (i<=240 or i>=3220):
            f=1280*cam.data.lens/cam.data.sensor_width
            elevation=np.arctan2(v[0,1],-v[0,2])
            half=np.arcsin(terra.scale.x/np.hypot(v[0,1],v[0,2]))
            margin=360-f*np.tan(elevation+half)
            earth_composition.append([i,round(float(640+px[0,0]),2),
                  round(float(360-px[0,1]),2),round(float(margin),2)])
        if abs(px[1,0])<=640 and abs(px[1,1])<=360:
            earth_motion.append((i,float(np.linalg.norm(px[0]-px[1]))))
    d=cam.matrix_world.to_quaternion().inverted()@sun
    if d.z<0 and abs(d.x)<-d.z*18/cam.data.lens and abs(d.y)<-d.z*10.125/cam.data.lens:
        sun_frames.append(i)
    gain.append(s.view_settings.exposure)
print("Evaluated",len(positions),flush=True)
pos=np.asarray(positions)
rot=np.asarray(quats)
# All calculations use evaluated Blender transforms. Normalise before atan2:
# the tiny single precision quaternion norm error otherwise resembles jitter.
rot/=np.linalg.norm(rot,axis=1,keepdims=True)
w,x,y,z=rot.T
yaw=np.degrees(np.unwrap(np.arctan2(-2*(x*z+w*y),-2*(y*z-w*x))))
pitch=np.degrees(np.arcsin(np.clip(2*(x*x+y*y)-1,-1,1)))
bank=np.degrees(np.arctan2(2*(x*z-w*y),2*(y*z+w*x)))
angle_tracks=np.stack((yaw,pitch,bank),axis=1)
axis_rate=np.diff(angle_tracks,axis=0)*60
velocity=np.diff(pos,axis=0)*60
steps=np.linalg.norm(velocity,axis=1)/60
angular=np.degrees(2*np.arccos(np.minimum(1.,np.abs(np.sum(rot[1:]*rot[:-1],axis=1)))))
omega=angular*60
acceleration=np.linalg.norm(np.diff(velocity,axis=0)*60,axis=1)
motion_segments=[]
for begin,end,label in [(0,10,"I  /  Arrival"),(10,19,"II  /  Approach"),
        (19,34,"III  /  Cabin"),(34,48,"IV  /  East traverse"),(48,60,"V  /  Return"),
        (20.28,22.35,"Visor bench"),(22.1,24.1,"Sample cell"),(24.23,26.27,"Control"),
        (27.6,31.64,"High bay"),(31.64,34,"Egress")]:
    a=round(begin*60)
    b=min(3599,round(end*60))
    seg=steps[a:b]
    rates=np.abs(axis_rate[a:b]).max(axis=0)
    motion_segments.append(dict(name=label,first_frame=a+1,last_pose=b+1,
        distance_m=round(float(seg.sum()),4),min_mps=round(60*float(seg.min()),4),
        max_mps=round(60*float(seg.max()),4),mean_mps=round(60*float(seg.mean()),4),
        peak_abs_bank_deg=round(float(np.max(np.abs(bank[a:b+1]))),5),
        peak_axis_rate_deg_s=dict(zip(('heading','pitch','roll'),rates.round(5).tolist())),
        max_rotation_deg_s=round(float(omega[a:b].max()),5),
        max_acceleration_mps2=round(float(acceleration[a:b-1].max()),4)))
routes=json.loads(s["Transfer waypoints"])
routes_at=[]
for index,route in enumerate(routes):
    curve=np.array(route)
    for a,b in zip(curve,curve[1:]):
        routes_at.extend(np.linspace(a,b,num=1+int(np.ceil(np.linalg.norm(a-b)/.105))))
survey=sorted((ob for ob in s.objects if ob.type=='CAMERA' and ob!=cam),key=lambda ob:ob.name)
limit=len(pos)+len(routes_at)
pos=np.vstack([pos,routes_at,[tuple(ob.matrix_world.translation) for ob in survey]])
clearance=np.full(len(pos),3.)
names=np.full(len(pos),"beyond 3m",dtype=object)
deps=bpy.context.evaluated_depsgraph_get()
count=0
head_extent={}
alignment={}
# Horizontal separation from the surveyed touchdown datum. Bound each
# projected triangle, not an entire batched array that spans several sites.
outboard=next(ob for ob in s.objects if ob.name.startswith("S0   /   Low saddle"))
survey_xy=np.array(outboard.matrix_world.translation)[:2]
owners={o.name:c.name for c in [s.collection,*bpy.data.collections] for o in c.objects}
separation={}
for ob in deps.objects:
    if ob.hide_render or ob.type not in {"MESH","CURVE","FONT"}:
        continue
    bounds=np.asarray([tuple(ob.matrix_world@Vector(v)) for v in ob.bound_box])
    if ob.type=='MESH':
        family=owners[ob.name]
        kind=None
        if family.startswith(('H01   /','L02   /','M03 ','71   /','72   /')):
            kind='occupied_modules'
        elif any(m.name.startswith(('EV · triple junction','EV · PV / blanket','EV · PV / ceria cover glass','EV / thin film laminate')) for m in ob.data.materials):
            kind='fixed_arrays'
        if kind and len(ob.data.loop_triangles):
            mesh=ob.data
            vertices=np.empty((len(mesh.vertices),3),dtype='f4')
            mesh.vertices.foreach_get('co',vertices.ravel())
            faces=np.empty((len(mesh.loop_triangles),3),dtype='i4')
            mesh.loop_triangles.foreach_get('vertices',faces.ravel())
            matrix=np.asarray(ob.matrix_world)
            projected=(vertices@matrix[:2,:3].T+matrix[:2,3])[faces]
            near=np.clip(survey_xy,projected.min(1),projected.max(1))
            d=np.linalg.norm(near-survey_xy,axis=1)
            if kind not in separation or d.min()<separation[kind]['metres']:
                separation[kind]=dict(metres=round(float(d.min()),3),object=ob.name,
                                      xy=near[d.argmin()].round(3).tolist())
    if ob.parent and ob.parent.name.startswith("Relay bearing "):
        pivot=ob.parent.name
        center=np.array(ob.parent.matrix_world.translation)
        radius=float(np.linalg.norm(bounds-center,axis=1).max())
        head_extent[pivot]=max(radius,head_extent.get(pivot,0))
    distances=np.linalg.norm(pos-np.clip(pos,bounds.min(axis=0),bounds.max(axis=0)),axis=1)
    travel=0
    if "Alignment travel rad" in ob:
        radius=np.linalg.norm(bounds-np.asarray(ob.matrix_world.translation),axis=1).max()
        travel=radius*ob["Alignment travel rad"]
        alignment[ob.name]=float(travel)
    indices=np.nonzero(distances<clearance+travel)[0]
    if not len(indices):
        continue
    if ob.name.startswith('Lunar highlands'):
        # Query the evaluated terrain BVH in place. Rebuilding the same
        # 8.56 million vertices in BMesh consumes several extra gigabytes.
        assert np.array_equal(np.asarray(ob.matrix_world),np.eye(4))
        count+=1
        for i in indices:
            found,near,normal,face=ob.closest_point_on_mesh(pos[i],distance=float(clearance[i]))
            if found:
                clearance[i]=float(np.linalg.norm(pos[i]-np.asarray(near)))
                names[i]=ob.name
        continue
    mesh=ob.to_mesh()
    mesh.transform(ob.matrix_world)
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(mesh)
    ob.to_mesh_clear()
    tree=BVHTree.FromBMesh(bm)
    bm.free()
    count+=1
    for i in indices:
        dist=tree.find_nearest(pos[i],float(clearance[i]+travel))[3]
        if dist is not None and dist-travel<clearance[i]:
            clearance[i]=dist-travel
            names[i]=ob.name
    del tree
# A point on a chord is within half a step of at least one sample. Subtracting
# that distance gives a conservative estimate between the sampled camera poses.
chord_bound=np.minimum(clearance[:3599],clearance[1:3600])-.5*steps
sweep={}
for bearing,radius in head_extent.items():
    center=np.array(bpy.data.objects[bearing].matrix_world.translation)
    sweep[bearing]=round(float(np.linalg.norm(pos-center,axis=1).min())-radius,4)
cameras=[{"camera":c.name,"clearance_m":round(float(clearance[limit+i]),4),"nearest":names[limit+i]} for i,c in enumerate(survey)]
cross=int(3600+np.argmin(clearance[3600:limit]))
assert max(map(abs,mirror_angles))<=mirror["Alignment travel rad"]+1e-6
result={"segments":motion_segments,"evaluated_frames":len(positions),
        "earth_distance_m":terra.location.length,
        "earth_radius_xyz_m":list(terra.scale),
        "earth_center_in_frustum":len(earth_motion),
        "earth_max_projection_shift_px":max(earth_motion,key=lambda q:q[1]),
        "alignment_rad":[min(mirror_angles),max(mirror_angles)],
        "camera_far_m":cam.data.clip_end,"cpu_threads":s.render.threads_mode,
        "chord_bound_m":round(float(chord_bound.min()),5),
        "closest_chord_start":int(chord_bound.argmin())+1,
        "min_sample_to_rotating_hardware_sphere_m":sweep,"alignment_displacement_bound_m":alignment,
        "survey_cameras":cameras,"side_routes":len(routes),"side_samples":len(routes_at),
        "min_side_m":round(float(clearance[cross]),4),
        "side_location":pos[cross].round(4).tolist(),"side_object":names[cross],"bvh_objects":count,
        "solar_disk_frames":len(sun_frames),"solar_disk_range":sun_frames[:1]+sun_frames[-1:],
        "max_rotation_frame":int(np.argmax(angular))+1,
        "length_m":float(steps.sum()),"average_mps":float(steps.sum()/60),
        "median_mps":float(np.median(steps)*60),
        "seconds_above_60_mps":float(np.count_nonzero(steps>1.)/60),
        "intervals":[[int(a),int(a+5),round(float(steps[a*60:(a+5)*60].sum()),3)] for a in range(0,60,5)],"max_speed_mps":float(60*steps.max()),
        "max_angular_deg_s":float(60*angular.max()),"max_delta_stops":float(np.abs(np.diff(gain)).max()),
        "closest":[]}
for a,b in [(1,99),(99,418),(418,511),(511,601),(601,940),(940,1141),(1141,1240),
            (1240,1368),(1368,1499),(1499,1634),(1634,1811),(1811,1940),(1940,2041),
            (2041,2148),(2148,2234),(2234,2418),(2418,2701),(2701,2881),(2881,3181),(3181,3601)]:
    k=int(clearance[a-1:b-1].argmin()+a-1)
    result["closest"].append([a,b-1,k+1,round(clearance[k],4),str(names[k])])
result["earth_top_margin_px_before_distortion"]={
    name:min((p for p in earth_composition if low<=p[0]<=high),key=lambda x:x[3])
    for name,low,high in [('arrival',1,240),('return',3220,3600)]}
result["S0_offset_xyz_m"]=list(outboard.matrix_world.translation)
result["S0_center_to_triangle_boxes_lower_bounds"]=separation
result["min_center_clearance_m"]=round(float(clearance[:3600].min()),6)
result["min_cabin_clearance_m"]=round(float(clearance[1140:2041].min()),6)
result["min_cabin_chord_m"]=round(float(chord_bound[1140:2040].min()),6)
result["trial_metres"]={str(a):round(float(steps[a-1:b-1].sum()),2)
                        for a,b in [(1,120),(393,512),(901,1020),(1141,2040),(2101,2220),(2545,2664),(2921,3040),(3481,3600)]}
import csv
output=root/os.getenv("REPORT","Review/V14/Clearance.json")
with output.with_suffix('.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(["frame","second","east_m","north_m","height_m","heading_deg","pitch_deg","roll_deg","mps",
        "heading_deg_s","pitch_deg_s","roll_deg_s","total_deg_s","exposure_ev","clearance_m_at_most_3","chord_bound_m","object"])
    for i in range(3600):
        rates=[steps[i]*60,*axis_rate[i],omega[i]] if i<3599 else ['']*5
        writer.writerow([i+1,round(i/60,6),*pos[i].round(5),*angle_tracks[i].round(6),
                         *(np.round(rates,6) if i<3599 else rates),round(gain[i],5),round(clearance[i],5),
                         round(chord_bound[i],5) if i<3599 else '',names[i]])
print(json.dumps(result,ensure_ascii=False,indent=2))
(root/os.getenv("REPORT","Review/V14/Clearance.json")).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
blocked=np.nonzero(clearance[3600:limit]<.48)[0]+3600
if len(blocked):
    obstructions={}
    for k in blocked:
        if names[k] not in obstructions or clearance[k]<obstructions[names[k]][0]:
            obstructions[names[k]]=(round(clearance[k],5),pos[k].round(3).tolist())
    print("SIDE OBSTRUCTIONS",json.dumps(obstructions))
assert all(k.interpolation=='LINEAR' for f in cam.animation_data.action.layers[0].strips[0].channelbag(cam.animation_data.action_slot).fcurves if f.data_path=='location' for k in f.keyframe_points)
assert 1.5<=float(60*steps[1140:2040].min()) and float(60*steps[1140:2040].max())<=2.5
assert np.max(np.abs(bank[1140:2041]))<=3
assert np.max(np.abs(axis_rate[1140:2040,0]))<=20
assert omega[1140:2040].max()<=20
assert min(sweep.values())>.53
assert chord_bound.min()>.32
assert clearance[:3600].min()>.38
assert result["min_side_m"]>.48
assert result["max_delta_stops"]<.12


assert min(c['clearance_m'] for c in cameras)>.16, 'Inspect survey eye placement'
