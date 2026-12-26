"""H2 and the two northern transfer galleries. Existing structural skins
and door apertures carry the local loads; wear follows the restraints."""
import math
import numpy as np
scene=bpy.context.scene
layer=collection('100   /   Habitat overburden and evacuation gallery')
origin=group('H2   /   Removable shielding and cable galleries',(0,0,0))
rng=random.Random(627418)
knit=finish('Basalt yarn compacted under the tie rod',(.142,.134,.123),.063,.857,.79)
weave=finish('Basalt braid over seal lap',(.187,.176,.161),.094,.811,.84)
stitch=finish('UV dulled overwrap',(.124,.117,.109),.17,.741,.63)
radius=31.82
pitch=89.5/15
width=2*radius*sin(pi/48)
# A real tensioned mat above the original retaining plate. Edge cords and
# the two crossed rows of the cinch run through the displaced profile.
mats=Part()
hooks=Part()
for i in range(15):
    cy=-48+pitch*(i+.5)
    p=V((-115.3,cy,12.94))
    for k in range(24):
        if i in (0,14) and (k<=4 or k>=18) or i>=12 and 5<=k<=8 and k+i>=20:
            continue
        if k in (5,6,16) and i in (2,5,8,11):
            continue
        a=pi*(k+.5)/24
        n=X*cos(a)+Z*sin(a)
        t=X*sin(a)-Z*cos(a)
        local=Matrix((t,Y,n)).transposed()
        q=p+n*(radius*cos(pi/48))
        if k in (0,1,22,23):
            # End slabs are rigid. Retain the continuous rainless dust
            # gutter and sectional anchor shoes without covering a pier.
            h=q+n*.975
            hooks.bar(h-Y*(pitch/2-.116),h+Y*(pitch/2-.116),.292,.281,steel_blue,.03,n)
            for x in (-1.96,-.584,.856,2.237):
                v=h+Y*x
                hooks.bar(v-.344*t,v+.344*t,.174,.408,alu,.017,n)
                for j in (-1,1):
                    b=v+t*j*.248+n*.197
                    hooks.tube(b,b+.069*n,.066,heated,6)
            continue
        w=.5*width-.166
        length=pitch*.5-.144
        grid=[]
        rows=16
        cols=12
        phase=rng.uniform(-pi,pi)
        pressure=rng.uniform(.077,.194)
        fold=rng.uniform(-.21,.119)
        cords=(4,12) if (i+2*k)%5!=2 else (5,11)
        for j in range(rows+1):
            y=2*j/rows-1
            strain=min(abs(j-cut) for cut in cords)
            for f in range(cols+1):
                x=2*f/cols-1
                bound=min(1-abs(x),1-abs(y))
                slack=(1-abs(x)**3)*(1-abs(y)**4)
                wave=.022*sin(8*x+7*y+phase)+.016*sin(19*y-4.1*x+phase)
                pleat=.021*cos(29*x+11*y+phase)*math.exp(-.96*strain)
                relief=(pressure+wave+fold*y)*slack+pleat
                relief*=1-.716*math.exp(-2.2*strain)
                h=.874+relief-.087*math.exp(-17*bound)
                if bound==0:
                    h=.747
                elif h<.849:
                    h=.849+rng.uniform(.001,.008)
                grid.append(q+t*(w*x)+Y*(length*y)+n*h)
        strips=[]
        for j in range(rows):
            for f in range(cols):
                a=j*(cols+1)+f
                strips.append((a,a+1,a+2+cols,a+1+cols))
        mats.add(grid,strips,rng.choices((knit,stitch,weave),weights=(8,2,1))[0],True)
        for j in cords:
            path=grid[j*(cols+1):(j+1)*(cols+1)]
            tape=[]
            for f,b in enumerate(path):
                if f in (0,cols):
                    b=q+t*(w*(1 if f else -1))+Y*length*(2*j/rows-1)+n*.943
                tape.extend((b+n*.029-Y*.046,b+n*.029+Y*.046))
            hooks.add(tape,[(2*j,2*j+2,2*j+3,2*j+1) for j in range(cols)],seal if (i+3*k)%11==1 else tread)
            for f in (0,cols):
                b=tape[2*f]
                hooks.box(b+Y*.046,(.241,.242,.148),steel_blue,.019,local)
                hooks.tube(b+Y*.046+n*.065,b+Y*.046+n*.133,.071,alu,6)
        for sign in (-1,1):
            h=q+Y*(length-.069)*sign+n*.903
            hooks.bar(h-t*(w-.13),h+t*(w-.13),.059,.078,heated,.009,n)
            for side in (-1,1):
                v=h+t*(w-.196)*side
                hooks.box(v,(.191,.284,.199),alu,.02,local)
                hooks.tube(v+n*.093,v+n*.172,.07,graphite,6)
        if (k*7+i*3)%17 in (2,9):
            v=grid[8*(cols+1)+9]
            hooks.box(v+n*.017,(.518,.725,.081),aged,.019,local)
            for h in (-.173,.173):
                hooks.bar(v+t*h-Y*.441+n*.066,v+t*h+Y*.44+n*.066,.059,.047,seal,0,n)
        if 15<=k<=21 and i in (2,7,10,13):
            # A tracer along a replacement mat is secured beneath both
            # retaining rails and crosses the bag at the field splice.
            v=q-Y*(length-.061)+n*1.006
            hooks.tube(v-t*w,v+t*w,.049,steel_blue,9)
            for side in (-1,1):
                b=v+side*t*(w-.364)
                hooks.tube(b-.143*t,b+.143*t,.089,brass,12)
