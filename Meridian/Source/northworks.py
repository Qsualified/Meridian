"""North works. Execute in the exterior scope after assembly.py."""
section("54   /   Northern sample reserve")

# The dust shield for the cold archive sits on the ungraded side of the hill.
# Walk the entire toe of the berm on the triangular terrain. The upper joints
# break at different azimuths on each course, like a built-up corbelled shell.
archive=V((151,355,0))
footprints=[]
for k in range(120):
    theta=tau*k/120
    radial=rotate(theta)@X
    radius=46.5+1.17*sin(5*theta)+1.53*cos(7*theta)+.41*sin(23*theta)
    toe=archive+radial*radius
    footprints.append(survey_foot(toe.x,toe.y))
sill=max(8.4,max(q.z for q in footprints)+1.2)
for k,q in enumerate(footprints):
    w=footprints[(k+1)%120]
    s=rotate(tau*k/120)@X
    t=rotate(tau*(k+1)/120)@X
    skirt=[]
    for idx,foot,radial in [(k,q,s),((k+1)%120,w,t)]:
        head=archive+radial*34+sill*Z
        skirt.extend([foot-1.6*Z,foot.lerp(head,.23)+Z*(.62+.34*sin(3.76*idx)),
                      foot.lerp(head,.49)+Z*(.35+.42*cos(.526*idx)),
                      foot.lerp(head,.73)+Z*(.15+.28*sin(1.79*idx)),head])
    solid(skirt,[(i,i+5,i+6,i+1) for i in range(4)],crush if k%23<16 else basalt)
    if k%5==1:
        a=archive+s*33.79+sill*Z
        b=archive+t*33.79+sill*Z
        solid([a,b,q.lerp(a,.132),w.lerp(b,.132),a+.77*Z,b+.77*Z],
              [(0,1,5,4),(0,4,2),(3,5,1),(2,4,5,3)],ceramic)
round_bin(archive,sill-.28,sill+1.13,34.2,ceramic,96)
round_bin(archive,sill+1.12,sill+1.68,33.8,oxide,96)
bands=[(33.55,1.62,48),(31.7,5.37,48),(28.84,8.84,40),
       (24.92,12.06,36),(19.81,14.75,26),(13.62,16.52,22),(7.83,17.48,12)]
for j,((radius,low,count),(top,high,_)) in enumerate(zip(bands,bands[1:])):
    origin=archive+(sill+low)*Z
    taper(origin,radius-.16,top-.16,high-low,oxide,96)
    for i in range(count):
        start=tau*(i+.5*(j%2))/count
        slab=[]
        for n in range(4):
            d=rotate(start+.0017+n*(tau/count-.0034)/3)@X
            for r,z in [(radius,low+.035),(top+.038,high-.045),
                        (top-.46,high-.058),(radius-.46,low+.035)]:
                slab.append(archive+d*r+Z*(sill+z))
        faces=[(a+b,a+b+4,a+4+(b+1)%4,a+(b+1)%4) for a in range(0,12,4) for b in range(4)]
        faces.extend([(0,1,2,3),(15,14,13,12)])
        finish_mat=ceramic if j<2 or (11*i+j)%17==2 else heatshield
        solid(slab,faces,finish_mat)
        if j>1 and (i+3*j)%5==1:
            chord(slab[4]+Z*.08,slab[5]+Z*.08,.14,.144,alu)
for k in (0,5,8,14,18,21):
    d=rotate(tau*k/24)@X
    for off in (-.21,.21):
        points=[archive+d*(r+.33)+(sill+h+.21)*Z+off*Z.cross(d) for r,h,n in bands]
        for a,b in zip(points,points[1:]):
            axial(a,b,.148,tube,10)
            axial(a,a.lerp(b,.078),.208,steel,10)
round_bin(archive,sill+16.99,sill+17.65,8.21,steel,64)
round_bin(archive,sill+17.62,sill+18.18,7.52,wrap,64)
round_bin(archive,sill+18.17,sill+19.83,4.34,oxide,48)
round_bin(archive,sill+19.81,sill+20.34,4.72,alu,48)
for i in range(16):
    d=rotate(tau*i/16)@X
    q=archive+Z*(sill+19)+d*4.33
    box(q,(.28,1.47,1.12),glass,0,axis_frame(d))
    chord(q+d*.68+.84*Z,q+d*.07-.74*Z,.105,.117,alu)
for i,r in enumerate([1.61,.77,.51]):
    c=archive+X*(i*2.28-1.84)+Z*(sill+20.32)
    round_bin(c,0,1.26+i*1.47,r,wrap)
    round_bin(c,1.26+i*1.47,1.57+i*1.47,r*1.17,nickel)
    if i>0:
        round_bin(c,1.57+i*1.47,3.3+i*3,.122,alu,10)
        round_bin(c,3.3+i*3,3.58+i*3,.134,red,10)

