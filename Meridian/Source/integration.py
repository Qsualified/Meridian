"""Inside the two-storey observation hall, a folded cryogenic instrument is being checked."""
section=atrium
foil_m = material("Pallet   /   vapour deposited polyimide",(.644,.302,.057),.91,.222,.28)
foil_f = material("Pallet   /   outer aluminised PET",(.522,.491,.434),.927,.241,.174)
tape_m = material("Pallet   /   seam tape",(.296,.121,.024),.694,.354,.22)
baffle_m = material("Bench   /   black optical baffle",(.006,.009,.012),.03,.578,.152)
inspection=Random(18416)
# Six removable skates support the payload. Two centre shoes are braked.
g=Part("N7 exchange   /   trolley, screw jacks and stops")
origin=Vector((3.112,24.618,1.007))
for end in (-1,1):
    for j in (-1,0,1):
        v=origin+j*X*.963+end*Y*.661
        disc(steel,v+.275*Z,Z,.132,.078,18)
        disc(oxide,v+.349*Z,Z,.077,.286,16)
        axle=v+.143*Z-.045*X
        disc(black,axle,Y,.142,.139,32)
        disc(alu,axle,Y,.097,.172,20)
        for side in (-1,1):
            box(steel,(v+axle)*.5+.102*side*Y+.139*Z,(.114,.022,.171),.008,(0,.26,0))
            disc(oxide,axle+.117*side*Y,Y,.057,.036,6)
        if not j:
            box(red,axle+.187*X-.081*Z,(.135,.123,.102),.014,(0,.338,0))
    box(alu,origin+end*Y*.649+.469*Z,(2.697,.198,.198),.014)
    box(oxide,origin+end*Y*.701+.532*Z,(2.751,.207,.111),.013)
    for sign in (-1,1):
        p=origin+end*.65*Y+sign*1.219*X
        rod(alu,p+.123*Z,p+.601*Z,.039,12)
        disc(black,p+.026*Z,Z,.119,.061,16)
        disc(steel,p+.103*Z,Z,.058,.173,12)
        rod(steel,p+.261*Z-.118*X,p+.261*Z+.119*X,.014)
        disc(orange,p+.259*Z+.134*X,X,.032,.071,12)
for j in (-1,0,1):
    box(steel,origin+.467*Z+X*j*.909,(.121,1.534,.17),.013)
box(deck,origin+Z*.61,(2.683,1.642,.118),.024)
box(black,origin+Z*.679,(2.619,1.578,.031),.014)
for i in range(12):
    v=origin+Z*.61+X*(i-5.5)*.215
    box(yellow if i in (1,2,7) else trim,v-.836*Y,(.178,.043,.072),.004)
    disc(steel,v-.863*Y,Y,.022,.039,6)
    if i in (0,7,9):
        sticker("id"+str(i+6),v-.784*Y-.146*Z,-Y,.167)
for sign in (-1,1):
    v=origin+X*sign*1.21
    for end in (-1,1):
        p=v+.613*Y*end
        disc(alu,p+.689*Z,Z,.068,.054,20)
        rod(oxide,p+.694*Z,p+1.146*Z,.036,14)
    rod(orange,v+.618*Y+1.144*Z,v-.618*Y+1.144*Z,.04,16)
    ring(black,v+1.144*Z,Y,.039,.049,.482,20)
g.finish()

# The gold blanket is tensioned in individual gores about the optical bench.
# Raised stitch lines, torn-back corners and a partly exposed vacuum endplate
# break the specular response. The opening and the baffles are solid geometry.
g=Part("N7 exchange   /   cold camera, feedthrough and transport trunnions")
c=origin+Z*1.541
axis=Vector((-.636,-.749,.188)).normalized()
lateral=axis.cross(Z).normalized()
local_up=lateral.cross(axis)
disc(graphite,c,axis,.548,1.382,64)
for sign in (-1,1):
    p=c+sign*.622*lateral
    disc(oxide,p,lateral,.193,.382,32)
    disc(steel,p+.151*sign*lateral,lateral,.223,.117,40)
    disc(red,p+.212*sign*lateral,lateral,.162,.048,20)
    for j in range(10):
        q=p+.241*sign*lateral+.121*(Z*cos(j*tau/10)+axis*sin(j*tau/10))
        disc(alu,q,lateral,.022,.041,6)
    for d in (-1,1):
        t=p+.398*d*axis
        end=Vector((t.x,t.y,1.693))
        rod(alu,end,p,.051)
        disc(steel,end,Z,.11,.072,16)
        for h in (-1,1):
            disc(oxide,end+h*.074*X+.037*Z,Z,.019,.035,6)
