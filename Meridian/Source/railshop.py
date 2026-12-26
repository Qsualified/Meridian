"""South maintenance siding. 4.62 m gauge, 594.5 mm top of running rail."""
section("62   /   Battery tractor and bolster wagons")
rail_axis=V((-100,-501,0))
for i,(station,length) in enumerate([(8,15.56),(24.37,16.46),(42.14,18.04),(59.41,15.36)]):
    p=rail_axis+Y*station
    # Axleboxes slide vertically in the outboard cheeks of each truck.
    for end in (-1,1):
        truck=p+Y*end*(length*.5-2.57)
        for offset in (-1.23,1.23):
            axle=truck+Y*offset+Z*1.067
            axial(axle-2.933*X,axle+2.933*X,.138,oxide,12)
            axial(axle-1.541*X,axle+1.541*X,.323,weathered,16)
            for side in (-1,1):
                hub=axle+X*side*2.31
                axial(hub-X*.175,hub+X*.175,.473,alu,20)
                axial(hub-X*side*.244,hub-X*side*.143,.551,steel,20)
                axial(hub+X*side*.21,hub+X*side*.52,.369,oxide,16)
                box(hub+X*side*.588,(.34,.762,.658),steel)
                axial(hub+X*side*.74,hub+X*side*.837,.257,weathered,16)
                for sign in (-1,1):
                    spring=hub+X*side*.685+Y*sign*.483
                    round_bin(spring,-.207,.658,.106,dark,10)
                    for j in range(5):
                        round_bin(spring,.088*j,.054+.088*j,.159,alu,10)
        for side in (-1,1):
            bearing=truck+X*side*2.877
            box(bearing+Z*1.489,(.365,3.739,.33),dust)
            box(bearing+Z*1.722,(.527,2.111,.233),steel)
            box(bearing+Z*1.197,(.57,.93,.643),oxide)
            box(bearing+X*side*.31+Z*1.279,(.092,.59,.237),ochre)
            hose=bearing+X*side*.365+Z*1.535
            line([hose-Y*1.64,hose-.58*Y-.42*Z,hose+.4*Y-.38*Z,hose+Y*1.7],.052,dark)
        q=p+Y*end*length*.5
        box(q+Z*1.442,(1.247,1.184,.52),steel)
        for side in (-1,1):
            r=q+side*1.972*X+1.566*Z
            axial(r-end*.49*Y,r+end*.28*Y,.224,weathered,12)
            box(r+end*.298*Y,(.691,.112,.564),oxide)
    box(p+Z*1.897,(6.42,length,.36),oxide)
    for j in range(18):
        box(p+Y*(j-8.5)*length/18+Z*2.115,(6.309,length/18-.027,.111),weathered if j%5 else steel)
    for side in (-1,1):
        edge=p+X*side*3.218
        box(edge+Z*1.938,(.138,length,.48),steel)
        for j in range(9):
            t=edge+Y*(j-4)*length*.109
            box(t+Z*1.914+X*side*.087,(.067,.43,.377),ochre if j in (0,4,8) else oxide)
            axial(t+Z*1.932+X*side*.102,t+Z*1.932+X*side*.189,.099,alu,8)
        box(p+X*side*2.561+Z*1.371,(1.04,length-9.32,.93),dust)
    finish("R04 / bogies and tie downs "+str(i+1))

# Faceted cab with inset tilted glazing, anti-glare hood, wiper arms,
# grille and protected lamp recesses. Tail energy module sits below roof.
p=rail_axis
profile=[(.42,2.19),(.22,3.27),(.64,4.183),(1.725,6.291),(2.33,6.771),
         (7.57,6.771),(8.142,6.226),(8.142,2.19)]
corners=[p+V((x,y,z)) for x in (-2.678,2.678) for y,z in profile]
solid(corners,[(j,j+8,(j+1)%8+8,(j+1)%8) for j in range(8)]+
      [tuple(range(8)),tuple(range(15,7,-1))],coating)
