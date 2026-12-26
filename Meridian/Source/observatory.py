"""Solar observatory and N7 shell hardware on the far side of the gallery ports."""
section("74   /   N7 calorimeter • optical bench")
# This unit follows Sol, whereas the deep space dishes on the rim point at Earth.
cosine_axis=V((-.602,-.799,.36)).normalized()
side=Z.cross(cosine_axis).normalized()
up=cosine_axis.cross(side).normalized()
p=V((22.103,54.402,0))
for s in (-1,1):
    for t in (-1,1):
        q=p+X*2.183*s+Y*2.172*t
        pier(q,.764,.679)
        chord(q+.697*Z,p+.829*(q-p)+Z*9.194,.61,.543,neutral)
        chord(q+.902*Z,p+.876*(q-p)-X*3.797*s+Z*8.62,.233,.282,steel)
        chord(q+.774*Z,p+.91*(q-p)-Y*3.807*t+Z*8.836,.174,.214,steel)
box(p+Z*9.016,(5.597,5.187,.641),steel)
box(p+Z*9.391,(5.531,5.107,.133),neutral)
for s in (-1,1):
    q=p+X*s*2.694+9.424*Z
    deckrail(q-2.364*Y,q+2.364*Y,1.054,steel)
    for k in (-1,1):
        c=p+Y*2.59*k+Z*9.42
        deckrail(c+s*.696*X,c+s*2.638*X,1.054,alu)
ladder(p+Y*2.746+Z*.583,p+Y*2.746+Z*10.343,X)
for k in range(6):
    c=p+Y*2.741+(1.249+k*1.539)*Z
    chord(c-X*.26,p+Y*1.959+Z*c.z,.122,.095,alu)
round_bin(p,9.469,10.124,1.756,alu)
round_bin(p,10.11,10.379,1.518,structure)
round_bin(p,10.356,10.689,1.631,cadmium)
o=p+Z*16.131
for s in (-1,1):
    a=p+side*s*1.021+10.511*Z
    q=o+side*s*1.898-.933*cosine_axis
    chord(a,q,.697,.881,neutral)
    chord(a-1.023*Y,q-.144*Y,.347,.366,steel)
    axial(q-s*side*.906,q+s*side*.519,.778,steel,28)
    axial(q+s*side*.463,q+s*side*.674,.572,alu,28)
    a=q-s*side*.516
    cable_end=p+s*1.091*side+Z*10.296
    line([a,a-.907*cosine_axis-.433*Z,a-1.481*cosine_axis-1.176*Z,
          cable_end-.879*Y+Z*1.283,cable_end],.116,structure)
axial(o-cosine_axis*2.088,o+cosine_axis*.25,1.22,structure,48)
axial(o-cosine_axis*.111,o+cosine_axis*.153,.792,blue_grey,48)
radius=4.662
depth=1.483
focal=radius*radius/(4*depth)
for i in range(24):
    a=tau*i/24
    d=side*cos(a)+up*sin(a)
    transverse=cosine_axis.cross(d)
    for k in range(5):
        r0=.153+.847*k/5
        r1=.153+.847*(k+1)/5
        ra=o+radius*r0*d+cosine_axis*depth*r0*r0
        rb=o+radius*r1*d+cosine_axis*depth*r1*r1
        chord(ra-cosine_axis*.106,rb-cosine_axis*.106,.075,.125,steel)
        if not i%2:
            chord(ra-.783*cosine_axis,rb-.112*cosine_axis,.089,.094,alu)
            chord(ra-.783*cosine_axis,rb-.783*cosine_axis,.076,.085,steel)
        verts=[]
        for ri in (r0+.0011,r1-.0011):
            for j in range(4):
                b=a+tau*((j-1.5)/3.077)/24
                verts.append(o+(side*cos(b)+up*sin(b))*radius*ri+cosine_axis*depth*ri*ri)
        m=mirror if (i*3+k)%7 not in (1,5) else tank_seal
        solid(verts,[(j,j+4,j+5,j+1) for j in range(3)],m)
        if k==4:
            chord(verts[4],verts[7],.126,.152,neutral if i%4 else steel)
    if i%6==3:
        q=o+radius*d*.789+cosine_axis*depth*.62
        b=o+cosine_axis*focal+d*.276
        for s in (-1,1):
            chord(q+s*.243*transverse,b+s*.087*transverse,.056,.077,steel)
        axial(q-cosine_axis*.071,q+.161*cosine_axis,.176,alu,16)
    # External wrap on the rim with a replaceable flexure every other sector.
    a0=o+radius*d+cosine_axis*(depth-.398)
    box(a0,(1.198,.117,.664),neutral if i%5 else cadmium,0,
        Matrix((transverse,-d,cosine_axis)).transposed())
