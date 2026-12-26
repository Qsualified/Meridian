"""Regional scarp belts and actual disturbed surface left by the rover."""
import bpy
import numpy as np
from math import sin,cos,tau
from mathutils import Vector

soil=next(o for o in bpy.data.objects if o.name.startswith('Lunar highlands'))
mesh=soil.data
xyz=np.empty((len(mesh.vertices),3),dtype=np.float32)
mesh.vertices.foreach_get("co",xyz.ravel())
x,y,z=xyz.T
tone=np.empty(len(mesh.vertices),dtype=np.float32)
mesh.attributes["reflectance"].data.foreach_get("value",tone)
pressed=np.empty_like(tone)
mesh.attributes['disturbance'].data.foreach_get('value',pressed)
rng=np.random.default_rng(71102)

# The rover corrected its heading twice before parking. Move the original
# cleat relief, not just its colour. Lock the last contact patches in place.
for side in (-1,1):
    axle=-6+1.1*side
    ii=np.flatnonzero((abs(x-axle)<.912)&(y<-16.42)&(y>-36.6))
    u,v=x[ii]-axle,y[ii]
    fade=np.clip(np.minimum((-16.42-v)*.72,(v+36.6)*.37),0,1)
    shift=fade*np.interp(v,[-36.6,-31.6,-28.3,-25.3,-22.8,-20.2,-18,-16.42],
                       [0,-.151,-.146,.092,.174,.021,-.117,0])
    slip=fade*np.interp(v,[-36.6,-29,-24.2,-21.5,-18.9,-16.42],[0,.06,.132,.014,-.112,0])
    blend=np.maximum(0,1-(u/.912)**2)**2
    x[ii]+=blend*(shift+slip*.29*side)
    # Old wheel lip exposed on the outside of the second turn.
    skid=u-side*(.305+slip*1.11)-.024*np.sin(3.5*v)
    smear=np.exp(-((v+24.19)/2.86)**2)+.662*np.exp(-((v+18.45)/1.19)**2)
    grit=rng.uniform(-1,1,len(v))
    cut=np.exp(-(skid/.093)**2)*smear
    spine=np.exp(-((skid-.12*side)/.059)**2)*smear
    z[ii]+=spine*(.016+.009*grit)-cut*(.012+.004*grit)
    under=fade*pressed[ii]
    yield_strength=np.interp(v,[-36.6,-31,-27.4,-25.8,-24,-22.89,-20.2,-19.6,-18,-16.42],
                              [.53,.36,.94,.57,.96,.22,.97,.83,.24,.62])
    z[ii]+=under*((.592-yield_strength)*.028+.0047*grit)
    tone[ii]*=np.clip(1+spine*.16-cut*.27+under*(.19-yield_strength*.382+grit*.124),.50,1.24)
    pressed[ii]=np.clip(pressed[ii]*(.53+yield_strength*.672)+cut*.47,0,1)
# Fractures in the northern wall of the basin. Sections of each scarp sit
# proud and the crest is cut by impact bowls with breached, uneven rims.
ix=np.flatnonzero((y>857)&(y<2520)&(abs(x)<1970))
u,v,h=x[ix],y[ix],z[ix]
edge=np.clip(np.minimum.reduce([(v-857)/52,(2520-v)/177,(1970-abs(u))/176]),0,1)
breaks=np.zeros_like(h)
stain=np.zeros_like(h)
faults=[(-675,1168,468,54,-.256,17),(-173,1037,274,48,.36,15),
        (236,1191,492,82,-.17,29),(571,1056,349,47,.11,19),
        (848,1290,288,86,.55,27),(137,1540,598,127,-.33,36),
        (-547,1516,286,78,-.16,31),(-84,1881,641,98,.254,43),
        (996,1639,624,126,-.216,32),(-1054,1367,455,109,-.54,48)]
for i,(a,b,length,width,angle,height) in enumerate(faults):
    t=((u-a)*cos(angle)+(v-b)*sin(angle))/length
    w=(-(u-a)*sin(angle)+(v-b)*cos(angle))/width
    w+=.138*np.sin(11.2*t+i)+.071*np.sin(33.1*t-.42*i)+.047*np.sin(62.9*t)
    span=np.clip(1.19-abs(t)**2,0,1)
    rubble=.683+.181*np.sin(25*t+i)+.097*np.sin(77*t-w)+.097*np.sin(97*t+3*w)
    crest=np.maximum(0,1-np.abs(w)*np.where(w<0,3.64,.898))
    exposed=span*crest*rubble
    foot=span*np.exp(-((w+.49)/.23)**2)
    breaks+=height*(exposed-.16*foot)
    stain+=.36*exposed-.152*foot
