"""Surveyed civil works: southern railhead, electrolysis line and buried residential district."""
import random
import math
from mathutils import Vector as V, Matrix
civil_rng=random.Random(88214)
soil_binder=material('Laser vitrified crust',(.157,.141,.128),.105,.83,54)
course=material('Porous basalt fill',(.087,.084,.079),.012,.95,21)
light_course=material('Ilmenite fibre aggregate',(.202,.194,.175),.083,.816,37)
cadmium=material('Service cradle enamel',(.565,.268,.078),.471,.416,86)
neutral=material('Dust whitened composite',(.422,.411,.361),.136,.573,71)
structure=material('CFRP and nickel inserts',(.041,.046,.048),.438,.537,69)
burnt=material('Oxidised cold trap',(.259,.154,.077),.694,.396,57)
woven_foil=material('Bonded Al / polyimide shield',(.617,.423,.199),.931,.328,58)
blue_grey=material('Thermal pump housing',(.101,.154,.184),.296,.493,80)
def pier(point,cap,radius):
    bottom=survey_foot(point.x,point.y)
    lid=V((point.x,point.y,cap))
    axial(bottom-Z*(radius+.2),bottom+.38*radius*Z,radius*1.55,course,12)
    axial(bottom-.24*Z,lid,radius,steel,12)
    axial(lid-.388*Z,lid+.15*Z,1.157*radius,alu,12)
    box(lid,(radius*2.49,radius*2.49,.149),structure)
    for s in (-1,1):
        for t in (-1,1):
            p=lid+X*s*radius+Y*t*radius
            axial(p,p+.2*Z,.074,alu,6)

def undulating_skin(center,side,up,w,h,amp,mat):
    # Tension creases and local gathered borders in a quilted solar blanket.
    normal=side.cross(up).normalized()
    vs,fs=[],[]
    nu,nv=24,16
    top=civil_rng.uniform(-1.1,1)
    for j in range(nv+1):
        v=j/nv
        for i in range(nu+1):
            u=i/nu
            k=len(vs)
            edge=sin(pi*u)**.57*sin(pi*v)**.45
            wave=sin(u*31+v*11)+sin(v*12+1.71*sin(15*u))+sin((u+top*v)*20)
            fold=.46*civil_rng.uniform(-1,1)+.23*wave+.7*math.exp(-abs(v-u+.13*top)*24)
            height=amp*edge*(fold+.68)
            vs.append(center+side*w*(u-.5)+up*h*(v-.5)+normal*height)
            if i and j:
                fs.append((k-nu-2,k-nu-1,k,k-1))
    solid(vs,fs,mat)
    for s in (-1,1):
        a=center+side*w*.493*s
        chord(a-up*h*.5,a+up*h*.5,.027,.046,neutral)
        a=center+up*h*.493*s
        chord(a-side*w*.5,a+side*w*.5,.026,.058,steel)
    for j in (-1,0,1):
        q=center+side*j*.301*w
        for h0 in [-1,1]:
            p=q+up*(h*.473*h0)
            axial(p-normal*.01,p+normal*.04,.042,alu,8)

section('67   /   H03 solar kiln and dredge train')
# One side closed for dust exclusion, with stepped mass walls and separate
# hoist galleries on the high side. No unsupported cantilever above the cut.
p=V((47,-1014,0))
for side in (-1,1):
    for j in range(8):
        y=p.y-31.5+9*j
        a=V((p.x+24*side,y,0))
        pier(a,5.83,1.022)
        b=a+Z*(31.73 if side<0 else 24.31)
        box((b+a)*.5,(1.337,1.187,b.z+.701),steel)
        for k in range(5):
            v=a+(.982*k+1.02)*X*side
            z=21.626-3.41*k
            box(v+Z*(z*.5),(1.202,8.87,z+.65),[soil_binder,light_course,course][(j+2*k)%3])
        if j<7:
            chord(a+Z*23.76,a+Y*9+Z*23.76,.912,.96,steel)
            chord(a+Z*15.77,a+Y*9+Z*23.76,.298,.31,alu)
        for z in [9.52,17.98,23.59]:
            q=a+Z*z
            for s in (-1,1):
                rod_end=q+Y*4.46*s
                axial(q,rod_end,.148,steel,10)
