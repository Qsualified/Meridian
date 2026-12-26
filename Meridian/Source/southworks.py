"""South valley. Stores, the kiln train, crane road and the service vaults."""
section("47   /   Cryogenic receiving")

# Every structure outside the graded pad picks up the actual highland surface.
# The insulated dewars are assembled from meridional gores and polar closures.
for x,y,r in [(-49,-1120,14.4),(-17,-1114,9.8)]:
    p=survey_foot(x,y)
    c=p+Z*(r+5.3)
    round_bin(p,-1.22,.62,r*.93,ceramic)
    round_bin(p,.61,1.17,r*.79,oxide)
    for i in range(12):
        ray=rotate(i*tau/12)@X
        leg=p+ray*(.759*r)
        chord(leg+Z,leg+Z*(r*.414+5.32),.57,.68,weathered)
        chord(leg+Z*1.21,p+ray*r*.413+Z*6.94,.42,.395,steel)
    for j in range(24):
        # Replaced belly section beside the vacuum takeoff.
        shell=nickel if (j==17 and x==-49) else woven if j%7==3 else wrap
        a=rotate(j*tau/24)@X
        b=rotate((j+1)*tau/24)@X
        for k in range(16):
            t=(k-8)*pi/16
            u=t+pi/16
            q0,q1,q2,q3=[c+r*(ray*cos(lat)+Z*sin(lat)) for ray,lat in [(a,t),(b,t),(b,u),(a,u)]]
            solid([q0,q1,q2,q3],[(0,1,2,3)],shell)
            if k not in (0,15):
                axial(q0,q3,.047,alu,6)
            if k in (5,10):
                axial(q0,q1,.117,steel,8)
        q=c+a*(r+1.18)
        v=c+b*(r+1.18)
        chord(q,v,1.68,.165,steel)
        axial(q+Z*.08,q+Z*1.27,.049,oxide,6)
        axial(q+Z*1.27,v+Z*1.27,.069,ochre if j%8<3 else alu,6)
        if j%2==1:
            chord(q,c+a*(r*.957)-Z*.306*r,.18,.17,oxide)
    round_bin(c,r-.162,r+.532,r*.15,steel)
    round_bin(c,r+.521,r+1.231,r*.114,coating)
    for side in (-1,1):
        q=c+X*side*(r+1.54)
        axial(q-Z*(r+3.76),q+Z*(r+1.6),.267 if side<0 else .138,tube,14)
        axial(q+Z*(r+1.6),c+Z*(r+1.6)+X*side*.62,.267 if side<0 else .138,tube,14)
        axial(c+Z*(r+1.6)+X*side*.62,c+Z*(r+1.12)+X*side*.62,.281,oxide,12)
        for h in range(-8,int(r)+1,4):
            axial(q+Z*h,q+Z*(h+.22),.386,steel,12)
        axial(q-Z*(r+3.76),q-Z*(r+3.76)+Y*18,.287,tube,12)
        round_bin(p+X*side*(r+1.54),-.6,1.42,.75,ceramic,12)
        ladder(q+Y*.75-Z*(r+4.87),q+Y*.75+Z*1.16,Y)
    # Vertical two-layer sunshields are open to cold space on their north side.
    for j in range(9):
        a=rotate(-2.91+j*.23)@X
        b=rotate(-2.91+(j+1)*.23)@X
        start=c+a*(r+4.52)
        end=c+b*(r+4.52)
        footpoint=survey_foot(start.x,start.y)
        round_bin(footpoint,-1.4,.72,1.07,ceramic,12)
        pole=start+Z*(r+1.32)
        axial(footpoint,pole,.194,steel,10)
        for layer in (0,.376):
            left=start.lerp(end,.012)+a*layer
            right=start.lerp(end,.988)+b*layer
            for dz in (-.88,-.357,.166,.689):
                lo=Z*r*dz
                hi=lo+Z*(r*.513)
                solid([left+lo,right+lo,right+hi,left+hi],[(0,1,2,3)],heatshield if layer else nickel)
                axial(left+lo,right+lo,.064,alu,6)
        axial(pole,end+Z*(r+1.32),.149,oxide,8)
    footpoint=survey_foot(end.x,end.y)
    axial(footpoint,end+Z*(r+1.32),.194,steel,10)
    finish("C11 / spherical vacuum vessel "+str(x))

