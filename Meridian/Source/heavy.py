"""S1 surface ferry and service structure. Local origin is the surveyed pad surface."""
import math
rng=random.Random(52984)
layer=collection("84   /   S1   ·   M50-L extended orbital ferry")
origin=group("M50   /   Arrivals   ·   cryogenic hold", (154,-727,.18))
origin["Body diameter m"]=8.64
origin["Role"]="M50-L / cold hold / elevator secured at L66"
origin["Hull height m"]=80.53
origin["Lengthening m"]=30.0
origin["Landing pads"]=6
next(o for o in bpy.data.objects if o.name.startswith('S1   /   Stand-by berth')).name='S1   /   M50-L turnaround berth'
next(o for o in bpy.data.objects if o.name.startswith('S0   /   Low saddle'))['Use']='S0 available for diversion. S1 at cold hold. S2 unloading.'
# Warm plate stock alternates with cooler thermal jackets. Dark splashing at
# the skirt follows physical height, interrupted by streaks and long oxide runs.
tank=finish("M50   /   cold rolled 304L",(.42,.443,.449),.77,.378,.24)
tank2=finish("M50   /   passivated weld lands",(.335,.347,.339),.75,.441,.32)
shell=finish("M50   /   silica topcoat",(.668,.679,.651),.107,.481,.41)
skirt=finish("M50   /   scorched thrust casing",(.429,.424,.402),.61,.441,.47)
ram=finish("M50   /   loaded oleo",(.489,.466,.432),.84,.281,.35)
nozzle=finish("M50   /   niobium oxide",(.069,.058,.052),.67,.494,.34)
scarlet=finish('M50   /   oxide orange safety',(.599,.107,.026),.172,.446,.483)
blueblack=finish('M50   /   graphite lettering',(.019,.033,.045),.22,.404,.32)
for material in [tank,tank2,shell,skirt]:
    graph=material.node_tree
    bs=graph.nodes['Principled BSDF']
    pos=next(n for n in graph.nodes if n.type=='NEW_GEOMETRY').outputs['Position']
    shader=graph.nodes.new
    conn=graph.links.new
    scale=shader('ShaderNodeVectorMath')
    scale.operation='MULTIPLY'
    scale.location=(-1610,-1396)
    scale.inputs[1].default_value=(.77,.77,24) if material in (tank,tank2) else (3.8,3.8,.81)
    conn(pos,scale.inputs[0])
    texture=shader("ShaderNodeTexNoise")
    texture.location=(-1364,-1396)
    texture.inputs["Scale"].default_value=1.36
    texture.inputs["Detail"].default_value=4.7
    texture.inputs["Roughness"].default_value=.672
    conn(scale.outputs[0],texture.inputs[0])
    rough=shader('ShaderNodeMapRange')
    rough.location=(-1139,-1380)
    rough.inputs['To Min'].default_value=.275 if material in (tank,tank2) else .393
    rough.inputs['To Max'].default_value=.519 if material in (tank,tank2) else .676
    conn(texture.outputs[0],rough.inputs[0])
    conn(rough.outputs[0],bs.inputs['Roughness'])
    if material in (tank,tank2):
        bs.inputs['Anisotropic'].default_value=.31
    z=shader('ShaderNodeSeparateXYZ')
    z.location=(-1342,-1805)
    conn(pos,z.inputs[0])
    shadow=shader("ShaderNodeMath")
    shadow.location=(-1046,-1728)
    shadow.operation='MULTIPLY_ADD'
    conn(texture.outputs[0],shadow.inputs[0])
    shadow.inputs[1].default_value=6.5
    conn(z.outputs[2],shadow.inputs[2])
    gradient=shader("ShaderNodeMapRange")
    gradient.location=(-823,-1679)
    gradient.interpolation_type='SMOOTHERSTEP'
    gradient.inputs['From Min'].default_value=5.1
    gradient.inputs['From Max'].default_value=16.7
    gradient.inputs['To Min'].default_value=.89
    gradient.inputs['To Max'].default_value=0
    conn(shadow.outputs[0],gradient.inputs[0])
    dust_mix=shader("ShaderNodeMixRGB")
    dust_mix.location=(-285,893)
    conn(gradient.outputs[0],dust_mix.inputs[0])
    conn(bs.inputs["Base Color"].links[0].from_socket,dust_mix.inputs[1])
    dust_mix.inputs[2].default_value=(.045,.041,.039,1)
    conn(dust_mix.outputs[0],bs.inputs["Base Color"])

body=Part()
centre=V((0,0,0))
# Open engine bay. The narrow inner wall is visible between the thrust beams.
body.lathe(centre,Z,[(4.01,4.24),(4.17,4.32),(5.1,4.32),(5.14,4.29),(6.09,4.29),
                     (6.17,4.32),(9.71,4.32)],skirt,144)
body.lathe(centre,Z,[(4.75,3.92),(4.08,4.02),(3.98,4.171),(4.01,4.24)],heated,144)
body.tube(Z*4.78,Z*5.03,4.13,graphite,128)
# Additional barrels share the 8.64 m mandrel. Keep the touchdown frame,
# doors, antenna fairing and individual weld pitch at their design sizes.
courses=[(9.69,13.53,tank2),(13.54,19.06,tank),(19.07,24.82,tank2),
         (24.83,31.37,tank),(31.38,36.92,tank2),(36.93,39.86,tank),
         (39.87,44.84,shell),(44.85,49.48,tank),(49.49,54.82,tank2),
         (54.83,56.33,blueblack),(56.34,64.51,shell),
         (64.52,65.17,tank2),(65.18,72.79,shell)]