for j in range(8):
    y=p.y-31.5+9*j
    a,b=V((23,y,31.73)),V((71,y,24.31))
    chord(a,b,.673,.912,alu)
    chord(a-3.841*Z,b-3.841*Z,.578,.622,steel)
    for i in range(10):
        q=a.lerp(b,i*.1)
        t=a.lerp(b,(i+1)*.1)
        chord(q,t-3.841*Z,.223,.238,steel)
        chord(q-3.841*Z,q,.245,.224,steel)
    # Staggered multi-course protective roof on the rotating kiln.
    slope=(b-a).normalized()
    normal=slope.cross(Y)
    orient=Matrix((slope,Y,normal)).transposed()
    for i in range(6):
        q=a.lerp(b,(i+.5)/6)
        box(q+.838*normal,(8.037,8.952,1.31),civil_rng.choice([soil_binder,light_course,course]),0,orient)
        for sign in (-1,1):
            v=q+Y*4.12*sign+1.531*normal
            chord(v-3.857*slope,v+3.857*slope,.081,.138,alu)
    box(a+X*.597-Z*3.151,(.728,8.927,6.296),neutral)
for s in (-1,1):
    for i in range(8):
        q=p+(i-3.5)*5.85*X+35.3*s*Y
        if s>0 and i in (3,4,5):
            continue
        box(q+Z*12.23,(5.761,.953,24.86),structure)
        for j in range(4):
            box(q+s*.66*Y+Z*(3.127+j*6.081),(5.634,.388,5.968),blue_grey if i%4 else neutral)
    q=p+Y*s*36.86+Z*20.687
    box(q,(43.,1.76,2.615),structure)
    box(q+Y*s*1.02,(32.811,.286,.338),cadmium)
for i in range(5):
    a=p+Y*(i-2)*12.359+Z*7.255
    axial(a-Y*6.132,a+Y*6.132,6.017,steel,44)
    for j in (-1,1):
        q=a+Y*5.462*j
        axial(q,q+.426*Y,6.38,burnt,44)
    box(a-4.671*Z,(14.731,8.31,4.17),course)
for x in [36.1,39.7,57.32]:
    a=V((x,-1053.8,3.13))
    b=a+Z*(32.14+(x-30)*.511)
    pier(a,3.152,1.514)
    axial(a,b,1.16,steel,28)
    for k in range(9):
        q=a.lerp(b,(k+.5)/9)
        axial(q-.071*Z,q+.071*Z,1.281,alu,24)
    axial(b-Z*7.38,b,1.327,neutral,24)
    axial(b,b+Z*.337,1.677,structure,24)
    axial(b+.341*Z,b+.751*Z,.79,alu,24)
finish("H03 / enclosed sinter bed")

section("68   /   Electrolysis and oxygen liquefaction")
# The rail corridor meets an enclosed solids conveyor above the service
# road. The plant sits east of the cut, with the clean transfer end up-grade.
for i,(x,y,r,h) in enumerate([(26,-214,7.82,29.3),(45,-213,5.72,21.6),(63,-203,10.118,15.3)]):
    p=V((x,y,0))
    axial(p-Z,p+.871*Z,r+2.0,course,32)
    axial(p+.871*Z,p+2.943*Z,r+.241,steel,48)
    axial(p+2.914*Z,p+Z*h,r,blue_grey if i==2 else neutral,48)
    for k in range(5):
        q=p+Z*(2.61+k*(h-2.61)/4)
        axial(q,q+.218*Z,r+.241,alu,64,r-.118)
    # A separate flanged short cap seats the overhead vacuum train.
    axial(p+Z*h,p+Z*(h+1.72),r*.916,structure,48)
    axial(p+Z*(h+1.72),p+Z*(h+1.914),r*.947,alu,48)
    axial(p+Z*(h+1.916),p+Z*(h+3.77),r*.381,burnt,32)
    for k in range(20):
        u=V((cos(k*tau/20),sin(k*tau/20),0))
        q=p+u*(r+.088)
        if i!=2 or k%2==0:
            chord(q+Z*2.661,q+Z*h,.103,.146,steel)
        if k%4==0:
            for s in (-1,1):
                b=q+u*1.36+Z.cross(u)*s*.234
                axial(b+Z*1.43,b+Z*(h*.69),.229,alu if s==1 else steel,16)
                for hh in [2.61,h*.477,h*.671]:
                    axial(b+Z*hh,b+Z*(hh+.101),.292,burnt,16)
                chord(q+1.971*Z,b+4.721*Z,.245,.238,steel)
    if i==0:
        for k in range(8):
            a=pi*.64+k*pi*.106
            v=V((cos(a),sin(a),0))
            q=p+(r+.42)*v
            undulating_skin(q+Z*14.13,Z.cross(v),Z,2.667,7.41,.132,woven_foil if k!=5 else nickel)
    for zz in (h*.422,h*.806):
        q=p+Z*zz
        axial(q,q+.123*Z,r+1.028,steel,56,r-.11)
        axial(q+.99*Z,q+1.034*Z,r+.998,cadmium,56,r+.954)
        for k in range(22):
            a=tau*k/22
            v=q+(r+.981)*(X*cos(a)+Y*sin(a))
            axial(v,v+Z,.034,steel,8)
    finish("Electrolyser and cold box   /   "+str(i+1))
