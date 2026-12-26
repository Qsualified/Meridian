"""Boot-height surfaces around the locks and layered shielding on both cores."""
import numpy as np
import bmesh
scene=bpy.context.scene
layer=collection("89   /   Aprons and inhabited shells")
origin=group("H01   /   worn perimeter and service fittings",(0,0,0))
rng=random.Random(990173)
rock_rng=np.random.default_rng(58713)
ground=next(o for o in scene.objects if o.name.startswith('Lunar highlands'))
bpy.context.view_layer.update()
# Preserve each rock's footprint and colour family. Intersect cleavage planes
# along a radial mesh, sink impact pits into faces, and add exposed glass veins.
bm=bmesh.new()
bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1)
bm.verts.index_update()
rays=np.array([v.co[:] for v in bm.verts])
triangles=np.array([[v.index for v in f.verts] for f in bm.faces],dtype='i')
bm.free()
for name in ('Exposed fragments','Rubble fields'):
    mesh=bpy.data.objects[name].data
    xyz=np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',xyz.ravel())
    tone=np.empty(len(xyz),'f')
    mesh.attributes['reflectance'].data.foreach_get('value',tone)
    faces=np.empty((len(mesh.polygons),3),'i')
    mesh.loops.foreach_get('vertex_index',faces.ravel())
    blocks=xyz.reshape(-1,42,3)
    mid=blocks.mean(axis=1)
    size=np.ptp(blocks,axis=1)
    affected=((mid[:,0]+9)**2/17**2+(mid[:,1]+2)**2/13**2<1)&(size[:,0]>.195)
    keep=np.flatnonzero(~affected)
    points=[blocks[keep].reshape(-1,3)]
    tones=[tone.reshape(-1,42)[keep].ravel()]
    local=faces.reshape(-1,80,3)[keep]-42*keep[:,None,None]
    indices=[(local+42*np.arange(len(keep))[:,None,None]).reshape(-1,3)]
    offset=len(points[0])
    for k in np.flatnonzero(affected):
        x,y,z=mid[k]
        ok,foot,normal,_=ground.ray_cast((x,y,50),-Z)
        assert ok
        scale=size[k]*.554
        # Broad flat shears, finer spalls and a broken lip on the leading face.
        planes=np.vstack((np.eye(3),-np.eye(3),rock_rng.normal(size=(6,3))))
        planes+=rock_rng.normal(0,.237,planes.shape)
        planes/=np.linalg.norm(planes,axis=1)[:,None]
        planes/=rock_rng.uniform(.68,1.21,(len(planes),1))
        pts=rays/(rays@planes.T).max(axis=1)[:,None]
        vein=pts@rock_rng.normal(size=3)
        grain=rock_rng.normal(0,.0152,len(pts))+.034*np.sin(4.44*vein)+.014*np.cos(15*pts[:,0]+9*pts[:,2])
        for j in range(13):
            center=pts[rng.randrange(len(pts))]
            d=np.linalg.norm(pts-center,axis=1)/rng.uniform(.062,.233)
            grain-=rng.uniform(.038,.164)*np.exp(-1.4*d*d)-.019*np.exp(-((d-1.13)/.31)**2)
        pts*=1+grain[:,None]
        pts[:,0]+=rng.uniform(-.47,.39)*pts[:,2]
        angle=rng.uniform(-pi,pi)
        pts=(pts*scale)@np.array([[cos(angle),sin(angle),0],[-sin(angle),cos(angle),0],[0,0,1]])
        pts+=np.array([x,y,foot.z+scale[2]*rng.uniform(-.17,.194)])
        shade=tone[42*k:42*k+42].mean()*(1+1.127*grain+.635*np.exp(-((vein-.281)/.086)**2))
        points.append(pts)
        tones.append(shade)
        indices.append(triangles+offset)
        offset+=len(pts)
    xyz=np.concatenate(points).astype('f')
    faces=np.concatenate(indices).astype('i')
    mesh.attributes.remove(mesh.attributes['reflectance'])
    mesh.clear_geometry()
    mesh.vertices.add(len(xyz))
    mesh.vertices.foreach_set('co',xyz.ravel())
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set('vertex_index',faces.ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype='i'))
    mesh.update(calc_edges=True)
    attr=mesh.attributes.new('reflectance','FLOAT','POINT')
    attr.data.foreach_set('value',np.concatenate(tones).astype('f'))
    print('Near breccia',name,int(affected.sum()),'surfaces',len(faces),flush=True)
    del points,indices,tones

