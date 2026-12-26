"""Weathered outcrops on the *final* displaced basin wall. Units are metres."""
from pathlib import Path
import math
import numpy as np
import bpy
from math import cos,sin,pi
rng=np.random.default_rng(124539)
# Keep existing silhouettes and placed blocks seated on the base mesh.
# A measured non-colour albedo field crosses bedding and fine material.
source=bpy.data.images.load(str(Path(__file__).parent/'maps'/'TaurusReflectance.png'))
source.colorspace_settings.name='Non-Color'
pixels=np.empty(1280*1280*4,'f')
source.pixels.foreach_get(pixels)
data=pixels.reshape(1280,1280,4)[:,:,0].copy()-.50
bpy.data.images.remove(source)
del pixels
terrain=soil.data
coords=np.empty((len(terrain.vertices),3),'f')
terrain.vertices.foreach_get('co',coords.ravel())
x,y,z=coords.T
near=(x>303)&(x<560)&(y<-465)&(y>-772)
far=((y>812)&(y<4520)&(abs(x)<4690))|((x<-835)&(x>-4170)&(y>61)&(y<1350))
far|=(x>649)&(x<2150)&(y>-938)&(y<1270)
focus=np.flatnonzero(near|(far&(z>22)))
u,v,h=coords[focus].T.copy()
local=near[focus]
del x,y,z,coords,far,near
normals=np.empty((len(terrain.vertices),3),'f')
terrain.vertices.foreach_get('normal',normals.ravel())
slope=normals[focus,2]
del normals
tone=np.empty(len(terrain.vertices),'f')
terrain.attributes['reflectance'].data.foreach_get('value',tone)
for start in range(0,len(focus),80000):
    ix=slice(start,start+80000)
    x,y,t=u[ix],v[ix],h[ix]
    # Project along the slope. Changes in grain size follow local wall
    # relief so the stains of a higher ledge spill down the next face.
    scale=np.where(local[ix],.587,4.53)
    sx=(.707*x+.707*y+.93*t)/scale
    sy=(.707*y-.707*x-.38*t)/scale
    fine=data[np.int32(sy+911)%1280,np.int32(sx+517)%1280]
    coarse=data[np.int32(.31*sy+.13*sx+214)%1280,np.int32(.33*sx-.1*sy+361)%1280]
    lip=np.clip((.96-slope[ix])/.43,0,1)
    protected=np.clip((t-21)/47,0,1)
    protected=np.where(local[ix],np.clip((x-303)/75,0,1)*np.clip((-y-465)/43,0,1),protected)
    ragged=np.tanh(6.7*fine+8.17*coarse)
    broken=np.tanh(5.97*fine-1.34*coarse)
    gain=(.176+.243*lip)*ragged+.227*broken+.032*lip
    tone[focus[ix]]*=1+protected*gain
terrain.attributes['reflectance'].data.foreach_set('value',tone)
print('Scarps / extended reflectance',len(focus),np.percentile(tone[focus],[1,50,99]).round(4),flush=True)
del tone,data,focus,u,v,h,local,slope
terrain.update()
bpy.context.view_layer.update()

# Centres and dimensions enclose the actual crest runs. Use the measured
# downhill vector, including reversals along the contact with a side valley.
belts=[(-2960,1133,583,289,44,62),(-2365,1195,518,269,51,68),
       (-1899,1438,486,273,37,51),(-1358,1673,329,651,39,52),
       (-1025,561,248,284,18,28),(-713,1392,543,413,20,31),
       (143,1108,431,212,17,29),(627,1042,309,157,21,42),
       (1285,2581,583,727,52,42),(1882,3043,670,594,61,56),
       (2884,3329,956,598,75,63),(3728,3306,764,614,79,54),
       (2354,1788,635,362,41,49),(907,-282,183,602,21,43)]
