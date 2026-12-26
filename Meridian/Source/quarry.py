"""Q02 open face, aggregate screening, arc furnace and precast transfer shop."""
section("78   /   Q02 • bench mining")
enamel_q=material("Ochre / group 4 machinery",(.431,.187,.044),.278,.57,64)
strom=material("Reduced titanium cladding",(.258,.256,.231),.656,.541,41)
brick=material("Sintered converter refractories",(.174,.102,.065),.18,.826,53)
slag=material("Frit stained at quench",(.063,.057,.054),.274,.709,52)
silver_q=material("Coated rejector foil",(.538,.536,.523),.66,.422,75)
qrng=random.Random(73211)
# Blast-free stepped cut. Hard rock and large fractured remnants lie along
# the individual benches, compacted haul lanes remain clear to the east.
for j in range(937):
    n=qrng.randrange(5)
    u=qrng.uniform(-99,96)
    x=-360-(0,14.9,27.6,40.3,56.9)[n]+qrng.uniform(.92,6.47)
    x+=.0074*max(abs(u)-55,0)**2+1.29*sin((u-491)*.068+2.713*n)
    foot=survey_foot(x,u-491)
    radius=.11+2.716*qrng.random()**3.65
    if x>-354 or (abs(u+16)<8.7 and n==0):
        continue
    steps=qrng.randrange(4,8)
    angle=qrng.random()*tau
    h=qrng.uniform(.22,1.188)
    vertices,faces=[],[]
    for k in range(steps):
        a=angle+k*tau/steps
        d=(X*cos(a)+Y*sin(a)*1.51)*radius*qrng.uniform(.72,1.24)
        top=d*qrng.uniform(.373,.972)+Z*h*radius*qrng.uniform(.65,1.39)+X*radius*.246
        vertices.extend([foot+d-Z*(radius+.519),foot+d+Z*radius*.104,foot+top])
        r=3*k
        t=3*((k+1)%steps)
        faces.extend([(r,t,t+1,r+1),(r+1,t+1,r+2),(t+1,t+2,r+2)])
    faces.append(tuple(range(2,steps*3,3)))
    solid(vertices,faces,qrng.choice((lithic,grit,course,slag,soil_binder)))
finish("Q02  /  broken toes")

# Twin tracked carriage on the rock side of the west haul loop.
p=V((-343.6,-507.,0))
for sign in (-1,1):
    middle=p+sign*4.21*X
    box(middle+Z*1.226,(2.941,14.1,2.29),structure)
    for j in range(7):
        axle=middle+Y*(j-3)*2.081+Z*1.19
        axial(axle-sign*X*1.56,axle+sign*X*1.63,.991,bracket,12)
        axial(axle+sign*X*1.641,axle+sign*X*1.77,.616,enamel_q,16)
        axial(axle+sign*X*1.726,axle+sign*X*1.842,.346,alu,6)
    for j in range(28):
        axis=middle+Y*(j-13.5)*.508
        box(axis+Z*.063,(3.122,.479,.322),steel)
        box(axis+Z*2.41,(3.122,.479,.231),strom)
box(p+Z*2.881,(11.833,14.643,1.054),enamel_q)
axial(p+Z*3.391,p+Z*4.246,5.06,bracket,32)
axial(p+Z*3.981,p+Z*4.95,4.836,alu,32)
box(p+Z*5.229,(13.261,14.178,1.213),steel)
for side in (-1,1):
    q=p+side*5.012*Y+6.237*Z
    box(q,(10.531,3.26,1.106),structure)
    for j in range(3):
        r=q+X*(j-1)*3.15+2.498*Z
        box(r,(2.916,3.053,4.832 if not j else 3.973),neutral if j==1 else enamel_q)
        for k in range(6):
            box(r+side*Y*1.533+(k-2.5)*.314*Z,(2.169,.193,.082),steel)
    a=q+3.297*X
    chord(a,a+7.791*Z,.588,.587,structure)
    chord(a-5*X,a+6.49*Z,.441,.407,alu)
    axial(a+7.666*Z,p-12*X+2.133*side*Y+7.83*Z,.152,alu,10)
    for j in (0,1):
        box(a+Z*(7.881+j*.57),(.453,.811,.521),chalk)