for i,(a,b,r,wear) in enumerate([(-351,973,55,.69),(-136,1118,83,.71),
    (47,958,30,.94),(148,1056,64,.694),(303,987,28,.67),(321,1013,14,.92),
    (418,1151,78,.931),(602,965,39,.84),(736,1081,58,.71),(-74,1467,169,.633),
    (-790,1220,138,.731),(1022,1538,152,.772),(152,1874,261,.671),(750,1249,121,.73)]):
    pick=np.flatnonzero((abs(u-a)<1.74*r)&(abs(v-b)<1.74*r))
    dx,dy=(u[pick]-a)/r,(v[pick]-b)/r
    theta=np.arctan2(dy,dx)
    rim=.039*np.sin(5*theta+.2*i)+.026*np.cos(8*theta-i)+.017*np.sin(21*theta)
    d=np.hypot(dx,dy)*(1+rim)
    depth=np.minimum(.233,np.maximum(0,1-d*d)*.379)
    lip=np.exp(-((d-.987)/.137)**2)*(.073+.029*np.sin(2*theta-i)+.021*np.cos(13*theta))
    apron=np.exp(-((d-1.184)/.251)**2)*(.022+.014*np.cos(25*theta))
    breaks[pick]+=((lip+apron)-depth)*r*wear
    stain[pick]+=wear*(2.9*lip+.89*apron-.232*depth)
z[ix]+=breaks*edge
tone[ix]*=np.clip(1+stain*edge,.639,1.45)
mesh.vertices.foreach_set("co",xyz.ravel())
mesh.attributes['reflectance'].data.foreach_set('value',tone)
mesh.attributes['disturbance'].data.foreach_set('value',pressed)
mesh.update()
bpy.context.view_layer.update()
del xyz,x,y,z,tone,pressed

# Generate small rockfalls, angular delaminated slabs and tilted outcrops.
# Vertices at the foot of each block independently follow measured relief.
G=bpy.data.collections.new("GEO / Block fields and cutter debris")
bpy.context.scene.collection.children.link(G)
breccia=bpy.data.materials["Impact breccia | angular clasts"]
def ground_at(x,y):
    ok,p,n,face=soil.ray_cast((x,y,1800),(0,0,-1))
    assert ok
    return p
def outcrops(name,sites):
    vv,ff,tones=[],[],[]
    for cx,cy,angle,length,width,height in sites:
        p=ground_at(cx,cy)
        step=Vector((cos(angle),sin(angle),0))
        cross=Vector((-sin(angle),cos(angle),0))
        base=len(vv)
        # Paired bedding planes with a broken corner and a cleaved front.
        n=int(rng.integers(5,9))
        spin=rng.uniform(0,tau)
        cut=rng.uniform(-.476,.286)
        lean=rng.uniform(-.195,.163)
        colour=rng.uniform(.044,.146)
        jitter=rng.uniform(.751,1.14,n)
        for j in range(n):
            a=spin+tau*(j+rng.uniform(-.147,.147))/n
            along=cos(a)*jitter[j]
            across=sin(a)*jitter[j]
            d=step*(length*along)+cross*(width*across)
            bed=ground_at(cx+d.x,cy+d.y) if length>1.9 else p+d
            crown=height*(.837+cut*along+.14*across+rng.uniform(-.096,.096))
            level=p.z+crown
            vv.extend([(bed.x,bed.y,min(bed.z-height*.74,level-height*.53)),
                       (bed.x,bed.y,level-height*rng.uniform(.23,.39)),
                       (cx+.761*d.x+lean*length,cy+.763*d.y,level)])
            tones.extend([colour*.713,colour*rng.uniform(.776,1.11),colour*rng.uniform(.882,1.297)])
        for j in range(n):
            a,b=base+3*j,base+3*((j+1)%n)
            ff.extend([(a,b,b+1),(a,b+1,a+1),(a+1,b+1,b+2),(a+1,b+2,a+2)])
        ff.append(tuple(base+3*k+2 for k in range(n)))
        ff.append(tuple(base+3*k for k in reversed(range(n))))
    m=bpy.data.meshes.new(name)
    m.from_pydata(vv,[],ff)
    m.materials.append(breccia)
    m.attributes.new('reflectance','FLOAT','POINT').data.foreach_set('value',np.asarray(tones,dtype=np.float32))
    obj=bpy.data.objects.new(name,m)
    G.objects.link(obj)
    print(name,len(sites),flush=True)

# Clustered talus. Retain the fracture silhouettes of returned lunar samples
# while decimating them to a scale appropriate to each field. True contact
# points are on the final displaced soil mesh, with variable embedment.
from mathutils import Euler
from math import pi
rng=np.random.default_rng(71105)
rock_lods={}
for sample in ('60639-0','67016-2','70017-8','78236-0'):
    original=bpy.data.objects['A3D   /   '+sample]
    copy=original.copy()
    G.objects.link(copy)
    dec=copy.modifiers.new('Talus silhouette','DECIMATE')
    dec.use_collapse_triangulate=True
    for resolution in (146,482):
        dec.ratio=resolution/len(copy.data.polygons)
        bpy.context.view_layer.update()
        evaluated=copy.evaluated_get(bpy.context.evaluated_depsgraph_get())
        sub=evaluated.to_mesh()
        v=np.empty((len(sub.vertices),3),dtype=np.float32)
        sub.vertices.foreach_get("co",v.ravel())
        f=np.empty((len(sub.loop_triangles),3),dtype=np.int32)
        sub.loop_triangles.foreach_get("vertices",f.ravel())
        v-=v.mean(axis=0)
        v/=np.max(np.abs(v),axis=0)
        v=v[:,[2,0,1]]
        # The vertices are centered on the material, not the scene origin.
        rock_lods[sample,resolution]=(v,f)
        evaluated.to_mesh_clear()
    bpy.data.objects.remove(copy,do_unlink=True)