section("48   /   Furnace train and rail head")
# Inclined rotating kiln with a floating shaft, riding tyres, gear and drive.
kiln=V((-60,-974,9.48))
slope=(Y+.039*Z).normalized()
up=X.cross(slope)
for i in range(11):
    q=kiln+slope*(i-5)*3.76
    axial(q-1.88*slope,q+1.88*slope,5.43,weathered if i in (0,1,8) else heatshield,40)
    axial(q-1.83*slope,q-1.67*slope,5.54,steel,40)
    for j in range(14):
        ray=up*cos(j*tau/14)+X*sin(j*tau/14)
        bar=q+ray*5.413
        axial(bar-1.63*slope,bar+1.823*slope,.087,oxide,6)
for station in (-14.28,.98,14.1):
    q=kiln+station*slope
    axial(q-.81*slope,q+.81*slope,5.92,alu,48)
    box((q.x,q.y,1.235),(14.31,4.62,3.19),ceramic,.16)
    for side in (-1,1):
        seat=q+X*side*4.68-up*5.012
        axial(seat-slope*1.294,seat+slope*1.294,.993,steel,24)
        for sign in (-1,1):
            footpoint=seat+slope*sign*1.281
            box((footpoint.x,footpoint.y,(footpoint.z+2.74)/2),(2.21,.59,footpoint.z-2.51),oxide)
            axial(footpoint-slope*.246,footpoint+slope*.246,.539,ochre_oxide,16)
for j in range(100):
    angle=j*tau/100
    ray=up*cos(angle)+X*sin(angle)
    q=kiln+slope*4.741+ray*5.54
    box(q,(.168,.968,.29),steel,0,Matrix((slope.cross(ray),slope,ray)).transposed())
drive=kiln+slope*4.71-7.26*X
axial(drive-3.58*slope,drive+1.34*slope,1.636,oxide,28)
axial(drive-3.56*slope,drive-1.16*slope,1.817,coating,24)
for h in (-2.91,.71):
    footpoint=drive+slope*h
    box((footpoint.x,footpoint.y,4.39),(2.99,1.67,9.13),ceramic)
for sign in (-1,1):
    end=kiln+slope*20.79*sign
    axial(end-slope*.62,end+slope*.62,5.99,steel,44)
    axial(end,end+slope*sign*2.46,4.739,oxide,40)
    for j in range(20):
        ray=up*cos(j*tau/20)+X*sin(j*tau/20)
        lug=end+ray*5.74
        axial(lug-slope*.703,lug+slope*.703,.145,alu,6)

# Dust separators step down to the feed end. A slotted hatch exposes
# the cartridge bundle within the insulation hood.
for x,y,h,r in [(-60,-947,31.3,5.13),(-69.3,-949.4,21.5,2.86),(-53.5,-956,17.1,2.57)]:
    p=survey_foot(x,y)
    round_bin(p,-1.07,.92,r+1.18,ceramic,16)
    for j in range(6):
        offset=(rotate(j*tau/6)@X)*(r*.928)
        chord(p+offset,p+offset+Z*(h*.54),.37,.404,steel)
    round_bin(p,.917,5.912,.922,steel,16)
    taper(p+Z*5.64,.86,r,h*.445-5.64,weathered,24)
    round_bin(p,h*.44,h,r,wrap,28)
    for j in range(5):
        level=h*(.448+j*.137)
        round_bin(p,level,level+.13,r+.107,oxide,28)
    taper(p+Z*h,r,r*.39,2.21,nickel)
    round_bin(p,h+2.18,h+2.54,r*.406,steel,20)
    axial(p+Z*(h+2.51),p+Z*(h+2.51)-X*(r+1.17),.366,tube,12)
    axial(p+Z*(h+2.51)-X*(r+1.17),p+Z*.71-X*(r+1.17),.366,tube,12)
    ladder(p-Y*(r+.66),p-Y*(r+.66)+Z*(h+1.39),X)
    for level in (h*.496,h-.43):
        q=p+Z*level
        axial(q,q+Z*.156,r+1.65,oxide,28,r-.07)
        for j in range(20):
            a=q+(rotate(j*tau/20)@X)*(r+1.58)
            b=q+(rotate((j+1)*tau/20)@X)*(r+1.58)
            axial(a,a+Z*1.34,.049,steel,6)
            axial(a+Z*1.34,b+Z*1.34,.058,ochre,6)
axial((-60,-947,10.23),(-60,-952,10.23),1.25,steel,24)
box((-60,-999,5.35),(12.13,5.68,11.91),weathered,.159)
for k in range(8):
    box((-60,-1001.934,2.11+.93*k),(9.837,.235,.686),nickel if k==2 else heatshield)