hot=o+cosine_axis*focal
for z,length,r,m in [(-.52,.123,.294,structure),(-.419,.726,.418,steel),(.26,.211,.431,alu),(.443,.24,.336,structure)]:
    axial(hot+cosine_axis*z,hot+cosine_axis*(z+length),r,m,32)
# Thermal link descends to a removable converter at ground level.
q=p+X*3.479-Y*.816
box(q+.381*Z,(2.432,3.263,1.419),grit)
box(q+2.275*Z,(2.194,2.656,2.468),blue_grey,.071)
for j in range(7):
    box(q+Y*1.369+Z*(1.462+.237*j),(1.761,.161,.093),alu)
for k in range(3):
    a=p+X*(1.906+.341*k)+Y*.614
    axial(a+1.44*Z,a+Z*8.741,.142,alu if k==1 else steel,16)
    for h in range(4):
        axial(a+(3.56+h*1.411)*Z,a+(3.664+h*1.411)*Z,.182,neutral,12)
finish("N7 / solar receiver")
# The existing cupola remains structurally uncut. Relieve and cap its
# external bays with grouped insulation quilts, bosses and dust aprons.
O=V((0,66,0))
for j in range(24):
    a=tau*j/24
    d=X*cos(a)+Y*sin(a)
    side=Z.cross(d)
    v=O+d*16.128+10.885*Z
    for k in (1,2,3,4,5):
        theta=(k+.5)*pi/20
        c=O+d*(16.635*cos(theta)*.991)+Z*(10.275+5.92*sin(theta))
        rail=(-d*16.62*sin(theta)+Z*5.92*cos(theta)).normalized()
        out=side.cross(rail)
        length=math.hypot(16.62*sin(theta),5.92*cos(theta))*pi/20
        w=16.621*cos(theta)*.247
        if k in (1,2,3) and j in (0,3,4,7,9,13,15,16,19,20,21):
            undulating_skin(c+out*.116,side,rail,w,length*.96,.136,
                woven_foil if ((j==19 and k<3) or (j in (4,7,16,21) and k==1)) else tank_seal)
        if (k==2 and j in (1,2,8,14,17,18,22,23)) or (k==4 and j in (0,4,6,11,17,18,19,22)):
            rot=Matrix((side,rail,out)).transposed()
            box(c+out*.219,(w*.964,length*.981,.611),structure,0,rot)
            for m in (-1,0,1):
                unit=c+out*.562+side*m*w*.307
                box(unit,(w*.285,length*.832,.093),neutral if k==4 else blue_grey,0,rot)
                for h in range(6):
                    box(unit+out*.079+rail*(h-2.5)*length*.123,
                        (w*.219,.073,.066),steel if k==4 else alu,0,rot)
        if j%3==1:
            t=c+out*.244+side*w*.427
            chord(t-rail*length*.519,t+rail*length*.518,.161,.177,alu)
    if j%3!=2:
        for z in (.334,.793):
            q=v+Z*z+d*.511
            chord(q-side*2.061,q+side*2.061,.121,.109,steel if z<.5 else alu)
        for u in (-1,1):
            p=v+side*1.966*u
            chord(p-.627*Z,p+d*.474+.824*Z,.115,.083,steel)
finish("N7 / shutter drive and exposed quilting")