for i,(start,end,mat) in enumerate(courses):
    r=4.296 if i in (9,11) else 4.32
    body.lathe(centre,Z,[(start,r-.017),(start+.06,r),(end-.061,r),(end,r-.017)],mat,160)
    bands=max(1,round((end-start)/1.88))
    for j in range(bands):
        z=start+(end-start)*j/bands
        body.lathe(Z*z,Z,[(-.048,4.292),(-.037,4.335),(.006,4.349),(.039,4.326),(.047,4.296)],
                   brushed if mat!=shell else aged,144)
        for k in range(8):
            a=(k+.174*(j%3)+.111*i)*pi/4
            d=cos(a)*X+sin(a)*Y
            body.tube(d*r+Z*(z+.019),d*r+Z*(z+(end-start)/bands-.013),.013,aged if mat==shell else tank2,8)
    if i not in (1,4,7,11):
        body.bolts(Z*(start+.027),Z,4.346,76,.023,titanium)
for z in [4.091,5.169,6.134,8.061,9.68,13.536,19.06,24.815,31.375,36.925,39.865,44.845,49.485,54.825,56.33,64.51,65.18,72.784]:
    body.loop(Z*z,Z,4.31,.046,titanium if z<54 else aged,128)
for z in (6.2,8.094,9.84,24.847,39.864,44.849,54.847,56.314,65.17):
    body.lathe(Z*z,Z,[(-.131,4.295),(-.098,4.392),(.097,4.392),(.128,4.299)],tank2 if z<12 else aged,128)
    for k in range(48):
        a=tau*k/48
        d=cos(a)*X+sin(a)*Y
        p=4.389*d+Z*z
        body.tube(p,p+d*.039,.032,alu if z<12 else graphite,6)
# A blunt compound fairing with an unpressurised antenna cap.
crown=[(72.745,4.317),(73.406,4.273),(74.35,4.119),(75.18,3.894),(76.06,3.514),
       (76.9,3.026),(77.83,2.382),(78.67,1.7),(79.37,1.027),(79.807,.492),(79.949,.198),(79.96,.001)]
body.lathe(centre,Z,crown,shell,160)
for z,r in crown[1:9:2]:
    body.loop(Z*z,Z,r,.018,aged,96)
for k in range(12):
    a=k*tau/12+.091
    d=X*cos(a)+Y*sin(a)
    body.cable([d*(r+.003)+Z*z for z,r in crown[:-2]],.013,aged)
body.tube(Z*79.76,Z*79.93,.556,navy,48,.392)
body.tube(Z*79.9,Z*80.21,.324,aged,32,.18)
body.tube(Z*80.14,Z*80.53,.079,titanium)
body.build("M50   /   304L hull, thrust skirt and fairing")

# Seven deeply recessed, cold engines. The black interior is a proper bell
# with a smaller throat and a lip rather than a black cap on a cylinder.
engines=Part()
for i in range(7):
    d=cos(i*tau/6+.22)*X+sin(i*tau/6+.22)*Y
    p=centre if i==6 else d*2.45
    z=.17 if i==6 else 0
    p=p+Z*z
    engines.lathe(p,Z,[(1.214,1.009),(1.351,.985),(1.83,.914),(2.384,.763),
                       (2.876,.548),(3.276,.294),(3.601,.253),(3.791,.363)],nozzle,56)
    engines.lathe(p,Z,[(3.59,.201),(3.2,.298),(2.85,.51),(2.381,.705),(1.844,.855),
                       (1.351,.93),(1.216,.958),(1.214,1.009)],charfoil,56)
    engines.tube(p+3.561*Z,p+3.861*Z,.241,black,28)
    engines.tube(p+3.741*Z,p+4.701*Z,.428,heated,32)
    for j,(z,r) in enumerate([(1.244,1.009),(1.331,.993),(1.841,.921),(2.407,.764),(2.886,.559),
                              (3.374,.281),(3.775,.418),(4.201,.445),(4.451,.443)]):
        engines.loop(p+z*Z,Z,r,.026 if j<5 else .051,titanium if j in (0,4,6,8) else heated,36)
    for j in range(12):
        a=tau*j/12
        v=cos(a)*X+sin(a)*Y
        engines.cable([p+v*r+Z*h for r,h in [(.99,1.341),(.918,1.833),(.758,2.398),(.557,2.861),
                                                  (.293,3.304),(.394,3.808),(.439,4.3)]],.016,heated,6)
    for side in (-1,1):
        v=side*Z.cross(d)
        q=p+v*.481+Z*3.847
        engines.tube(q,q+Z*.462,.151,brushed,12)
        engines.cable([q,q+.397*Z,q+.28*v+.718*Z,q+.137*v+.979*Z],.09,heated,10)
        engines.bar(q+.131*Z,p+.772*Z+4.093*Z+.719*v,.107,.127,graphite,.013)
for k in range(36):
    a=tau*k/36
    d=cos(a)*X+sin(a)*Y
    t=Z.cross(d)
    q=d*4.185+4.09*Z
    engines.bar(q,q+Z*1.03+.14*d,.081,.103,heated,.014)
    if k%3:
        engines.bar(q+Z*.084,q+.833*Z+.14*d+.32*t,.042,.076,graphite,.008)
    else:
        engines.box(q+.402*Z+.149*d,(.363,.19,.546),tank2,.03,Matrix.Rotation(a,3,'Z'))
        engines.tube(q+.161*d+.387*Z,q+.324*d+.387*Z,.082,black,12)
