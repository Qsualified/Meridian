"""Radial dust collar, removable skirt and service infrastructure."""
section("27   /   Lock A retrofit")
anchor=V((0,0,2.65))
# Overhead maintenance hood. Each bay has its own stiffening, ties and guide tubes.
for j in range(14):
    a=radians(-81.25+12.5*j)
    d=V((sin(a),0,cos(a)))
    u=V((cos(a),0,-sin(a)))
    rot=Matrix.Rotation(a,3,'Y')
    q=anchor+d*2.649-Y*.537
    box(q,(.57,1.94,.101),steel if j in (0,3,11) else wrap,.018,rot)
    box(q-d*.076+u*.281,(.061,2.041,.131),alu,0,rot)
    box(q-Y*.977,(.58,.066,.18),oxide,0,rot)
    for i in [-1,1]:
        p=q-d*.092+u*.218*i
        axial(p+Y*.512,p-Y*.946,.023,steel,10)
        for k in range(4):
            v=p+Y*(.511-k*.442)
            axial(v,v-d*.065,.028,oxide,8)
        p=q-Y*1.023+u*.212*i
        axial(p,p+Y*.034,.022,alu,6)
    if j in [2,4,8,11]:
        chord(q-d*.032-Y*.73,q-d*.524+Y*.184,.086,.084,alu)
    if j==7:
        box(q-d*.221,(.436,.554,.248),steel,.019,rot)
        axial(q-d*.22-Y*.277,q-d*.22-Y*.469,.113,dark,32)
        axial(q-d*.22-Y*.471,q-d*.22-Y*.482,.094,glass,32)
for side in [-1,1]:
    v=anchor+X*side*2.661-Y*1.323
    box(v-Z*1.118,(.21,.29,2.769),steel,.035)
    box(v-Z*2.469,(.882,.967,.482),dust,.036)
    for j in range(5):
        p=v+X*.106*side-Z*(1.56-j*.178)
        box(p,(.037,.312,.069),ochre if j%2 else oxide)
    for n in range(4):
        q=anchor+X*side*(2.294+.076*n)+Z*.014*n
        line([q-Y*.42,q-Y*1.19+Z*.54,q-Y*1.37+Z*1.04-X*side*.18,
              anchor+X*side*1.63-Y*(1.267+n*.06)+Z*1.824,anchor+X*side*.931-Y*(1.32+n*.042)+Z*2.278,
              anchor+X*side*.409-Y*1.282+Z*2.41,anchor+Y*.24+Z*2.526],.028,dark if n%3 else alu)
        v=q-Y*.366
        axial(v,v-Y*.132,.056,steel,12)
    q=V((2.77*side,-2.69,.086))
    box(q,(1.212,1.72,.141),steel,.019)
    for i in range(2):
        v=q+Y*.579*(i-.5)
        round_bin(v,.072,1.194,.235,mirror,36)
        round_bin(v,.251,.306,.244,steel)
        round_bin(v,1.061,1.125,.25,ochre)
        round_bin(v,1.185,1.268,.188,steel)
        line([v+Z*1.248,v+Z*1.526+X*side*.287,v+Z*.964+X*side*.491,q+X*.674*side+Y*.834+Z*.332],.027,dark)
# Dust threshold abrasions and scuffed traction strips
for i in range(9):
    y=2.045+i*.36
    p=V((0,-y,1.432-.158*i))
    for j in range(11):
        x=rng.uniform(-.79,.782)
        q=p+X*x-Y*.159+Z*.0013
        box(q,(rng.uniform(.013,.088),rng.uniform(.004,.029),.0017),dust,0,rotate(rng.uniform(-.33,.33)))
# Witness marks, edge break and individual cable sockets
for n in range(64):
    a=n*tau/64
    rot=Matrix.Rotation(a,3,'Y')
    d=rot@Z
    q=anchor+d*1.51-Y*.348
    box(q,(.116,.055,.036),alu if n%3 else oxide,0,rot)
    if n%3:
        axial(q+Y*.022,q-Y*.048,.015,steel,6)
for j in [-1,1]:
    q=anchor+X*j*1.58-Y*.338+Z*1.02
    for k in range(4):
        p=q+Z*.086*k
        axial(p,p-Y*.078,.034,alu,16)
        line([p-Y*.06,p-Y*.276-X*j*.088,p-Y*.222+X*j*.383-Z*.242,anchor+X*j*1.992+Z*.54-Y*.236],.016,dark if k else ochre)
finish("Sill and canopy")

# Machined double knife edge, insulating break and the inset seal retainer.
# The dust wiper is outside the pressure lands. The two bearing surfaces
# remain uninterrupted when the plug rotates home.
for r0,r1,begin,end,m in (
        (1.1975,1.201,.091,.364,steel),
        (1.198,1.214,.371,.397,alu),
        (1.215,1.225,.392,.399,steel),
        (1.225,1.23,.393,.401,alu),
        (1.246,1.256,.403,.416,steel),
        (1.27,1.28,.404,.415,alu),
        (1.286,1.291,.408,.415,dark),
        (1.299,1.302,.378,.384,steel),
        (1.364,1.374,.377,.404,alu),
        (1.378,1.381,.396,.403,steel),
        (1.394,1.402,.395,.404,dark),
        (1.42,1.428,.377,.388,steel)):
    axial(anchor-Y*begin,anchor-Y*end,r1,m,192,r0)