# A separate lock juts out of the cut. The loading apron has expansion gaps,
# a sidecar power pack and a two-part sliding pressure plug under its canopy.
cold_lock=V((203,355,4.62))
axial(cold_lock-24*X,cold_lock+6*X,5.43,ceramic,40)
for off in (-6,-3,1,4.6,6.26):
    a=cold_lock+off*X
    axial(a-.42*X,a+.38*X,5.68,oxide if off!=4.6 else nickel,40,4.98)
axial(cold_lock+5.94*X,cold_lock+6.23*X,4.98,dark,40)
for side in (-1,1):
    box(cold_lock+X*6.31+side*1.83*Y,(.18,3.56,6.07),wrap)
    for k in range(4):
        box(cold_lock+X*6.45+side*1.83*Y+Z*(k-1.5)*1.61,(.14,3.31,.134),alu)
    q=cold_lock+Y*side*5.9
    box(q-Z*.11,(10.8,2.26,9.61),ceramic)
    box(q+4.8*Z,(11.12,2.55,.29),steel)
    deckrail(q+Y*side+4.95*Z-X*5.28,q+Y*side+4.95*Z+X*5.28)
    chord(q+X*4.73+3.46*Z,q+X*8.13+5.87*Z,.38,.35,oxide)
    box(q+X*5.51,(.29,.57,1.73),dark)
    box(q+X*5.68+.49*Z,(.07,.29,.36),green if side>0 else warm)
box(cold_lock+6.43*X+5.9*Z,(5.13,15.38,.37),alu)
for k in range(4):
    q=V((210.46+k*2.57,355,1.22-.319*k))
    box(q,(2.54,13.78,.41),ceramic,0,Matrix.Rotation(.123,3,"Y"))
    for side in (-1,1):
        box(q+6.41*Y*side+Z*.26,(2.48,.23,.17),oxide,0,Matrix.Rotation(.123,3,"Y"))
        box(q+6.41*Y*side-Z*(q.z+.21)*.5,(2.54,.87,q.z+.42),ceramic)
switchboard(V((206,344,.15)),3.91,5.12)
finish("N51 / archive shield and cold lock")

rackway([(203,309),(203,337),(206,344)],4.54,2)
section("55   /   Circumferential welding cell")

# The removable mandrel is tipped towards the south end of the haul road.
# A finished barrel behind it and bare stiffeners at the front expose the
# stages of construction. Its load passes through two pairs of drive rollers.
normal=V((.816,-.578,0)).normalized()
tangent=Z.cross(normal)
drum_frame=axis_frame(normal)
drum=V((194,434,16.32))
for k in range(6):
    q=drum+normal*(k-2.5)*4.454-Z*16.14
    box(q,(4.419,30.24,.57),ceramic,0,drum_frame)
    for sign in (-1,1):
        q1=q+sign*14.41*tangent
        box(q1+.287*Z,(4.42,.219,.118),oxide,0,drum_frame)
        if k in (0,1,5):
            box(q1+.353*Z,(3.22,.198,.02),ochre,0,drum_frame)
for end in (-5.59,5.59):
    track=drum+end*normal
    axial(track-.57*normal,track+.57*normal,13.43,oxide,72,12.5)
    axial(track-.28*normal,track+.28*normal,13.51,alu,72,13.32)
    box(track-15.53*Z,(3.72,25.73,.83),steel,0,drum_frame)
    for sign in (-1,1):
        radial=tangent*sign*.584-Z*.81176
        wheel=track+radial*14.554
        for side in (-1,1):
            axle=wheel+side*.83*normal
            box(axle-Z*1.11,(.42,3.1,2.91),oxide,0,drum_frame)
            box(axle+Z*.394,(.64,2.57,.48),ochre_oxide,0,drum_frame)
            chord(axle+sign*tangent*3.62-2.97*Z,axle,.45,.529,alu)
        axial(wheel-.774*normal,wheel+.774*normal,1.044,steel,28)
        axial(wheel-1.49*normal,wheel+1.49*normal,.518,alu,20)
        axial(wheel+1.52*normal,wheel+2.48*normal,.69,oxide,16)
        for i in range(5):
            a=wheel+(1.62+i*.187)*normal
            axial(a,a+.052*normal,.74,steel,16)
        for i in range(8):
            a=wheel+normal*2.47+.493*(tangent*cos(i*pi/4)+Z*sin(i*pi/4))
            axial(a,a+.082*normal,.063,alu,6)

for off in [-8.39,-3.13,.65,3.44,8.35]:
    q=drum+off*normal
    axial(q-.116*normal,q+.116*normal,12.89,alu,80,12.33)
    if off==8.35:
        for k in range(72):
            radial=tangent*cos(tau*k/72)+Z*sin(tau*k/72)
            a=q+radial*12.6+.116*normal
            axial(a,a+.092*normal,.086,oxide,6)