mark((-60,-1002.061,10.34),"K 07    /    MILL",1.12,wrap)
finish("K07 / sinter drum and dry scrubbers")

# Folded cantilever over the west siding. Only the outer row of columns
# touches the ground so a transporter can move between the bed and the rail.
for j in range(8):
    y=-996+8.48*j
    p=survey_foot(-115,y)
    round_bin(p,-1.3,.681,2.116,ceramic,12)
    q=p+Z*17.2
    chord(p,q,1.11,1.49,weathered)
    chord(q-Z*5.74,q+X*10.89-Z*2.14,.812,.734,oxide)
    chord(q-4*X,q+X*21.13-3.373*Z,.682,.823,steel)
    chord(q,q+Z*4.04,.33,.38,steel)
    axial(q-4*X,q+Z*4.04,.207,alu,10)
    axial(q+Z*4.04,q+X*19.58-3.162*Z,.142,steel,8)
    if j<7:
        for offset in (-3,5,14.3,20.7):
            a=q+X*offset-Z*((offset+4)*.134)-Z*.42
            chord(a,a+Y*8.48,.338,.58,steel)
        for k in range(6):
            a=q+X*(k*4.16-4)-Z*(k*.558)+Z*.42
            b=a+X*4.16-Z*.558
            solid([a,b,b+Y*8.417,a+Y*8.417],[(0,1,2,3)],nickel if j==2 else heatshield)
            axial(a,b,.111,alu,6)
        notch=q+X*20.96-Z*3.154
        box(notch+Y*4.2,(.353,8.416,1.3),coating if j!=1 else ochre_oxide)
        if j in (0,3,6):
            box(notch+Y*4.2-Z*.69,(.279,3.44,.18),warm)
for j in (0,3,4,6):
    p=survey_foot(-109,-992+j*8.48)
    box(p+Z*.68,(7.74,7.321,1.81),ceramic)
    for level in range(2+(j%3)):
        q=p+Z*(2.46+level*1.811)
        box(q,(7.28,6.373,1.718),wrap if j%2 else woven,.098)
        for side in (-1,1):
            box(q+side*2.3*X,(.124,6.41,1.741),steel)
            box(q+side*2.833*Y,(7.367,.17,1.814),oxide)
finish("S13 / cantilever shed and transfer deck")
# The truck bay has an empty pallet, a cooling spool and a pair of
# articulated, low-geared cable haulers. Each bogie runs on mesh wheels.
def hauler(x,y,heading,loaded):
    p=survey_foot(x,y)
    rot=rotate(heading)
    forward=rot@Y
    side=rot@X
    box(p+1.25*Z,(4.17,9.632,.67),weathered,0,rot)
    box(p+1.617*Z,(5.114,10.678,.194),alu,0,rot)
    for s in (-1,1):
        for at in (-3.892,-2.088,2.088,3.892):
            point=p+side*s*2.107+forward*at
            hub=survey_foot(point.x,point.y)+Z*.823
            axial(hub-side*s*.742,hub+side*s*.134,.681,gasket,18)
            axial(hub-side*s*.437,hub+side*s*.434,.831,steel,24,.665)
            axial(hub-side*s*.163,hub+side*s*.448,.286,alu,16)
            for i in range(14):
                spoke=Z*cos(i*tau/14)+forward*sin(i*tau/14)
                tip=hub+spoke*.827
                axial(tip-.426*side,tip+.426*side,.043,oxide,6)
                axial(hub+spoke*.285+side*s*.312,tip+side*s*.247,.042,alu,6)
            box(hub+side*s*.43+Z*.862,(.331,1.526,.28),ochre_oxide,0,rot)
        eye=p-4.874*forward+side*s*2.314+Z*1.365
        box(eye,(.337,.162,.221),warm,0,rot)
    cab=p+forward*4.326+Z*2.264
    box(cab,(4.32,1.431,1.129),coating,0,rot)
    for i in range(6):
        box(cab+side*(i-2.5)*.586+forward*.726,(.434,.064,.54),dark,0,rot)
    mast=cab-side*1.62
    round_bin(mast,.528,2.433,.097,steel,10)
    round_bin(mast,2.387,2.713,.276,coating,12)
    round_bin(mast,2.641,2.794,.17,glass,12)
    if loaded:
        centre=p+3.412*Z-.712*forward
        for s in (-1,1):
            box(centre+s*1.557*forward-Z*1.493,(4.34,.45,.447),ochre,0,rot)
            axial(centre+s*1.61*forward,centre+s*1.789*forward,1.9,oxide,26,.62)
        for k in range(17):
            a=centre+forward*(k-8)*.186
            axial(a-.086*forward,a+.086*forward,1.538,ribbon if k%2 else dark,24)
        axial(centre-1.981*forward,centre+1.981*forward,.624,nickel,24)
    finish("Multi-axle transporter "+str(x))

