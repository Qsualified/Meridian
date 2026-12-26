"""Western thermal plant. Pick up each panel and header at its installed location."""
import numpy as np
import math
scene=bpy.context.scene
rng=random.Random(173525)
layer=collection('92   /   Western thermal circuit')
origin=group('W01   /   Clamshells and radiator harnesses',(0,0,0))
ground=next(o for o in scene.objects if o.name.startswith("Lunar highlands"))
bpy.context.view_layer.update()
panelmat=next(m for m in bpy.data.materials if m.name.endswith('FSP / white silicate emitter'))
graph=panelmat.node_tree
bs=graph.nodes['Principled BSDF']
link=graph.links.new
geo=next(n for n in graph.nodes if n.type=='NEW_GEOMETRY')
fade=graph.nodes.new('ShaderNodeMixRGB')
fade.blend_type='MULTIPLY'
fade.location=(693,916)
link(geo.outputs['Random Per Island'],fade.inputs[0])
link(bs.inputs['Base Color'].links[0].from_socket,fade.inputs[1])
fade.inputs[2].default_value=(.609,.653,.684,1)
link(fade.outputs[0],bs.inputs['Base Color'])
along=V((cos(math.radians(46)),sin(math.radians(46)),0))
for i,(x,y,count,sign,angle) in enumerate([(-608,159,10,1,22),(-554,178,11,1,14),(-505,163,9,1,24),
        (-594,112,8,-1,16),(-550,99,5,-1,26),(-507,108,4,-1,48)],2):
    pipes=Part()
    prefix='W0'+str(i)+'  /  '
    panels=next(o for o in scene.objects if o.name.startswith(prefix) and o.name.endswith('FSP / white silicate emitter'))
    cap=next(o for o in scene.objects if o.name.startswith(prefix) and o.name.endswith('oxide marker'))
    root=V((x,y,max((cap.matrix_world@p.co).z for p in cap.data.vertices)-2.14))
    a=math.radians(angle)
    rise=Z*cos(a)-along.cross(Z)*sin(a)
    normal=along.cross(rise)
    tiles=np.array([tuple(panels.matrix_world@p.co) for p in panels.data.vertices]).reshape(-1,8,3)
    for j,corners in enumerate(tiles):
        center=V(corners.mean(axis=0))
        half=np.ptp(corners@np.array(rise))*.5
        shield=center-rise*(half-.126)
        # An irradiated panel is replaced individually. The two isolation
        # bars, inspection patch and short capillary lead stay on the rails.
        for side in (-1,1):
            d=side*normal
            p=shield+d*.159
            pipes.bar(p-along*2.991,p+along*2.991,.117,.179,titanium if side>0 else steel_blue,.012,d)
            for k in (-1,1):
                q=p+k*2.87*along
                pipes.tube(q-.191*rise,q+.184*rise,.168,navy,8)
                pipes.tube(q+.095*d,q+.211*d,.092,brushed,6)
            if (j+3*i+side)%13 in (1,2):
                q=p+rise*.399+along*(1.969 if j%2 else -1.994)
                pipes.bar(q-.389*along,q+.389*along,.674,.061,sleeve,.024,d)
        if (j+2*i)%7==1:
            p=shield+along*2.88+normal*.223
            pipes.cable([p+.728*rise,p+.555*rise+.218*normal,p+.274*rise+.33*normal,
                         p+.61*normal-.16*rise,p+.41*normal-.443*rise,p-.046*normal-.656*rise],.059,gasket,8)
    for k in range(count+1):
        p=root+sign*along*k*6.58
        for face in (1,-1):
            q=p+normal*face*.875
            pipes.tube(q-.131*along,q+.139*along,.493,navy,14)
            pipes.loop(q+.106*along,along,.488,.046,titanium,16)
            pipes.tube(q+.281*rise,q+1.114*rise,.136,titanium,10)
            pipes.tube(q+.611*rise,q+.931*rise,.211,redoxide if k%5==0 else graphite,12)
            pipes.cable([q+.996*rise,q+1.215*rise,q+1.397*rise-normal*face*.124,
                         q+1.496*rise-normal*face*.319,p+1.583*rise],.126,sleeve,10)
        ok,foot,n,_=ground.ray_cast((p.x,p.y,125),-Z)
        assert ok
        pipes.tube(foot-.272*Z,foot+1.256*Z,.721,tread,16,.526)
        pipes.tube(foot+1.103*Z,foot+1.297*Z,.613,titanium,16)
        pipes.bolts(foot+1.294*Z,Z,.491,8,.067,graphite)
        if k%3==1:
            for side in (-1,1):
                pipes.bar(foot+1.261*Z,p+2.37*side*along-.181*Z,.168,.259,steel_blue,.018,Z)
        for j in range(26):
            b=rng.uniform(0,tau)
            q=foot+(X*cos(b)+Y*sin(b))*rng.uniform(.754,2.075)
            ok,r,n,_=ground.ray_cast((q.x,q.y,125),-Z)
            assert ok
            chip(pipes,r,rng.uniform(.073,.417),rng.choice((regolith,charcoal,berm)))
    hub=root+2.148*Z
    pipes.tube(hub,hub+.661*Z,.917,steel_blue,24,.817)
    pipes.tube(hub+.621*Z,hub+.758*Z,.844,aged,24)
    pipes.bolts(hub+.756*Z,Z,.729,10,.063,graphite)
    for face in (-1,1):
        q=hub+face*.493*normal
        pipes.tube(q+.554*Z,q+1.191*Z,.145,navy,12)
        pipes.loop(q+1.083*Z,Z,.251,.044,redoxide,16)
    pipes.build('W0'+str(i)+'   /   expansion joints and thermal returns')