for i in range(40):
    angle=tau*i/40
    radial=tangent*cos(angle)+Z*sin(angle)
    q=drum+radial*12.56
    chord(q-normal*8.29,q+normal*8.24,.223,.198,alu)
    for j,(lo,hi) in enumerate(((-8.36,-5.63),(-5.61,-.42),(-.4,5.53),(5.56,8.29))):
        if (j==2 and 4<=i<=16) or (j==3 and (7<=i<=20 or i in (35,36))):
            continue
        arc=[]
        for k in range(4):
            a=angle+.00086+k*(tau/40-.00172)/3
            out=tangent*cos(a)+Z*sin(a)
            for step in [lo,hi]:
                arc.append(drum+out*(12.782+.006*sin(i*42+j*6))+step*normal)
        skin=wrap if j<=1 and (i+4*j)%13 else nickel
        if j==3 and i in (1,2,4,23,31):
            skin=woven
        solid(arc,[(a,a+2,a+3,a+1) for a in (0,2,4)],skin)
        if i%7==2 and j==3:
            axial(arc[0]+radial*.08,arc[1]+radial*.08,.11,alu,10)
    if i in (1,15,19,21,28,36):
        a=q+radial*.36
        for off in (-4.46,-1.12,1.74):
            box(a+normal*off,(.62,.47,.28),oxide,0,Matrix((normal,radial.cross(normal),radial)).transposed())

# Welding carriage, optical heads, coolant lines and a sliding inspection booth.
for sign in (-1,1):
    a=drum+9.84*normal+tangent*sign*6.74-15.63*Z
    box(a,(1.93,2.94,.46),steel,0,drum_frame)
    for offset in (-.59,.59):
        q=a+tangent*offset
        axial(q,q+Z*(17.87 if sign==1 else 13.6),.249,alu,12)
        for k in range(4):
            axial(q+Z*(1.17+3.62*k),q+Z*(1.48+3.62*k),.341,steel,12)
    for k in range(4 if sign==1 else 3):
        q=a+Z*(3.78+k*3.41)
        box(q,(3.08,5.48,.285),weathered,0,drum_frame)
        deckrail(q+1.471*normal-2.67*tangent+.164*Z,q+1.471*normal+2.67*tangent+.164*Z)
    pivot=a+Z*(17.32 if sign==1 else 13.05)
    axial(pivot-tangent,pivot+tangent,.716,ochre_oxide,18)
    elbow=pivot-normal*1.47+tangent*sign*2.96+Z*(3.9 if sign==1 else -3.39)
    target=drum+normal*8.73+tangent*sign*11.49+Z*(5.16 if sign==1 else -5.16)
    for aa,bb in [(pivot,elbow),(elbow,target)]:
        chord(aa,bb,.417,.49,coating)
        axial(aa+normal*.474,bb+normal*.474,.124,steel,10)
    axial(elbow-.565*normal,elbow+.565*normal,.493,alu,20)
    axial(target-.31*normal,target+.72*normal,.344,oxide,16)
    line([pivot+Z,elbow+.79*normal,elbow+1.23*normal-Z*.49,target+normal*.672],.09,dark)
    line([a+.72*normal,pivot*.61+a*.39+normal*.88,pivot+normal*.74,pivot+Z],.137,dark)
    ladder(a+.83*normal-1.94*tangent,a+.83*normal-1.94*tangent+Z*(14.98 if sign==1 else 11.43),tangent)
for x,y,w,h in [(211,438,3.58,3.12),(211,442,2.74,4.46),(185,411,4.1,4.5)]:
    switchboard(V((x,y,.128)),w,h)
    spoil(V((x,y,0)),w*.56,.271,.93,.75)
finish("N52 / section roller and seam manipulators")

section("56   /   Thermal relay")

