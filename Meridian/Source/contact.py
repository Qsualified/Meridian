"""End of the geology pass. Trace real foundation footprints on the final DEM."""
import json
import math
from collections import defaultdict
from random import Random

cv=Random(780712)
reflectance=soil.data.attributes["reflectance"].data
scene=bpy.context.scene
ground_systems=bpy.data.collections["02   /   SURFACE SYSTEMS"]
pending=[]
# The pads are batched by material. A box and its several hundred neighbours
# may occupy the same datablock. Recover the separate feet from mesh edges.
for obj in ground_systems.all_objects:
    if obj.type!='MESH' or obj.hide_render:
        continue
    geom=obj.data
    if not len(geom.vertices) or not geom.materials or geom.materials[0].name.startswith(("Mature regolith","Impact breccia","EV · Disturbed fill")):
        continue
    bounds=np.asarray([obj.matrix_world@Vector(a) for a in obj.bound_box])
    west,south,base=bounds.min(axis=0)
    east,north,top=bounds.max(axis=0)
    if top<-76. or base>175:
        continue
    if base>.124 and -248<west and east<193 and -151<south and north<216:
        continue
    co=np.empty((len(geom.vertices),3),dtype='f4')
    geom.vertices.foreach_get('co',co.ravel())
    transform=np.asarray(obj.matrix_world)
    co=co@transform[:3,:3].T+transform[:3,3]
    edges=np.empty((len(geom.edges),2),dtype='i4')
    geom.edges.foreach_get("vertices",edges.ravel())
    labels=np.arange(len(co),dtype='i4')
    i,j=edges.T
    while True:
        a,b=labels[i],labels[j]
        unequal=a!=b
        if not np.any(unequal):
            break
        a,b=a[unequal],b[unequal]
        np.minimum.at(labels,np.maximum(a,b),np.minimum(a,b))
        labels=labels[labels]
    order=labels.argsort()
    stops=np.flatnonzero(np.diff(labels[order]))+1
    first=np.r_[0,stops]
    last=np.r_[stops,len(co)]
    points=co[order]
    low=np.minimum.reduceat(points,first,axis=0)
    high=np.maximum.reduceat(points,first,axis=0)
    size=high-low
    pick=(size[:,2]>.083)&(size[:,:2].min(axis=1)>.068)&(high[:,2]>-76.)
    pick&=(size[:,:2].max(axis=1)<48)&(low[:,2]<98.)
    # Ground outside the cut may lie far above zero at the same XY.
    pick&=~((low[:,2]>.156)&(low[:,0]>-249)&(high[:,0]<188)&
            (low[:,1]>-150)&(high[:,1]<222))
    for k in np.flatnonzero(pick):
        q=points[first[k]:last[k]]
        foot=q[q[:,2]<=low[k,2]+min(.061,size[k,2]*.22),:2]
        if len(foot)<3:
            continue
        lo=foot.min(axis=0)
        hi=foot.max(axis=0)
        length,width=sorted(map(float,hi-lo),reverse=True)
        if width<.082 or length>41 or length>width*11.4:
            continue
        cx,cy=(hi+lo)*.5
        if abs(cx+6)<2 and -18.3<cy<-11:
            continue
        # A lower plate cast into the terrain must reach the physical surface.
        bed=ground_at(cx,cy).z
        if low[k,2]>bed+.066 or high[k,2]<bed+.056:
            continue
        pending.append((length*width,cx,cy,width,length,low[k,2],foot.copy()))

def convex_foot(pts):
    pts=sorted(set(map(tuple,pts)))
    boundary=[]
    for sequence in (pts,pts[::-1]):
        side=[]
        for p in sequence:
            while len(side)>1:
                a,b=side[-2:]
                if (b[0]-a[0])*(p[1]-b[1])>(b[1]-a[1])*(p[0]-b[0])+.000001:
                    break
                side.pop()
            side.append(p)
        boundary+=side[:-1]
    return boundary