engines.build("M50   /   seven cold bells, feed manifolds and skirt stiffeners")

# Six pinned landing frames. The compression strut carries the load from
# the hinged shoulder to the yoke. The outboard legs splay to 21.2 m.
legs=Part()
for j in range(6):
    a=tau*j/6
    rot=Matrix.Rotation(a,3,'Z')
    d=cos(a)*X+sin(a)*Y
    side=Z.cross(d)
    foot=d*10.6
    yoke=foot+Z*.881
    mount=d*4.31+Z*10.628
    knee=foot-d*2.043+Z*4.185
    strut=(knee-mount).normalized()
    legs.lathe(foot,Z,[(-.027,.015),(-.027,1.463),(.052,1.834),(.152,2.01),(.274,2.03),
                       (.294,1.946),(.162,1.536),(.163,.617),(.365,.442),(.415,.012)],tread,64)
    legs.loop(foot+.254*Z,Z,2.017,.043,heated,64)
    legs.loop(foot+.193*Z,Z,1.322,.044,wire,48)
    legs.tube(foot+.158*Z,yoke,.548,tank2,24,.331)
    legs.bolts(foot+.168*Z,Z,.689,16,.06,graphite)
    for k in range(14):
        v=cos(k*tau/14)*X+sin(k*tau/14)*Y
        legs.bar(foot+.528*v+.301*Z,foot+1.896*v+.193*Z,.102,.115,heated,.017)
    legs.box(mount-d*.036,(.612,1.446,2.518),skirt,.105,rot)
    for sign in (-1,1):
        q=mount+sign*side*.536
        legs.bar(q+1.184*Z-d*.095,q+.029*Z+d*.539,.24,.315,titanium,.033,side)
        legs.bar(q+d*.486,q-1.219*Z-d*.072,.241,.32,brushed,.028,side)
        legs.box(q+Z*.972,(.268,.362,.226),tank2,.023,rot)
        legs.tube(q+.167*d+.932*Z,q+.25*d+.932*Z,.069,graphite,6)
    for pivot,r,w in [(mount,.477,.814),(knee,.383,.698),(yoke,.296,.55)]:
        legs.tube(pivot-side*w,pivot+side*w,r,graphite,32)
        for sign in (-1,1):
            v=sign*side
            p=pivot+w*v
            legs.tube(p-.034*v,p+.119*v,.887*r,titanium,24,.773*r)
            legs.tube(p+.11*v,p+.166*v,.477*r,heated,24)
            legs.bolts(p+.132*v,v,.661*r,8,.034,steel_blue)
    legs.tube(mount,knee,.307,ram,32)
    legs.tube(mount+.143*strut,mount.lerp(knee,.644),.458,skirt,32)
    legs.lathe(mount,strut,[(.501,.452),(.721,.49),(1.04,.51),(2.285,.505),(3.465,.49),(3.831,.448)],
               silver if j%3 else kapton,32,.069)
    for i in range(8):
        p=mount+strut*(.62+i*.466)
        legs.tube(p-.034*strut,p+.046*strut,.546 if i<7 else .489,strap if i not in (0,7) else brushed,28)
    for k in range(11):
        p=mount.lerp(knee,.669+k*.011)
        legs.lathe(p,strut,[(-.044,.319),(-.009,.388),(.022,.377),(.049,.32)],wire,24)
    legs.tube(mount.lerp(knee,.641),mount.lerp(knee,.669),.462,titanium,32,.366)
    for sign in (-1,1):
        q=yoke+side*sign*.314
        p=knee+side*sign*.428
        legs.bar(p,q,.277,.357,skirt,.047,side)
        legs.bar(p+.145*d,q+.122*d,.212,.042,brushed,.011,side)
        t=4.079*d+side*sign*1.754+Z*6.797
        legs.tube(t,q,.116,titanium,16)
        legs.tube(t,t.lerp(q,.587),.191,aged,20)
        legs.tube(t.lerp(q,.526),t.lerp(q,.587),.214,graphite,20)
        legs.bar(t-.366*d,t+.281*d,.324,.526,heated,.052)
        legs.tube(t-.219*side,t+.219*side,.204,brushed,16)
        legs.bar(t+.016*d,p-.27*d,.113,.168,steel_blue,.018)
        a0=mount+side*sign*.48+.439*d
        for k in range(2):
            off=side*sign*k*.057
            legs.cable([a0+off+Z*.89,a0+off+Z*.423,a0+off+d*.41,a0+off+d*.581-.282*Z,
                     mount.lerp(knee,.317)+off+side*sign*.428+d*.324,
                     mount.lerp(knee,.597)+off+side*sign*.439+d*.284,
                     p+off+.232*d+.328*Z,p+off+.291*d,p+off+.21*d-Z*.219,
                     q+off+.147*d+Z*.532,q+off+.145*d],.035 if k==0 else .023,gasket if not k else sleeve,9)
    for k in range(4):
        p=knee.lerp(yoke,.115+k*.225)
        legs.bar(p-side*.491,p+side*.491,.156,.133,heated,.019)
        v=side*.419*(-1)**k
        legs.bar(p+v,knee.lerp(yoke,.314+k*.225)-v,.093,.079,titanium,.009)
    q=knee.lerp(yoke,.54)+d*.26
    legs.box(q,(.052,.72,.461),sulphur,.014,rot)
    mark("J"+str(j+1),q+.032*d,d,.318,black)
    legs.box(mount+.432*d+.554*Z,(.231,.616,.263),navy,.013,rot)
legs.build("M50   /   six landing frames, pinned oleos, cable loops and shoes")