def fallen_blocks(name,sites):
    points=[]
    faces=[]
    values=[]
    before=0
    for x0,y0,bearing,length,width,height in sites:
        point=ground_at(x0,y0)
        sample=('60639-0','67016-2','70017-8','78236-0')[rng.integers(4)]
        level=482 if length>6.4 else 146
        template,tris=rock_lods[sample,level]
        angles=Euler((rng.uniform(-1.36,1.36),rng.uniform(-.81,.81),bearing))
        v=(template*np.asarray([length,width,height]))@np.asarray(angles.to_matrix()).T
        v[:,2]-=np.quantile(v[:,2],rng.uniform(.27,.557))
        v+=np.array(point)
        points.append(v)
        values.append(rng.uniform(.048,.139)*rng.uniform(.84,1.16,len(v)))
        faces.append(tris+before)
        before+=len(v)
    vv=np.concatenate(points).astype('f4')
    ff=np.concatenate(faces).astype('i4')
    m=bpy.data.meshes.new(name)
    m.vertices.add(len(vv))
    m.vertices.foreach_set("co",vv.ravel())
    m.loops.add(ff.size)
    m.loops.foreach_set("vertex_index",ff.ravel())
    m.polygons.add(len(ff))
    m.polygons.foreach_set("loop_start",np.arange(0,ff.size,3,dtype='i4'))
    m.polygons.foreach_set('use_smooth',np.ones(len(ff),dtype=bool))
    m.update(calc_edges=True)
    m.materials.append(breccia)
    m.attributes.new('reflectance','FLOAT','POINT').data.foreach_set('value',np.concatenate(values).astype('f4'))
    G.objects.link(bpy.data.objects.new(name,m))
    print(name,len(sites),len(ff),flush=True)

fields=[]
for a,b,length,width,angle,height in faults:
    for j in range(12):
        dx=rng.uniform(-.8,.8)*length
        dy=rng.uniform(-.21,.04)*width
        cx=a+dx*cos(angle)-dy*sin(angle)
        cy=b+dx*sin(angle)+dy*cos(angle)
        for k in range(17):
            radius=.44+rng.uniform(.087,.93)**2*height*.557
            fields.append((cx+rng.normal(0,.083*length),cy+rng.normal(-width*.302,.386*width),
                       angle+rng.uniform(-.57,.57),radius,radius*rng.uniform(.362,.993),radius*rng.uniform(.472,1.27)))
fallen_blocks("Northern escarpment / jointed breccia",fields)
fields=[]
for a,b,l,w in [(122,891,46,27),(239,956,49,27),(18,902,99,33),(475,882,102,76),
                (-37,865,39,17),(-222,835,89,19),(51,717,28,11),(329,797,51,21),
                (-267,-870,57,114),(328,-801,29,67),(342,-605,63,44)]:
    for j in range(81):
        radius=.119+4.39*rng.random()**3.7
        fields.append((a+rng.uniform(-l,l),b+rng.uniform(-w,w),rng.uniform(-1,1),radius,.52*radius,.623*radius))
fallen_blocks("Colluvial fans / angular fragments",fields)
# Small spalls and coarser wheel spoil at the outside of each steering bend.
fields=[]
for cx,cy,spread,length in [(-7.47,-21.3,.131,1.36),(-5.391,-24.66,.143,1.74),
       (-6.572,-22.441,.156,1.45),(-4.49,-19.611,.168,1.825),
       (-7.627,-19.43,.232,1.495),(-2.982,-9.286,.227,.931)]:
    for j in range(81):
        size=rng.uniform(.034,.99)**3*.045+.004
        fields.append((cx+rng.normal(0,spread),cy+rng.normal(0,length),
              rng.uniform(-pi,pi),size,size*rng.uniform(.4,.99),size*rng.uniform(.331,.721)))
fallen_blocks("Steering cuts / dislodged clods",fields)
fields=[]
for x0,y0,size,extent in [(-7.56,-21.6,.023,.74),(-4.53,-19.93,.026,.572),
                           (-5.36,-23.21,.022,.591),(-7.53,-26.18,.037,.761),
                           (-2.79,-8.48,.018,.57),(-1.969,-9.189,.016,.318)]:
    for j in range(89):
        r=.002+size*rng.random()**2
        fields.append((x0+rng.normal(0,.053),y0+rng.normal(0,extent),rng.uniform(-1.71,1.54),r,r*.791,r*.813))
outcrops("Fragments / broken track lips",fields)