for i in range(16):
    a=tau*(i+.5)/16
    rot=Matrix.Rotation(a,3,'Y')
    d=rot@Z
    u=rot@X
    q=anchor-Y*.408+1.55*d
    # Rollers, grease caps, open rectangular locking jaw.
    box(q,(.181,.053,.126),steel,.012,rot)
    box(q-.031*Y,(.133,.014,.089),dark,.004,rot)
    for h in (-1,1):
        v=q+.073*h*u
        box(v-Y*.039,(.023,.065,.11),alu,.004,rot)
        axial(v-u*.024,v+u*.024,.023,alu,12)
        axial(v-Y*.051,v-Y*.081,.009,steel,6)
        v=q+u*(h*.144)-d*.014+Y*.063
        box(v,(.084,.082,.081),alu,.008,rot)
        axial(v-Y*.039,v-Y*.055,.021,steel,16)
        axial(v-Y*.055,v-Y*.062,.012,dark,6)
    v=q-Y*.055+d*.025
    axial(v-u*.064,v+u*.064,.015,alu,16)
    axial(v-u*.041,v+u*.041,.024,steel,24)
    # Adjacent removable tongue and the inspection colour mark on each pin.
    v=q+u*.193-Y*.012
    box(v+Y*.047,(.049,.091,.081),steel,0,rot)
    box(v,(.031,.003,.054),orange if i in [0,4,8,12] else alu,0,rot)
    for j in (-1,1):
        w=q+j*.049*u+d*.071+Y*.037
        axial(w,w-Y*.012,.012,dark,8)
        axial(w-Y*.012,w-Y*.017,.007,alu,6)
for n,r in [(32,1.33),(48,1.465)]:
    for i in range(n):
        rot=Matrix.Rotation(i*tau/n,3,'Y')
        q=anchor-Y*.38+(rot@Z)*r
        axial(q+.001*Y,q-Y*.006,.032,steel,20,.023)
        axial(q-Y*.02,q-Y*.03,.007,dark,6)
        if i%5 in (1,2):
            box(q+rot@V((.019,-.018,.007)),(.027,.003,.006),ochre,0,rot)
# Inner barrel guide rail and a stop block on the upper and lower jambs.
for j in (-1,1):
    for i in (-1,1):
        a=i*(pi/2-.49*j)
        rot=Matrix.Rotation(a,3,'Y')
        d=rot@Z
        u=rot@X
        p=anchor+d*1.209-Y*.198
        box(p,(.107,.349,.046),steel,.008,rot)
        box(p-d*.024,(.066,.287,.028),dark,.005,rot)
        for k in (-1,1):
            v=p+Y*k*.114-d*.044
            axial(v,v+d*.009,.014,alu,12)
            axial(v,v-d*.004,.008,steel,6)
# Vacuum services and tie points, high on the port quadrant. Branches to
# the service connectors and the cable gland of each inspection lamp.
for i in range(3):
    path=[]
    for k in range(26):
        a=-2.21+.057*k
        d=V((sin(a),0,cos(a)))
        q=anchor+d*(1.739+.038*i)-Y*(.329+.025*cos(a*17))
        path.append(q)
        if k%5==0:
            rot=Matrix.Rotation(a,3,'Y')
            box(q+Y*.018,(.034,.088,.043),steel,.004,rot)
            box(q-Y*.029,(.017,.016,.047),alu,0,rot)
    line(path,.0155,dark if i!=1 else cloth)
    q=path[-1]
    t=q-X*.48-Y*.116+Z*.096
    line([q,q+Z*.139-X*.124-Y*.039,t+Z*.26-X*.098,t],.0155,dark)
    axial(t,t-Y*.059,.028,alu,10)
    axial(path[0],path[0]+Y*.121,.033,alu,12)
for i in (-1,1):
    p=anchor+X*i*1.618+Z*.813-Y*.347
    box(p,(.293,.229,.185),steel,.021)
    box(p-Y*.119,(.269,.039,.162),dark,.012)
    decal("HATCH HOLD" if i>0 else "VENTED",p-Y*.14,-Y,.218)
    for k in (-1,1):
        for j in (-1,1):
            w=p+X*k*.116+Z*j*.063-Y*.138
            axial(w,w-Y*.007,.009,alu,6)
# Dust thrown up from the entry grating streaks the sill and first contact
# surfaces. Use long dragged nicks on the aluminium, ragged flecks on the paint.
wear=random.Random(927)
for i in range(254):
    a=pi+wear.gauss(0,.59)
    rot=Matrix.Rotation(a,3,'Y')
    d,u=rot@Z,rot@X
    h=wear.uniform(1.228,1.365)
    if h<1.296:
        h=wear.uniform(1.201,1.212)
        edge=.3972
    else:
        edge=.3803
    p=anchor+d*h-Y*edge
    length=wear.uniform(.004,.077)
    width=wear.uniform(.00032,.002)
    lift=wear.uniform(-.013,.013)
    solid([p-u*length*.5,p+d*width,p+u*length*.5+d*lift,p-d*width],[(0,1,2,3)],dust if i%4 else alu)
finish("Capture shoes, vacuum jacket and seal seats")