for j in range(9):
    v0=tau*j/9+.113
    angle=tau/9-.014
    verts,faces=[],[]
    fold=inspection.uniform(.2,.86)
    for iy in range(31):
        t=iy/30
        for ix in range(19):
            f=ix/18
            a=v0+angle*f
            ray=cos(a)*lateral+sin(a)*local_up
            anchor=sin(pi*f)**.74*sin(pi*t)**.46
            crease=.039*math.exp(-abs(t+f*.431-fold)*29)
            edge=.013*sin(t*53+sin(f*9)*1.06)+.008*cos(31*f-57*t)
            height=anchor*(.032+crease+edge+inspection.uniform(-.007,.007))
            p=c+(t-.5)*axis*1.316+ray*(.577+height)
            n=len(verts)
            verts.append(p)
            if ix and iy:
                faces.append((n-20,n-1,n,n-19))
    g.add(foil_m if j not in (2,7) else foil_f,verts,faces,range(len(faces)))
    for rail in (verts[::19],verts[18::19]):
        cable(tape_m,rail,.008,6,1)
    for k in range(1,30,5):
        p=verts[k*19]
        d=(p-c)-axis*axis.dot(p-c)
        disc(steel,p,d,.013,.019,8)
for offset in (-.652,-.203,.432,.651):
    p=c+axis*offset
    ring(linen if offset<0 else alu,p,axis,.553,.637,.042,64)
    for k in range(7):
        a=tau*(k+.42)/7
        ray=cos(a)*lateral+sin(a)*local_up
        disc(oxide,p+.631*ray,ray,.029,.041,6)
back=c-.696*axis
disc(alu,back,axis,.508,.08,44)
for j in range(7):
    v=back+.36*(cos(tau*j/7)*lateral+sin(tau*j/7)*local_up)
    disc(steel,v-.041*axis,axis,.076,.116,12)
    disc(blue if j==3 else oxide,v-.102*axis,axis,.056,.089,18)
front=c+.737*axis
disc(steel,front,axis,.518,.116,56)
disc(baffle_m,front+.075*axis,axis,.406,.049,64)
for k in range(6):
    p=front+axis*(.115+.046*k)
    ring(black,p,axis,.311-.012*k,.424,.042,56)
    ring(alu,p,axis,.421,.427,.017,56)
disc(gold,front+.105*axis,axis,.251,.024,56)
for j in range(18):
    a=tau*j/18
    ray=cos(a)*lateral+sin(a)*local_up
    p=front+ray*.473+.065*axis
    disc(oxide,p,axis,.018,.037,6)
    if j in (3,13):
        rod(alu,p,p+.243*axis,.023)
        rod(alu,p+.238*axis,p+.238*axis+.152*ray,.031)
g.finish()

g=Part("N7 exchange   /   purge cart, drive leads and optical inspection arm")
p=origin+1.041*X+.513*Y+.704*Z
disc(steel,p,Z,.115,.108,24)
joints=[p,p+1.019*Z,p+.327*X+1.79*Z,p-.685*X+2.294*Z]
for a,b in zip(joints,joints[1:]):
    for side in (-1,1):
        rod(steel,a+Y*side*.032,b+Y*side*.032,.018)
    disc(alu,b,Y,.061,.146,18)
    disc(black,b-.068*Y,Y,.044,.031,8)
head=joints[-1]
d=(c-head).normalized()
disc(alu,head,d,.143,.124,32,.184)
ring(black,head+.069*d,d,.16,.186,.047,32)
disc(lamp_white,head+.08*d,d,.158,.019,32)
panel_light(head+.113*d,(.263,.207),19.45,(.872,.944,1.),d)
cable(black,[p+.196*Z,joints[1]+.054*X,joints[2]+.081*Z,head-.014*d],.012,10)
# A warm work light recessed into the lower east cable bridge.
q=Vector((5.832,25.371,5.213))
box(steel,q,(.677,1.41,.198),.022)
for side in (-1,1):
    rod(alu,q+side*.514*Y,q+side*.514*Y+.328*Z,.049)