verts,triangles,tones=[],[],[]
tongues=[]
eroded_faces=[]
erosion=np.random.default_rng(73261)
for centre_x,centre_y,width,depth,span,limit in belts:
    count=0
    for ex,ey in rng.uniform(-1,1,(limit*9,2)):
        x=centre_x+width*ex
        y=centre_y+depth*ey
        ok,p,n,face=soil.ray_cast((x,y,1800),(0,0,-1))
        assert ok
        if p.z<30 or n.z>.905 or n.z<.203:
            continue
        heading=math.atan2(n.y,n.x)+rng.uniform(-.29,.29)
        dx,dy=cos(heading),sin(heading)
        length=span*rng.uniform(.472,1.736)
        breadth=length*rng.uniform(.27,.59)
        rise=breadth*rng.uniform(.42,1.05)
        lean=rng.uniform(-.23,.29)
        position=rng.uniform(-.536,.557)
        joint=rng.uniform(.136,.512)
        segments=int(rng.integers(9,19))
        shade=rng.uniform(.069,.145)
        base=len(verts)
        # Thin cap through a friable foot. The front plane breaks along
        # offset joints. Every terminal row keys into the actual bedrock.
        rows=[(-1.1,-.154,.78),(-.68,.161,.96),(-.32,.561,1.04),(.074,.79,1.083),
              (.291,.716,1.22),(.329,.536,.821),(.302,.481,.621),(.435,.323,.93),
              (.568,.14,.86),(1.11,-.11,.73)]
        # Upper basin seen behind S1. Keep the measured crest, then key
        # shallower, irregular scarps into it. Intermediate rows drape onto
        # the relief so a long triangle cannot bridge two separate ravines.
        weathered=(-3020<x<-756 and 126<y<2090)
        if weathered:
            rise*=.47
            joint*=.48
            segments=segments*2+3
            rows=[(-1.1,-.11,.86),(-.91,.018,.9),(-.72,.112,.94),(-.52,.184,.98),
                  (-.31,.413,1.),(-.19,.481,1.04),(-.054,.578,1.08),(.064,.59,1.04),
                  (.147,.68,1.09),(.226,.64,1.12),(.272,.54,.94),(.333,.389,.77),
                  (.43,.331,.88),(.51,.18,.92),(.65,.138,.97),(.87,.024,.94),(1.16,-.09,.87)]
            eroded_faces.append((len(triangles),len(triangles)+segments*(len(rows)-1)*2))
            phase=erosion.uniform(0,2*pi)
            variation=erosion.uniform(.052,.179)
        for i in range(segments+1):
            t=2*i/segments-1
            shear=joint if t>position else 0
            shift=rng.uniform(-.102,.102)+shear+lean*t
            factor=max(0,1-t*t)**.48
            if weathered:
                shear=joint*.5*(1+math.tanh(5*(t-position)))
                shift=.31*shift+.69*(shear+lean*t+.105*sin(6.1*t+phase))
                fracture=.794+.151*sin(6.4*t+phase)+.105*cos(11.2*t-phase)+.136*(fracture-.83)
            fracture=rng.uniform(.71,1.17)
            if abs(t-position)<1.23/segments:
                fracture*=.829 if weathered else .542
            for j,(fraction,elevation,albedo) in enumerate(rows):
                f=fraction+shift
                s=t+rng.uniform(-.316,.316)/segments
                a=x+dy*length*s+dx*breadth*f
                b=y-dx*length*s+dy*breadth*f
                bed=ground_at(a,b).z
                height=elevation*rise*factor*fracture
                if weathered:
                    weather=sin(8.2*t+4.8*f+phase)*cos(3.8*t-4.6*f)+.47*sin(16*t+f)
                    height+=rise*factor*(weather*variation+erosion.uniform(-.044,.044))
                # Broad portion follows the slope. Cap facets retain a
                # less inclined cleavage, partly embedded at the rear.
                level=bed+.31*factor*(p.z-bed-.39*breadth*f)
                if weathered:
                    level=bed+np.clip(.088*factor*(p.z-bed-.33*breadth*f),-1.24,1.39)
                if i in (0,segments) or j in (0,len(rows)-1):
                    level=bed-.231*rise-.673
                verts.append((a,b,level+height-.023*rise))
                tones.append(shade*albedo*rng.uniform(.773,1.156))
                if i and j:
                    l=len(verts)-1
                    k=l-len(rows)
                    triangles.extend(((k-1,l-1,l),(k-1,l,k)))
        # Released blocks settle preferentially below the weakest joint.
        for _ in range(rng.integers(3,12)):
            down=breadth*rng.uniform(.72,3.18)
            lateral=length*(position+rng.normal(0,.168+down/(12*length)))
            size=length*(.038+.169*rng.random()**2.41)
            tongues.append((x+dx*down+dy*lateral,y+dy*down-dx*lateral,
                            heading+rng.uniform(.37,2.41),size,size*rng.uniform(.39,.96),size*rng.uniform(.36,.91)))
        count+=1
        if count==limit:
            break