# Longitudinal cable ducts, breakaway vent stacks and access closures.
systems=Part()
for j,a in enumerate([.48,1.371,2.238,3.71,4.558,5.42]):
    d=cos(a)*X+sin(a)*Y
    t=Z.cross(d)
    rot=Matrix.Rotation(a,3,'Z')
    for k,r in enumerate([.109,.063,.048]):
        y=(-.112,.061,.182)[k]
        p=d*4.425+t*y
        systems.tube(p+Z*7.925,p+Z*(67.25 if j%2 else 63.76),r,aged if k else tank2,16)
        for z in (10.31,13.91,20.434,26.147,31.371,36.896,41.693,47.48,52.084,56.147,62.58):
            systems.tube(p+Z*z,p+Z*(z+.132),r+.023,graphite,12)
            systems.loop(p+Z*(z+.143),Z,r+.022,.018,titanium,12)
        systems.cable([p+8.07*Z,p+7.832*Z,p+.013*t+Z*7.681,p-.219*d+Z*7.539,p-.521*d+Z*7.537],r,heated)
    for k in range(23):
        z=8.186+k*2.475
        p=d*4.467+Z*z
        systems.box(p,(.309,.538,.097),titanium,.017,rot)
        for sign in (-1,1):
            systems.tube(p+.258*sign*t,p+.258*sign*t+.177*d,.021,graphite,6)
    for lo,hi in [(11.238,13.136),(16.171,19.912),(20.799,25.845),
                  (28.17,32.687),(35.564,39.714),(40.134,44.446),
                  (47.221,51.613),(52.669,55.845),(57.91,61.886)]:
        systems.box(4.532*d+Z*((lo+hi)/2),(.106,.521,hi-lo),shell if lo>21 else tank2,.041,rot)
    z=67.14 if j%2 else 63.67
    systems.box(4.381*d+Z*z,(.427,.58,.61),shell,.051,rot)
    systems.box(4.602*d+Z*(z+.023),(.047,.448,.443),graphite,.023,rot)
    for i in range(6):
        systems.box(4.644*d+Z*(z-.142+.064*i),(.073,.426,.025),titanium,.006,rot)
for j in range(6):
    a=tau*j/6+.24
    d=cos(a)*X+sin(a)*Y
    t=Z.cross(d)
    rot=Matrix.Rotation(a,3,'Z')
    for z,r in [(14.71,4.333),(72.461,4.29)]:
        q=d*r+Z*z
        systems.box(q,(.746,1.323,1.117),aged if z<20 else shell,.191,rot)
        systems.box(q+.36*d,(.169,1.101,.79),graphite,.063,rot)
        for axis,offset in [(d+.36*Z,.134*Z),(t-.32*Z,t*.461),(-t-.32*Z,-t*.461)]:
            axis=axis.normalized()
            p=q+offset+.285*d
            systems.lathe(p,axis,[(0,.096),(.12,.132),(.228,.201),(.294,.239),(.295,.19),(.045,.067)],heated,24)
            systems.tube(p+.095*axis,p+.113*axis,.104,black,20)
            systems.loop(p+.291*axis,axis,.217,.017,titanium,24)
        for i in (-1,1):
            systems.box(q+.45*d+.421*i*t+Z*.29,(.057,.131,.074),scarlet,.011,rot)
# Recessed flight deck lights under individual pressure hoods.
for a in (4.14,4.394,4.648,4.902,5.156,5.41,.526,.78,1.034):
    d=cos(a)*X+sin(a)*Y
    rot=Matrix.Rotation(a,3,'Z')
    p=4.31*d+70.132*Z
    systems.box(p,(.201,.911,1.374),aged,.086,rot)
    systems.box(p+.092*d,(.121,.856,1.306),navy,.055,rot)
    systems.box(p+.155*d,(.026,.711,1.124),glass,.011,rot)
    systems.box(p+.148*d+.704*Z,(.367,.931,.074),ivory,.022,rot)
    systems.box(p+.176*d-.643*Z,(.132,.887,.055),titanium,.015,rot)
# Tangent plates let the ship name sit flat without floating off the barrel.
for a in (3.981,5.77,1.914):
    d=cos(a)*X+sin(a)*Y
    t=Z.cross(d)
    rot=Matrix.Rotation(a,3,'Z')
    for i in range(2):
        q=4.269*d+Z*(61.873-i*2.317)
        systems.box(q,(.155,2.805,2.398),shell,.071,rot)
    mark("M 50 L",d*4.359+Z*61.959,d,.872,blueblack)
    mark("MERIDIAN",d*4.363+Z*60.78,d,.408,blueblack)
    systems.box(d*4.36+60.27*Z,(.02,2.261,.121),scarlet,0,rot)
    for j in range(3):
        systems.box(d*4.365+(59.941-j*.168)*Z-t*.618,(.025,.983-.181*j,.08),blueblack,0,rot)
    for j in (-1,1):
        q=4.318*d+Z*17.762+t*.651*j
        systems.box(q,(.113,.945,1.456),tank2,.036,rot)
        systems.box(q+.061*d,(.032,.862,1.347),tank,.009,rot)
        for k in range(4):
            for side in (-1,1):
                v=q+d*.081+t*.363*side+Z*(k-1.5)*.354
                systems.tube(v,v+.031*d,.029,graphite,6)