# Dust flung sideways by the treads has less reach on the sheltered inboard
# shoulder. Place the toe of each small pile on the existing displaced grade.
toe=Part()
for x,y,reach,extent in [(-14,1.43,1.124,3.55),(0,-4.885,1.029,3.697),(-7.1,-14,.286,5.79),(-4.9,-14,.286,5.79)]:
    for side in (-1,1):
        for i in range(181):
            py=y+extent*rng.uniform(-.6,.6)
            dx=rng.expovariate(5.4 if y==-14 else 1.97)
            px=x+side*(reach+dx)+.053*sin(5.16*py+side)
            ok,p,n,_=ground.ray_cast((px,py,10),-Z)
            assert ok
            r=(.014+rng.random()**3*(.054 if y==-14 else .095))*(1+.332*sin(py*4.19))
            chip(toe,p,r,rng.choice((regolith,clast,berm,regolith,charcoal)))
        if y==-14:
            for center in (y-1.7,y+1.7):
                for i in range(93):
                    distance=rng.uniform(-.578,.578)
                    px=x+side*(.225+rng.uniform(0,.112)+.035*sin(24*distance))
                    ok,p,n,_=ground.ray_cast((px,center+distance,10),-Z)
                    assert ok
                    chip(toe,p,.016+rng.random()*.045,rng.choice((regolith,shoulder,berm)))