hauler(-112,-905,.071,True)
hauler(-68,-834,-.41,False)
hauler(-66,-515,.26,True)
hauler(-107,-392,-.368,False)


section("49   /   Loading battery")
# Sloping elevated feed into the conveyor. A shroud opens on one side with
# the repair access platform parked beneath the drive drum.
pit=V((-66,-896,3.7))
head=V((-45.82,-896,15.36))
shaft=(head-pit).normalized()
normal=shaft.cross(Y)
mat=Matrix((shaft,Y,normal)).transposed()
length=(head-pit).length
for s in (-1,1):
    arm=Y*s*2.57
    chord(pit+arm,head+arm,.57,.88,steel)
    for ang in (0,1.2):
        delta=arm+normal*(ang-.212)
        axial(pit+delta,head+delta,.169,weathered,10)
    for j in range(3):
        q=pit.lerp(head,.191+.283*j)+arm
        footpoint=survey_foot(q.x,q.y)
        round_bin(footpoint,-.82,.467,.911,ceramic,12)
        axial(footpoint,q,.366,oxide,12)
box((head+pit)*.5,(length,5.129,1.712),gasket,0,mat)
for i in range(17):
    p=pit.lerp(head,(i+.5)/17)
    axial(p-2.712*Y,p+2.712*Y,.583,steel,12)
    if i not in (4,5,6):
        box(p+normal*1.477,(length/17-.04,5.32,.17),heatshield,0,mat)
    for side in (-1,1):
        box(p+side*2.648*Y+normal*.346,(length/17-.118,.084,1.741),wrap,0,mat)
taper(pit+2.15*Z,1.258,6.42,8.68,weathered,16)
round_bin(pit,10.764,11.46,6.61,steel,16)
round_bin(pit,11.444,11.49,6.12,crush,16)
round_bin(pit,1.28,2.31,1.22,cermet,16)
for j in range(8):
    d=rotate((j+.5)*pi/4)@X
    p=pit+d*5.246
    basepoint=survey_foot(p.x,p.y)
    round_bin(basepoint,-.58,.418,.89,ceramic,12)
    axial(basepoint,p+10.69*Z,.226,alu,10)
    chord(p+10.68*Z,p+6.51*Z-2.11*d,.33,.35,oxide)
p=pit-Y*6.12+Z*6.129
box(p,(12.54,2.272,.38),steel)
deckrail(p-X*6.21-1.12*Y,p+X*6.21-1.12*Y)
for s in (-1,1):
    a=p+X*s*4.866
    chord(a,a+Y*3.818-Z*5.373,.23,.24,oxide)
ladder(p-X*6.16-Z*9.845,p-X*6.16+Z*1.31,Y)
finish("R16 / mill feed and diverter")

# Offset thermal stores on the west side; vertical bay plates drop by
# different amounts for access. Bent roof fins shade the docking throats.
p=V((-119,-774,0))
box(p+Z*.41,(22.114,36.63,1.19),ceramic,.136)
box(p-X*5.18+Z*9.954,(10.992,35.714,19.17),weathered,.184)
for j,h in enumerate([9.08,14.122,16.951,17.71,11.392]):
    q=p+(j-2)*Y*6.94
    box(q+Z*h+X*4.52,(12.61,6.854,.713),heatshield)
    box(q-X*5.256+Z*(h+5.17),(10.312,6.503,6.77),nickel if j==1 else woven,.093)
    axial(q+.91*Z,q+Z*(h+6.31),.547,alu,16)
    axial(q+Z*(h+6.31),q+Z*(h+6.31)-3.33*X,.547,tube,16)
    for s in (-1,1):
        corner=q+3.347*Y*s
        chord(corner+X*9.686+Z*.521,corner+9.686*X+h*Z,.453,.462,oxide)
        chord(corner+9.686*X+Z*(h-3.773),corner+5.116*X+h*Z,.286,.314,steel)
    base=(.967,.971,.961,7.01,2.642)[j]
    box(q+X*9.22+Z*((h+base)*.5),(.212,6.47,h-base),wrap)
    for k in range(1,int(h-base)):
        box(q+X*9.356+Z*(base+k),(.081,6.47,.117),steel)
    box(q+X*9.312+Z*base,(.288,6.46,.241),ochre)
    if j==3:
        for s in (-1,1):
            centre=q+X*4.337+Z*2.648+Y*s*1.454
            axial(centre-4.68*X,centre+4.68*X,1.335,coating,22)
            axial(centre+4.56*X,centre+4.84*X,.81,oxide,18)