# Intermediate isolation lock, with a return drum above each leaf pair.
for a in (5.96,pi):
    d=cos(a)*X+sin(a)*Y
    t=Z.cross(d)
    rot=Matrix.Rotation(a,3,'Z')
    h=4.205*d+Z*42.18
    systems.box(h,(.38,3.31,4.324),tank2,.14,rot)
    systems.box(h+.194*d,(.154,2.987,3.984),blueblack,.071,rot)
    for sign in (-1,1):
        c=h+.244*d+.725*t*sign
        systems.box(c,(.146,1.427,3.816),aged,.065,rot)
        systems.box(c+.068*d,(.033,1.29,3.329),shell,.014,rot)
        for k in range(5):
            p=c+.052*d+sign*.787*t+(k-2)*.792*Z
            systems.box(p,(.239,.21,.26),titanium,.025,rot)
            systems.tube(p-.137*Z+.118*d,p+.137*Z+.118*d,.05,heated,12)
        systems.box(c+.113*d+.843*Z,(.083,.938,.41),navy,.017,rot)
        mark("PL  04" if sign==1 else "CARGO",c+.161*d+.844*Z,d,.18,white)
        systems.box(c+.116*d-1.228*Z,(.064,1.02,.122),scarlet,.023,rot)
    systems.box(h+.221*d+2.171*Z,(.537,3.152,.231),tank2,.054,rot)
    systems.tube(h+.432*d+2.17*Z-1.451*t,h+.432*d+2.17*Z+1.451*t,.113,brushed,20)
for a in (1.05,3.989,5.086):
    d=cos(a)*X+sin(a)*Y
    t=Z.cross(d)
    rot=Matrix.Rotation(a,3,'Z')
    # A thermal expansion loop offsets from the long lower return.
    for k in range(3):
        p=d*4.412+t*(k-.52)*.199
        radius=(.113,.051,.039)[k]
        systems.cable([p-.213*d+Z*24.09,p+Z*24.331,p+Z*32.532,p+.11*d+Z*32.927,
                       p+.11*d+Z*34.82,p+Z*35.228,p+Z*53.587,p-.317*d+Z*53.917],
                      radius,(aged,graphite,titanium)[k],12)
        for z in (25.837,31.226,35.676,39.632,45.13,49.37,52.478):
            systems.tube(p+Z*z,p+Z*(z+.098),radius+.02,tank2,12)
    for n in range(13):
        z=25.133+n*2.304
        systems.box(d*4.442+.079*t+Z*z,(.319,.793,.087),heated,.009,rot)
systems.build("M50   /   RCS quads, ports, weld covers and harness raceways")
# External cargo lift, parked at the transfer lock with both threshold gates shut.
def edge_rail(part,a,b,spacing=1.39):
    count=max(1,round((b-a).length/spacing))
    for j in range(count+1):
        q=a.lerp(b,j/count)
        part.tube(q,q+Z*1.093,.042,titanium,10)
        part.tube(q,q+Z*.139,.069,graphite,10)
    part.tube(a+Z*1.096,b+Z*1.096,.051,sulphur,12)
    part.tube(a+Z*.562,b+Z*.562,.031,steel_blue,10)
    part.bar(a+Z*.087,b+Z*.087,.049,.172,tank2,.012)

lift=Part()
for a,width,z in [(pi,1.94,65.68),(4.255,2.41,65.69)]:
    d=cos(a)*X+sin(a)*Y
    side=Z.cross(d)
    rot=Matrix.Rotation(a,3,'Z')
    p=d*4.294+Z*(z+1.551)
    lift.box(p-d*.212,(.611,width+.81,3.923),shell,.168,rot)
    lift.box(p+.074*d,(.211,width+.438,3.423),navy,.089,rot)
    for j in (-1,1):
        q=p+d*.157+side*width*.251*j
        lift.box(q,(.151,width*.492,3.118),aged,.047,rot)
        lift.box(q+d*.08,(.052,width*.445,2.922),ivory,.021,rot)
        lift.box(q+d*.109+Z*.613,(.069,width*.275,.589),graphite,.028,rot)
        lift.box(q+d*.147+Z*.613,(.018,width*.221,.484),glass,.007,rot)
        for k in (-1,1):
            lift.box(q+Z*k*1.308+d*.133,(.048,width*.337,.116),titanium,.014,rot)
        for k in range(4):
            q=p+d*.204+side*j*(.5*width+.109)+(k-1.5)*.84*Z
            lift.box(q,(.16,.177,.461),titanium,.026,rot)
            lift.tube(q-.16*Z+d*.086,q+.16*Z+d*.086,.049,graphite)
    mark("L66    /    TRANSFER",p+d*.111+1.852*Z,d,.199,blueblack)
lift.box(p-d*.163+Z*2.322,(1.448,3.406,.829),aged,.092,rot)
lift.box(p+d*.601+Z*2.334,(.113,2.66,.518),blueblack,.035,rot)
mark("CAPACITY    4 000 kg",p+d*.666+Z*2.341,d,.193,white)
for j in (-1,1):
    q=d*4.271+j*side*1.476
    for i in range(21):
        z=7.12+i*3.035
        lift.box(q+Z*z-d*.248,(.992,.381,.289),titanium,.031,rot)
        lift.box(q+Z*z+d*.129,(.246,.343,.31),shell,.025,rot)
    lift.box(q+.268*d+37.63*Z,(.242,.209,61.211),tank2,.034,rot)
    lift.box(q+.401*d+37.63*Z,(.073,.176,61.126),brushed,.012,rot)
    lift.tube(q+.659*d+Z*65.558,q+.659*d+Z*69.45,.048,gasket,8)
    lift.tube(q+.101*d+Z*7.02,q+.101*d+Z*68.349,.039,wire,8)
    for z in (65.748,66.056,67.617):
        lift.tube(q+.386*d+Z*z-side*.196,q+.386*d+Z*z+side*.196,.192,graphite,16)
    lift.bar(q+.304*d+Z*67.803,q+2.991*d+Z*65.424,.166,.147,steel_blue,.017)
    lift.box(q+d*.28+Z*7.28,(.432,.302,.678),scarlet,.041,rot)
    edge_rail(lift,q+.202*d+Z*65.653,q+2.959*d+Z*65.653)
