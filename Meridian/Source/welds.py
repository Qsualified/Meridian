"""S1 flight side: proof marks, thermal interfaces and recurring servicing."""
rng=random.Random(713418)
layer=collection('91   /   S1 inspected welds and vacuum jackets')
origin=next(o for o in bpy.data.objects if o.name.startswith('M50   /   Arrivals'))
mat=bpy.data.materials
tanks=[mat['OPS  /  M50   /   '+name] for name in ('cold rolled 304L','passivated weld lands',
      'silica topcoat','scorched thrust casing','niobium oxide')]
oxidebrown=finish('M50   /   weld tint',(.162,.124,.086),.787,.472,.39)
heattint=finish('M50   /   divergent heat shield',(.066,.056,.059),.773,.504,.617)
vent=finish('M50   /   coated fabric boots',(.198,.209,.214),.123,.712,.561)

# Forming leaves a broad, shallow distortion between the welds; the local
# curvatures and rolling marks vary separately from handling and plume stain.
for index,m in enumerate(tanks):
    graph=m.node_tree
    shader=graph.nodes.new
    link=graph.links.new
    bs=graph.nodes['Principled BSDF']
    pos=next(n for n in graph.nodes if n.type=='NEW_GEOMETRY').outputs['Position']
    scale=shader('ShaderNodeVectorMath')
    scale.location=(-1632,-2547)
    scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(.903,.903,2.571) if index<2 else (2.276,2.276,.598)
    link(pos,scale.inputs[0])
    ripples=shader('ShaderNodeTexNoise')
    ripples.location=(-1393,-2512)
    ripples.inputs['Scale'].default_value=1.22 if index<3 else 1.977
    ripples.inputs['Detail'].default_value=2.45
    ripples.inputs['Roughness'].default_value=.536
    link(scale.outputs[0],ripples.inputs[0])
    bumps=shader('ShaderNodeBump')
    bumps.location=(-269,-2397)
    bumps.inputs['Strength'].default_value=.557 if index<2 else .321
    bumps.inputs['Distance'].default_value=.044 if index<2 else .022
    link(ripples.outputs[0],bumps.inputs['Height'])
    link(bs.inputs['Normal'].links[0].from_socket,bumps.inputs['Normal'])
    link(bumps.outputs[0],bs.inputs['Normal'])
    if index<2:
        bs.inputs['Anisotropic'].default_value=.465
    ramp=shader('ShaderNodeValToRGB')
    ramp.location=(-1141,-2477)
    first,last=ramp.color_ramp.elements
    first.position=.237
    last.position=.766
    first.color=(.29,.271,.229,1) if index<4 else (.093,.066,.039,1)
    last.color=(1.205,1.193,1.159,1) if index<4 else (.729,.676,.64,1)
    link(ripples.outputs[0],ramp.inputs[0])
    toning=shader('ShaderNodeMixRGB')
    toning.location=(36,1156)
    toning.blend_type='MULTIPLY'
    toning.inputs[0].default_value=(.474,.522,.305,.703,.963)[index]
    link(bs.inputs['Base Color'].links[0].from_socket,toning.inputs[1])
    link(ramp.outputs[0],toning.inputs[2])
    link(toning.outputs[0],bs.inputs['Base Color'])
    if index==4:
        bs.inputs['Specular IOR Level'].default_value=.226
        bs.inputs['Metallic'].links[0].from_node.inputs[1].default_value=(.822,.822,.822,1)

patch=Part()
zero=V((0,0,0))
# Weld affected zones, small inspection squares and an offset datum line.
for k,(lo,hi,surface) in enumerate(courses):
    steps=round((hi-lo)/1.88)
    for j in range(steps):
        z=lo+(hi-lo)*j/steps
        if j:
            for sign in (-1,1):
                p=Z*(z+sign*.068)
                patch.lathe(p,Z,[(-.032,4.317),(-.024,4.325),(.004,4.324),(.032,4.318)],
                            sleeve if surface==tanks[2] else oxidebrown,144)
        a=3.345+.541*k+.153*j
        d=X*cos(a)+Y*sin(a)
        t=Z.cross(d)
        q=4.325*d+Z*(z+.228)
        rot=Matrix.Rotation(a,3,'Z')
        patch.box(q,(.019,.333,.193),navy if k!=1 else oxidebrown,.006,rot)
        mark('%02d  /  %02d'%(k+1,j+1),q+.011*d,d,.092,white)
        for h in range(4):
            p=q+t*(.207+h*.047)
            patch.tube(p-.059*Z,p+Z*(.08 if h==0 else .007),.013,graphite,6)
    for a in (3.147,4.018,4.975,5.914):
        d=X*cos(a)+Y*sin(a)
        t=Z.cross(d)
        for j in range(round((hi-lo)/.361)):
            p=d*4.317+Z*(lo+.211+j*.361)
            patch.tube(p,p+.031*d,.023,graphite if j%5 else titanium,6)
            patch.tube(p+.031*d,p+.039*d,.012,brushed,6)