# A vacuum-jacketed duct crosses the two haul lanes and the pallet siding.
# Solid girders and a pair of stays carry the maximum unsupported road span.
west=V((208,474,0))
east=V((255,474,0))
for base,height in [(west,31.5),(east,15.13)]:
    foot=survey_foot(base.x,base.y)
    round_bin(foot,-2.46,.66,4.71,ceramic,24)
    round_bin(foot,.641,1.22,3.67,steel,20)
    spoil(foot,4.58,.49,1.81,1.37)
    for sign in (-1,1):
        a=base+Y*sign*2.41
        toe=a+Z*.83
        shoulder=a+Z*14.83
        crown=base+Z*height+Y*sign*1.61
        chord(toe,shoulder,1.52,1.43,ceramic)
        box(toe+Z*.69,(1.86,1.93,1.23),oxide)
        chord(shoulder,crown,1.01,1.08,wrap)
        for k in (3.4,8.1,13.5):
            box(a+Z*k,(1.74,1.78,.279),steel)
        if base==west:
            for dz in (0,.43,1.25):
                box(crown-Z*dz,(1.47,1.49,.211),ochre_oxide)
            for offset in (-.19,.19):
                for run,drop in [(14,.15),(29,1.48),(-11,1.95)]:
                    point=base+X*run+Y*sign*1.98+.34*Y*offset
                    head=crown-Z*drop+X*offset
                    if run<0:
                        heel=survey_foot(point.x,point.y)
                        round_bin(heel,-2.01,.64,1.38,ceramic,12)
                        footbolt=heel+Z*.48+X*offset
                    else:
                        footbolt=point+X*offset+Z*14.78
                    axial(head,footbolt,.079,alu,10)
                    axial(footbolt,footbolt.lerp(head,.086),.156,steel,10)
                    axial(head,head.lerp(footbolt,.052),.144,oxide,10)
    box(base+Z*14.16,(3.33,7.16,.839),oxide)
    box(base+Z*height,(1.61,4.42,.477),alu)
    cap=base+Z*height+Z*.24
    round_bin(cap,0,.729,.131,steel,12)
    round_bin(cap,.72,.953,.136,red,12)
    ladder(base+1.07*X+2.43*Y+1.03*Z,base+X*1.07+2.43*Y+15.8*Z,Y)
    for i in (-1,1):
        q=base+Y*.82*i
        line([q+Z*.693,q+Z*13.48,q+Z*15.08+(X if base==west else -X)*.58,
              q+Z*15.92+(X if base==west else -X)*2.27],.542 if i==1 else .339,tube)
        for h in (2.65,4.43,9.54,12.22):
            round_bin(q,h,h+.267,.699 if i==1 else .424,alu,16)
for side in (-1,1):
    a=west+2.01*side*Y+Z*14.7
    b=east+2.01*side*Y+Z*14.7
    chord(a,b,.167,1.38,weathered)
    for dz in (-.679,.679):
        chord(a+Z*dz,b+Z*dz,.523,.112,alu)
    for i in range(19):
        q=a.lerp(b,(i+.5)/19)
        box(q,(.156,.489,1.35),steel)
        if i in (1,5,9,15):
            box(q-Z*.911,(1.53,.736,.211),oxide)
            box(q-Z*1.04,(1.23,.53,.057),warm)
    deckrail(a+Z*.79,b+Z*.79,1.06,nickel)
    q=west+X*2.25+side*.82*Y+Z*15.92
    r=east-X*2.25+side*.82*Y+Z*15.92
    axial(q,r,.548 if side==1 else .34,wrap if side==1 else steel,20)
    for i in range(13):
        p=q.lerp(r,(i+.5)/13)
        axial(p,p+X*.266,.668 if side==1 else .469,alu if i%4 else ochre_oxide,16)
        box(p-Z*.397,(.323,.49,.78),steel)
for i in range(14):
    q=west+X*47*(i+.5)/14+Z*15.28
    box(q,(3.319,4.31,.181),oxide)
    box(q-Z*1.02,(.19,4.21,.41),alu)
    box(q-Z*1.681-Y*1.84,(3.302,.58,.15),nickel)
    for side in (-1,1):
        h=q+X*side*1.321-Y*1.84
        axial(h-.69*Z,h-1.68*Z,.082,steel,8)
for offset in (-.162,0,.162):
    q=west-1.84*Y+Z*13.73+offset*Y
    axial(q,q+47*X,.071,dark,8)
box(west+X*3.51-Y*2.35+14.62*Z,(4.12,.17,.944),wrap)
mark(west+X*3.51-Y*2.46+14.62*Z,"HX  /  7       13 m",.497,oxide)
switchboard(V((255,465,.12)),5.04,4.32)
switchboard(V((205,465,.12)),4.27,3.76)
finish("N53 / suspended thermal header")

rackway([(255,474),(268,474),(272.47,471)],6.73,2)
section("57   /   Lifting station")

# Long-reach slewing crane over the mould-car tracks. Each boom stage
# slides into the receiving box, with shoes, hose runs and wear strips.
crane=V((204,551,0))
boom_dir=V((42,9.73,0)).normalized()
crosswise=Z.cross(boom_dir)
yaw_frame=axis_frame(boom_dir)
spoil(crane,6.61,.7,2.71,-.82)
for z0,z1,r,m in [(-1.6,.73,6.97,ceramic),(.69,1.41,5.73,steel),
                  (1.37,3.04,5.21,ceramic),(3.01,3.73,5.46,oxide),
                  (3.7,4.12,5.23,alu),(4.08,4.63,5.54,weathered)]:
    round_bin(crane,z0,z1,r,m,36)