# Protect the blunt side of the buried station with slumped cover. Anchor
# the spoil to the existing cast panels and the ramp outside them.
plant=Part()
base=next(o for o in scene.objects if o.name.startswith('W01  /  Shielded station | sintered arch'))
o=V((-554,137,max((base.matrix_world@p.co).z for p in base.data.vertices)-8.31))
aprons=[obj for obj in scene.objects if obj.name.startswith('W01  /  Shielded station |') and
        obj.name.endswith(('Disturbed fill','agglutinated fill'))]
verts,faces=[],[]
for j in range(177):
    angle=math.radians(-76.46+j*.667)
    d=cos(angle)*X+sin(angle)*Y
    for k in range(39):
        r=22.861+.612*k+.426*sin(7*angle+1.09*k)+.109*rng.random()
        p=o+d*r
        ok,foot,n,_=ground.ray_cast((p.x,p.y,121),-Z)
        assert ok
        z=foot.z
        for fill in aprons:
            hit,q,n,_=fill.ray_cast((p.x,p.y,121),-Z)
            if hit:
                z=max(z,q.z)
        fade=max(0,min(1,(38-k)/6,j/7,(176-j)/7))
        rough=.291*sin(angle*13+1.7*k)+.144*sin(71*angle+2.04*k)+rng.uniform(-.175,.181)
        p.z=z+fade*(.81+rough+.583*sin(21*angle+.121*k))*min(1,k/3)-.137*(1-fade)
        verts.append(p)
        if k and j:
            h=len(verts)-1
            faces.extend(((h-40,h-39,h),(h-40,h,h-1)))
        if 2<k<34 and rng.random()<.214:
            chip(plant,p,.121+.92*rng.random()**2.31,rng.choice((berm,charcoal,clast,regolith)))
plant.add(verts,faces,berm,True)
for j in range(24):
    a=(j+.5)*tau/24
    d=cos(a)*X+sin(a)*Y
    t=Z.cross(d)
    rot=Matrix.Rotation(a,3,'Z')
    p=o+d*14.217+Z*11.04
    for sign in (-1,1):
        q=p+t*sign*1.51
        plant.box(q,(.298,.116,3.411),titanium,.023,rot)
        for k in (-1,0,1):
            v=q+Z*k*1.318
            plant.tube(v+.084*d,v+.232*d,.109,graphite,6)
    if j%5==0:
        plant.box(p,(.791,2.517,2.992),steel_blue,.094,rot)
        for k in range(9):
            v=p+.448*d+Z*(k-4)*.271
            plant.bar(v-.991*t,v+1.011*t,.487,.082,aged,.018,Z+d*.262)
    else:
        for sign in (-1,1):
            q=p+t*sign*.69
            plant.bar(q-1.462*Z,q+1.476*Z,.692,.169,sleeve if j%4 else silver,.038,d)
        v=p+.253*d
        plant.tube(v+.688*Z,v+.688*Z-.359*d,.311,graphite,20)
        plant.bolts(v+.688*Z,d,.227,8,.047,brushed)
    p=o+Z*16.454+d*9.832
    q=o+Z*16.454+9.832*(d*cos(tau/24)+t*sin(tau/24))
    for sign in (0,1):
        plant.tube(p+.911*sign*Z,q+.911*sign*Z,.049 if sign else .13,titanium,8)
    plant.tube(p,p+Z*.913,.064,steel_blue,8)
plant.loop(o+18.823*Z,Z,4.296,.171,graphite,72)
for i in range(18):
    d=cos(tau*i/18)*X+sin(tau*i/18)*Y
    v=o+18.854*Z
    plant.bar(v+.517*d,v+4.052*d,.324,.239,titanium,.026,Z)
plant.tube(o+18.71*Z,o+19.427*Z,1.656,navy,32)
plant.tube(o+19.337*Z,o+19.582*Z,1.728,aged,32)
plant.bolts(o+19.582*Z,Z,1.372,16,.101,graphite)
plant.build('W01   /   retaining apron and remote service decks')