lift.box(5.847*d+Z*65.476,(2.986,3.225,.357),tank2,.049,rot)
lift.box(5.851*d+Z*65.669,(2.889,3.117,.067),tread,.015,rot)
for i in range(6):
    q=d*4.451+Z*65.142+side*(i-2.5)*.556
    lift.bar(q,q+d*2.84,.124,.313,titanium,.023)
edge_rail(lift,7.269*d+Z*65.695-side*1.448,7.269*d+Z*65.695+side*1.448)
lift.build("M50   /   pressure locks, lift carriage, arrested ropes and outer rails")

# Lattice mast. Main chords are continuous, with external splices and gussets.
layer=collection("85   /   S1   ·   K-1 service structure")
origin=group("K-1   /   pad-mounted access tower", (136,-727,.18))
mast=Part()
corners=[V((x,y,0)) for x,y in [(-2.59,-2.82),(2.59,-2.82),(2.59,2.82),(-2.59,2.82)]]
decks=[.63,5.192,9.644,13.129,18.354,22.812,26.493,31.44,35.61,
       40.273,44.813,49.012,52.722,56.493,61.44,65.61,69.999,74.813,78.595]
# The framed openings, deck beams and swing heads share anchor heights.
swing_levels=[(13.129,2.144),(56.493,1.722),(65.61,2.489),(40.273,2.284)]
for j,q in enumerate(corners):
    mast.box(q+.312*Z,(1.735,1.72,.662),tread,.076)
    mast.box(q+.69*Z,(1.193,1.193,.147),steel_blue,.022)
    mast.bolts(q+.779*Z,Z,.491,8,.063,titanium)
    mast.tube(q+.593*Z,q+79.166*Z,.342,aged,20,.238)
    for k in (-1,1):
        mast.bar(q+.799*Z+.445*k*X,q+2.124*Z,.146,.298,titanium,.017)
    for i,z in enumerate(decks):
        r=.36-z*.00132
        mast.tube(q+(z-.29)*Z,q+(z+.337)*Z,r+.034,scarlet if i in (3,9,13,15) else tank2,16)
        mast.tube(q+(z-.021)*Z,q+(z+.068)*Z,r+.082,brushed,16)
        mast.bolts(q+(z+.071)*Z,Z,r+.024,8,.034,graphite)
for i,z in enumerate(decks):
    for j,q in enumerate(corners):
        v=corners[(j+1)%4]
        mast.bar(q+z*Z,v+z*Z,.239,.336,tank2,.031)
        if i==0:
            continue
        a=q+Z*decks[i-1]
        b=v+Z*decks[i-1]
        # Offset diagonals clear the service-lift openings.
        if j!=1 or i not in (4,10,14,16):
            mast.tube(a,v+z*Z,.102,aged,10)
            mast.tube(b,q+z*Z,.102,aged,10)
            midpoint=(a+v+z*Z)/2
            d=(v-q).normalized().cross(Z)
            mast.tube(midpoint-.152*d,midpoint+.152*d,.213,brushed,8)
        for p in (q,v):
            mast.bar(p+z*Z+(v-q).normalized()*(.494 if p==q else -.494),p+(z-.543)*Z,.187,.123,steel_blue)
    if i not in (2,4,5,7,10,12,14):
        mast.box((0,0,z-.171),(5.432,5.956,.342),graphite,.046)
        mast.box((0,0,z+.029),(5.361,5.91,.058),tread,.009)
        edge_rail(mast,V((-2.501,2.75,z+.052)),V((2.49,2.75,z+.052)))
        edge_rail(mast,V((-2.501,-2.75,z+.052)),V((2.49,-2.75,z+.052)))
for j in range(4):
    p=V((-1.996,-1.87+1.192*j,.847))
    r=[.423,.327,.264,.189][j]
    mast.tube(p,p+72.1*Z,r,[ivory,silver,navy,aged][j],20)
    for i in range(21):
        q=p+Z*(1.167+3.39*i)
        mast.tube(q,q+.156*Z,r+.052,graphite,16)
        mast.loop(q+.041*Z,Z,r+.051,.034,alu,20)
    mast.cable([p+71.944*Z,p+72.47*Z,p+.221*X+72.78*Z,p+.513*X+72.92*Z,
                p+1.243*X+72.94*Z,p+1.484*X+72.726*Z,p+1.496*X+72.261*Z],r,aged,16)
for j in (-1,1):
    p=V((1.18+j*.546,2.311,.744))
    mast.bar(p,p+77.907*Z,.112,.148,brushed,.021)
    mast.tube(p+.129*Y,p+.129*Y+77.82*Z,.036,strap,9)
    for i in range(14):
        q=p+(3.234+5.319*i)*Z
        mast.bar(q,q+.498*Y,.109,.094,graphite,.008)
for k in range(217):
    p=V((1.18,2.371,.97+k*.358))
    mast.tube(p-.546*X,p+.546*X,.034,titanium,9)
for k in range(45):
    p=V((1.18,2.318,2.031+k*1.703))
    mast.cable([p+X*.569*cos(a)+Y*.696*sin(a) for a in [i*pi/12 for i in range(13)]],.031,aged,8)