glass_up=(1.085*Y+2.108*Z).normalized()
face=X.cross(glass_up)
frame=Matrix((X,glass_up,face)).transposed()
visor=p+Y*1.1825+Z*5.237
box(visor+face*.074,(5.265,2.331,.168),oxide,0,frame)
for j in (-1,0,1):
    q=visor+X*j*1.675
    box(q+face*.152,(1.601,1.968,.124),dark,0,frame)
    box(q+face*.204,(1.458,1.817,.063),glass,0,frame)
    arm=q+face*.269-glass_up*.968-X*.533
    axial(arm,arm+glass_up*.713+X*.97,.034,alu,8)
    axial(arm+X*.963+glass_up*.329,arm+X*.963+glass_up*1.189,.043,steel,6)
    axial(q+X*.814-glass_up*.97+face*.196,q+X*.814+glass_up*.97+face*.196,.066,alu,8)
box(visor+glass_up*1.117+.32*face,(5.873,.223,.867),dust,0,frame)
box(p+.252*Y+3.467*Z,(3.23,.36,.917),steel)
for j in range(6):
    box(p+.061*Y+Z*(3.144+.123*j),(2.997,.088,.061),dark)
box(p+.148*Y+2.479*Z,(6.59,.392,.576),weathered)
mark(p-.062*Y+2.489*Z,"S 04    /    4.62",.341,wrap)
for side in (-1,1):
    q=p+side*2.222*X+.212*Y+3.422*Z
    box(q,(1.018,.417,.791),oxide,.071)
    for x in (-.22,.22):
        a=q+X*x
        axial(a-Y*.331,a,.193,alu,20)
        axial(a-Y*.349,a-Y*.327,.141,warm,20)
    pillar=p+X*side*2.696
    box(pillar+3.437*Y+Z*5.254,(.083,2.78,2.041),oxide)
    box(pillar+3.437*Y+Z*5.254,(.167,2.509,1.814),glass)
    for delta in (-.418,.418):
        box(pillar+(3.437+delta)*Y+Z*5.254,(.208,.067,1.827),alu)
    lock=pillar+6.434*Y+4.007*Z
    for rad,depth,skin in [(1.392,.213,weathered),(1.259,.362,alu),(1.162,.388,dark),
                           (1.077,.412,wrap),(.464,.489,oxide),(.379,.531,glass)]:
        axial(lock,lock+X*side*depth,rad,skin,32)
    for i in range(10):
        a=lock+(Y*cos(tau*i/10)+Z*sin(tau*i/10))*1.204
        axial(a+X*side*.332,a+X*side*.463,.083,steel,6)
    for offset in (-1.328,1.328):
        q=lock+X*side*.626+Y*offset
        axial(q-Z*1.267,q+Z*.673,.057,ochre,8)
        for h in (-1.267,.673):
            axial(q+Z*h,q+Z*h-X*side*.634,.066,steel,8)
    ladder(p+6.412*Y+X*side*3.407+Z*.729,p+6.412*Y+X*side*3.407+Z*2.441,Y)
    box(p+6.412*Y+X*side*3.084+Z*2.299,(1.017,2.664,.225),oxide)
    tray=p+X*side*1.469+Y*11.953
    box(tray+Z*3.413,(2.694,6.897,2.458),wrap,.16)
    for j in range(4):
        handle=tray+Y*(j-1.5)*1.651
        box(handle+Z*4.653,(2.791,1.57,.173),nickel)
        box(handle+X*side*1.385+Z*3.424,(.173,1.56,1.74),oxide)
        for k in range(7):
            box(handle+X*side*1.487+Z*(2.839+.188*k),(.092,1.224,.094),alu)
    for h in (2.47,4.408):
        rail=tray+X*side*1.643+Z*h
        axial(rail-3.337*Y,rail+3.337*Y,.074,ochre if h>3 else steel,8)
        for k in (-3.337,0,3.337):
            axial(rail+Y*k,rail+Y*k-X*side*.347,.068,alu,8)
    q=p+X*side*1.752+Y*6.658+Z*6.738
    round_bin(q,0,.54,.376,steel,14)
    round_bin(q,.542,.784,.264,red if side<0 else green,14)
    line([q,q+2.158*Y-.322*Z,q+3.667*Y-1.745*Z,q+4.616*Y-2.118*Z],.113,dark)