# Four process lines in a double-layer deck with an unbroken low-flying
# corridor below. Bearings can slide longitudinally through a flange.
for y,z,x0,x1 in [(-208,17.46,-45,28),(-178.42,12.55,-34,67)]:
    for x in ([x0,-31,11.85,x1] if y<-200 else [x0,8,34,56,x1]):
        q=V((x,y,0))
        for s in (-1,1):
            foot=q+Y*s*2.165
            pier(foot,1.147,.689)
            chord(foot+.86*Z,foot+Z*(z+.82),.539,.54,steel)
            for sign in (-1,1):
                chord(foot+Z*(z-4.699),foot+Z*(z-.58)+sign*3.025*X,.302,.367,alu)
            for h in (2.441,z*.5,z-3.814):
                box(foot+h*Z,(.654,.651,.351),cadmium)
        for k in range(4):
            a=q+Z*(.922+.236*k*z)
            chord(a-2.165*Y,a+2.165*Y,.233,.189,steel)
            chord(a-2.165*Y,a+2.165*Y+.228*z*Z,.156,.159,alu)
    count=math.ceil((x1-x0)/6.112)
    for k in range(count):
        a=V((x0+(x1-x0)*k/count,y,z))
        b=a+X*((x1-x0)/count)
        for j in range(4):
            u=a+Y*(j-1.5)*.858
            v=b+Y*(j-1.5)*.858
            radius=(.271,.343,.186,.354)[j]
            axial(u,v,radius,[alu,tube,steel,neutral][j],16)
            for t in (.091,.951):
                q=u.lerp(v,t)
                axial(q,q+.094*X,radius+.073,structure,16)
                axial(q+.038*X,q+.054*X,radius+.079,alu,16)
        for s in (-1,1):
            u=a+Y*2.04*s
            v=b+Y*2.04*s
            box((u+v)*.5-.587*Z,((v-u).length,.366,.651),steel)
            axial(u+.864*Z,v+.864*Z,.061,cadmium,10)
            chord(u-.502*Z,u+.888*Z,.074,.087,alu)
        chord(a-Z*.51-2.19*Y,a-Z*.51+2.19*Y,.326,.263,steel)
    finish("Feed and insulated line "+str(int(-y)))