box(lamp_warm,q-.115*Z,(.453,1.269,.043),.013)
panel_light(q-.153*Z,(.414,1.17),64,(1,.815,.61),(-.91,-.57,-1.))
q=origin-1.022*X+.411*Y+.932*Z
rod(steel,q-.242*Z,q+.042*Z,.034)
box(oxide,q+.217*Z,(.173,.57,.441),.031)
box(black,q+.217*Z-.085*X,(.021,.534,.407),.012)
sticker('lcd19',q+.257*Z-.097*X,-X,.491,.284)
for i in range(5):
    v=q-.104*X+.064*Z+(i-2)*Y*.092
    disc(steel,v,X,.023,.036,16)
    disc([ok,hold,black,hold,black][i],v-.019*X,X,.013,.013,16)
v=Vector((5.885,25.251,1.32))
box(graphite,v,(1.012,.803,.61),.052)
for side in (-1,1):
    b=v+.39*X*side
    box(steel,b,(.059,.829,.622),.013)
    for j in (-1,1):
        q=b+.401*j*Y
        box(alu,q,(.102,.064,.516),.012)
        disc(black,q+.048*X,X,.018,.033,6)
box(oxide,v+.321*Z,(1.04,.814,.134),.031)
sticker('POWER',v-.514*X+.104*Z,-X,.464)
for i,m in enumerate([black,blue,liner]):
    a=v-.478*X-.107*Z+(i-1)*.21*Y
    disc(steel,a-.04*X,X,.071,.097,12)
    disc(m,a-.118*X,X,.048,.077,16)
    start=a-.151*X
    b=back+(.28-i*.157)*lateral-.315*local_up
    disc(steel,b-.103*axis,axis,.047,.218,12)
    q=Vector((4.137,25.738+.057*i,1.042+.006*i))
    t=q-.235*X-.084*Y
    cable(m,[start,start-.113*X-.104*Z,start-.241*X-.177*Z,
             q+.609*X-.381*Y,q,t,
             t-.089*X+.256*Z,b-.216*axis-.218*Z,b-.086*axis],.019 if i else .024,10)
# Strap spool, an opened instrument shroud and a clipped job card.
p=origin-.871*X-.476*Y+.707*Z
disc(tape,p+.086*Z,Z,.139,.167,32)
ring(oxide,p+.172*Z,Z,.061,.142,.016,32)
disc(black,p+.185*Z,Z,.04,.011,24)
for j in range(9):
    q=p+.248*X+.008*j*Z
    box(liner if j!=5 else sage,q,(.224,.304,.009),.004,(0,0,.085*sin(2.41*j)))
q=origin-1.287*X-.316*Y+.86*Z
box(nylon,q,(.024,.244,.294),.007)
sticker('list1',q-.014*X,-X,.191,.251,tilt=.054)
rod(steel,q+.141*Z,q+.292*Z,.014)
rod(steel,q+.292*Z,q+.292*Z-.316*Y,.016)
g.finish()

# Cable returns on the north service face terminate in boxed connectors.
g=Part("M03-N   /   bulkhead penetrations and keyed clamps")
for j,(x,w) in enumerate([(1.926,.734),(2.899,.966),(5.34,1.156),(6.916,1.622)]):
    z=3.584-.34-1.732
    a=Vector((x+.31,30.387,z))
    box(oxide,a,(.86,.226,.378),.013)
    box([trim,ivory,alu,graphite][j],a-.131*Y,(.816,.095,.33),.014)
    for k in range(4):
        q=a+(k-1.5)*.164*X
        disc(steel,q-.192*Y,Y,.057,.084,12)
        disc(black,q-.23*Y,Y,.041,.064,12)
    sticker('id'+str(17+j),a-.181*Y+.113*Z,-Y,.166)
    for side in (-1,1):
        q=a+side*.369*X+.117*Z
        disc(steel,q-.183*Y,Y,.017,.021,6)
g.finish()
