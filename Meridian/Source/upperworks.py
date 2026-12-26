"""Service platforms, power electronics and removable jacket sections along the process routes."""
import math
rng=random.Random(457871)
scene=bpy.context.scene
layer=collection("95   /   Installed surface services")
origin=group("ISRU   /   East process blocks",(0,0,0))
ground=next(o for o in scene.objects if o.name.startswith('Lunar highlands'))
bpy.context.view_layer.update()
for j,(x,y,h) in enumerate([(112,42,23.24),(132,42,24.4),(119,73,29.2),(145,59,17.48),(78,15,16.12)]):
    c=V((x,y,0))
    skid=Part()
    for sign in (-1,1):
        d=sign*X
        p=c+2.992*d
        # Retort clamps, detachable neck, pressure instrumentation and a
        # blanket fastened underneath the relief runs. A crew walk is kept free.
        for k in (1,4,7):
            u=p+Z*(1.05+k*h*.097)
            for i in range(12):
                a=(i+.071*j)*tau/12
                n=X*cos(a)+Y*sin(a)
                q=u+n*2.524
                skid.box(q,(.204,.189,.353),steel_blue,.022,Matrix.Rotation(a,3,'Z'))
                skid.tube(q,q+n*.166,.058,titanium,6)
        for k in range(4):
            a=tau*k/4+.336
            n=X*cos(a)+Y*sin(a)
            t=Z.cross(n)
            z=h*(.31+.144*k)
            q=p+Z*z+2.433*n
            skid.tube(q-.103*n,q+.561*n,.324,navy,20)
            skid.tube(q+.427*n,q+.566*n,.417,titanium,24)
            skid.bolts(q+.569*n,n,.361,10,.043,graphite)
            skid.tube(q+.561*n,q+.822*n,.202,heated,20)
            skid.cable([q+.726*n,q+.977*n+.021*t,q+1.112*n+.157*t,
                        q+1.183*n+.367*t,q+1.184*n+.649*t,
                        q+.992*n+.828*t,q+.43*n+.967*t,q-.521*n+1.029*t],.132,sleeve,10)
            u=q+.744*n
            skid.tube(u,u+.622*Z,.081,brushed,12)
            skid.loop(u+.627*Z,Z,.217,.039,redoxide if k%2 else sulphur,16)
            for i in range(3):
                end=u+.631*Z+(n*cos(tau*i/3)+t*sin(tau*i/3))*.213
                skid.tube(u+.631*Z,end,.021,titanium,8)
        for k in (-1,1):
            q=p+k*1.799*Y+1.372*d+(h+.831)*Z
            skid.bar(q-.796*Z,q+1.326*Z,.349,.129,wirecoat,.017,d)
            for f in (-1,1):
                a=q+f*.781*Z
                skid.tube(a-.333*d,a+.233*d,.149,graphite,16)
                skid.tube(a+.102*d,a+.187*d,.176,brushed,16)
        q=p+(h+3.963)*Z
        skid.loop(q,Z,.91,.128,steel_blue,32)
        skid.bolts(q+.119*Z,Z,.879,14,.059,alu)
        skid.tube(q+.072*Z,q+.232*Z,.736,graphite,28)
        for k in range(3):
            a=p+X*(k-1)*.529-Y*2.86+Z*(h*.93-.073)
            skid.cable([a-.127*Z,a+.311*Z,a+.461*Z+.146*Y,
                        a+.523*Z+.338*Y,a+.532*Z+1.026*Y],.171,titanium if k else aged,12)
        for k in range(4):
            q=c+sign*6.62*X+Z*(h*(k+1)*.25)
            for b in (-1,1):
                r=q+5.66*b*Y
                skid.box(r,(.652,.685,.727),steel_blue,.039)
                for i in (-1,1):
                    for f in (-1,1):
                        p0=r+.171*i*Z+.171*f*Y
                        skid.tube(p0+.296*d,p0+.422*d,.063,brushed,6)
            a=q-.436*Z+.516*d
            for n in (0,1):
                u=a-.207*Z*n
                skid.tube(u-4.822*Y,u+4.822*Y,.093,sleeve if n else graphite,12)
                for s in (-1,0,1):
                    v=u+Y*s*3.683
                    skid.tube(v-.069*Y,v+.072*Y,.129,titanium,10)
            if (k+j)%3==0:
                u=q+1.121*Z+Y*2.868-.191*d
                skid.box(u,(1.143,1.458,1.863),aged,.087)
                skid.box(u+.561*d,(.132,1.323,1.608),navy,.021)
                for n in range(8):
                    skid.box(u+.667*d+(n-3.5)*.161*Z,(.112,1.087,.048),titanium,.008)
        u=c+5.643*d-6.738*Y+.916*Z
        skid.cable([u+.869*Y,u+.211*Y,u+.077*Z-.153*Y,u+.348*Z-.32*Y,
                    u+Z*(h*.762)-.32*Y,u+Z*(h*.762+.341),u+Z*(h*.762+.345)+1.766*Y],.084,wirecoat,10)
        for k in range(6):
            q=u-.32*Y+Z*(1.622+.113*h*k)
            skid.bar(q,q+1.237*Y,.157,.111,aged,.014)
    skid.build('Process skid '+str(j+1)+'   /   relief valves, clamps and isolators')