banks=defaultdict(list)
vertices=[]
faces=[]
albedos=[]
packing=[]
gravel=[]
placements=[]
for _,cx,cy,width,length,bottom,foot in sorted(pending,key=lambda entry:-entry[0]):
    key=(math.floor(cx),math.floor(cy))
    if any(math.hypot(px-cx,py-cy)<r for px,py,r in banks[key]):
        continue
    hull=convex_foot(foot)
    if len(hull)<3:
        continue
    radius=.459*width
    for i in range(math.floor(cx-radius),math.floor(cx+radius)+1):
        for j in range(math.floor(cy-radius),math.floor(cy+radius)+1):
            banks[i,j].append((cx,cy,radius))
    near=abs(cx)<14 and -47<cy<41
    apron=min(1.62,.182+.17*width+.081*length)*cv.uniform(.68,1.17)
    if near:
        apron*=.63
    height=min(apron*.239,.073+width*.035)*cv.uniform(.73,1.21)
    if near:
        height=min(.063,height)
    thick=Vector((cx,cy))
    rim=[Vector(p) for p in hull]
    samples=[]
    for i,a in enumerate(rim):
        b=rim[(i+1)%len(rim)]
        d=b-a
        count=math.ceil(d.length/(.046 if near else min(.977,.211+.072*length)))
        if len(rim)<9:
            count=max(3,count)
        normal=Vector((d.y,-d.x)).normalized()
        for j in range(count):
            p=a.lerp(b,j/count)
            ray=(p-thick).normalized()
            v=ray if not j else (.43*ray+normal).normalized()
            samples.append((p,v))
    phase=cv.uniform(-math.pi,math.pi)
    base=len(vertices)
    for j,(p,v) in enumerate(samples):
        t=tau*j/len(samples)
        packing_force=.648+.192*cos(3*t+phase)+.191*sin(t+phase)+.107*cos(6*t)+cv.uniform(-.13,.12)
        spread=apron*(packing_force+cv.uniform(.069,.411))
        crest=height*(packing_force+.092+cv.uniform(-.13,.193))
        ok,bed,normal,face=soil.ray_cast((p.x,p.y,1100),(0,0,-1))
        assert ok
        anchor=reflectance[soil.data.polygons[face].vertices[0]].value
        settled=max(0,bottom-bed.z)
        # A ragged fillet at the foot, followed by a short compressed berm
        # and a feathered edge sunk back into the original height field.
        for k,(u,lift,tint,density) in enumerate([(-.146,.41,.72,.82),(.031,.848,.86,.913),
                (.286,.997,1.191,.32),(.69,.354,1.064,.58),(1.034,-.593,.981,.18)]):
            offset=u*spread*cv.uniform(.893,1.102)
            pos=p+v*float(offset)
            g=ground_at(pos.x,pos.y)
            rise=lift*crest*cv.uniform(.763,1.14)
            if k<3:
                rise+=settled*max(0,1-u*1.713)
            if k==4:
                rise=min(-.031,rise)
            q=g.z+rise
            vertices.append((pos.x,pos.y,q))
            albedos.append(min(.189,max(.039,anchor*tint*cv.uniform(.811,1.149))))
            packing.append(density*cv.uniform(.627,1.021))
            if k==2 and cv.random()<(.254 if near else .147):
                size=min(.154,apron*.109)*cv.uniform(.13,1.143)
                spot=p+v*spread*cv.uniform(.44,1.217)
                gravel.append((spot.x,spot.y,phase+t+cv.uniform(-.389,.383),size,
                               size*cv.uniform(.431,1.026),size*cv.uniform(.438,.917)))
        a=base+j*5
        b=base+((j+1)%len(samples))*5
        faces.extend((a+k,a+k+1,b+k+1,b+k) for k in range(4))
    placements.append([round(float(v),3) for v in (cx,cy,width,length)])
# Keep the same origin, material and metric texture scale as the native field.
new=bpy.data.meshes.new("Foundation stripping / local fill")
new.from_pydata(vertices,[],faces)
new.materials.append(soil.data.materials[0])
new.attributes.new('reflectance','FLOAT','POINT').data.foreach_set("value",np.asarray(albedos,dtype='f4'))
new.attributes.new('disturbance','FLOAT','POINT').data.foreach_set("value",np.asarray(packing,dtype='f4'))
new.polygons.foreach_set("use_smooth",np.ones(len(faces),dtype=bool))
G.objects.link(bpy.data.objects.new(new.name,new))
outcrops("Excavated fragments • bearing pads",gravel)
scene['Foundation trace • XY and spans']=json.dumps(placements,separators=(',',':'))
print("FOUNDATIONS",len(placements),"of",len(pending),"candidates,",len(vertices),"vertices",flush=True)