# Forward cutter drum. Stainless cutters project from twenty-four
# helically offset pockets on the hub. A scraper spans the return run.
drum=p-13.11*X+4.374*Z
axial(drum-3.14*Y,drum+3.14*Y,3.669,structure,32)
for sign in (-1,1):
    axle=drum+sign*3.42*Y
    axial(axle-sign*.192*Y,axle+sign*.274*Y,3.16,enamel_q,32)
    axial(axle+sign*.244*Y,axle+sign*.491*Y,1.193,steel,16)
    chord(axle+sign*.419*Y,p+sign*3.791*Y+6.171*Z,.853,1.177,bracket)
    a=p-1.91*X+sign*3.7*Y+7.98*Z
    b=axle+sign*.364*Y+.93*Z
    axial(a,b,.362,alu,12)
    axial(a,a.lerp(b,.52),.559,enamel_q,12)
for j in range(24):
    for k in range(4):
        theta=tau*(j+.23*k)/24
        n=X*cos(theta)+Z*sin(theta)
        rot=Matrix((n,Y,n.cross(Y))).transposed()
        a=drum+n*3.677+Y*(k-1.5)*1.545
        box(a,(.697,1.427,.637),steel,0,rot)
        for sign in (-1,1):
            box(a+.424*n+sign*.494*Y,(.37,.303,.436),alu,0,rot)
finish("Q02  /  face mill and dust traps")

# Enclosed belt runs from the feed hopper to its screening tower, then
# around the elbow down the ridge of the furnace. Carry each joint on a pier.
for i,(a,b) in enumerate([
        (V((-346.7,-507,6.366)),V((-265,-507,23.044))),
        (V((-265,-507,22.833)),V((-265,-552,22.011))),
        (V((-252,-533,12.135)),V((-252,-442,12.24))) ]):
    axis=(b-a).normalized()
    across=Z.cross(axis).normalized()
    local=Matrix((axis,across,axis.cross(across))).transposed()
    for side in (-1,1):
        chord(a+side*2.107*across-Z*1.128,b+side*2.107*across-Z*1.128,.301,.823,steel)
    box((a+b)*.5-Z*.93,((b-a).length,4.175,.196),bracket,0,local)
    segments=round((b-a).length/4.036)
    for j in range(segments):
        u=a.lerp(b,(j+.5)/segments)
        w=(b-a).length/segments
        if (j+i)%9 not in (0,1):
            box(u, (w-.031,3.252,1.568),strom if j%7!=2 else silver_q,0,local)
            box(u+axis*(w*.364),( .114,3.391,1.671),alu,0,local)
        else:
            box(u-.087*Z,(w,3.241,.104),dark,0,local)
            for k in range(3):
                r=u+.31*(k-1)*w*axis
                axial(r-1.79*across-.313*Z,r+1.79*across-.313*Z,.222,steel,8)
    for coord in ([-333.5,-310,-287.1] if i==0 else [-522] if i==1 else [-520,-501,-480,-450]):
        at=(coord-a.x)/(b.x-a.x) if not i else (coord-a.y)/(b.y-a.y)
        p=a.lerp(b,at)-Z*1.867
        for sign in (-1,1):
            pad=p+sign*2.183*across
            pier(pad,1.787,1.012)
            leg=V((pad.x,pad.y,1.639))
            chord(leg,pad,.682,.611,neutral)
            chord(leg,pad-sign*4.322*across,.313,.314,alu)
            chord(pad,leg-axis*2.527,.375,.411,steel)
            pier(leg-axis*2.527,1.977,.68)
        chord(p-2.546*across,p+2.546*across,.839,.891,steel)
    finish("Q05  /  covered transfer "+str(i+1))

