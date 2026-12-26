"""Raised cutter lips, scraped bench faces and heavy milling heads."""
import numpy as np
import json
scene=bpy.context.scene
layer=collection('93   /   Working bench cuts and mobile equipment')
origin=group("Q1 Q2   /   Cutter face and aggregate",(0,0,0))
rng=random.Random(8348901)
ground=next(o for o in scene.objects if o.name.startswith('Lunar highlands'))
bpy.context.view_layer.update()
drums=json.loads(scene['Drum poses'])
mesh=ground.data
xyz=np.empty((len(mesh.vertices),3),'f')
mesh.vertices.foreach_get('co',xyz.ravel())
tone=np.empty(len(xyz),'f')
mesh.attributes['reflectance'].data.foreach_get('value',tone)
pits=[(337,109,64,50,106),(-112,-237,55,30,-237)]
for cx,cy,rx,ry,road in pits:
    mask=(abs(xyz[:,0]-cx)<rx*1.14)&(abs(xyz[:,1]-cy)<ry*1.14)
    x,y=xyz[mask,0],xyz[mask,1]
    rho=(abs((x-cx)/rx)**2.52+abs((y-cy)/ry)**2.52)**(1/2.52)
    clear=np.clip((np.abs(y-road)-4)/4,0,1)
    for mx,my,z,yaw,name in drums:
        clear*=np.clip((np.hypot(x-mx,y-my)-3.87)/2.83,0,1)
    weather=.517*np.sin(.481*x+.351*y)+.262*np.sin(.617*x-1.374*y)+.26*np.cos(2.147*x+.819*y)
    exposed=np.clip((rho-.34)/.243,0,1)*np.clip((1.07-rho)/.183,0,1)
    facet=np.maximum(0,np.sin((x+.31*weather)*2.513)*np.cos(.311*y)+.34)
    height=xyz[mask,2]
    vein=np.sin(height*6.124+.524*weather+.124*y+.058*x)
    cut=exposed*clear
    xyz[mask,2]+=cut*(.214*weather-.139*facet+.128*vein)
    tone[mask]*=1+cut*(.295*weather+.213*vein-.267*facet)
    floor=np.clip((.584-rho)/.194,0,1)
    score=0
    for j in range(4):
        v=(y-cy)+j*4.81-(x-cx)*(.157*j-.174)+.574*weather
        q=((v+2.314)%4.63)-2.314
        load=np.clip(.65+.56*np.sin(x*.172+j*1.274)+.311*weather,0,1)
        path=load*np.exp(-(q/.353)**2)
        score+=path
        xyz[mask,2]+=clear*floor*load*(.072*np.exp(-((q-.428)/.248)**2)-.044*path)
    tone[mask]*=1+floor*(.124*weather-.164*np.minimum(score,1.431))
mesh.vertices.foreach_set('co',xyz.ravel())
mesh.attributes['reflectance'].data.foreach_set('value',tone)
mesh.update()
del xyz,tone
bpy.context.view_layer.update()
for cx,cy,rx,ry,road in pits:
    debris=Part()
    for i in range(128):
        a=rng.random()*tau
        radius=rng.choice([.571,.772,.932,1.026])+rng.uniform(-.032,.045)
        x=cx+math.copysign(abs(cos(a))**.794,cos(a))*rx*radius
        y=cy+math.copysign(abs(sin(a))**.794,sin(a))*ry*radius
        for j in range(22):
            px=x+rng.gauss(0,2.618)
            py=y+rng.gauss(0,1.753)
            if abs(py-road)<6.3 or any((px-u)**2+(py-v)**2<31 for u,v,z,yaw,label in drums):
                continue
            ok,q,n,_=ground.ray_cast((px,py,90),-Z)
            assert ok
            size=.051+rng.random()**3.51*(1.324 if j<6 else .486)
            chip(debris,q-.064*Z*size,size,rng.choice((regolith,berm,clast,charcoal,shoulder)))
    debris.build(('Q1' if cx>0 else 'Q2')+'   /   talus from three working benches')