# Fastener bands, lightning bonds and the actual load connections on the
# leeward faces of the nine storage tanks, opposite the main valve manifold.
bank=Part()
for i,(x,y,r,h) in enumerate([(73,73,4.51,13.26),(83,86,5.13,18.9),(71,93,4.97,14.12),
    (87,104,4.77,21.3),(68,110,5.45,16.6),(115,100,6.25,15.44),(131,100,6.25,15.44),
    (146,99,5.2,18.6),(151,79,5.2,19.78)]):
    p=V((x,y,0))
    for j in range(12):
        a=j*tau/12
        d=X*cos(a)+Y*sin(a)
        t=Z.cross(d)
        rot=Matrix.Rotation(a,3,'Z')
        q=p+d*(r+.018)
        for z in (3.06,h*.514,h*.771,h-.41):
            v=q+z*Z
            bank.box(v,(.211,.291,.321),navy,.028,rot)
            for sign in (-1,1):
                q0=v+.079*Z*sign+.066*d
                bank.tube(q0,q0+.091*d,.038,brushed,6)
        if (i+j)%4==1:
            v=q+4.306*Z
            bank.tube(v-.056*d,v+.268*d,.39,steel_blue,24)
            bank.tube(v+.224*d,v+.347*d,.475,alu,28)
            bank.bolts(v+.351*d,d,.411,12,.042,navy)
            bank.tube(v+.343*d,v+.389*d,.33,graphite,24)
            bank.box(v+.419*d,(.067,.328,.129),aged,.016,rot)
        if j%3==1:
            v=q+.122*d
            bank.tube(v+3.082*Z,v+(h-.34)*Z,.071,titanium,10)
            for f in (.409,.712,.912):
                w=v+h*f*Z
                bank.tube(w-.123*Z,w+.161*Z,.107,wirecoat,12)
            bank.cable([v+3.091*Z,v+2.447*Z,v+2.18*Z+.241*t,v+1.219*Z+.796*t,
                        v+.792*Z+.812*t,v+.431*Z+.811*t],.065,gasket,8)
bank.build('LOX   /   pressure checks and conductive straps')