toe.build("LT04 and lock porches   /   disturbed pebbles")
# Fixed-height passes from the deposition head. Mix a broken seam and a
# narrower inside edge into the existing aggregate bump in world metres.
for material in list(bpy.data.materials):
    if not material.name.endswith(('sintered arch','Reduced regolith facing','Kiln-cut aggregate',
                                    'Laser vitrified crust','Ilmenite fibre aggregate','Porous basalt fill')):
        continue
    tree=material.node_tree
    bs=tree.nodes['Principled BSDF']
    link=tree.links.new
    source=next(n for n in tree.nodes if n.type=='NEW_GEOMETRY')
    noise=tree.nodes.new('ShaderNodeTexNoise')
    noise.location=(-931,911)
    noise.inputs['Scale'].default_value=1.81
    noise.inputs['Detail'].default_value=4.2
    noise.inputs['Roughness'].default_value=.669
    link(source.outputs['Position'],noise.inputs[0])
    offset=tree.nodes.new('ShaderNodeVectorMath')
    offset.operation='SCALE'
    offset.location=(-634,833)
    offset.inputs['Scale'].default_value=.102
    link(noise.outputs[0],offset.inputs[0])
    uv=tree.nodes.new('ShaderNodeVectorMath')
    uv.operation='ADD'
    uv.location=(-409,823)
    link(offset.outputs[0],uv.inputs[0])
    link(source.outputs['Position'],uv.inputs[1])
    passline=tree.nodes.new('ShaderNodeTexWave')
    passline.wave_type='BANDS'
    passline.bands_direction='Z'
    passline.location=(-131,861)
    passline.inputs['Scale'].default_value=2.834 if 'arch' in material.name else 2.016
    link(uv.outputs[0],passline.inputs[0])
    edge=tree.nodes.new('ShaderNodeValToRGB')
    edge.location=(92,816)
    edge.color_ramp.elements[0].position=.022
    edge.color_ramp.elements[0].color=(.51,.479,.442,1)
    edge.color_ramp.elements[1].position=.326
    edge.color_ramp.elements[1].color=(1.016,1.012,1.019,1)
    link(passline.outputs[0],edge.inputs[0])
    mix=tree.nodes.new('ShaderNodeMixRGB')
    mix.location=(656,716)
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.523
    link(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(edge.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs['Base Color'])
    lip=tree.nodes.new('ShaderNodeBump')
    lip.location=(667,449)
    lip.inputs['Strength'].default_value=.427
    lip.inputs['Distance'].default_value=.023
    link(edge.outputs[0],lip.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket,lip.inputs['Normal'])
    link(lip.outputs['Normal'],bs.inputs['Normal'])
    print('Sinter courses',material.name)

# Removable jackets on both independent service corridors: dirt is graded
# from their own undersides; the undulation stops at each end binding.
for i,(xa,xb,y,z) in enumerate([(-36.6,-16.08,9,3.66),(34,15.47,24,3.13)]):
    ob=bpy.data.objects['Isolated stub | beta cloth, installed'+('.001' if i else '')]
    shroud=ob.data.materials[0].copy()
    shroud.name=('H01' if not i else 'L02')+'   /   return jacket with electrostatic fines'
    ob.data.materials[0]=shroud
    tree=shroud.node_tree
    link=tree.links.new
    bs=tree.nodes['Principled BSDF']
    geo=next(n for n in tree.nodes if n.type=='NEW_GEOMETRY')
    world=tree.nodes.new('ShaderNodeSeparateXYZ')
    world.location=(-632,1043)
    link(geo.outputs['Position'],world.inputs[0])
    speckle=tree.nodes.new('ShaderNodeTexNoise')
    speckle.location=(-665,801)
    speckle.inputs['Scale'].default_value=3.241
    speckle.inputs['Detail'].default_value=5.26
    speckle.inputs['Roughness'].default_value=.697
    link(geo.outputs['Position'],speckle.inputs[0])
    broken=tree.nodes.new('ShaderNodeMath')
    broken.location=(-311,965)
    broken.operation='MULTIPLY_ADD'
    link(speckle.outputs[0],broken.inputs[0])
    broken.inputs[1].default_value=2.03
    link(world.outputs['Z'],broken.inputs[2])
    lower=tree.nodes.new('ShaderNodeMapRange')
    lower.location=(-43,967)
    lower.interpolation_type='SMOOTHERSTEP'
    link(broken.outputs[0],lower.inputs[0])
    lower.inputs[1].default_value=z+1.46
    lower.inputs[2].default_value=z-.293
    lower.inputs[3].default_value=.014
    lower.inputs[4].default_value=.926
    stain=tree.nodes.new('ShaderNodeMixRGB')
    stain.location=(668,649)
    stain.blend_type='MULTIPLY'
    link(lower.outputs[0],stain.inputs[0])
    link(bs.inputs['Base Color'].links[0].from_socket,stain.inputs[1])
    stain.inputs[2].default_value=(.225,.215,.209,1)
    link(stain.outputs[0],bs.inputs['Base Color'])
    jacket=Part()
    start=V((xa,y,z))
    step=(xb-xa)/10
    axis=X*(1 if step>0 else -1)
    for k in range(10):
        p=start+X*step*k
        length=abs(step)
        profile=[(.089,1.338),(.103,1.37),(.175,1.369),(.198,1.361)]
        amplitude=.020+.004*sin(k*1.773+i)
        profile+=[(.199+(length-.404)*t/19,1.39+amplitude*sin(t*pi/19)+.004*sin(1.21*t+k)) for t in range(20)]
        profile+=[(length-.199,1.363),(length-.11,1.368),(length-.09,1.34)]
        jacket.lathe(p,axis,profile,shroud,80,.033)
        for t in (.15,length-.15):
            jacket.loop(p+axis*t,X,1.374,.019,sleeve,48)
        for j in range(4):
            if i==1 and j==1:
                # The folded crown replaces this buried longitudinal tie.
                continue
            angle=pi*(.118+.5*j)+.041*(k%2)
            radial=Y*cos(angle)+Z*sin(angle)
            path=[p+axis*t+radial*(r+.018) for t,r in profile[1:-1]]
            jacket.cable(path,.0255,sleeve if j!=1 else fabric,7)
        for j in range(12):
            d=Y*cos(j*tau/12)+Z*sin(j*tau/12)
            q=p+1.407*d
            jacket.tube(q-.023*d,q+.044*d,.046,brushed,6)
            if j in (1,5,8):
                jacket.box(q+.028*d,(.231,.156,.098),steel_blue,.019,frame(d,X))
                jacket.tube(q+.058*d,q+.121*d,.051,brushed,6)
        if k in (1,4,7,9):
            p+=axis*.339
            band_radius=1.483 if i==1 else 1.459
            jacket.lathe(p,axis,[(-.064,1.375),(-.043,band_radius),(.032,band_radius),(.054,1.379)],titanium,60)
            q=p-1.444*Y
            jacket.box(q,(.196,.186,.433),graphite,.026)
            for t in (-1,1):
                jacket.tube(q+t*.138*Z,q+t*.138*Z-Y*.144,.058,brushed,6)
            jacket.box(q-Y*.111,(.187,.035,.086),sulphur if k==4 else aged,.007)
    jacket.build(('H01' if not i else 'L02')+'   /   jacket laps and vacuum ties')
# M03 southern riser clamps, purge manifolds and maintenance walk brackets.
plant=Part()
for x in (-7.519,-5.04,-.047,2.52,5.04):
    p=V((x,18.164,7.232))
    for sgn in (-1,1):
        q=p+.934*sgn*X
        plant.box(q+Z*1.016,(.101,.217,5.434),titanium,.012)
        for z in (-1.23,-.09,1.094,2.267,3.376):
            v=q+Z*z
            plant.box(v+.13*Y,(.197,.435,.147),steel_blue,.016)
            plant.tube(v-.101*Y,v-.169*Y,.051,alu,6)
    if x in (-7.519,-.047,5.04):
        plant.box(p+.158*Y,(1.556,.544,1.674),navy,.069)
        plant.box(p-.127*Y,(1.451,.095,1.585),aged,.03)
        for j in (-1,1):
            q=p+X*.343*j-.169*Y+.18*Z
            plant.tube(q,q-Y*.106,.304,steel_blue,28)
            plant.loop(q-.103*Y,Y,.209,.044,brushed,28)
            plant.bolts(q-.103*Y,-Y,.263,10,.024,titanium)
            plant.tube(q-.107*Y,q-.118*Y,.182,gasket,24)
            plant.tube(q-.112*Y,q-.395*Y,.124,sleeve,18)
            plant.cable([q-Y*.306,q-Y*.482-.018*Z,q-.555*Y-.079*Z,
                         q-.587*Y-.179*Z,q-.587*Y-.978*Z,q-.43*Y-1.228*Z,
                         q+.182*Y-1.436*Z],.112,brushed,12)
            plant.tube(q-.587*Y-.766*Z,q-.587*Y-.613*Z,.16,sulphur if j==1 else redoxide,14)
        plant.box(p-.186*Y+.625*Z,(.732,.031,.131),graphite,.008)
        mark('N2    /    PURGE',p-.205*Y+.626*Z,-Y,.078,white)
for j in range(12):
    q=V((-8.542+j*1.542,17.219,11.108))
    plant.bar(q+Y*1.21-Z*1.247,q,.116,.194,titanium,.018)
    plant.box(q,(.324,.369,.188),steel_blue,.019)
    plant.tube(q-.164*Y,q-.233*Y,.084,alu,8)
plant.build('M03   /   pressure equalisation and bolted walk support')

# Work up both ends of the D01 spring line. A continuous gasket seats the
# tie plates; pairs of sampling risers follow the end buttresses down to grade.
profile=[(50.16,-.974),(48.24,10.86),(47.19,15.16),(45.23,27.23),(43.11,34.68),
         (38.64,43.79),(31.22,51.38),(20.65,57.6),(10.14,60.07),(5.19,60.85)]
for face,y in [(-1,240.71),(1,333.41)]:
    ties=Part()
    out=Y*face
    for side in (-1,1):
        span=[V((-76.4+side*w,y,h)) for w,h in profile]
        for j,(a,b) in enumerate(zip(span,span[1:])):
            v=(b-a).normalized()
            d=Y.cross(v)*side
            p,q=a-.532*d,b-.532*d
            ties.bar(p,q,.716,.227,steel_blue,.041,out)
            ties.bar(p+out*.124,q+out*.124,.271,.158,titanium,.032,out)
            if j:
                anchor=p+.145*out
                ties.bar(anchor-v*.653,anchor+v*.631,.919,.259,aged,.051,out)
                for along in (-.428,.402):
                    for across in (-.302,.313):
                        k=anchor+v*along+d*across
                        ties.tube(k+.113*out,k+.211*out,.109,steel_blue,6)
            if j<5:
                for k in range(3):
                    u=p.lerp(q,(k+.386)/3)
                    ties.bar(u-.31*d,u+1.492*d,.194,.319,graphite,.033,out)
                    ties.tube(u+.296*d,u+.296*d+.347*out,.119,brushed,8)
        for i in range(2):
            path=[q+(.752+i*.407)*side*X+out*.17 for q in span[:6]]
            path.extend([span[5]+out*.134,span[5]-.51*X*side-1.567*out])
            ties.cable(path,.188 if i else .134,aged if i else navy,12)
            for a,b in zip(path,path[1:6]):
                d=(b-a).normalized()
                k=a.lerp(b,.463)
                ties.tube(k-.132*d,k+.143*d,.23 if i else .178,steel_blue,12)
                ties.tube(k-.053*d,k+.049*d,.236 if i else .182,redoxide if i else alu,12)
    ties.build('D01   /   shield segments, axial ties and sample return')
bpy.context.view_layer.update()