rub=finish('Q   /   abraded tooth steel',(.159,.137,.108),.681,.495,.917)
for x,y,z,yaw,label in drums:
    rover=Part()
    base=V((x,y,z))
    axes=Matrix.Rotation(yaw,3,'Z')
    u=axes@X
    v=axes@Y
    for sign in (-1,1):
        d=v*sign
        q=base+Z*1.483+d*.918
        rover.box(q,(2.317,.108,.129),graphite,.019,axes)
        for h in (-1,0,1):
            p=q-.243*Z+.723*h*u
            rover.box(p,(.654,.105,.312),aged if h else navy,.031,axes)
            for k in (-1,1):
                rover.tube(p+k*.238*u,p+k*.238*u+.083*d,.034,titanium,6)
        rover.cable([q-.751*u,q-.427*u+.074*d-.061*Z,q+.151*d-.042*Z,
                     q+.412*u+.083*d,q+.846*u],.027,gasket,8)
        for k in (-1,1):
            wheel=base+u*.98*k+d*1.156+Z*.554
            rover.loop(wheel+.241*d,d,.394,.028,wire,26)
            rotor=base+2.478*k*u+d*1.346+Z*.655
            rover.tube(rotor-.068*d,rotor+.066*d,.187,steel_blue,16)
            rover.bolts(rotor+.068*d,d,.132,8,.021,titanium)
            rover.tube(rotor+.066*d,rotor+.094*d,.091,brass,8)
            rover.bar(q+k*.846*u-.049*Z,rotor-k*.813*u+.391*Z,.066,.087,steel_blue,.009,d)
            rover.cable([q+k*.873*u,q+k*1.451*u+.127*d-.184*Z,rotor-.836*k*u+.372*Z,
                         rotor-.213*k*u+.249*Z,rotor+.092*Z],.024,gasket,8)
        for i in range(136):
            dx=rng.uniform(-4.87,4.26)
            q=base+dx*u+(1.428+rng.expovariate(3.3))*d
            ok,p,n,_=ground.ray_cast((q.x,q.y,90),-Z)
            assert ok
            chip(rover,p,.011+rng.random()**2.341*.119,rng.choice((charcoal,regolith,berm,clast)))
    rover.build(label+'   /   pinned rollers, supply returns and swept fines')