# The southern outlet stairwell is staggered to leave the hoist faces visible.
for i,(x,y,w,d,h) in enumerate([(17.35,-184.7,11.9,18.93,15.7),
                              (41.78,-188.4,19.5,16.73,9.65),
                              (64.93,-231.69,22.2,14.31,12.16)]):
    p=V((x,y,0))
    box(p+Z*.527,(w+1.04,d+1.07,1.561),soil_binder)
    box(p+Z*h*.493,(w,d,h*.973),structure)
    n=math.ceil(d/2.19)
    for s in (-1,1):
        for k in range(n):
            q=p+X*s*(w*.5+.122)+Y*(k-(n-1)*.5)*d/n+Z*(h*.5)
            box(q,(.227,d/n-.045,h-.342),[neutral,blue_grey,steel][i])
            for a in (.146,.273,.317):
                box(q+Z*h*a+X*.122*s,(.083,d/n-.229,.261),structure)
        for k in range(4):
            q=p+Y*s*(d*.5+.122)+X*(k-1.5)*w*.25+Z*(h*.5)
            box(q,(w*.25-.121,.336,h-.478),steel if k==1 else neutral)
    for k in range(4):
        q=p+X*(k-1.5)*w*.205+Z*h
        box(q,(.166*w,d*.792,.443),alu)
        for j in range(15):
            box(q+Y*(j-7)*.663+Z*.245,(.151*w,.325,.081),structure)
    for k in range(5):
        a=p-.31*X*w+Y*(d*.5+1.5)+Y*.33*k+Z*(h*.54)
        b=V((a.x,y+6.028,a.z))
        line([b,a,a+X*w*.54,a+X*w*.54+Z*h*.521,a+X*w*.54+Z*h*.521-Y*5.442],.128,alu if k%2 else steel)
    finish("Melt filtering and slag storage "+str(i))

section("69   /   Buried habitation spine")
# Each radial armour bay carries mould parting grooves and an interrupted
# inspection gap. Upper courses sit back from the umbilical penetrations.
def shield_ring(c,r,z,span,step,h,sectors,block):
    for j in range(sectors):
        a=(j+step)*tau/sectors
        dr=civil_rng.uniform(-.077,.054)
        mid=(r+dr)*V((cos(a),sin(a),0))
        up=civil_rng.uniform(-.018,.024)
        verts=[]
        for side in (0,1):
            for bias in (-.5,.5):
                for k in range(5):
                    angle=a+(k-2)*tau/sectors*.2463
                    radius=r+bias*span+dr-side*h*.274
                    height=z+h*side+up+(.013 if side and bias<0 else -.018)
                    verts.append(c+radius*(X*cos(angle)+Y*sin(angle))+Z*height)
        faces=[]
        for k in range(4):
            faces.extend([(k,k+1,k+6,k+5),(k+10,k+15,k+16,k+11),(k,k+10,k+11,k+1),(k+5,k+6,k+16,k+15)])
        faces.extend([(0,5,15,10),(4,14,19,9)])
        solid(verts,faces,civil_rng.choice(block))
        if j%4==1:
            d=mid.normalized()
            p=c+mid+Z*(z+h*.49)+d*(span*.5-.023)
            # Sacrificial anchor through the printed lifting eye.
            q=p+d*.077
            axial(p-.29*d,q,.168,steel,12)
            axial(q,q+.088*d,.087,alu,6)
            if j%12==1:
                v=Z.cross(d)
                chord(q-.48*v,q+.48*v,.054,.058,orange)