m=bpy.data.meshes.new('Basement / jointed crown and breached strata')
m.from_pydata(verts,[],triangles)
smooth_mask=np.zeros(len(triangles),dtype=bool)
for first,last in eroded_faces:
    smooth_mask[first:last]=True
m.polygons.foreach_set('use_smooth',smooth_mask)
m.materials.append(breccia)
m.attributes.new('reflectance','FLOAT','POINT').data.foreach_set('value',np.asarray(tones,dtype='f4'))
G.objects.link(bpy.data.objects.new(m.name,m))
print('Strata',len(verts),len(triangles),'facets',flush=True)
outcrops('Chutes / fragments deposited below ruptures',tongues)

# The close east ridge shows a small loose fraction, chips collecting
# below the largest blocks and secondary impact lobes. Stay off the pads.
fallen,spall=[],[]
for cx,cy,rx,ry,reach,az in [
        (507,-479,9,7,18,2.71),(503,-495,26,13,26,1.29),
        (530,-514,29,18,43,.91),(519,-556,41,27,59,1.09),
        (491,-642,64,29,71,.46),(378,-713,34,47,51,1.41),
        (350,-637,21,28,38,-.26),(370,-547,23,32,42,-.71),
        (321,-710,11,51,17,-1.41)]:
    for k in range(7):
        angle=az+rng.uniform(-.91,.91)
        u,v=cx+rng.uniform(-rx,rx),cy+rng.uniform(-ry,ry)
        front=rng.uniform(.43,1.91)
        width=rng.uniform(.39,2.21)
        for i in range(78):
            t=rng.random()**1.73
            lateral=rng.normal(0,width*(1.1+2.1*t))
            a=u+cos(angle)*t*reach-sin(angle)*lateral
            b=v+sin(angle)*t*reach+cos(angle)*lateral
            if (a-482)**2+(b+427)**2<27**2 or (a-458)**2+(b+467)**2<18**2 or b>-461 or a<303:
                continue
            r=(.065+front*rng.random()**3.83)*(1-.47*t)
            target=fallen if r>.491 else spall
            target.append((a,b,rng.uniform(-pi,pi),r,r*rng.uniform(.35,.81),r*rng.uniform(.33,.71)))
# Short debris trains below the two fresh benches. Use the measured rock
# profiles, with spalls progressively buried farther down the slope.
for cx,cy,heading in [(481,-512,-1.014),(493,-538,-1.65),(506,-593,-1.38),(484,-624,-.5)]:
    for _ in range(31):
        u=rng.uniform(-9,9)
        x=cx+u
        y=cy+.64*u+rng.normal(0,3.5)
        r=.28+1.76*rng.random()**2
        fallen.append((x,y,heading+rng.uniform(-1.1,1.1),r,r*rng.uniform(.47,.93),r*rng.uniform(.39,.83)))
        for _ in range(6):
            run=r*rng.uniform(.85,3.45)
            bearing=heading+rng.uniform(-.74,.74)
            radius=.034+.32*r*rng.random()**2
            spall.append((x+cos(bearing)*run,y+sin(bearing)*run,bearing,radius,.72*radius,.55*radius))
fallen_blocks('East rim / secondary trains on the lee slope',fallen)
outcrops('East rim / fines shed from larger clasts',spall)
