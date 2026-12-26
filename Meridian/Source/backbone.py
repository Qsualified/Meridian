"""R08 hillside link. Elevation feed, azimuth bearing, racks and a cable route."""
section("61   /   R08 deep space terminal")
# A 48 m segmented paraboloid follows the same line of sight as earth.py.
# The stem is carried by bedrock pads at their measured local elevation.
az=math.radians(8)
el=math.radians(10)
forward=X*sin(az)+Y*cos(az)
east=X*cos(az)-Y*sin(az)
boresight=forward*cos(el)+Z*sin(el)
up=boresight.cross(-east)
pads=[]
for j in range(8):
    d=rotate(tau*j/8)@X
    target=V((-31,548,0))+d*12.83
    pads.append(survey_foot(target.x,target.y))
datum=V((-31,548,max(p.z for p in pads)+1.46))
for j,p in enumerate(pads):
    a=V((p.x,p.y,datum.z))
    b=V((pads[(j+1)%8].x,pads[(j+1)%8].y,datum.z))
    round_bin(p,-4.41,.871,3.424,ceramic,14)
    axial(p-.14*Z,a+Z*.339,1.72,basalt,12)
    round_bin(a,-.225,.315,2.332,steel,20)
    chord(a,b,1.36,1.337,ceramic)
    chord(a,datum,1.54,1.282,ceramic)
    deckrail(a+Z*1.113,b+Z*1.113)
    if j%2==0:
        a1=(a+datum)*.5+Z*3.16
        axial(a+Z*.41,a1,.628,oxide,8)
round_bin(datum,.47,1.12,13.11,weathered,48)
round_bin(datum,1.111,2.18,8.56,ceramic,48)
for h,rad,mat in [(2.18,8.626,alu),(2.62,8.12,dark),(3.06,8.61,oxide),(3.50,8.19,ochre_oxide)]:
    round_bin(datum,h,h+.44,rad,mat,56)
for k in range(36):
    d=rotate(tau*k/36)@X
    q=datum+8.301*d
    round_bin(q,3.14,3.39,.123,alu,6)
    if k%9==1:
        round_bin(q,1.17,2.04,.716,steel,12)
        round_bin(q,2.03,2.44,.344,ochre,12)
taper(datum+3.923*Z,7.72,4.53,15.52,coating,24)
round_bin(datum,19.416,20.08,5.4,oxide,32)
for k in range(12):
    d=rotate(tau*k/12)@X
    a,b=datum+Z*3.925+7.79*d,datum+Z*19.62+4.76*d
    axial(a,b,.194,alu,10)
    if k in [0,4,6]:
        axial(a+d*.381,b+d*.381,.223,dark,10)
hub=datum+34.61*Z
for side in (-1,1):
    a=datum+19.68*Z+side*east*3.33
    b=hub+side*east*8.317
    for offset in (-1,1):
        chord(a+forward*offset*2.65,b,1.731,1.521,wrap)
    axial(b-east*1.13,b+east*1.13,2.94,steel,40)
    axial(b-east*1.209,b+east*1.209,2.399,coating,40)
    axial(b-east*1.37,b+east*1.37,1.264,ochre_oxide,20)
    arm=hub+east*side*6.139
    # A rear counterweight is balanced about the elevation axis.
    counter=arm-boresight*8.016
    chord(counter,arm,1.04,1.13,oxide)
    box(counter,(4.82,4.1,5.22),weathered,0,rotate(-az))
    for z0 in [-1.42,0,1.42]:
        box(counter+z0*Z,(4.968,4.178,.212),steel,0,rotate(-az))
    line([datum+Z*18.612+side*east*4.572,b-side*east*.86-5.681*Z-3.6*forward,
          b-side*east*1.046-Z*3.775-5.21*forward,arm-boresight*4.35],.149,dark)
axial(hub-east*9.981,hub+east*9.981,.939,oxide,24)
finish("R08  /  earth station, slewing gear")
dish=hub+boresight*6.19
focal=16.78
def reflector(r,a):
    radial=east*cos(a)+up*sin(a)
    return dish+radial*r+boresight*(r*r/(4*focal))
# Concentric panel courses use different sector counts. Shadow gaps, back
# chords and annular stiffeners remain visible from the return flight.
for j in range(8):
    inner=1.714+j*2.779
    outer=inner+2.749
    count=[12,18,24,30,36,48,54,60][j]
    for i in range(count):
        p0=tau*i/count
        p1=tau*(i+1)/count
        gap=.018/inner
        surface=[]
        for rr in (inner,(inner+outer)*.5,outer):
            surface.extend(reflector(rr,t) for t in (p0+gap,(p0+p1)*.5,p1-gap))
        m=wrap if (i*29+j*3)%31==7 else (coating if j in [1,6] else chalk)
        solid(surface,[(k,k+1,k+4,k+3) for k in [0,1,3,4]],m)
        edge=reflector(outer,p0)
        end=reflector(outer,p1)
        axial(edge-boresight*.18,end-boresight*.18,.204 if j==7 else .088,alu,8)
        if j in (2,5,7):
            axial(edge-boresight*.21,edge-boresight*1.421,.112,steel,8)
            axial(edge-boresight*1.421,end-boresight*1.421,.121,oxide,8)
    finish("R08  /  reflector course %02d"%(j+1))