section("75   /   M03 • southern servicing side")
# Bolt-on shield cases stand clear of the pressure vessel. Each blanket
# turns up under the seam tapes and terminates below the inspection walk.
for j in range(7):
    c=V((2.52*(j-3),18.577,8.526))
    for sign in (-1,1):
        t=c+X*1.191*sign
        chord(t-Z*3.126,t+Z*3.015,.113,.113,steel)
        for k in (0,1,2,3,4,5):
            p=t+Z*(k-2.5)*1.114
            box(p-Y*.055,(.174,.13,.234),alu)
            axial(p-.101*Y,p-.174*Y,.043,oxide,6)
    if j in (0,1,3,4,5):
        for k in range(3):
            p=c+Z*(k-1)*1.97
            undulating_skin(p,X,Z,2.262,1.892,.104,
                            woven_foil if (j,k) in [(1,1),(1,2),(5,0)] else
                            tank_seal if j in (3,4) and k>0 else shell_finish)
            if j in (3,4) and k==0:
                for h in (-1,1):
                    q=p+h*X*.744-Y*.096
                    chord(q-Z*.953,q+Z*.948,.036,.069,steel)
    else:
        box(c-.214*Y,(2.245,.529,5.977),blue_grey)
        for k in range(5):
            t=c-Y*.536+Z*(k-2)*1.17
            box(t,(2.16,.362,1.097),neutral if k%3 else steel)
            if k in (0,1,4):
                for h in range(7):
                    box(t-Y*.184+Z*.114*(h-3),(1.861,.041,.063),structure)
            else:
                for sign in (-1,1):
                    v=t+sign*.84*X-.219*Y
                    axial(v-.163*Z,v+.167*Z,.049,alu,10)
                box(t-Y*.199+X*.298,(.238,.052,.147),oxblood)
    for k in (-1,1):
        q=c-.12*Y+Z*(3.606+.761*k)
        box(q,(2.453,.731,.728),grit if (j+k)%3 else light_course)
for height,span,material0 in [(11.253,1.499,steel),(11.489,1.651,alu),(12.29,.173,alu)]:
    y=17.881 if span>1 else 17.115
    box((0,y,height),(18.614,span,.181 if span>1 else .067),material0)
for x in (-8.85,-7.12,-4.69,-2.284,.309,2.71,5.129,7.375,8.894):
    q=V((x,17.091,11.617))
    axial(q-.512*Z,q+.982*Z,.043,steel,12)
    chord(q-Z*.324,q+Y*1.611-Z*1.546,.134,.145,alu)
axial((-9.113,17.091,12.619),(9.131,17.091,12.619),.058,neutral,12)
for x in (-8.819,-4.161,4.092,8.836):
    q=V((x,17.769,0))
    for j,m in enumerate((alu,steel,tube)):
        p=q+X*.244*(j-1)
        a=V((p.x*(.826 if abs(x)>6 else .243),13.998,5.185))
        line([p+Z*11.2,p+Z*9.829,p-1.058*Y+Z*7.96,
              p-2.437*Y+Z*(6.527+.244*j),a+Z*.179,a-.6*Z],.114 if j==2 else .079,m)
        for z in (10.788,10.202):
            axial(p+z*Z,p+(z+.11)*Z,.151,oxide,10)
    v=q-.314*Y+Z*10.056
    box(v,(.932,1.18,.177),steel)
# Permanent rail carrier and its lifting hook, parked to the left of the lock.
a=V((-6.273,17.172,11.36))
box(a,(1.176,.837,.773),cadmium)
for t in (-1,1):
    q=a+t*.371*X
    axial(q-Y*.483,q+Y*.37,.191,structure,18)
    axial(q-.124*X-.229*Y,q-.124*X-.229*Y-Z*2.701,.029,alu,10)
box(a-.219*Y-2.852*Z,(.744,.322,.524),steel)
p=a-.203*Y-3.382*Z
for j in range(12):
    r0=j*.347-2.474
    r1=r0+.347
    axial(p+X*.211*cos(r0)+Z*.269*sin(r0),p+X*.211*cos(r1)+Z*.269*sin(r1),.061,cadmium,8)
p=V((4.761,17.033,9.781))
box(p,(3.617,.28,1.178),neutral,.066)
for s in (-1,1):
    chord(p+s*X*1.58+.414*Z,p+1.541*Y+s*1.577*X+1.258*Z,.118,.165,steel)
mark(p-.146*Y,"M03",.738,structure)
finish("M03 / hoist, multilayer insulation and return loop")

# Exposed crown of the short spool under the east exit. Fasteners bear on
# the 1.853 m pressure bands. At the service tee a single cover is removed.
section("84   /   L02 • B06 thermal crossover")
spool=V((15.47,24,3.13))
import numpy as np
spool_cover=material('L02 / tempered aluminised cloth',(.337,.349,.346),.49,.547,92)
spool_patch=material('L02 / iron oxide seam shielding',(.314,.239,.168),.61,.509,84)
for finish_mat in (spool_cover,spool_patch):
    for n in finish_mat.node_tree.nodes:
        if n.type=='BUMP':
            n.inputs['Strength'].default_value=.207
            n.inputs['Distance'].default_value=.00034