mats.build('H2   /   cinched and settled basalt overburden bags')
hooks.build('H2   /   dust gutters, witness straps and tie shoes')

# Two inspection routes to the assembly hall. All hardware is outside
# the existing rail line and the full width of each circular end door.
diagonal=(-X+Y).normalized()
for start,stop,title in [
        (V((42,24,4.8))+diagonal*7.06,V((0,66,4.8))-diagonal*16.05,'EAST'),
        (V((-37.12,66,4.8)),V((-16.05,66,4.8)),'WEST')]:
    d=(stop-start).normalized()
    u=d.cross(Z).normalized()
    length=(stop-start).length
    count=math.ceil(length/2.43)
    pitch=length/count
    rot=Matrix((u,d,Z)).transposed()
    bay=Part()
    for j in range(count):
        p=start+d*(j*pitch)
        q=p+d*(pitch*.5)
        # Recessed floor hatch, chamfered nosing, grounding lugs.
        if j%3!=1:
            b=q-Z*1.299
            bay.box(b,(1.711,pitch-.217,.023),tread if j%5 else steel_blue,.005,rot)
            for sign in (-1,1):
                for edge in (-1,1):
                    pad=b+u*sign*.687+d*edge*(pitch*.5-.263)
                    bay.box(pad+Z*.014,(.183,.064,.016),gasket,.004,rot)
                    bay.box(pad+Z*.021,(.124,.018,.013),brushed,.003,rot)
                for edge in range(6):
                    a=b+u*sign*.801+d*(edge-2.5)*(pitch-.441)/5
                    bay.tube(a+Z*.006,a+Z*.018,.023,alu,6)
        for sign in (-1,1):
            n=u*sign
            # Cable chase below each rail. The tray is positively held by
            # two saddle brackets fixed to the existing liner in every bay.
            for t in (.106,.894):
                a=p+d*t*pitch+n*1.701-Z*.403
                bay.bar(a-n*.064,a+n*.214,.121,.362,steel_blue,.021)
                bay.bar(a+n*.083,a+Z*.372-n*.141,.043,.054,brushed,.005)
            a=p+n*1.69-Z*.271
            bay.bar(a+d*.074,a+d*(pitch-.073),.143,.114,ivory,.019)
            if sign==1:
                for offset,material in ((.041,titanium),(.133,navy),(.194,seal)):
                    off=n*1.725-Z*(.34+offset)
                    bay.tube(p+off,p+off+d*pitch,.028,material,10)
                for at in (.207,.421,.771):
                    a=q+n*1.706+d*(at-.5)*pitch-Z*.491
                    bay.bar(a+n*.077,a-n*.062,.071,.305,tread,.011)
                    bay.tube(a-n*.061,a-n*.088,.039,brushed,6)
            v=q+n*1.56
            for station in (-.414,.414):
                a=v+d*pitch*station
                bay.tube(a-.052*d,a+.052*d,.062,graphite,12)
                bay.tube(a+.039*d,a+.077*d,.065,brushed,12)
                bay.tube(a,a+n*.364,.027,titanium,8)
            # Service panels settle against the polygonal pressure liner.
            n1=(n*.827+Z*.562).normalized()
            w=Z*.827-n*.562
            b=q+n1*1.901
            r=Matrix((d*sign,w,n1)).transposed()
            bay.box(b,(pitch-.263,.536,.119),fabric if sign==1 else aged,.027,r)
            bay.box(b-n1*.066,(pitch-.389,.394,.028),ivory if (j+sign)%5 else steel_blue,.013,r)
            for edge in (-1,1):
                v=b+d*edge*(pitch*.5-.248)-n1*.078
                for t in (-.147,.147):
                    bay.tube(v+w*t,v+w*t-n1*.023,.032,brushed,6)
            if (j-sign)%4==1:
                # Recessed louvres and a grouped row of fill/test couplers.
                b-=n1*.079
                for m in range(11):
                    v=b+d*(m-5)*.082
                    bay.bar(v-w*.121,v+w*.121,.041,.034,graphite,.005,n1)
                for shift in (.621,.791):
                    a=b+d*shift
                    bay.tube(a,a-n1*.093,.069,brushed,12)
                    bay.tube(a-n1*.092,a-n1*.122,.052,orange if shift>.7 else navy,10)
            y=q+n*1.257-Z*1.282
            bay.bar(y-pitch*d*.463,y+pitch*d*.463,.143,.047,steel_blue,.006)
            if j%3==0:
                b=y-n*.051+Z*.026
                bay.bar(b-d*.153,b+d*.153,.047,.015,white,.002)
        if j in (1,4,7,10,13) and j<count-1:
            # Hood and lateral cooling fins mate to the old overhead fixture.
            for sign in (-1,1):
                v=p+Z*1.746+u*sign*.584
                bay.box(v,(.087,.821,.23),steel_blue,.019,rot)
                for i in range(6):
                    k=v+d*.129*(i-2.5)+.044*sign*u
                    bay.box(k,(.103,.029,.248),alu,.005,rot)
                h=p+Z*1.731+d*sign*.346
                bay.box(h,(1.116,.054,.219),graphite,.013,rot)
            for dx in (-.194,0,.194):
                a=p+Z*1.704+d*dx
                bay.tube(a-u*.581,a+u*.581,.019,graphite,8)
        if j>0:
            for sign in (-1,1):
                # A stepped splice plate on the front face of each hoop.
                for angle in (-.424,.287,.736,1.09):
                    n=u*sign*cos(angle)+Z*sin(angle)
                    a=p+1.886*n-d*.09
                    bay.tube(a,a-.031*d,.063,titanium,12)
                    bay.tube(a-d*.029,a-.055*d,.034,graphite,6)
            if j%3==0:
                v=p+Z*1.714-d*.132
                bay.box(v,(1.26,.098,.201),navy,.018,rot)
                for sign in (-1,1):
                    joggle=v+u*sign*.479+Z*.079
                    bay.bar(joggle,joggle+Z*.23+d*.137,.047,.057,brushed,.006)
                mark('N7    >    '+str(count-j).zfill(2),v-d*.053,-d,.102,white)
        # Small compensating bellows and insulation sleeves on the two
        # pipes running above the crew path.
        for side in (-1,1):
            a=q+u*side*.81+Z*1.62
            bay.tube(a-d*.213,a+d*.213,.113,tread,14)
            for t in (-.195,-.164,.164,.195):
                bay.tube(a+d*t,a+d*(t+.019),.126,brushed,14)
            if (j+side)%4==0:
                bay.tube(a-.109*d,a+.109*d,.123,orange,14)
    bay.build('N7   /   '+title+'   /   gallery trays and dielectric restraints')