box(p+4.42*Y+6.945*Z,(2.723,3.584,.419),oxide,.103)
round_bin(p+4.42*Y,7.14,7.44,1.145,wrap,32)
finish("S04 / sealed inspection cab")

# Cradled offset pipe elbow with transport closures and two webbing belts.
elbow=rail_axis+24.37*Y+Z*4.244
for k in range(11):
    a=elbow+Y*(k-5)*1.237
    b=a+Y*1.237
    a+=X*(.038*(k-5)**2-.591)
    b+=X*(.038*(k-4)**2-.591)
    axial(a,b,1.847,nickel if k in (0,10) else wrap,28)
    axial(a-.174*Y,a+.136*Y,1.961,steel,28)
    if k in (1,8):
        axial(a-.15*Y,a+.256*Y,2.01,ochre_oxide,28)
        for s in (-1,1):
            lug=a+X*s*1.986
            shoe=V((-100+2.939*s,lug.y,2.197))
            chord(lug,shoe,.248,.117,ochre_oxide)
            box(shoe,(.398,.736,.323),steel)
        box(a-Z*1.912,(4.513,1.382,.37),oxide)
axial(b-.104*Y,b+.342*Y,2.017,oxide,28)
finish("S04 / jacketed elbow")

# Folded knuckle-boom with a grapple parked on its own transport chock.
# The final wagon carries removable shield sectors on edge.
base=rail_axis+39.26*Y
round_bin(base,2.124,2.978,2.787,oxide,26)
round_bin(base,2.931,3.41,2.364,ochre,30)
round_bin(base,3.408,3.853,2.156,steel,30)
for j in range(20):
    q=base+(rotate(tau*j/20)@X)*2.596
    round_bin(q,2.89,3.081,.094,alu,6)
hinges=[base+Z*4.806,base+Y*2.869+Z*8.953,
        base+Y*8.981+Z*5.228,base+Y*8.147+Z*3.324]
for side in (-1,1):
    cheek=base+side*1.037*X
    box(cheek+Z*4.258,(.514,2.819,1.868),ochre_oxide)
    for j,q in enumerate(hinges):
        end=q+side*X*(1.386-j*.117)
        axial(q,end,.734-j*.117,weathered,20)
        axial(end,end+side*.146*X,.391-j*.061,alu,16)
        if j==3:
            break
        start=q+side*.743*X
        stop=hinges[j+1]+side*.743*X
        chord(start,stop,.427,1.049,ochre_oxide if j==0 else coating)
        hosepos=side*.493*X
        line([start+hosepos-.39*Y,start.lerp(stop,.38)+hosepos+Z*.223,
              start.lerp(stop,.76)+hosepos+Z*.238,stop+hosepos-.184*Z],.071,dark)
        if j<2:
            cyl=cheek-Y*1.044+Z*3.936 if j==0 else hinges[j-1]+side*X*.493
            pin=stop.lerp(start,.447)
            axial(cyl,cyl.lerp(pin,.667),.236,steel,14)
            axial(cyl.lerp(pin,.616),pin,.138,alu,14)
    box(hinges[-1]+X*side*.847-Z*.751,(.463,1.814,.814),oxide)
    rack=base-Y*3.119+X*side*1.44
    box(rack+3.247*Z,(2.613,4.672,2.124),wrap,.096)
    for j in range(8):
        box(rack+X*side*1.322+Z*(2.657+.17*j),(.111,3.979,.091),steel)
    deckrail(base+X*side*3.105+Z*2.174-Y*5.579,base+X*side*3.105+Z*2.174-Y*1.224)