for x,y,r,h,style in [(-43,-32,8.35,10.8,0),(-45,9,9.5,10.3,2),(-46,66,10,11.7,0),
                    (-51,111,11.5,8.2,1),(-114,72,12.7,13.66,2),(-165,1,11.2,8.4,0),
                    (-160,64,18.72,15.5,1),(-211,88,15,9.4,1),(-208,19,12.7,11.84,2),
                    (42,-5,10.43,9.1,1),(42,24,8.18,12.42,2),(40,-39,8.12,8.71,0)]:
    c=V((x,y,0))
    if style==1:
        n=math.ceil(r*.57/1.018)
        for k in range(n):
            rr=r*(1.098-.835*(2/math.pi)*math.asin(k/n))
            shield_ring(c,rr,h-.742+.531*k*r/n,1.461,(k%2)*.5,.547*r/n,max(12,round(tau*rr/2.88)),
                        [soil_binder,light_course,soil_binder,course])
    elif x!=42 or y!=24:
        for k in range(3):
            shield_ring(c,r+1.13-.369*k,h-1.32+k*.851,1.552,.5*(k%2),.86,
                        round(tau*r/3.687),[course,light_course,soil_binder])
    else:
        # The eastern lab catches the full sun at the lock exit. Its exterior
        # is a layered pressure vessel, with an occupied thermal service belt.
        for k in range(4):
            shield_ring(c,r+.92-.254*k,h+.738*k-.16,1.681,.5*(k%2),.756,23,
                        [light_course,neutral,soil_binder,soil_binder])
        for j in range(32):
            a=tau*j/32
            d=V((cos(a),sin(a),0))
            side=Z.cross(d)
            q=c+(r+.331)*d
            # Bonded foil boxes over the lower instrumentation bays.
            if j not in (10,11,12,13,14,22,23,24,25,26):
                if j%5!=1:
                    undulating_skin(q+Z*6.177,side,Z,1.584,2.662,.052,
                                     woven_foil if j%7 in (2,3,4) else nickel)
                else:
                    rot=Matrix((d,side,Z)).transposed()
                    box(q+Z*6.12,(.419,1.321,2.587),blue_grey,0,rot)
                    for k in range(3):
                        p=q+Z*(5.659+.58*k)+d*.311
                        axial(p,p+.399*d,.172,steel,12)
                        axial(p+.37*d,p+.412*d,.202,alu,12)
                for s in (-1,1):
                    v=q+s*.816*side
                    chord(v+4.43*Z,v+9.162*Z,.076,.121,alu)
            u=q+Z*8.788
            if j%2==0:
                chord(u,u+d*.714,.081,.115,steel)
                axial(u+d*.693,u+d*.693+Z,.046,alu,12)
        for radius,z,m,size in [(r+.56,8.727,steel,.164),(r+.93,8.84,alu,.058),
                                 (r+1.02,9.831,cadmium,.038),(r+.48,12.384,steel,.101)]:
            for j in range(56):
                a=tau*j/56
                b=tau*(j+1)/56
                axial(c+Z*z+(X*cos(a)+Y*sin(a))*radius,c+Z*z+(X*cos(b)+Y*sin(b))*radius,size,m,10)
    finish("Interlocking shield / "+str(x)+" E "+str(y)+" N")

# Rib vault over the entire atrium. Thermal bridges protrude only through
# the short periphery; fanlights terminate below the independently borne roof.
for bay in range(9):
    y=19.217+1.413*bay
    for side in (-1,1):
        p=V((9.033*side,y,11.72))
        box(p,(.858,.233,1.386),steel)
    for j in range(16):
        x=(j-7.5)*1.213
        z=12.941+2.118*math.sqrt(max(0.,1-(x/9.965)**2))
        a=math.atan(.213*x/math.sqrt(9.965**2-x*x))
        box((x,y,z),(1.203,1.394,1.371),
            civil_rng.choice([soil_binder,light_course,light_course,course]),0,Matrix.Rotation(a,3,'Y'))
        box((x,y,(z+11.63)*.5),(1.217,1.411,z-11.63),course)
        if bay in (0,3,5,8):
            box((x,y,z+.718),(1.199,.171,.153),alu,0,Matrix.Rotation(a,3,'Y'))
for y in (19.708,28.441):
    p=V((-.46,y,15.62))
    axial(p-Z,p+.333*Z,.991,steel,24)
    axial(p+.332*Z,p+.552*Z,.873,neutral,24)
    for j in range(10):
        axial(p+Z*.553+X*.712-Y*.055*j,p+Z*.553-X*.712-Y*.055*j,.031,alu,8)
for side in (-1,1):
    for i in range(6):
        q=V((9.313*side,20.063+i*1.991,2.678))
        if side>0 and i==2:
            continue
        for k in range(5):
            box(q+Z*(k-2)*.88,(.924,1.931,.859),soil_binder if k%2 else light_course)
# The catwalk is carried by two saddles that straddle the L02 shell.
for y in (23.098,25.702):
    q=V((12.413,y,5.732))
    chord(q-1.434*X,q+1.411*X,.201,.227,steel)
    for x in (10.976,11.472):
        p=V((x,y,0))
        axial(p-.351*Z,p+5.712*Z,.132,steel,12)
        axial(p-Z*.24,p+.42*Z,.361,course,12)
        chord(p+3.174*Z,p+2.331*X+5.652*Z,.198,.193,alu)
finish("M03  /  sintered roof and access saddles")