# Removable service fronts on the two C32 bays which face the shield.
p=V((-160,64,0))
works=Part()
for k in (10,11):
    a=(k+.296)*tau/12
    n=X*cos(a)+Y*sin(a)
    u=Z.cross(n)
    r=Matrix((n,u,Z)).transposed()
    q=p+n*19.007+Z*8.06
    for sign in (-1,1):
        v=q+u*sign*2.22768+n*.244
        for j in range(3):
            c=v+Z*(j-1)*1.462
            works.box(c,(.083,3.517,1.373),stitch if j==2 and k==11 else aged,.037,r)
            for end in (-1,1):
                h=c+1.481*u*end
                works.box(h+n*.061,(.117,.143,1.402),steel_blue,.019,r)
                for shift in (-.537,.531):
                    t=h+n*.096+Z*shift
                    works.tube(t,t+n*.086,.058,brushed,6)
            if j==1 or (k==10 and j==0):
                for l in range(7):
                    h=c+Z*(l-3)*.141
                    works.box(h+n*.084,(.151,2.111,.074),titanium,.014,r)
            else:
                works.box(c+n*.064,(.112,1.814,.888),ivory,.029,r)
                h=c+u*.607+n*.123
                works.bar(h-Z*.151,h+Z*.151,.091,.123,graphite,.017)
                works.box(c+n*.124-u*.31,(.043,.641,.219),navy,.009,r)
                mark('C32  /  '+str(k),c+n*.15-u*.31,n,.104,white)
        c=v+u*sign*1.986
        works.cable([c-n*.462-Z*2.543,c+n*.091-Z*2.543,c+n*.25-Z*2.39,
                     c+n*.25+Z*2.496,c+n*.09+Z*2.694,c-n*.573+Z*2.694],.109,brushed,11)
        for z in (-1.483,-.618,.77,1.951):
            h=c+n*.129+Z*z
            works.box(h,(.532,.31,.137),heated,.014,r)
works.build('C32   /   heat exchangers and removable fronts')