section("79   /   Q05 • grading and firing")
# Vibration screens are mounted on three floors of the transfer tower.
p=V((-265,-507,0))
for side in (-1,1):
    for end in (-1,1):
        toe=p+X*side*6.241+Y*end*7.11
        pier(toe,1.145,1.984)
        box(toe+Z*16.425,(1.616,1.674,31.176),light_course)
        for h in (1.4,8.97,16.54,24.11):
            a=toe+Z*h
            chord(a,a+7.572*Z-14.2*end*Y,.374,.477,bracket)
            chord(a,a+7.572*Z-12.46*side*X,.568,.578,steel)
    v=p+Y*side*8.134
    for h in (5.8,13.271,20.773):
        box(v+h*Z,(10.314,.48,4.061 if h<16 else 1.543),brick if h<11 else strom)
    a=v+1.494*Z+1.246*Y*side
    axial(a,a+27.2*Z,.921,silver_q,20)
    for j in range(9):
        q=a+Z*(.741+j*3)
        axial(q,q+.332*Z,1.097,structure,16)
for h in (1.4,8.97,16.54,24.11,31.68):
    q=p+Z*h
    box(q,(15.816,16.862,.77),alu)
    if h<26:
        box(q+Z*3.386,(10.951,11.994,6.583),slag)
        for j in range(8):
            box(q+5.606*X+3.386*Z+Y*(j-3.5)*1.471,(.376,1.266,5.281),enamel_q if j in (0,7) else neutral)
    else:
        axial(q,q+3.49*Z,4.926,strom,20)
        axial(q+3.528*Z,q+4.344*Z,5.116,alu,20)
        for j in range(3):
            r=q+(j-1)*2.617*Y+3.951*Z
            axial(r,r+Z*(6.8 if not j else 5.113),1.193,steel,14)
            axial(r+3.454*Z,r+4.229*Z,1.315,heatpaint,14)
finish("Q05  /  surge hopper and grading tower")

# The continuous kiln has removable heat hoods over a shallow arch,
# an exposed return pipe gallery, and independently insulated end chambers.
plinth=V((-258,-548,0))
box(plinth,(51.76,39.134,1.126),course)
box(plinth+Z*2.209,(47.836,36.77,3.313),grit)
for side in (-1,1):
    for j in range(6):
        p=plinth+side*17.241*Y+(j-2.5)*7.851*X
        box(p+6.394*Z,(7.736,2.663,7.384),brick if j in (0,5) else light_course)
        box(p+4.117*Z+Y*side*1.546,(5.794,.722,5.056),structure)
        for k in range(4):
            r=p+Z*(2.432+1.168*k)+side*Y*1.959
            box(r,(5.521,.128,1.091),strom if k else enamel_q)
        upper=p-7*Y*side
        axial(upper+3.331*Z,upper+11.755*Z,3.27,slag,18)
        chord(p+8.396*Z,upper+12.108*Z,.958,1.273,alu)
    u=plinth+X*side*22.83
    box(u+10.17*Z,(1.641,33.581,14.476),soil_binder)
    for k in range(4):
        q=u-6.716*X*side+Y*(k-1.5)*7.711+Z*5.386
        r=q+side*X*10.173
        axial(q,r,.777,silver_q,14)
        axial(r,r+11.778*Z,.745,strom,14)
        for h in (2,5,8,10):
            axial(r+h*Z,r+(h+.319)*Z,.887,bracket,14)
        axial(r+11.254*Z,r+11.805*Z,.959,alu,14)
        axial(r+11.319*Z,q+11.319*Z,.591,alu,14)
for i in range(7):
    u=plinth+X*(i-3)*6.351
    # Flattened, faceted ceramic shells with separated outer skins.
    for a,b in [((-18,10.),(-13,15.532)),((-13,15.532),(-6,18.271)),
                ((-6,18.271),(7,18.271)),((7,18.271),(14,14.408)),((14,14.408),(18,10.))]:
        q=u+a[0]*Y+a[1]*Z
        r=u+b[0]*Y+b[1]*Z
        d=(r-q).normalized()
        n=X.cross(d)
        mat=brick if i==0 else slag if i in (3,4) else strom
        rot=Matrix((X,d,n)).transposed()
        box((q+r)*.5,(6.27,(r-q).length+.141,.672),mat,0,rot)
        chord(q+3.176*X+n*.425,r+3.176*X+n*.425,.367,.537,alu)
        for k in range(4):
            v=q.lerp(r,(k+.593)/4)+.494*n
            box(v,(5.919,.373,.199),neutral if i in (1,2) else steel,0,rot)
    q=u+Z*18.92+Y*1.6
    box(q,(5.4,8.873,.615),silver_q)
    for j in range(2):
        a=q+Y*(j*4.737-2.37)
        axial(a,a+.7*Z,1.7,bracket,24)
        axial(a+.56*Z,a+1.56*Z,1.292,overshield,24)