# Sealed inspection hatches, paired quick disconnects and pressure test ports.
for j,(a,z) in enumerate([(3.474,8.872),(3.799,15.845),(4.437,12.28),(4.96,7.341),
                           (5.072,22.4),(2.915,18.44),(3.43,60.488),(4.941,63.48),(1.647,11.44),
                           (3.428,29.32),(5.252,34.39),(4.114,46.013),(5.863,50.97)]):
    d=X*cos(a)+Y*sin(a)
    t=Z.cross(d)
    rot=Matrix.Rotation(a,3,'Z')
    q=4.271*d+z*Z
    patch.box(q,(.222,1.641,1.173),graphite,.094,rot)
    patch.box(q+.112*d,(.088,1.555,1.09),aged if z>26 else tanks[1],.038,rot)
    for end in (-1,1):
        p=q+.182*d+end*.672*t
        patch.bar(p-Z*.419,p+Z*.419,.059,.092,brushed,.008,d)
        for k in (-1,0,1):
            v=p+.347*k*Z
            patch.tube(v+.027*d,v+.087*d,.038,graphite,6)
    for k in range(2):
        p=q+.16*d+.193*(2*k-1)*t+.089*Z
        patch.tube(p,p+.069*d,.184,steel_blue,24)
        patch.tube(p+.058*d,p+.137*d,.121,brushed,16)
        patch.tube(p+.124*d,p+.174*d,.101,sulphur if k==0 and j%3==0 else gasket,14)
        patch.loop(p+.171*d,d,.084,.013,titanium,24)
        patch.bolts(p+.068*d,d,.154,8,.014,alu)
        patch.cable([p+.181*d,p+.2*d-.213*Z,p+.203*d+.128*t-.282*Z,
                     p+.194*d+.219*t-.184*Z,p+.154*d+.224*t-.112*Z],.012,graphite,7)
    patch.box(q+.162*d-.324*Z,(.027,.712,.129),navy,.009,rot)
    mark(('N2  PURGE','DRY  BREAK','PRESS  SENSE')[j%3],q+.178*d-.324*Z,d,.084,white)
for j,a in enumerate((4.14,4.394,4.648,4.902,5.156,5.41,.526,.78,1.034)):
    d=X*cos(a)+Y*sin(a)
    t=Z.cross(d)
    q=4.48*d+70.132*Z
    for sign in (-1,1):
        v=q+sign*.389*t
        patch.bar(v-.564*Z,v+.57*Z,.041,.074,titanium,.007,d)
        for k in range(5):
            p=v+Z*(k-2)*.225
            patch.tube(p+.034*d,p+.059*d,.019,alu,6)
        patch.bar(q+Z*sign*.578-.405*t,q+Z*sign*.578+.405*t,.077,.064,steel_blue,.009,d)
    if j in (3,4,7):
        for k in range(6 if j==4 else 3):
            v=q+.028*d+(.496-.109*k)*Z
            patch.bar(v-.353*t,v+.356*t,.097,.096,aged,.013,d-.393*Z)