for i in range(30):
    d=rotate(tau*i/30)@X
    a=crane+d*5.463+3.39*Z
    axial(a-d*.044,a+d*.137,.131,alu,6)
    round_bin(crane+d*6.15,.608,1.25,.215,oxide,8)
for sign in (-1,1):
    for offset in (-1,1):
        q=crane+X*offset*8.09+Y*sign*6.68
        foot=survey_foot(q.x,q.y)
        round_bin(foot,-1.7,.571,1.842,ceramic,16)
        axial(foot+Z*.48,q+Z*1.994,.562,steel,14)
        chord(crane+1.86*Z,q+1.79*Z,1.14,.829,heatshield)
        box(q+Z*1.841,(1.48,1.47,.689),oxide)

bed=crane+4.86*Z
box(bed-boom_dir*3.87,(17.81,8.81,.893),steel,0,yaw_frame)
for j in (-1,1):
    q=bed+crosswise*j*4.186+Z*.46
    deckrail(q-boom_dir*12.48,q+boom_dir*4.81,1.13,ochre)
    q=bed+crosswise*j*2.19
    chord(q-boom_dir*5.61,q+Z*4.36,1.03,1.36,oxide)
    chord(q+boom_dir*2.52,q+Z*4.36,1.03,1.36,ceramic)
    axial(q+Z*4.36-crosswise*.68,q+Z*4.36+crosswise*.68,1.07,steel,24)
for i in range(5):
    a=bed-boom_dir*10.21+Z*(.936+i*.945)
    box(a,(4.32,7.47,.906),ceramic if i<4 else heatshield,0,yaw_frame)
    for side in (-1,1):
        box(a+crosswise*side*3.764,(2.46,.288,.393),oxide,0,yaw_frame)
for offset in (-1,1):
    a=bed-boom_dir*6.32+crosswise*offset*1.91+Z*1.961
    axial(a-crosswise*1.32,a+crosswise*1.32,1.44,dark,24)
    for j in range(12):
        p=a+crosswise*(j-5.5)*.198
        axial(p,p+.112*crosswise,1.464,weathered,22)
    for j in (-1,1):
        p=a+crosswise*1.34*j
        axial(p-crosswise*.14,p+crosswise*.14,1.68,alu,22)
        box(p-Z*.79,(1.58,.515,1.94),oxide,0,yaw_frame)
cab=bed+boom_dir*2.83-crosswise*3.297+Z*2.279
box(cab,(3.22,2.12,3.57),wrap,0,yaw_frame)
box(cab+.48*Z,(3.282,2.19,1.38),glass,0,yaw_frame)
box(cab+1.726*Z,(3.91,2.6,.248),oxide,0,yaw_frame)
for sign in (-1,1):
    for end in (-1,1):
        box(cab+.48*Z+boom_dir*end*1.607+crosswise*sign*1.063,(.147,.135,1.48),alu,0,yaw_frame)
ladder(bed-4.33*Z-boom_dir*12.87,bed-boom_dir*12.87+1.39*Z,crosswise)
pivot=bed+4.36*Z
hook_tip=V((246,560.73,34.62))
forward=(hook_tip-pivot).normalized()
up=forward.cross(crosswise)
boom_frame=Matrix((forward,crosswise,up)).transposed()
length=(hook_tip-pivot).length
for i,(start,stop) in enumerate([(0,.32),(.32,.618),(.618,.847),(.847,1)]):
    a=pivot+forward*length*start
    b=pivot+forward*length*stop
    width=3.116-i*.471
    depth=3.47-i*.598
    box((a+b)*.5,((b-a).length+.02,width,depth),heatshield if i==0 else wrap,0,boom_frame)
    box(b-.313*forward,(.63,width+.189,depth+.24),oxide,0,boom_frame)
    box(b-.953*forward,(.177,width+.038,depth+.062),ochre_oxide,0,boom_frame)
    for sign in (-1,1):
        v=crosswise*sign*(width*.5+.047)
        for offset in (-.364,.366):
            f=a+v+up*depth*offset
            chord(f,b+v+up*depth*offset,.111,.172,alu)
        if i==0:
            for j in range(5):
                box(a+v+forward*(4.88+j*.79),(.34,.061,1.73),ochre_oxide,0,boom_frame)