nx,ny=61,33
for i in range(10):
    split=spool+1.853*i*X
    for j in (-1,0,1):
        if (i,j) in ((4,-1),(4,0),(7,1)):
            continue
        film=spool_patch if (i,j) in ((3,-1),(6,1),(8,0)) else spool_cover
        verts,faces=[],[]
        lo=.681*j-.328
        drift=civil_rng.uniform(4.12,9.51)
        # Bias-cut fabric is taut at a binding. Spread local creases across
        # courses instead of changing the normal abruptly at every grid point.
        slack=np.array([civil_rng.uniform(-1,1) for _ in range(17*31)]).reshape(17,31)
        for _ in range(2):
            slack=.48*slack+.13*(np.roll(slack,1,0)+np.roll(slack,-1,0)+
                                 np.roll(slack,1,1)+np.roll(slack,-1,1))
        for row in range(ny):
            v=row/(ny-1)
            angle=lo+v*.656
            normal=Z*cos(angle)+Y*sin(angle)
            for col in range(nx):
                u=col/(nx-1)
                # The inner quilt peaks at 1.422 m. Keep a positive gap
                # below the outer skin and leave room for the return tubes.
                span=.077+1.699*u
                relief=max(0,sin(pi*u)*sin(pi*v))**.65
                slope=.0051*sin(17*u+8*v+drift)+.0039*cos(13*v-9*u+drift)
                ridge=v-.451*u-.263-.047*sin(5*u+drift)
                fold=.011*math.exp(-(ridge/.044)**2)-.0048*math.exp(-((ridge-.066)/.045)**2)
                wrinkle=.0028*slack[row//2,col//2]
                tension=.59*math.exp(-((span-1.514)/.071)**2) if i in (0,2,5,8) else 0
                height=1.433+relief*(.023+slope+fold+wrinkle)*(1-tension)
                verts.append(split+X*span+normal*height)
                if row and col:
                    k=len(verts)-1
                    faces.append((k-nx-1,k-nx,k,k-1))
        solid(verts,faces,film,len(faces))
        for edge in (0,ny-1):
            n=Z*cos(lo+.656*edge/(ny-1))+Y*sin(lo+.656*edge/(ny-1))
            q=verts[edge*nx]+.002*n
            axial(q,q+X*1.699,.012,steel,10)
        for k in (4,26,52):
            for row in (2,ny-3):
                q=verts[row*nx+k]
                n=Z*cos(lo+.656*row/(ny-1))+Y*sin(lo+.656*row/(ny-1))
                axial(q-.004*n,q+.017*n,.022,alu,10)
    for side in (-1,1):
        direction=.821*Z+side*.571*Y
        p=split+1.382*direction
        axial(p-.024*direction,p+.24*direction,.079,steel,12)
        q=p+.225*direction
        box(q,(.164,.338,.26),dark,.02)
        axial(q-.073*X,q+.079*X,.151,alu,12)
        if i in (3,4,6,9):
            box(q-.106*X,(.04,.201,.185),cadmium,.008)
# Thermal return tubes and one flexible expansion joint at the tee.
for side in (-1,1):
    p=spool+1.608*(.821*Z+side*.571*Y)
    axial(p-.31*X,p+7.651*X,.093,steel,16)
    axial(p+8.978*X,p+18.514*X,.093,steel,16)
    for end in (7.596,8.974):
        q=p+X*end
        axial(q-.063*X,q+.065*X,.136,alu,16)
    line([p+X*7.608,p+X*7.771+Z*.139,p+X*8.018+Z*.385,
          p+X*8.774+Z*.328,p+X*8.887+.116*Z,p+X*8.989],.099,dark)
    for k in (0,10):
        q=p+k*1.853*X
        axial(q-.201*X,q+.248*X,.189,blue_grey,16)
        axial(q-.211*X,q-.181*X,.221,steel,16)
p=spool+X*8.34+1.638*Z-.212*Y
box(p,(1.512,.73,.652),blue_grey,.074)
box(p+.355*Z,(1.416,.683,.103),neutral,.022)
box(p-.769*X,(.052,.648,.478),structure,.026)
decal('COOLANT',p-.798*X,-X,.492)
for m in (-1,1):
    q=p+X*.562*m
    box(q+.412*Z,(.127,.72,.026),steel)
    for side in (-1,1):
        box(q+side*.366*Y,(.131,.034,.813),alu)
        axial(q+side*.392*Y,q+side*.435*Y,.027,steel,8)
    t=p+X*(.337*m)
    axial(t+.401*Z,t+.592*Z,.085,alu,16)
    axial(t+.559*Z,t+.633*Z,.126,cadmium,8)
finish("L02 / strapped service tee and jacket")