for h in (3.17,16.92):
    box(p+Z*h-Y*17.984-X*5.16,(11.48,.48,.64),alu)
box(p-X*5.18-Y*17.98+Z*11.44,(9.41,.397,3.2),coating)
mark(p-X*5.18-Y*18.20+Z*11.44,"B 9",2.4,oxide)
finish("B9 / rail depot")

# Crane track is clear of the L44 crossing. The north end has a separate
# line of buffers so the long girder can service several coupled wagons.
section("50   /   Travelling transfer crane")
for side in (-1,1):
    p=V((-85+28*side,-554,0))
    box(p+Z*.283,(2.074,61.12,.854),ceramic)
    box(p+Z*.836,(.487,61.083,.32),steel)
    for sign in (-1,1):
        box(p+sign*29.84*Y+Z*1.527,(1.181,1.13,1.421),ochre_oxide)
        truck=p+sign*9.61*Y
        box(truck+Z*1.982,(2.163,6.694,1.654),oxide,.158)
        for j in (-2.16,-.63,1.03,2.38):
            hub=truck+Y*j+1.59*Z
            axial(hub-.428*X,hub+.428*X,.593,steel,20)
            axial(hub-1.13*X,hub+1.13*X,.39,alu,18)
        knee=truck+Z*2.564
        crown=p+sign*2.11*Y+Z*17.12-X*side*4.134
        chord(knee,crown,1.716,1.345,coating)
        chord(knee+side*.84*X,crown+side*.84*X,.196,1.51,oxide)
        chord(knee-side*.84*X,crown-side*.84*X,.196,1.51,steel)
        for i in range(4):
            q=knee.lerp(crown,.14+i*.227)
            box(q,(2.041,1.914,.246),ochre_oxide if i in (0,3) else steel)
        chord(crown-Z*.54,crown-side*X*8.11+Z*1.24,.922,.714,oxide)
    box(p+Z*17.49-side*4.134*X,(2.394,7.73,1.292),weathered)
    axial(p+Y*9.65+2.296*Z,p-Y*9.65+2.296*Z,.311,steel,10)
    ladder(p+side*1.02*X,p+side*1.02*X+Z*4.44,Y)
    box(p+Z*2.634,(2.85,4.5,.554),steel)
    box(p+Z*3.82,(2.51,3.327,1.85),nickel,.083)
    for j in (-1,0,1):
        box(p+X*side*1.271+Z*(3.41+j*.189),(.123,2.883,.08),dark)
for sign in (-1,1):
    q=V((-85,-554+sign*2.113,19.069))
    box(q,(58.631,1.637,2.142),heatshield,.133)
    for h in (-1.019,1.117):
        box(q+Z*h,(59.133,2.013,.193),steel)
    for j in range(-9,10):
        box(q+X*j*3.074,(.146,1.778,2.045),oxide if j%6 else ochre_oxide)
    box(q+Z*1.272,(58.913,.312,.179),alu)
    deckrail(q+Y*sign*.941+Z*1.209-29*X,q+Y*sign*.941+Z*1.209+29*X)
    for j in (-1,1):
        edge=q+X*j*28.91
        round_bin(edge,1.217,2.616,.067,alu,8)
        round_bin(edge,2.62,2.838,.129,red,10)
        box(q+X*j*12.442-Z*1.224,(2.74,.637,.262),warm)
box((-87.88,-557.092,19.064),(12.264,.22,1.806),wrap)
mark((-87.88,-557.22,19.064),"H 04     /     90 t",1.22,oxide)
cab=V((-104.23,-558.19,17.46))
box(cab+Y*1.17+Z*.867,(4.66,4.358,2.066),weathered,.136)
box(cab-Z*.866,(4.312,3.884,1.671),glass,.13)
box(cab-1.89*Z,(4.77,4.114,.558),coating,.087)
for j in range(-2,3):
    box(cab+X*j*1.046-Y*1.94-.845*Z,(.111,.183,1.811),alu)