# Transverse hatch frames and replaceable wear panels on the four enclosed
# conveyors. Keep all additions on the original elevated machine envelope.
for j,(start,stop) in enumerate([((251,67,14.47),(232,23,19.58)),((232,23,19.58),(132,42,19.67)),
                                 ((251,67,14.47),(279,161,18.13)),((-213,-236,14.18),(-57,-222,13.42))]):
    a,b=V(start),V(stop)
    d=(b-a).normalized()
    t=Z.cross(d).normalized()
    n=d.cross(t)
    rot=Matrix((d,t,n)).transposed()
    m=math.ceil((b-a).length/4.421)
    span=(b-a).length/m
    run=Part()
    for k in range(m):
        p=a.lerp(b,(k+.5)/m)
        top=p+n*1.547
        for r in (-1,1):
            v=top+d*(span*.5-.014)*r
            run.box(v,(.044,3.43,.049),navy,0,rot)
            for z in (-1,1):
                w=p+d*(span*.5-.044)*r+t*1.751*z+n*.592
                run.box(w,(.087,.079,1.842),titanium,.014,rot)
                for h in (-.637,.612):
                    run.tube(w+h*n,w+h*n+t*z*.089,.054,gasket,6)
            q=p+1.756*t*r+.442*n
            run.box(q,(span-.19,.074,.152),steel_blue,0,rot)
            if (k+j)%4==1 or k==m-2:
                q+=.545*n
                run.box(q,(1.91,.113,.727),graphite,.036,rot)
                run.box(q+.056*r*t,(1.788,.109,.635),aged if k%3 else wirecoat,.028,rot)
                for u in (-1,1):
                    run.box(q+u*.35*d+t*r*.115+.222*n,(.289,.124,.076),brushed,.012,rot)
                run.box(q-.213*n+.123*t*r,(.401,.073,.079),sulphur,.008,rot)
            else:
                for u in (-1,1):
                    run.box(q+u*.672*n,(span-.232,.066,.079),brushed,0,rot)
            if k%5==2:
                center=top+1.109*d*r
                run.box(center,(1.353,2.746,.147),navy,.043,rot)
                run.box(center+.096*n,(1.256,2.642,.101),seal,.025,rot)
                for h in (-1,1):
                    point=center+.43*d*h+.167*n
                    run.box(point,(.094,2.63,.087),brushed,0,rot)
                    for z in (-1,1):
                        v=point+1.161*t*z
                        run.tube(v,v+.083*n,.059,graphite,6)
    run.build('TC%02d   /   roll access and replaceable liners'%(j+1))

# At the converter banks the outer radiator pivots carry a sealed hinge
# with a slack service loop. Positions come from the installed plate meshes.
for name,yaw,count in (('E11',5,4),('E13',74,3),('E16',78,2)):
    obj=next(o for o in scene.objects if o.name.startswith(name+'  /') and o.name.endswith('FSP / white silicate emitter'))
    vertices=[obj.matrix_world@v.co for v in obj.data.vertices]
    assert len(vertices)==8*count
    rot=Matrix.Rotation(math.radians(yaw),3,'Z')
    axis,side=rot@X,rot@Y
    skid=Part()
    for k in range(count):
        tilt=math.radians(34 if k<count-1 else 71)
        run=side*cos(tilt)+Z*sin(tilt)
        out=axis.cross(run)
        center=sum(vertices[8*k:8*k+8],V())/8
        hinge=center-run*3.172
        base=hinge+2.15*side-4.997*Z
        frame_panel=Matrix((axis,run,out)).transposed()
        for sign in (-1,1):
            d=axis*sign
            axle=hinge+2.321*d
            skid.tube(axle-.381*d,axle+.076*d,.334,steel_blue,20)
            skid.tube(axle+.072*d,axle+.124*d,.276,brushed,20)
            skid.bolts(axle+.127*d,d,.223,8,.044,graphite)
            v=center+d*2.249
            skid.box(v,(.147,6.302,.378),titanium,.029,frame_panel)
            for h in (-2.46,-.841,.916,2.581):
                q=v+h*run
                skid.box(q,(.191,.124,.411),navy,.016,frame_panel)
                skid.tube(q+.173*out,q+.263*out,.044,brushed,6)
            feed=hinge+d*1.644
            a=base+d*1.644-2.52*side+4.098*Z
            skid.cable([a+side*.133,a-side*.253,a-side*.429+.13*Z,a-side*.47+.632*Z,
                        feed-.801*side+.128*Z,feed-.476*side+.345*Z,feed+.18*run+.17*out],
                       .071,gasket,10)
            skid.tube(a-.101*side,a+.131*side,.171,brushed,14)
            for j in range(4):
                q=base+side*sign*2.591+axis*(j-1.5)*1.076
                for h in (.713,3.72):
                    skid.tube(q+axis*.471+Z*h,q+axis*.471+Z*(h+.374),.057,brushed,8)
                skid.box(q+Z*2.573+axis*.216,(.273,.066,.237),navy,0,rot)
                for i in range(2):
                    w=q+Z*2.632+axis*(.178+.094*i)
                    skid.tube(w,w+.047*side*sign,.029,aged if i else sulphur,10)
        for h in (-2.872,-.991,.819,2.859):
            p=center+h*run-.167*out
            skid.box(p,(4.514,.103,.121),navy,.023,frame_panel)
    skid.build(name+'   /   rotary unions and inverter resets')