finish("Q06  /  clayless tile and block furnace")

# Store finished shielding tiles in keyed transport frames with a rail
# gantry spanning both the cooling racks and the flatbed loading position.
section("80   /   Q07 • transfer yard")
for side in (-1,1):
    p=V((-259+side*22.61,-426,0))
    box(p,(2.142,59.57,1.041),grit)
    box(p+.695*Z,(.689,59.41,.381),steel)
    for i in range(7):
        q=p+(i-3)*8.67*Y+.882*Z
        box(q,(1.872,.46,.217),neutral)
    u=p-9.518*Y
    box(u+1.445*Z,(2.529,14.891,1.246),structure)
    for end in (-1,1):
        a=u+5.931*end*Y+1.871*Z
        b=u+1.87*end*Y+16.51*Z-1.196*X*side
        chord(a,b,1.27,1.25,enamel_q)
        chord(a,b-3.631*end*Y,.249,.348,steel)
        for j in range(4):
            v=a-end*Y*j*1.276-.464*Z
            axial(v-.986*X,v+.986*X,.598,alu,12)
    box(u+16.63*Z-1.196*X*side,(2.161,7.17,2.198),enamel_q)
for side in (-1,1):
    p=V((-259,-435.518+side*2.437,18.683))
    box(p,(52.11,1.362,2.711),enamel_q)
    box(p+Z*1.373,(52.19,1.416,.248),silver_q)
    box(p+Z*1.598,(52.168,.316,.222),bracket)
    for j in range(15):
        q=p+X*(j-7)*3.433
        box(q,(.286,1.488,2.406),alu)
q=V((-269,-435.518,20.936))
box(q,(6.718,7.229,1.102),steel)
box(q+1.291*Z,(5.631,3.14,1.683),neutral)
for sign in (-1,1):
    a=q+2.33*X*sign
    axial(a-1.197*Y,a+1.197*Y,1.33,structure,20)
    for side in (-1,1):
        t=a+side*1.394*Y
        axial(t,t-11.927*Z,.077,steel,6)
        box(t-12.323*Z,(.398,.467,1.676),alu)
    box(a-11.899*Z,(.68,3.251,.646),enamel_q)
box(q-11.832*Z,(6.33,1.513,.535),bracket)
for i in range(4):
    for j in range(6):
        if (i,j) in [(0,0),(2,1),(1,3),(3,4),(0,5),(2,0),(3,0)]:
            continue
        p=V((-272.64+i*9.179,-447+j*8.618,.381))
        box(p,(7.438,5.378,.862),bracket)
        n=qrng.randrange(1,7)
        for side in (-1,1):
            for end in (-1,1):
                box(p+3.061*X*side+Y*2.47*end+2.591*Z,(.406,.536,5.432),cadmium)
        for k in range(n):
            r=p+.053*X*qrng.uniform(-2,2)+.086*Y*qrng.uniform(-1,1)+Z*(.811+k*.835)
            box(r,(6.79,4.227,.762),grit if k%2 else light_course)
            box(r+(3.409*X),(.076,2.75,.455),lithic)
finish("Q07  /  precast racks and rail crane")
# Drop chutes support both free terminal rollers.
for x,y,base,top in [(-265,-551,17.32,23.343),(-252,-445,7.374,13.35)]:
    p=V((x,y,top))
    axial(p-Z*(top-base),p,2.72,structure,8)
    for h in (.526,1.019,2.137):
        axial(p-h*Z,p-(h-.16)*Z,2.87,alu,8)
    for side in (-1,1):
        a=p+side*X*3.016
        q=V((a.x,a.y,base if base>10 else .96))
        if base<10:
            pier(q,1.043,.81)
        chord(a,q,.42,.535,steel)
        chord(a,p,.442,.47,steel)
finish("Q07  /  terminal chutes")