patch.build('M50   /   weld surveys, bay connections and solar visors')
# Oxidised bell skirts, ribbed cooling jackets, thrust frame isolators.
engines=Part()
for j in range(7):
    d=X*cos(j*tau/6+.22)+Y*sin(j*tau/6+.22)
    p=d*2.45 if j<6 else .17*Z
    for b in range(22):
        f=b/21
        a=1.296+f*1.91
        stations=[(1.214,1.009),(1.351,.985),(1.83,.914),(2.384,.763),(2.876,.548),(3.276,.294)]
        for (lo,r),(hi,r2) in zip(stations,stations[1:]):
            if lo<=a<hi:
                radius=r+(r2-r)*(a-lo)/(hi-lo)
                break
        engines.loop(p+Z*a,Z,radius+.003,.013 if b%4 else .019,
                     oxidebrown if b%4==0 else heattint,48)
    for k in range(6):
        a=tau*k/6
        e=cos(a)*X+sin(a)*Y
        t=Z.cross(e)
        q=p+2.96*Z+.626*e
        engines.tube(q,q+.914*Z,.087,titanium,12)
        engines.tube(q-.097*Z,q+.411*Z,.125,heated,12)
        engines.cable([p+1.795*Z+e*.946,p+2.383*Z+e*.813,
                       p+2.774*Z+e*.716,q-.064*Z,q+Z*.213],.047,oxidebrown,8)
        engines.bar(q+e*.041+Z*.866,p+e*1.079+Z*4.878,.146,.113,heated,.012,t)
        for z in (.071,.372,.774):
            v=q+Z*z
            engines.tube(v-.027*Z,v+.029*Z,.143 if z<.4 else .11,graphite,12)
for j in range(6):
    a=tau*j/6
    d=cos(a)*X+sin(a)*Y
    side=Z.cross(d)
    foot=d*10.6
    top=d*4.31+Z*10.628
    knee=foot-d*2.043+Z*4.185
    u=(knee-top).normalized()
    normal=side.cross(u).normalized()
    for sign in (-1,1):
        h=side*sign
        q=top+h*.573+Z*.617+d*.33
        engines.tube(q-.061*d,q+.129*d,.139,heated,16)
        engines.loop(q+.129*d,d,.114,.024,brushed,16)
        cablepath=[q+.083*d,q+.288*d,q+.481*d-.129*Z,q+.596*d-.398*Z,top+u*.994+h*.507-normal*.247,
                   top+u*2.046+h*.527-normal*.233,top+u*3.667+h*.493-normal*.216,
                   top+u*4.845+h*.459-normal*.254,knee+h*.491+Z*.38,knee+h*.524]
        engines.cable(cablepath,.055,gasket if j%3 else vent,12)
        for k in (1,2,3,4):
            q=top+u*(.608+k*.802)+h*.49-normal*.234
            engines.bar(q+.114*normal,q-.131*normal,.084,.081,steel_blue,.014,h)
            engines.tube(q,q+.128*h,.064,titanium,6)
            engines.tube(q-.055*u,q+.047*u,.098,sleeve,10)
        q=top.lerp(knee,.41)+h*.503
        engines.bar(q-.491*u,q+.415*u,.271,.084,navy,.016,h)
        engines.bar(q-.344*u+.053*h,q+.168*u+.053*h,.121,.021,aged,.005,h)
        engines.tube(q-.346*u,q-.346*u+.087*h,.047,graphite,6)
    for i in range(6):
        q=top.lerp(knee,.537+.017*i)
        engines.tube(q-.025*u,q+.026*u,.471,vent if i!=4 else brushed,28)
    for k in range(42):
        b=rng.uniform(0,tau)
        p=foot+(X*cos(b)+Y*sin(b))*rng.uniform(1.811,2.26)
        chip(engines,p,.051+.241*rng.random()**2,rng.choice((regolith,berm,charcoal,clast)))
engines.build('M50   /   regenerator returns, pin guards and downlinks')