axial(dish-boresight*5.987,dish+boresight*.32,1.771,oxide,32)
axial(dish+boresight*.31,dish+boresight*1.848,1.226,wrap,32)
for j in range(18):
    a=tau*j/18
    for i in range(8):
        p0=reflector(1.74+i*2.777,a)-boresight*.298
        p1=reflector(1.74+(i+1)*2.777,a)-boresight*.298
        rear0=p0-boresight*(4.32-i*.39)
        rear1=p1-boresight*(4.32-(i+1)*.39)
        axial(p0,p1,.18,alu,8)
        axial(rear0,rear1,.153,steel,8)
        axial(rear0,p1,.099,oxide,8)
        if i<3:
            axial(hub,rear1,.219,steel,10)
focus=dish+boresight*focal
axial(focus-boresight*1.49,focus+boresight*.09,1.12,dark,40)
axial(focus,focus+boresight*2.17,1.52,wrap,32)
for j in range(4):
    a=(j+.5)*tau/4
    clevis=focus+boresight*.86+(east*cos(a)+up*sin(a))*1.42
    for side in (-1,1):
        anchor=reflector(20.946,a+side*.094)
        axial(anchor,clevis,.144,steel,10)
        axial(anchor-boresight*.71,anchor+boresight*.238,.541,oxide,12)
    if j==0:
        axial(anchor+east*.21,clevis+east*.21,.103,alu,8)
finish("R08  /  feed and backup structure")
# Cut a climbing service walkway and cable trench through the natural slope.
p0=survey_foot(-71,545)
p1=survey_foot(-58,582)
p2=survey_foot(-82,623)
p3=survey_foot(-65,645)
station=V((-71,545,0))
bottom=[]
for dx in (-13,0,13):
    for dy in (-9,9):
        bottom.append(survey_foot(station.x+dx,station.y+dy))
station.z=max(p.z for p in bottom)+1.16
for p in bottom:
    round_bin(p,-2.786,.68,2.512,ceramic,12)
    axial(p, V((p.x,p.y,station.z)),1.463,steel,12)
box(station,(30,22,.76),ceramic)
box(station+4.324*Z,(26.43,16.22,7.891),basalt)
box(station+8.34*Z,(27.72,17.98,.373),ceramic)
for i in range(7):
    base=station+X*(i-3)*3.666+Z*4.439
    for side in [-1,1]:
        panel=base+Y*8.18*side
        box(panel,(3.602,.544,7.474),wrap if i<4 else weathered)
        box(panel+Z*1.477,(3.319,.69,1.28),oxide)
        if i in (2,3,6):
            box(panel+Z*1.47,(3.101,.72,.926),glass)
        for k in (-1,1):
            box(panel+X*1.716*k,(.13,.82,7.591),alu)
    if i in (0,1,4,5,6):
        a=base+Z*4.17+Y*(1.7 if i<4 else -1.3)
        box(a+Z*.89,(3.26,8.22,1.819),oxide)
        for k in range(8):
            box(a+Z*1.853+Y*(k-3.5)*.995,(3.201,.939,.179),coating)
    if i==3:
        round_bin(base,4.083,7.911,1.328,alu,24)
        round_bin(base,7.89,8.174,1.471,dark,24)
mark(station+V((-7.27,-8.51,3.828)),"R08",1.33,dark)
deckrail(station-13.38*X-9.14*Y+Z*8.499,station+13.38*X-9.14*Y+Z*8.499)
finish("R08  /  receiver lab and equipment raft")
for j,(a,b) in enumerate([(station+X*14,datum-X*13),(station+Y*10,p1),(p1,p2),(p2,p3)]):
    count=ceil((a-b).length/4.86)
    direction=b-a
    side=direction.cross(Z).normalized()
    for k in range(count+1):
        target=a.lerp(b,k/count)
        foot0=survey_foot(target.x,target.y)
        level=foot0+.89*Z
        if j==0 or (j==1 and k==0):
            level.z=max(level.z,target.z+.368)
        round_bin(foot0,-.681,.248,.764,basalt,8)
        axial(foot0,level,.224,oxide,8)
        if k:
            travel=(level-last).normalized()
            frame=Matrix((side,travel,side.cross(travel))).transposed()
            box((last+level)*.5,(2.44,(last-level).length+.086,.176),weathered,0,frame)
            for t in [-1,1]:
                edge=side*t*1.16
                deckrail(last+edge,level+edge,.917,alu)
                axial(last+edge-Z*.372,level+edge-Z*.372,.233,steel,10)
        last=level
    finish("R08  /  service access %d"%j)
print("R08 receiver elevation",round(datum.z,2),round(hub.z,2),flush=True)