for sign in (-1,1):
    a=bed+3.774*boom_dir+1.342*sign*crosswise
    b=pivot+forward*14.32-up*1.81+1.332*sign*crosswise
    axial(a,a.lerp(b,.68),.43,oxide,16)
    axial(a.lerp(b,.63),b,.29,alu,16)
    axial(a.lerp(b,.63),a.lerp(b,.684),.52,nickel,16)
    axial(b-crosswise*.521,b+crosswise*.521,.668,alu,16)
    sheave=pivot+up*3.01+crosswise*sign*.554
    axial(sheave-.233*crosswise,sheave+.233*crosswise,.512,steel,20)
    chord(sheave,sheave-1.447*up,.345,.29,alu)
    axial(bed-boom_dir*6.32+crosswise*sign*1.91+Z*3.38,sheave+Z*.489,.048,dark,8)
    tip=hook_tip+crosswise*sign*.554
    axial(tip-.371*crosswise,tip+.371*crosswise,1.097,ochre_oxide,24)
    axial(tip+Z*1.049,sheave+Z*.481,.051,dark,8)
    axial(tip-.398*crosswise,tip+.398*crosswise,.663,steel,20)
    for off in (-.881,.881):
        a=tip+boom_dir*off
        axial(a,a-Z*17.49,.053,steel,8)
    line([pivot+crosswise*sign*2.61,pivot+forward*4.14+crosswise*sign*2.07-up,
          pivot+forward*9.72+crosswise*sign*1.73-up*1.346,b],.084,dark)
block=hook_tip-Z*17.53
box(block,(2.61,1.7,1.66),ochre_oxide,0,yaw_frame)
axial(block-crosswise,block+crosswise,.908,steel,16)
round_bin(block,-2.47,-.57,.311,alu,16)
beam=block-Z*2.76
box(beam,(1.24,8.24,.856),weathered)
for side in (-1,1):
    q=beam+side*Y*3.71
    box(q,(1.47,.423,1.22),ochre)
    for sign in (-1,1):
        a=q+sign*.517*X
        b=a+sign*1.689*X-2.38*Z
        axial(a,b,.084,steel,10)
        box(b,(.391,.488,.516),ochre_oxide)
# The suspended load is an unfinished half-shell with a concave, ribbed invert.
for i in range(10):
    deflection=(i-5)*pi/13
    l=beam+3.51*Z+6.34*(X*sin(deflection)-Z*cos(deflection))
    r=beam+3.51*Z+6.34*(X*sin(deflection+pi/13)-Z*cos(deflection+pi/13))
    solid([l-Y*4.41,r-Y*4.41,r+Y*4.41,l+Y*4.41],[(0,1,2,3)],nickel)
    for index in (-4.31,-3.71,0,3.71,4.31):
        chord(l+Y*index,r+Y*index,.149,.172,alu)
    axial(l-4.41*Y,l+4.41*Y,.082,steel,8)
axial(r-4.41*Y,r+4.41*Y,.082,steel,8)
finish("N54 / slewing crane and suspended barrel segment")

section("58   /   Rail transfer")