finish("S04 / folding crane")
p=rail_axis+Y*59.41+Z*2.171
for j in range(5):
    q=p+(j-2)*2.518*Y
    radius=2.742 if j<3 else 2.256
    for side in (-1,1):
        sole=q+X*radius*side
        box(sole+.306*Z,(.779,1.986,.612),steel)
        axial(sole+.612*Z,sole+2.392*Z,.21,oxide,10)
    for k in range(12):
        lo=k*pi/12
        hi=lo+pi/12
        start=q+2.281*Z+radius*(X*cos(lo)+Z*sin(lo))
        end=q+2.281*Z+radius*(X*cos(hi)+Z*sin(hi))
        for sign in (-1,1):
            axial(start+Y*sign*.796,end+Y*sign*.796,.132,alu,8)
        axial(start-.798*Y,start+.798*Y,.116,weathered,8)
        if j!=3:
            solid([start-.78*Y,start+.78*Y,end+.78*Y,end-.78*Y],[(0,1,2,3)],wrap if j<3 else nickel)
    for side in (-1,1):
        strap=q+Y*side*.423
        chord(strap+X*radius*side+.491*Z,strap-X*radius*side+Z*2.348,.141,.071,ochre)
finish("S04 / nested shield pack")

section("63   /   Wheel service annexe")
# Existing west skin at x=-71.45. Segmented walkways serve two different
# levels. Raised wall channels carry the coolant returns past both bays.
wall=V((-71.469,-451,0))
for j,h in enumerate((1.23,1.651,6.15,6.633)):
    start=wall+Z*h-Y*(18.85-.668*j)-X*(.212+.178*(j%2))
    stop=start+Y*(35.71-1.023*j)
    axial(start,stop,.152 if j%2 else .104,tube if j in (1,2) else oxide,12)
    for k in range(8):
        anchor=start.lerp(stop,k/7)
        axial(anchor-.078*Y,anchor+.078*Y,.202,alu,10)
        box(anchor+.165*X,(.578,.131,.624),steel)
    for elbow in (start,stop):
        axial(elbow,elbow+X*1.041,.202,steel,12)
for y,h,length,width in [(-464.7,2.27,9.79,3.345),(-439.5,3.613,10.33,2.242)]:
    p=V((wall.x,y,h))
    for k in range(4):
        plate=p+Y*(k-1.5)*length*.25-X*width*.5
        box(plate,(width,length*.25-.061,.199),weathered)
        for j in range(7):
            box(plate+Y*(j-3)*.311+Z*.119,(width,.064,.063),steel)
    edge=p-X*width+Z*.14
    for sign in (-1,1):
        outer=edge+Y*sign*(length*.5-.145)
        inner=p+Y*sign*(length*.5-.145)
        deckrail(outer,inner-X*.581+Z*.14,1.062,ochre)
        shoe=survey_foot(outer.x,outer.y)
        round_bin(shoe,-.568,.338,.587,weathered,12)
        axial(shoe,outer,.196,oxide,10)
        chord(outer-Z*1.731,inner-X*.574,.257,.243,alu)
    deckrail(edge-Y*(length*.5-.161),edge+Y*(length*.5-1.626),1.089,ochre)
    ladder(survey_foot(edge.x-.181,edge.y+length*.5-.856),edge+Y*(length*.5-.856)-.181*X+1.129*Z,Y)
    # Service outlets with hanging leads and local status lights.
    for j in range(3):
        outlet=p+Y*(j-1)*length*.283-X*.751+Z*(1.531+.186*j)
        box(outlet,(1.179,2.226,2.431),oxide,.061)
        box(outlet-X*.623,(.122,2.079,2.283),wrap if j==1 else coating)
        for sign in (-1,1):
            stud=outlet-.68*X+Y*sign*.613-Z*.461
            axial(stud,stud-.234*X,.237,steel,12)
            axial(stud-.234*X,stud-.349*X,.149,ochre if sign<0 else dark,12)
            box(stud-X*.071+Z*1.113,(.086,.183,.116),green if j==0 else warm)
            line([stud-X*.314,stud-X*.608-Z*.241,stud-X*.821-Z*(.81+.136*j),
                  stud-X*.751-Y*sign*.526-Z*.965,stud-X*.441-Y*sign*.733],.054,dark)
        for k in range(5):
            box(outlet-X*.699+Z*(.394+.117*k),(.043,.749,.067),steel)
    beam=p+Z*(3.428 if h<3 else 3.613)-X*width
    box(beam,(.218,length,.27),oxide)
    for sign in (-1,1):
        corner=beam+Y*sign*(length*.48)
        chord(corner,corner+X*width,.262,.172,alu)
        chord(corner,corner+X*width+Z*.839,.121,.141,steel)
    for j in range(3):
        box(beam+Y*(j-1)*length*.321-Z*.129,(.271,length*.269,.114),warm)
    finish("T04 / hook-up station "+str(y))
