"""H9. Spread blanket tension between taped gores, end stays and rows of fasteners."""
import math
import numpy as np
from mathutils.kdtree import KDTree
scene=bpy.context.scene
layer=collection('97   /   H9 blanket restraints')
origin=next(o for o in scene.objects if o.name.startswith('H9   /   Surface configuration'))
rng=random.Random(3157)
# The shield is held under tension. Preserve the small woven scratches
# but make the long, pressed creases the principal source of reflections.
metal=bpy.data.materials['OPS  /  Gold MLI / exposed face']
graph=metal.node_tree
graph.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.328
for node in graph.nodes:
    if node.type=='BUMP':
        if node.inputs['Distance'].default_value>.015:
            node.inputs['Distance'].default_value=.0027
            node.inputs['Strength'].default_value=.134
        else:
            node.inputs['Strength'].default_value*=.61
    elif node.type=='MAP_RANGE' and .12<node.inputs['To Min'].default_value<.16:
        node.inputs['To Min'].default_value=.298
        node.inputs['To Max'].default_value=.448
    elif node.type=='VALTORGB':
        low,high=node.color_ramp.elements
        low.color=(.269,.113,.028,1)
        high.color=(.768,.456,.162,1)
        low.position=.181
        high.position=.796

binding=Part()
for name,width,height in (('H9  /  Insulation blankets',43,109),('H9  /  Floating blanket',53,97)):
    cover=next(o for o in scene.objects if o.name.startswith(name))
    upper=width==53
    if not upper:
        # The D2 and H9 descent stages share an original. Give H9 its
        # own sheet geometry without changing the parked D2 article.
        cover.data=cover.data.copy()
    mesh=cover.data
    coords=np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',coords.ravel())
    starts=np.empty(len(mesh.polygons),'i')
    total=np.empty_like(starts)
    indices=np.empty(len(mesh.loops),'i')
    mesh.loops.foreach_get('vertex_index',indices)
    mesh.polygons.foreach_get('loop_start',starts)
    mesh.polygons.foreach_get('loop_total',total)
    # The original strips have (width-1)*(height-1) quads. Smaller
    # neighbouring grids are repairs and lip bindings, not extra gores.
    delta=indices[starts+2]-indices[starts]
    regular=(total==4)&(delta==width+1)&(indices[starts+1]==indices[starts]+1)
    parts=np.flatnonzero(np.diff(np.pad(regular,(1,1)).astype('i'))).reshape(-1,2)
    offsets=[indices[starts[a]] for a,b in parts if b-a==(width-1)*(height-1)]
    assert len(offsets)==12,offsets
    delta=np.zeros_like(coords)
    grid=np.zeros(len(coords),bool)
    original=KDTree(12*width*height)
    u=np.linspace(0,1,width)[None,:]
    v=np.linspace(0,1,height)[:,None]
    factory=(22,70) if upper else (4,28,54,83,104)
    for panel,first in enumerate(offsets):
        last=first+width*height
        sheet=coords[first:last].reshape((height,width,3))
        grid[first:last]=True
        for index in range(first,last):
            original.insert(coords[index],index)
        x,y,z=np.moveaxis(sheet,-1,0)
        if upper:
            dist=np.hypot(x,y)
            direction=np.stack((x/dist,y/dist,z*0),axis=2)
            bare=np.full_like(dist,4.326)
            scale=1.
        else:
            a=round((math.atan2(y.mean(),x.mean())-pi/4)/(pi/2))*pi/2+pi/4
            d=np.array([cos(a),sin(a),0.])
            direction=np.broadcast_to(d,sheet.shape)
            dist=x*d[0]+y*d[1]
            side=y*d[0]-x*d[1]
            body=1.877+np.sqrt(np.maximum(0,1.114**2*(1-((z-3.082)/1.308)**2)-side**2))
            bare=np.maximum(body+.101,2.89+.158*v-.14*np.sin(pi*v))
            scale=1.93
        hem=np.minimum(1,np.minimum(u,1-u)*10.8)
        tension=hem*np.minimum(1,np.minimum(v,1-v)*27.3)
        anchor=np.zeros_like(dist)
        fold=.011+.009*np.sin(3.26*u+panel)*np.sin(8.13*v+panel*.67)
        # Knife folds leaving each buttonhole widen and fade towards the
        # middle of the sheet. The adjacent return has a shorter travel.
        for j,k in enumerate(factory):
            if upper:
                tension*=np.clip((abs(v-k/(height-1))-.021)*37,0,1)
            for side0 in (u,1-u):
                pin=k/(height-1)
                anchor+=np.exp(-((v-pin)/.028)**2-(side0/.157)**2)
                for sign in (-1,1):
                    slope=rng.uniform(.103,.287)*sign
                    width0=.0095+.016*side0
                    d=(v-pin-slope*side0*(1-.125*side0))/width0
                    falloff=np.maximum(0,1-side0/rng.uniform(.523,.986))**1.33
                    crease=np.exp(-1.17*d*d)-.384*np.exp(-.821*(d-1.42)**2)
                    fold+=rng.uniform(.012,.034)*crease*falloff
        # Soft longitudinal puckers follow the tape. Shorter pressure
        # ridges branch near stitches, without hard triangular highlights.
        for j in range(11):
            theta=rng.uniform(-.25,.32)
            f=v-j*.104-theta*(u-.5)-.026*np.sin(4.914*u+panel+.592*j)
            delta_v=f/rng.uniform(.021,.074)
            rise=np.exp(-delta_v**2)-.48*np.exp(-.774*(delta_v+1.38)**2)
            fold+=rise*rng.uniform(-.013,.021)*np.sin(4.7*u+.54*panel+.47*j)
        warp=3.1*np.sin(7.382*v+panel)+1.7*np.sin(9.7*u+panel*1.29)
        fold+=.0052*np.sin(44.3*u+warp)*np.sin(22.7*v-5.4*u+panel)
        fold+=.0028*np.sin(73.1*v+1.41*warp+23.2*u+panel)
        fitted=bare+(fold-.024*anchor)/scale
        push=(fitted-dist)*tension*(.965 if upper else .947)
        delta[first:last]=(direction*push[:,:,None]).reshape(-1,3)
        new=sheet+direction*push[:,:,None]
        # Narrow pinned tapes with a genuine return lip. The two ends
        # cross into the welded seam, and the pressed strip follows the foil.
        for row in ([11,46,82] if upper else [4,54,104]):
            if (row+panel)%3 and row not in (46,54):
                continue
            tape=[]
            for h in range(width):
                r=V(direction[row,h])
                point=cover.matrix_local@V(new[row,h])
                tangent=V(new[row+1,h]-new[row-1,h]).normalized()
                tape.extend([point+.002*r-.029*tangent,point+.006*r-.023*tangent,
                             point+.007*r+.021*tangent,point+.003*r+.029*tangent])
            faces=[(k,k+4,k+5,k+1) for k in range(len(tape)-4) if k%4!=3]
            binding.add(tape,faces,brass if row in (54,46) or panel%3 else heated)
            for i in (1,width-2):
                r=V(direction[row,i])
                pt=tape[4*i+1]
                binding.tube(pt-.051*r,pt+.018*r,.041,steel_blue,12)
                binding.tube(pt+.01*r,pt+.034*r,.023,brushed,6)
    # Repairs were sewn over the previous surface. Move their shared stitch
    # positions with the new fold rather than leaving the thread in mid-air.
    original.balance()
    allowance=.032 if upper else .027
    for i in np.flatnonzero(~grid):
        _,near,distance=original.find(coords[i])
        if distance<allowance:
            delta[i]=delta[near]
    mesh.vertices.foreach_set('co',(coords+delta).ravel())
    smooth_flags=np.empty(len(mesh.polygons),dtype=bool)
    mesh.polygons.foreach_get('use_smooth',smooth_flags)
    smooth_flags[regular]=True
    mesh.polygons.foreach_set('use_smooth',smooth_flags)
    mesh.update()
    print('Pressure blankets',name,len(offsets),'panels, peak change in local m',
          round(float(np.max(abs(delta))),5),flush=True)
binding.build('H9   /   blanket cinches and pressure buttons')