box(cab+X*.54-Y*2.34-.041*Z,(4.412,.883,.154),oxide)
lift=V((-71,-554,21.15))
box(lift,(8.236,6.173,.539),oxide)
for sign in (-1,1):
    shaftpoint=lift+Y*sign*1.19+Z*.89
    axial(shaftpoint-3.771*X,shaftpoint+3.771*X,.749,weathered,18)
    for j in range(23):
        q=shaftpoint+X*(j-11)*.287
        axial(q-.05*X,q+.05*X,.792,alu,12)
    for side in (-1,1):
        hook=lift+Y*sign*1.08+X*side*2.57-Z*10.73
        axial(hook-.281*X,hook+.281*X,.56,steel,16)
        for delta in (-.42,.42):
            axial(hook+Y*delta,hook+Y*delta+Z*11.56,.068,alu,8)
        chord(hook,hook-Z*1.504+X*side*.674,.176,.18,ochre)
box(lift-10.984*Z,(6.467,3.802,.509),ochre_oxide)
load=lift-13.227*Z
axial(load-4.29*X,load+4.29*X,1.711,wrap,32,1.511)
for sign in (-1,1):
    for r in (3.195,4.09):
        q=load+X*sign*r
        axial(q-.188*X,q+.188*X,1.85,alu if r>4 else ochre,32,1.479)
finish("H04 / capacity 90 t")

section("52   /   Track shop")
# Open vehicle overhaul bay. The south doors have folded to either side,
# exposing a dismounted axle and the sequence of inspection platforms.
bay=V((-61,-451,0))
box(bay+Z*.14,(20.77,44.69,.88),ceramic,.141)
for side in (-1,1):
    box(bay+X*side*9.884+Z*3.934,(.68,44.439,7.59),weathered)
    for j in range(7):
        a=bay+X*side*10.33+Y*(j-3)*6.329
        for k in range(4):
            box(a+Z*(1.52+k*1.682),(.239,6.17,1.547),coating if j!=4 else nickel)
    box(bay+X*side*8.114+Z*1.06,(3.34,41.338,1.474),oxide)
    deckrail(bay+side*6.48*X-12*Y+1.87*Z,bay+side*6.48*X+20*Y+1.87*Z)
    for k in range(4):
        box(bay+X*side*(7.436+.476*k)-22.42*Y+Z*4.13,(.41,1.414,7.23),nickel if k%2 else wrap)
    box(bay+X*side*7.15+Z*7.56,(.37,41.361,.231),warm)
    for j in range(3):
        center=bay+X*side*8.13+Y*(4.861+j*5.2)+Z*3.34
        axial(center-1.85*Y,center+1.85*Y,1.486,wrap,20)
        for offset in (-1,1):
            axial(center+offset*1.79*Y,center+offset*1.92*Y,1.534,steel,20)
for i in range(9):
    p=bay+Z*7.431+Y*(i-4)*5.553
    for j in range(14):
        a=p+X*10.116*cos(j*pi/14)+Z*6.266*sin(j*pi/14)
        b=p+X*10.116*cos((j+1)*pi/14)+Z*6.266*sin((j+1)*pi/14)
        axial(a,b,.193,oxide,8)
        if i!=8:
            solid([b,a,a+5.513*Y,b+5.513*Y],[(0,1,2,3)],woven if j not in (3,10) else nickel)
        if i in (0,8):
            solid([a,b,p],[(0,1,2)],heatshield)
box(bay-Y*22.416+Z*9.661,(13.226,.56,2.311),steel)
mark(bay-Y*22.719+Z*9.661,"04      SERVICE",1.375,coating)
box(bay+Y*22.117+Z*4.11,(20.241,.478,7.276),ceramic)
axle=bay-Y*15.125+Z*2.543
axial(axle-4.436*X,axle+4.436*X,.531,steel,20)
for side in (-1,1):
    q=axle+X*side*3.494
    axial(q-.81*X,q+.81*X,1.88,oxide,28,1.576)
    for j in range(12):
        d=Y*cos(j*tau/12)+Z*sin(j*tau/12)
        axial(q,q+d*1.71,.164,alu,8)
    box(q-X*side*1.646-Z*1.361,(.854,2.817,1.991),ochre_oxide)
finish("T04 / axle repair bay")