# Two coupled cars ride the two existing 4.62 m gauge rails. The nearest
# carries the drive and tether pack. Its trailing flat supports the cold head.
for bay,cy in enumerate([414.1,428.49]):
    center=V((246,cy,1.688))
    box(center,(6.28,13.54,.472),oxide)
    for sign in (-1,1):
        box(center+sign*2.97*X-.231*Z,(.211,13.69,.684),steel)
        for end in (-1,1):
            bogie=center+sign*2.31*X+end*4.58*Y
            box(bogie-.438*Z,(.48,4.26,.291),alu)
            for offset in (-1,1):
                q=bogie+offset*1.04*Y-Z*.649
                axial(q-.249*X,q+.247*X,.416,steel,20)
                axial(q-.211*sign*X,q-.287*sign*X,.479,oxide,20)
                axial(q-.29*sign*X,q+.427*sign*X,.184,alu,16)
                box(q+.502*sign*X,(.27,.542,.398),oxide)
                round_bin(q+.503*sign*X,.234,.418,.173,alu,10)
                for i in range(6):
                    n=q+.651*sign*X+.153*(Y*cos(i*pi/3)+Z*sin(i*pi/3))
                    axial(n,n+.056*X*sign,.037,steel,6)
        for i in range(4):
            q=center+X*3.108*sign+Y*(i-1.5)*1.272
            box(q+.617*Z,(.324,1.17,1.598),wrap if i else weathered)
            box(q+.721*Z+sign*.194*X,(.082,1.04,1.19),steel)
            for j in range(6):
                box(q+Z*(.666+j*.103)+sign*.241*X,(.047,.88,.044),alu)
            box(q+Z*.306+sign*.252*X,(.067,.281,.098),green if i==1 else dark)
    if bay==0:
        for side in (-1,1):
            reel=center+side*1.724*X+1.79*Z+1.17*Y
            axial(reel-2.83*Y,reel+2.83*Y,1.167,dark,28)
            for off in (-2.81,2.81):
                q=reel+off*Y
                axial(q-Y*.113,q+Y*.113,1.37,alu,24)
                axial(q-Y*.314,q+Y*.314,.461,oxide,20)
                box(q-Z*.67,(1.07,.385,1.356),steel)
            for i in range(23):
                p=reel+Y*(i-11)*.23
                axial(p-.069*Y,p+.069*Y,1.195,weathered,16)
        cab=center-Y*4.648+Z*1.79
        box(cab,(5.66,3.62,3.15),wrap,.137)
        box(cab+Z*.48,(5.74,3.692,1.23),glass)
        box(cab+Z*1.57,(6.01,4.034,.193),nickel)
        for j in (-1,0,1):
            box(cab+X*j*2.771+Z*.47-Y*1.848,(.172,.139,1.46),alu)
        for end in (-1,1):
            box(cab+X*end*2.179-Z*.646-Y*1.853,(.864,.18,.294),oxide)
            box(cab+X*end*2.179-Z*.646-Y*1.962,(.622,.091,.194),led)
        mark(cab-Z*.615-Y*1.842,"N  24",.48,oxide)
        round_bin(cab,1.71,2.63,.359,steel,12)
        round_bin(cab,2.61,3.06,.542,wrap,12)
        deckrail(center+2.81*X+6.46*Y+.245*Z,center-2.81*X+6.46*Y+.245*Z)
    else:
        vessel=center+Z*4.43
        axial(vessel-4.35*Y,vessel+4.35*Y,3.51,wrap,40)
        for i in (-1,1):
            q=vessel+i*4.42*Y
            axial(q-.241*Y,q+.241*Y,3.61,steel,40)
            axial(q+i*.23*Y,q+i*.879*Y,2.619,nickel,36)
            axial(q+i*.87*Y,q+i*1.38*Y,1.242,oxide,28)
            for s in (-1,1):
                bar=q+s*2.44*X-3.64*Z
                box(bar,(1.32,1.117,1.13),weathered)
                chord(bar,q+s*3.14*X-1.42*Z,.392,.49,ochre_oxide)
        for k in range(8):
            p=vessel+Y*(k-3.5)*1.05
            axial(p,p+.119*Y,3.584,alu,34)
            for side in (-1,1):
                box(p+X*side*3.612,(.379,.232,1.187),oxide)
        for offset in (-.419,0,.419):
            q=vessel-X*3.83+Z*offset
            line([q+2.46*X-Y*5.66,q-Y*4.49,q-Y*2.81,q+Y*3.78,q+2.52*X+Y*5.76],.145,tube)
        for angle in (.91,1.92,2.43):
            radial=X*cos(angle)+Z*sin(angle)
            a=vessel+3.54*radial+Y*.88
            axial(a-.154*radial,a+1.018*radial,.573,alu,16)
            axial(a+.96*radial,a+1.38*radial,.786,steel,20)
            axial(a+1.378*radial,a+1.489*radial,.58,wrap,20)
box(V((246,421.31,1.43)),(.673,1.54,.391),steel)
for side in (-1,1):
    line([V((246+side*1.31,420.66,1.84)),V((246+side*1.31,421.31,.883)),
          V((246+side*1.31,421.96,1.84))],.076,dark)
finish("N55 / feed car and jacket delivery")

section("59   /   Mould house")

# The sintering hall backs into the slope. One insulated rolling door has
# been parked halfway up to clear a mould under the loading canopy.
mill=V((164,510,0))
edge_samples=[survey_foot(x,y).z for x in range(129,199,6) for y in (489,510,531)]
eave=max(11.8,max(edge_samples)+3.79)
for sign in (-1,1):
    for i in range(10):
        anchor=mill+X*(i-4.5)*6.8+Y*sign*20.9
        h=survey_foot(anchor.x,anchor.y).z
        box(anchor+Z*((eave+h)*.5-1),(6.74,.67,eave-h+2),ceramic)
        box(anchor+Z*(eave-.31),(6.82,.87,.72),steel)
        for edge in (-1,1):
            q=anchor+X*edge*3.21
            chord(q+Y*sign*2.96+Z*(h-.731),q+Z*(eave-2),.464,.587,ceramic)
        if sign==1 or i%3:
            box(anchor+sign*.369*Y+Z*(eave-2.69),(6.02,.147,2.49),oxide)
            for j in range(7):
                box(anchor+sign*.57*Y+Z*(eave-3.56+j*.286),(5.9,.44,.087),alu)