for j in range(5):
    p=V((-.934+j*.448,-2.915,.856))
    mast.tube(p,p+63.731*Z,.131 if j<3 else .08,aged if j%2 else steel_blue,12)
    for z in (5.62,13.648,22.144,31.19,38.863,44.668,52.419,61.19):
        mast.tube(p+z*Z,p+(z+.181)*Z,.163,titanium,14)
for k in range(13):
    mast.box((0,-2.998,1.928+k*4.993),(2.229,.356,.149),titanium,.018)
# Weather enclosure and lift motor. A small covered control room is offset east.
mast.box((.937,-.892,71.281),(2.399,2.41,2.921),aged,.088)
for i in range(3):
    p=V((.218+i*.742,-2.133,71.614))
    mast.box(p,(.671,.086,.764),navy,.029)
    mast.box(p-.057*Y,(.604,.045,.698),glass,.019)
mast.box((0,0,78.898),(3.182,2.81,.586),aged,.063)
mast.tube(Z*79.121,Z*80.946,.116,titanium,16)
for i in range(3):
    mast.tube(Z*79.191+X*(i-1)*.503,Z*(80.653+.617*(i%2))+X*(i-1)*.503,.042,steel_blue)
mast.tube(Z*80.763,Z*80.954,.341,graphite,24)
mast.build('K-1   /   triangulated mast, landings, risers and hoist')
# Slow incandescent envelope. No simulated plume or energy source inside the nozzle.
beacon_lens=finish("K-1   /   occulting red beacon",(.299,.002,.001),.093,.352)
graph=beacon_lens.node_tree
emitter=graph.nodes['Principled BSDF']
flash=graph.nodes.new('ShaderNodeMath')
flash.location=(-254,-273)
flash.operation='MULTIPLY'
path=graph.nodes.new('ShaderNodeLightPath')
path.location=(-534,-316)
graph.links.new(path.outputs['Is Camera Ray'],flash.inputs[0])
emitter.inputs['Emission Color'].default_value=(1,.006,.0009,1)
graph.links.new(flash.outputs[0],emitter.inputs['Emission Strength'])
beacon_lens.cycles.emission_sampling='NONE'
for i in range(-1,31):
    for f,strength in [(0,9),(38,9),(64,925),(78,925),(113,9)]:
        flash.inputs[1].default_value=strength
        flash.inputs[1].keyframe_insert('default_value',frame=i*126+f)
beacon_body=Part()
beacon_body.lathe(centre,Z,[(80.928,.282),(81.192,.284),(81.27,.261),(81.356,.158),(81.38,.001)],beacon_lens,36)
beacon_body.loop(Z*81.233,Z,.28,.018,heated,24)
beacon_body.build("K-1   /   red obstruction lamp   ·   2.1 s period")

# Fold-back arms hinge here, with insulated bends reaching the mating flanges.
arms=Part()
for i,(z,width) in enumerate(swing_levels):
    root=V((2.361,0,z))
    end=V((13.339,0,z))
    arms.tube(root-1.041*Z,root+1.382*Z,.539,steel_blue,24)
    for k in (-1,1):
        arms.tube(root+Z*k*.783,root+Z*k*.916,.716,titanium,24)
        arms.bolts(root+Z*k*.925,Z*k,.584,14,.042,graphite)
    arms.bar(root-.479*X-.135*Z,end-.135*Z,width,.253,tread,.026)
    for j in (-1,1):
        y=width*.483*j
        a=root+Y*y
        b=end+Y*y
        edge_rail(arms,a,b)
        for h in (-.14,-1.41):
            arms.bar(a+h*Z,b+h*Z,.147,.159,titanium,.014)
        for k in range(8):
            p=a.lerp(b,k/8)
            q=a.lerp(b,(k+1)/8)
            arms.bar(p-1.417*Z,q-.159*Z,.116,.118,aged,.017)
            arms.bar(p-.131*Z,p-1.416*Z,.107,.107,steel_blue,.011)
        arms.bar(a-3.616*Z,a+4.714*X-1.42*Z,.211,.232,steel_blue,.016)
        anchor=a-3.61*Z
        arms.bar(anchor,X*2.53+Z*anchor.z+2.79*Y*j,.236,.338,graphite,.022)
    for k in range(7):
        p=root+1.612*X*k-Z*.423
        arms.bar(p-Y*.581*width,p+Y*.581*width,.11,.157,graphite,.013)
    if i<2:
        for j in range(3):
            q=root+Y*((j-1)*.499)-Z*.846
            r=.214 if j==1 else .139
            arms.cable([q-2.37*X-2.622*Z,q-2.34*X-.682*Z,q-2.173*X-.347*Z,
                        q-1.691*X-.111*Z,q-1.274*X,q+X*10.582],r,ivory if j else silver,16)
            for k in range(6):
                a=q+X*(1.21+1.704*k)
                arms.tube(a,a+.101*X,r+.037,tank2,16)
                arms.tube(a+.109*X,a+.132*X,r+.039,graphite,16)
            arms.tube(q+10.348*X,q+11.682*X,r+.092,heated,20)
            for k in range(7):
                arms.loop(q+X*(10.516+.099*k),X,r+.094,.033,aged,20)
        arms.box(end+.311*X-.645*Z,(.623,2.091,1.602),titanium,.13)
        arms.box(end+.328*X-.082*Z,(.764,2.25,.296),sulphur,.036)
    else:
        # Access is enclosed only at the cabin end.
        for k in range(4):
            p=end-X*(.347+.524*k)
            arms.bar(p+3.422*Z-Y*1.32,p+3.422*Z+Y*1.32,.126,.234,aged,.021)
            for j in (-1,1):
                q=p+Y*1.228*j
                arms.bar(q,q+3.442*Z,.114,.131,titanium,.013)
        arms.box(end-1.061*X+3.586*Z,(2.815,2.882,.141),ivory,.028)
        arms.box(end+.19*X,(.676,width,.198),sulphur,.024)
    for k in range(5):
        q=root+X*(6.184+.396*k)-.783*Z-Y*.54*width
        arms.box(q,(.366,.056,.384),scarlet if k%2 else ivory,.012)
    mark(("FUEL","OX","CREW","PL 04")[i],root+3.482*X-Y*(width*.49+.109)-.826*Z,-Y,.38,white)
    arms.box(root+3.482*X-Y*(width*.49+.047)-.826*Z,(1.816,.104,.618),navy,.042)