# An extended swing arm holds a removed hub level with the jig. Pins turn
# vertically at the wall and horizontally at the wrist.
mount=wall-Y*4.643
column=survey_foot(mount.x-1.349,mount.y)
round_bin(column,-.921,.526,1.331,weathered,16)
round_bin(column,.513,6.958,.486,oxide,18)
for h in (2.816,4.863,5.715):
    q=column+Z*h
    round_bin(q,-.237,.237,.741,alu,16)
    chord(q,q+X*1.518,.384,.464,steel)
pivot=column+Z*4.868
elbow=pivot-X*3.974+Y*1.377
wrist=elbow+Y*3.549+X*.199
for start,stop in [(pivot,elbow),(elbow,wrist)]:
    chord(start,stop,.61,.871,ochre_oxide)
    chord(start-Z*.346,stop-Z*.346,.618,.104,steel)
    round_bin(stop,-.611,.612,.467,steel,16)
    round_bin(stop,.567,.743,.284,alu,12)
    for sign in (-1,1):
        shift=(stop-start).cross(Z).normalized()*sign*.38
        line([start+shift,start.lerp(stop,.273)+shift-Z*.574,start.lerp(stop,.76)+shift-Z*.634,stop+shift],.057,dark)
axial(pivot-Z*1.96,elbow-Z*.147,.156,alu,12)
axial(pivot-Z*1.96,pivot.lerp(elbow,.513)-Z*1.033,.231,steel,14)
hub=wrist-Z*2.621
for sign in (-1,1):
    chord(wrist+sign*X*.32,hub+sign*X*.772,.151,.176,alu)
    axial(hub+sign*.662*X,hub+sign*.922*X,.329,steel,14)
axial(hub-.69*X,hub+.69*X,1.334,weathered,24,1.187)
axial(hub-.783*X,hub+.783*X,.288,oxide,20)
for j in range(14):
    ray=Y*cos(j*tau/14)+Z*sin(j*tau/14)
    axial(hub+ray*.242,hub+ray*1.24,.112,alu,8)
    point=hub+ray*1.356
    axial(point-.741*X,point+.741*X,.093,steel,6)
bench=survey_foot(-74.134,-448.282)
box(bench+Z*1.572,(3.969,4.792,.264),steel)
for u in (-1,1):
    for v in (-1,1):
        shoe=bench+X*u*1.727+Y*v*2.139
        basepoint=survey_foot(shoe.x,shoe.y)
        round_bin(basepoint,-.239,.189,.238,oxide,10)
        axial(basepoint,shoe+Z*1.543,.101,alu,10)
for k in range(5):
    tool=bench+Y*(.301*k-1.71)+X*(.149*k-.836)+1.772*Z
    direction=rotate(.112*k-.293)@X
    axial(tool-.57*direction,tool+.46*direction,.065,steel,8)
    axial(tool+.386*direction,tool+.69*direction,.099,ochre,8)
for i in (0,1,2):
    round_bin(bench+X*.541+Y*.811,1.706+i*.14,1.827+i*.14,.741,nickel,24)
finish("T04 / hub rig, service bench and spare seals")