# Each roof module has a short, near-vertical light well on the lee side.
for i in range(5):
    start=mill+X*(i-2.5)*13.6+Z*eave
    profile=[(-.17,.28),(2.2,1.735),(7.22,4.86),(11.49,6.02),(13.61,5.93),(13.6,.218)]
    for y in (-21.34,21.34):
        side=start+Y*y
        solid([side+X*x+Z*z for x,z in profile],[tuple(range(6)) if y<0 else tuple(reversed(range(6)))],ceramic)
    for j,((x0,z0),(x1,z1)) in enumerate(zip(profile,profile[1:])):
        a=start+x0*X+z0*Z
        b=start+x1*X+z1*Z
        m=glass if j==4 else heatshield
        for k in range(12):
            y0=-21.37+k*3.561
            y1=y0+3.54
            solid([a+Y*y0,b+Y*y0,b+Y*y1,a+Y*y1],[(0,1,2,3)],m)
            chord(a+y0*Y,b+y0*Y,.087,.156,alu)
        if j==4:
            for f in (.06,.5,.94):
                c=a.lerp(b,f)
                chord(c-Y*21.34,c+Y*21.34,.26,.21,steel)
        if i==4 and j==0:
            deckrail(a-21.27*Y,a+21.27*Y,1.08,alu)
for end in (-1,1):
    head=mill+X*end*34
    for side in (-1,1):
        q=head+Y*side*14.47
        h=survey_foot(q.x,q.y).z
        box(q+Z*((eave+h)*.5-1),(.914,12.79,eave-h+2),ceramic)
        for off in (8.35,19.94):
            q=head+Y*side*off
            box(q+Z*(eave*.5),(.988,.788,eave+.39),oxide)
        if end==1:
            for row in range(4):
                q=head+X*.587+Y*side*14.41+Z*(eave-1.973-row*2.83)
                box(q,(.379,11.18,2.49),wrap if row!=2 else weathered)
                for i in range(3):
                    box(q+X*.239+Y*(i-1)*3.67,(.148,.143,2.59),alu)
            line([head+X*.884+side*Y*9.63,head+X*1.43+side*Y*9.63+Z*4.82,
                  head+X*1.12+side*Y*9.63+Z*(eave-.69),head+side*Y*10.5+Z*(eave+.42)],.168,steel)
    box(head+Z*(eave-1.71),(1.19,16.31,3.69),ceramic)
    gate_h=eave-3.52-(6.94 if end==1 else 0)
    box(head+Z*(eave-3.52-gate_h*.5),(.312,16.11,gate_h),oxide)
    for j in range(ceil(gate_h/.551)):
        q=head+X*.23*end+Z*(eave-3.59-.551*j)
        box(q,(.172,15.97,.469),nickel)
    if end==1:
        box(head+X*.731+Z*(eave-1.64),(.41,13.69,2.38),wrap)
        mark(head+X*.961+Z*(eave-1.69),"CERAMICS     03",1.04,oxide,rot=(pi/2,0,pi/2))
for i in range(9):
    x=183+i*3.725
    q=V((x,510,.24))
    box(q,(3.66,15.97,.63),ceramic)
    for sign in (-1,1):
        box(q+Y*sign*3.46+.359*Z,(3.71,.154,.139),steel)
        box(q+Y*sign*7.12+.32*Z,(3.31,.223,.027),ochre)
for i in (-1,1):
    anchor=V((207,510+7.54*i,0))
    toe=survey_foot(anchor.x,anchor.y)
    round_bin(toe,-1.05,.761,1.08,ceramic,12)
    axial(toe+.69*Z,anchor+Z*8.51,.28,steel,12)
    chord(anchor-9*X+Z*8.51,anchor+3.31*X+Z*8.51,.437,.614,oxide)
    chord(anchor+Z*5.67,anchor-X*3.58+Z*8.47,.281,.36,alu)
for i in range(7):
    q=V((198.85+1.8*i,510,8.82))
    box(q,(1.754,16.36,.247),wrap)
    box(q-Z*.188,(.229,15.87,.321),alu)
    if i%3==0:
        box(q-Z*.376,(.327,8.94,.08),warm)
for i in range(3):
    q=V((201.8+2.15*i,510,1.24))
    box(q,(2.04,8.12,.57),steel)
    for sign in (-1,1):
        axial(q+Y*sign*3.31-.39*Z,q+Y*sign*3.67-.39*Z,.293,oxide,14)
        box(q+Y*sign*4.04+Z*1.62,(.229,.183,4.21),ochre_oxide)
    for j in range(6):
        q0=q+Z*(.89+j*.548)
        box(q0,(1.94,7.21,.392),ceramic)
        for off in (-2.53,2.53):
            box(q0+Y*off-.292*Z,(1.71,.47,.186),weathered)
switchboard(V((206,492,.067)),4.12,3.38)
for side in (-1,1):
    q=V((197+.22*side,569,4.4))
    line([q+.62*Y,q-Y*.62,q-Y*1.37-Z*.89,q-Y*1.39-Z*4.17],.168,steel)
    round_bin(q-Y*1.39,-4.71,-3.86,.33,ceramic,10)
finish("N56 / hillside kiln and loadout apron")

rackway([(204,592),(204,577),(197,577),(197,569)],4.4,2)