arms.build('K-1   /   hinged fuel and oxidizer arms, enclosed crew interface')

# Pipe bridges terminate at the local valve rack and vacuum-jacketed day tanks.
origin=group('K-1   /   liquid transfer compound',(136,-727,.18))
station=Part()
# Horizontal day tanks. Use the same datums for the shell, relief heads,
# saddle foundations and the hose runs in welds.py.
day_tanks=[(V((-14.81-4.91*i,-18.29-1.686*(i%2),2.193)),
            (1.403,1.537,1.468)[i],3.86+.397*i) for i in range(3)]
for i,(p,r,length) in enumerate(day_tanks):
    station.lathe(p,Y,[(-length-1.26,.062),(-length-1.19,.628),(-length-.967,r*.725),
        (-length-.54,r*.937),(-length,r),(length,r),(length+.54,r*.937),(length+.967,r*.725),
        (length+1.19,.628),(length+1.26,.062)],ivory if i!=2 else aged,48)
    for sign in (-1,1):
        q=p+sign*Y*length*.653
        station.box((q.x,q.y,.416),(r*2.313,.864,.861),tread,.062)
        station.loop(q,Y,r,.135,tank2,40)
        for j in (-1,1):
            station.bar(q+j*.652*X-Z*1.528,q+j*1.482*X-Z*.872,.252,.248,navy,.024)
        station.loop(p+length*sign*Y,Y,r,.047,titanium,40)
    for k in range(6):
        station.loop(p+Y*(k-2.5)*length*.336,Y,r,.024,aged,40)
    q=p+Y*(length+1.21)
    station.tube(q-.132*Y,q+.513*Y,.468,graphite,20)
    station.tube(q+.456*Y,q+.574*Y,.542,brushed,24)
    station.bolts(q+.58*Y,Y,.458,12,.041,graphite)
    height=1.163+.447*i
    elbow=V((q.x,-4.87-i*.63,height))
    stop=V((-1.996,-4.87-i*.63,height))
    station.cable([q+.523*Y,q+1.037*Y,q+1.516*Y-.119*Z,q+1.812*Y-.456*Z,
                   V((q.x,q.y+2.11,height)),elbow-Y*.862,elbow-.24*Y+.24*X,elbow+.957*X,
                   stop-X*.834,stop-.214*X+.24*Y,stop+Y*.871,V((-1.996,-1.87+1.192*i,height))],
                   .174+.022*i,ivory if i!=1 else silver,18)
    station.tube(q+Y*.91,q+Y*1.133,.283,steel_blue,18)
    station.tube(q+Y*.999,q+Y*.999+Z*.612,.103,titanium,12)
    station.loop(q+Y*.999+Z*.612,Z,.251,.041,scarlet,20)
    for k in range(4+i*2):
        a=stop-X*(1.73+2.766*k)
        station.tube(a-.077*X,a+.098*X,.248,titanium,20)
        station.loop(a+.091*X,X,.242,.044,graphite,16)
    station.tube(p+Z*r,p+Z*(r+.672),.37,navy,18)
    station.tube(p+Z*(r+.572),p+Z*(r+.693),.452,tank2,20)
    station.box(p+r*X,(.096,2.367,.851),blueblack,.017)
    mark(('LOX 01','LOX 02','LCH4')[i],p+(r+.053)*X,X,.51,white)
for j in range(8):
    p=V((-4.25-2.6*j,-5.475,.12))
    station.box(p,(.675,2.22,.263),tread,.032)
    for k in (-1,1):
        station.bar(p+Y*k*.977,p+Y*k*.977+Z*2.324,.163,.133,steel_blue,.017)
    for i in range(3):
        q=p+Z*(.82+i*.417)
        station.bar(q-.991*Y,q+.991*Y,.107,.123,titanium,.012)
for j in range(5):
    q=V((-10.2-j*2.174,-10.1,.663))
    station.box(q,(1.548,1.257,1.353),aged if j%2 else navy,.069)
    for k in range(6):
        station.box(q+.64*Y+(.463-.122*k)*Z,(1.198,.08,.051),graphite,.011)
    for k in (-1,1):
        station.cable([q+.667*Z+k*.462*X,q+.85*Z+k*.462*X+.266*Y,
                        q+.792*Z+k*.462*X+1.003*Y,q-.066*Z+k*.462*X+1.203*Y,
                        q-.247*Z+k*.462*X+1.478*Y,q-.167*Z+k*.462*X+3.967*Y],.064,gasket)
station.build('K-1   /   vacuum jackets, day tanks, purge rack and transfer lines')
print('S1: M50-L 80.53 m, 8.64 m barrel / K-1 81.38 m above sintered surface',flush=True)