# Transfer line strips, ears and shut-off levers on the articulated service heads.
origin=next(o for o in bpy.data.objects if o.name.startswith('K-1   /   pad-mounted access tower'))
arms=Part()
for j,(z,width) in enumerate(swing_levels):
    for sign in (-1,1):
        d=sign*Y
        a=V((2.361,0,z))+d*(width*.483)
        for k in range(8):
            q=a+1.372*k*X
            for h in (-.168,-1.41):
                p=q+Z*h+d*.083
                arms.box(p,(.292,.061,.319),graphite,.016)
                for x in (-1,1):
                    for t in (-1,1):
                        v=p+X*.082*x+.097*Z*t
                        arms.tube(v,v+.073*d,.028,alu,6)
        for k in range(3):
            h=(k+1)*.098
            p=a+d*.072+Z*h
            end=p+10.537*X
            arms.cable([p-.697*X-.48*Z,p-X*.407-Z*.129,p,p+.872*X-Z*.032,
                        p+2.173*X,p+4.017*X-.058*Z,p+6.14*X,p+7.03*X-.031*Z,
                        p+9.514*X,end,end+.211*X-.106*Z,end+.283*X-.486*Z],.035,navy if k else sleeve,10)
        for k in range(11):
            p=a+d*.064+1.007*k*X+.188*Z
            arms.box(p,(.066,.144,.37),steel_blue,.014)
            arms.tube(p,p+.107*d,.039,brushed,6)
        p=a+10.806*X-.721*Z
        arms.box(p,(1.069,.149,1.312),navy,.071)
        for k in range(3):
            q=p+X*(k-1)*.301+Z*.243
            arms.tube(q,q+d*.147,.139,brushed,20)
            arms.tube(q+d*.125,q+d*.338,.096,heated,16)
            arms.loop(q+d*.34,d,.106,.023,redoxide if k==1 else titanium,16)
            arms.cable([q+.315*d,q+.481*d-.051*Z,q+.547*d-.226*Z,
                        q+.392*d-.539*Z,q+.131*d-.757*Z,q-.326*d-.768*Z],.068,sleeve,10)
        p=a-.296*X+.811*Z
        arms.tube(p-.182*d,p+.211*d,.298,vent,20)
        arms.tube(p+.169*d,p+.277*d,.191,heated,20)
        arms.bolts(p+.203*d,d,.248,8,.039,brushed)
arms.build('K-1   /   flying leads and hydraulic latch packs')
origin=next(o for o in bpy.data.objects if o.name.startswith('K-1   /   liquid transfer compound'))
tender=Part()
for i,(p,r,length) in enumerate(day_tanks):
    q=p+(r+.697)*Z
    tender.bolts(q,Z,.381,12,.039,graphite)
    tender.tube(q,q+.304*Z,.244,steel_blue,16)
    tender.loop(q+.192*Z,Z,.249,.044,aged,20)
    tender.tube(q+.281*Z,q+.478*Z,.136,alu,12)
    tender.tube(q+.422*Z,q+.538*Z,.174,vent,12)
    tender.loop(q+.457*Z,Z,.177,.033,titanium,18)
    for sign in (-1,1):
        v=sign*X
        a=q+v*.154+Z*.134
        b=p+v*(r+.153)+Z*.487
        tender.cable([a,a+v*.967,a+v*1.184-Z*.123,a+v*(r-.156)-.561*Z,
                      b+Z*.449,b,b-.361*Z,b-.456*Z-v*.081,b-.45*Z-v*.348],.085,titanium if sign==1 else gasket,12)
        tender.tube(b-.168*Z,b+.136*Z,.129,steel_blue,12)
        tender.loop(b-.062*Z,Z,.128,.024,brushed,16)
        for k in (0,1):
            u=p+Y*sign*(length-.423-k*.661)
            tender.lathe(u,Y,[(-.087,r-.013),(-.047,r+.066),(.041,r+.066),(.071,r-.013)],navy if k else titanium,48)
            tender.box(u+r*.997*Z,(.678,.241,.166),aged,.025)
            for x in (-1,1):
                tender.tube(u+.219*x*X+r*Z,u+.219*x*X+(r+.146)*Z,.062,graphite,6)
        u=p+Y*sign*(length+1.196)
        tender.tube(u-.216*Y*sign,u+.096*Y*sign,.636,aged,32)
        tender.bolts(u+.098*Y*sign,Y*sign,.564,12,.049,steel_blue)
        if sign<0:
            tender.tube(u-.094*Y,u-.221*Y,.397,graphite,24)
            tender.tube(u-.19*Y,u-.244*Y,.269,titanium,22)
            tender.tube(u-.231*Y,u-.263*Y,.136,redoxide,12)
            tender.box(u+Y*.346+Z*.957,(1.12,.144,.344),navy,.029)
            mark(('LOX 01','LOX 02','LCH4')[i],u+Y*.269+.957*Z,-Y,.245,white)
tender.build('K-1   /   transfer bottle caps, supports and relief heads')
