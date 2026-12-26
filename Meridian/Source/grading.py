"""Finish the truck entrance and clear the fresh rockfall from the two extension roads."""
import bpy
import json
import numpy as np
scene=bpy.context.scene
bpy.context.view_layer.update()
# The S1 ramp is formed in harbor.paving before the thermal joints receive
# loose material. Do not lower the pavers independently of their deposits.

# The radial ejecta use three five-sided rings and two end vertices.
# Move intact stones to the shoulder and seat them to the local DEM again.
soil=next(o for o in scene.objects if o.name.startswith('Lunar highlands'))
talus=scene.objects['Rockfall tongues / radial ejecta']
assert np.array_equal(np.asarray(talus.matrix_world),np.eye(4))
co=np.empty((len(talus.data.vertices),3),dtype='f4')
talus.data.vertices.foreach_get('co',co.ravel())
blocks=co.reshape(-1,17,3)
xy=blocks[:,:,:2].mean(1)
moved=0
for road in json.loads(scene['Haul roads'])[-2:]:
    xy_road=np.asarray(road)
    for a,b in zip(xy_road,xy_road[1:]):
        along=b-a
        t=np.clip((xy-a)@along/(along@along),0,1)
        normal=xy-a-t[:,None]*along
        distances=np.linalg.norm(normal,axis=1)
        for j in np.flatnonzero(distances<3.31):
            shift=normal[j]*(5.5/distances[j]-1)
            old_xy=xy[j].copy()
            xy[j]+=shift
            old=soil.ray_cast((*old_xy,1800),(0,0,-1))
            new=soil.ray_cast((*xy[j],1800),(0,0,-1))
            assert old[0] and new[0]
            blocks[j]+=(*shift,new[1].z-old[1].z)
            moved+=1
talus.data.vertices.foreach_set('co',co.ravel())
talus.data.update()
print('Graded S1, shoulder clasts',moved,flush=True)