# Heavy stationary mill heads. Reinforced buckets cut with a replaceable
# carbide edge, held at both ends of the axle rather than on a floating roll.
for i,(x,y) in enumerate([(94,-22),(144,-41)]):
    unit=Part()
    p=V((x,y,0))
    a=p-4*Y+5.19*Z
    b=p-15*Y+(3*i-1)*X+2.66*Z
    unit.tube(b-4.37*X,b+4.37*X,.377,graphite,24)
    for k in (-1,1):
        d=X*k
        q=b+2.81*d
        cap=q+1.431*d
        unit.tube(cap-.069*d,cap+.123*d,.812,navy,32)
        unit.tube(cap+.111*d,cap+.244*d,.524,titanium,24,.399)
        unit.bolts(cap+.127*d,d,.671,14,.059,alu)
        unit.loop(cap+.171*d,d,.504,.077,heated,28)
        unit.tube(cap+.219*d,cap+.279*d,.274,rub,12)
        for j in range(14):
            angle=tau*j/14
            rot=Matrix.Rotation(angle,3,'X')
            radial=rot@Z
            advance=rot@Y
            u=q+radial*2.487
            unit.box(u+.232*advance,(2.618,.197,.156),rub,.026,rot)
            unit.box(u-.141*radial-.279*advance,(2.527,.093,.376),tread,.019,rot)
            for t in (-1,1):
                unit.box(u+1.263*t*X-.299*radial,(.117,.758,.659),steel_blue,.021,rot)
            for h in range(7):
                w=u+X*(h-3)*.367+.321*advance
                unit.bar(w-.101*radial-.089*advance,w+.067*radial+.168*advance,.206,.126,heated,.014,radial)
                unit.tube(w-.183*advance,w-.183*advance+.126*radial,.043,navy,6)
            u=q+1.298*d
            unit.bar(u+.827*radial,u+1.782*radial,.152,.113,titanium,.016,d)
            unit.tube(u+1.667*radial,u+1.667*radial+.123*d,.07,graphite,6)
        unit.loop(q+1.327*d,d,1.721,.095,wire,36)
        unit.loop(q+1.317*d,d,1.082,.076,heated,36)
        heel=a+1.629*d
        tip=b+.961*d
        unit.bar(heel,tip,.527,.642,navy,.069,X)
        unit.bar(heel+.221*Z,tip+.143*Z,.562,.117,aged,.026,X)
        unit.tube(tip-.433*X,tip+.433*X,.563,steel_blue,20)
        unit.tube(heel-.614*X,heel+.614*X,.657,titanium,24)
        for j in (0,1,2):
            r=heel+.613*Z+d*(j*.157-.148)
            s=tip+(j*.159-.121)*d+.177*Z
            unit.cable([r+.711*Y+.919*Z,r+.066*Y+.619*Z,r-.688*Y+.074*Z,
                        r.lerp(s,.39),r.lerp(s,.882),s-.12*Y,s-.23*Z],.066 if j else .099,gasket if j else sleeve,10)
        for j in range(6):
            v=heel.lerp(tip,.115+.139*j)
            unit.bar(v+.588*Z-.356*X,v+.588*Z+.356*X,.089,.117,steel_blue,.013,Z)
        for j in range(5):
            v=p+d*4.811+Y*(j-2)*2.25+1.32*Z
            unit.tube(v-.064*d,v+.087*d,.614,graphite,24)
            unit.tube(v+.061*d,v+.152*d,.374,tread,18)
            unit.bolts(v+.087*d,d,.487,10,.039,brushed)
            unit.tube(v+.148*d,v+.204*d,.137,navy,8)
            unit.loop(v+.086*d,d,.98,.068,rub,28)
        for j in range(16):
            v=p+d*3.49+Y*(j-7.5)*.682+2.713*Z
            unit.box(v,(2.34,.121,.193),wire,.017)
            for h in (-1,1):
                unit.tube(v+.912*h*X,v+.912*h*X+.13*Z,.073,graphite,6)
        # In view from the ramp, the track return wraps over both idlers.
        for j in (-1,1):
            v=p+d*3.49+j*4.56*Y+1.32*Z
            for k1 in range(1,6):
                t=k1*pi/6
                pos=v+1.232*(j*Y*sin(t)+Z*cos(t))
                unit.box(pos,(2.406,.583,.192),tread,.019,Matrix.Rotation(-j*t,3,'X'))
                unit.tube(pos+1.087*d,pos+1.257*d,.106,graphite,8)
        body=p+3.32*d+1.19*Y+6.074*Z
        for face in (-1,1):
            v=body+2.443*Y*face
            unit.box(v,(2.813,.233,2.401),steel_blue,.058)
            for n in range(2):
                t=v+X*(n-.5)*1.353+Y*.129*face
                unit.box(t,(1.244,.083,2.218),aged if n else navy,.036)
                for k1 in range(8):
                    unit.box(t+Y*.067*face+Z*(k1*.161-.364),(1.027,.171,.069),graphite,.014,(Matrix.Rotation(-face*.311,3,'X')))
                for h in (-1,1):
                    unit.tube(t+X*.531*h-.829*Z,t+X*.531*h-.829*Z+.117*Y*face,.056,brushed,6)
        q=p+4.989*d+Z*4.235
        for j in range(9):
            v=q+Y*(j-4)*.883
            unit.tube(v+.084*Z,v+1.697*Z,.049,aged,10)
            for z in (.82,1.651):
                unit.tube(v-.442*Y+Z*z,v+.442*Y+Z*z,.044,sulphur if z>1 else titanium,10)
        for j in range(3):
            v=p+5.175*d+4.147*Z+Y*(j-1)*2.483
            unit.box(v,(.084,2.177,.766),steel_blue,.026)
            for h in (-1,1):
                unit.box(v+.057*d+.866*Y*h,(.105,.117,.633),aged,.011)
        for j in range(183):
            v=p+4.717*d+Y*rng.uniform(-6.08,6.08)+d*rng.expovariate(2.381)
            ok,foot,n,_=ground.ray_cast((v.x,v.y,98),-Z)
            assert ok
            chip(unit,foot,.021+.229*rng.random()**2.467,rng.choice((regolith,berm,charcoal)))
    unit.build('Mill '+str(i+1)+'   /   carbide bucket teeth, bogies and motor deck')