section("70   /   South rim ranging and traffic control")
# The rising flight reveals the shallow back truss, then the white aperture
# and servo deck. The axis points to the same target as the Earth in the file.
def tracking_dish(x,y,radius,offset,tag):
    feet=[survey_foot(x+sx*radius*.42,y+sy*radius*.42) for sx in (-1,1) for sy in (-1,1)]
    z=max(a.z for a in feet)+3.674
    p=V((x,y,z))
    for a in feet:
        pier(a,z,.883)
        q=V((a.x,a.y,z))
        chord(q,p+Z*.842,.615,.653,steel)
        chord(a+Z*1.045,p,.384,.417,alu)
    box(p+Z*.429,(radius*1.077,radius*1.077,.827),structure)
    for i in range(10):
        q=p+X*(i-4.5)*radius*.102+Z*.886
        box(q,(radius*.101,radius*1.067,.105),neutral)
    # Independent antenna service van, thermal louvres and parked lift.
    q=p+Y*radius*.346+Z*2.24
    box(q,(radius*.816,radius*.234,2.627),steel)
    for i in range(8):
        h=q+X*(i-3.5)*radius*.1+Y*radius*.119
        box(h,(radius*.093,.169,2.486),neutral if i!=3 else blue_grey)
        for j in range(4):
            box(h+.123*Y+Z*(j-.5)*.244,(radius*.061,.118,.113),structure)
    axial(p+Z*.84,p+Z*5.086,radius*.197,neutral,40)
    axial(p+Z*4.4,p+Z*5.39,radius*.255,steel,40)
    axial(p+Z*5.091,p+Z*5.288,radius*.259,cadmium,40)
    for k in range(8):
        d=X*cos(k*tau/8)+Y*sin(k*tau/8)
        u=p+d*radius*.235
        chord(u+Z*.872,p+d*radius*.154+Z*4.89,.419,.413,steel)
    elev=math.radians(10.0)
    az=math.radians(8.0+offset)
    axis=V((sin(az)*cos(elev),cos(az)*cos(elev),sin(elev)))
    u=axis.cross(Z).normalized()
    v=axis.cross(u)
    o=p+Z*(radius+6.2)
    for sign in (-1,1):
        a=p+sign*u*radius*.165+Z*5.089
        b=o+sign*u*radius*.138-axis*1.661
        chord(a,b,1.359,1.44,neutral)
        chord(a+1.62*axis,b,.453,.287,alu)
        axial(b-u*1.11,b+u*1.104,1.277,steel,24)
        axial(b+sign*u*1.105,b+sign*u*1.326,.871,cadmium,24)
    axial(o-1.886*axis,o,radius*.174,structure,32)
    axial(o,o+.237*axis,radius*.139,black_body,40)
    depth=radius*.287
    focus=radius*radius/(4*depth)
    for i in range(32):
        a=i*tau/32
        d=u*cos(a)+v*sin(a)
        for j in range(7):
            ri=.137+.863*j/7
            re=ri+.863/7
            center=o+d*radius*ri+axis*depth*ri*ri
            end=o+d*radius*re+axis*depth*re*re
            chord(center-axis*.179,end-axis*.179,.087,.082,steel)
            if i%2==0:
                chord(center-.966*axis,end-axis*.181,.074,.069,alu)
                chord(center-.966*axis,end-.966*axis,.087,.072,alu)
            if j%2==0:
                b=a+tau/32
                q=o+radius*ri*(u*cos(b)+v*sin(b))+axis*depth*ri*ri
                chord(center-.957*axis,q-.957*axis,.068,.076,steel)
            # The conductive face and rolled perimeter share the final
            # boresight datum with the receiver in ridgeline.py.
        if i%8==1:
            top=o+axis*focus
            chord(o+d*radius*.821+axis*depth*.674,top,.141,.129,steel)
            chord(o+d*radius*.916+axis*depth*.841,top,.048,.055,alu)
    axial(o+axis*(focus-.741),o+axis*(focus+.821),.74,steel,24)
    axial(o+axis*(focus-.833),o+axis*(focus-.572),.991,neutral,24)
    finish(tag)
black_body=material("RF absorber",(.016,.019,.02),.017,.75,45)
tracking_dish(482,-427,19.77,0,"R19 / elevation drive and ranging antenna")
tracking_dish(458,-467,9.815,12,"R20 / surface logistics link")
tracking_dish(-124,-1020,8.887,-4,"S01 / port relay")
