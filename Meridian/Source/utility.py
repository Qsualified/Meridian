"""Field-built trusses, evaporator loops, power conditioning and closed pipeways."""
section("22   /   Power field")
def lattice(a,b,width,depth,pitch,r,mat=alu,braces=True):
    a,b=V(a),V(b)
    d=(b-a).normalized()
    u=d.cross(Z).normalized() if abs(d.z)<.97 else X
    v=d.cross(u)
    n=max(2,round((b-a).length/pitch))
    offsets=[u*width*.5*i+v*depth*.5*j for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for k,off in enumerate(offsets):
        adj=offsets[(k+1)%4]
        axial(a+off,b+off,r,mat,8)
        for i in range(n+1):
            p=a.lerp(b,i/n)
            axial(p+off,p+adj,r*.59,steel,6)
            if i<n and (braces or k%2==1):
                q=a.lerp(b,(i+1)/n)
                axial(p+(off if i%2 else adj),q+(adj if i%2 else off),r*.43,mat,6)

def switchboard(p,w,h):
    # DC isolation cabinets are front-serviced. The back carries radiating
    # fin panels and the vacuum feedthroughs, not a duplicate set of doors.
    key=round(31.71*p.x+17.193*p.y+5.517*h)
    layout=key%4
    n=(2,3,2,1)[layout]
    front=-Y if key%5!=1 else Y
    side=Z.cross(front)
    box(p+Z*h*.5,(w,w*.799,h),oxide,.051)
    # Stringers span the machinery bases and project through local fill.
    for sign in (-1,1):
        v=p+side*sign*w*.368
        box(v-.05*Z,(.237,.762*w,.176),steel)
        for edge in (-1,1):
            a=v+front*edge*w*.295
            axial(a-.392*Z,a+.009*Z,.227,ceramic,10)
            axial(a-.244*Z,a-.074*Z,.28,nickel,10)
            for s in (-1,1):
                t=a+side*s*.187
                axial(t-.09*Z,t+.014*Z,.039,alu,6)
    box(p+Z*.086,(w*1.018,w*.818,.309),dust)
    # Group the breakers into replaceable drawers under a common sill.
    bottom=.19*h if layout==2 else .136*h
    length=.921*h-bottom
    pitch=w*.953/n
    for i in range(n):
        q=p+front*.408*w+side*(i-.5*(n-1))*pitch+Z*(bottom+.5*length)
        box(q,(.972*pitch,.126,length),steel)
        color=(coating,wrap,ceramic,coating,wrap)[(key+i)%5]
        box(q+front*.052,(.928*pitch,.079,length-.126),color)
        if layout==3:
            # A sealed rectifier drawer with bolted liquid cold plate.
            a=q+front*.128+.087*Z
            box(a,(.836*pitch,.196,length*.76),wrap)
            for t in range(8):
                box(a+front*.114+(t-3.5)*side*pitch*.093,
                    (.059,.073,length*.717),alu)
            rodpoint=a-side*pitch*.341
            for dz in (-1,1):
                b=rodpoint+Z*.25*length*dz
                axial(b,b+front*.288,.123,steel,10)
        else:
            # Isolate a single actuator. An adjacent bay holds a replaceable
            # fin stack or a test jumper instead of an identical grille.
            if (key+i)%3==0:
                v=q+front*.142+Z*(.133*length)
                box(v,(pitch*.711,.139,length*.381),dark)
                for k in range(5):
                    b=v+front*.087+Z*(k-2)*length*.069
                    box(b,(pitch*.663,.081,.033),alu)
            else:
                v=q+front*.148+Z*(.163*length)
                box(v,(min(.789,.558*pitch),.136,.48),oxide)
                for end in (-1,1):
                    a=v+side*end*.139
                    axial(a+front*.053,a+front*.133,.092,alu,12)
                    axial(a+front*.125,a+front*.166,.064,orange if end<0 else dark,12)
                box(v+front*.09-Z*.166,(.322,.066,.049),steel)
            a=q+front*.123-.119*length*Z+side*.328*pitch
            for end in (-1,1):
                v=a+.122*Z*end
                axial(v,v+.128*front,.038,steel,8)
                box(q+side*pitch*-.415+front*.096+.31*length*end*Z,(.052,.052,.196),oxide)
            axial(a+.132*front-.141*Z,a+.132*front+.141*Z,.033,ochre if i==0 else steel,10)
            sticker=q+front*.093+Z*(.39*length)
            decal('id'+str((key+7*i)%25),sticker,front,min(.712,pitch*.627))
            v=q+front*.128-.324*length*Z
            box(v,(pitch*.496,.107,.177),dark)
            box(v+front*.064-side*.083,(.041,.028,.035),green if i==0 else alu)
            box(v+front*.066+side*.036,(.142,.027,.062),nickel)
    back=p-front*.412*w+.55*h*Z
    box(back,(.822*w,.196,h*.564),dark)
    ribs=8+key%6
    for i in range(ribs):
        q=back-front*.153+side*(i/(ribs-1)-.5)*.76*w
        box(q,(.052,.244,h*.528),alu if i%5!=3 else oxide)
    for sign in (-1,1):
        v=back-.323*h*Z+side*sign*w*.297
        axial(v,v-.18*front,.102,steel,12)
        axial(v-.17*front,v-.25*front,.074,dark,12)
        box(p+side*sign*(w*.5+.039)+Z*.58*h,(.145,.697*w,.664*h),wrap)
    box(p+Z*h,(1.029*w,.858*w,.146),steel)
    for sign in (-1,1):
        v=p+Z*h+side*sign*w*.414
        box(v+Z*.111,(.168,.75*w,.153),alu)
        for end in (-1,1):
            q=v+Z*.201+front*end*w*.294
            axial(q-.074*X,q+.074*X,.139,steel,12,.073)
    if layout in (0,2):
        box(p+Z*(h+.214),(w*.961,w*.748,.082),mirror)
    else:
        for j in range(4):
            box(p+Z*(h+.132)+side*w*(j-1.5)*.161,(.079,.732*w,.102),alu)

# Structural bents share a cable deck. The camera passes under the first one.
def bent(x,y,h,w):
    p=V((x,y,0))
    for j in [-1,1]:
        q=p+X*j*w*.5
        box(q+Z*.43,(4.85,5.44,1.63),ceramic,.13)
        box(q+Z*.149,(5.216,5.822,.795),basalt,.163)
        for side in (-1,1):
            for end in (-1,1):
                cap=q+1.48*side*X+1.94*end*Y+1.291*Z
                box(cap,(.827,.836,.199),oxide)
                axial(cap,cap+.414*Z,.298,nickel,16)
                axial(cap+.356*Z,cap+.467*Z,.284,steel,16)
                for i in (-1,1):
                    for t in (-1,1):
                        point=cap+X*.313*i+Y*.313*t
                        axial(point+.092*Z,point+.234*Z,.066,alu,6)
                for h0 in (3.98,6.944,9.928,12.81):
                    p0=cap+h0*Z
                    axial(p0-.093*Z,p0+.088*Z,.176,steel,12)
        lattice(q+1.16*Z,q+Z*(h+2),2.96,3.88,3,.141,wrap)
        box(q+Z*(h-1.69),(3.29,4.1,1.18),alu)
        for k in [-1,1]:
            v=q+Y*k*1.95
            chord(v+Z*(h-8),v-X*j*6+Z*(h-1.46),.49,.46,alu)
            for f in range(2):
                axial(v+X*j*(1.28-f*.31)+Z*1.16,v+X*j*(1.28-f*.31)+Z*h,.112,steel,10)
        ladder(q+X*1.96*j+Z*1.19,q+X*1.96*j+Z*(h+.31),Y)
        switchboard(q+X*j*4.25+Z*.08,3.14,3.63)
        for i in range(3):
            v=q+Y*.46*(i-1)
            line([v+X*j*3.08+Z*1.72,v+X*j*2.4+Z*2.14,v+X*j*2+Z*5.4,v+X*j*1.16+Z*(h+.52),v-X*j*5+Z*(h+.6)],.102,dark)
        for k in range(2,6):
            v=q-X*j*1.55-Y*1.971+Z*(h-k*2.23)
            box(v,(.218,.225,.533),orange)
        box(q-Y*2.145+Z*(h-2.93),(3.3,.23,.92),coating)
        mark(q-Y*2.27+Z*(h-2.93),"PWR    "+str(abs(x)),.5,dark)
    lattice(p-X*(w/2+2)+Z*h,p+X*(w/2+2)+Z*h,4,3.48,3,.129,alu)
    box(p+Z*(h+1.77),(w+5,4.72,.197),steel)
    for j in [-1,1]:
        deckrail(p-X*(w/2+2)+Z*(h+1.89)+Y*j*2.25,p+X*(w/2+2)+Z*(h+1.89)+Y*j*2.25)
        v=p+Y*2*j+Z*(h-1.87)
        for k in range(7):
            q=v+X*(k-3)*w*.127
            box(q,(1.363,.424,.27),dark)
            box(q-Z*.135,(1.189,.37,.034),led)
    for i in range(5):
        q=p+Z*(h+.45)+Y*(i-2)*.456
        axial(q-X*w*.5,q+X*w*.5,.142,steel if i%2==0 else alu,12)
        for k in range(9):
            axial(q+X*(k-4)*w*.095,q+X*((k-4)*w*.095+.14),.182,ochre if k==4 else oxide,12)
    finish("Power gantry")
bent(-42,-106,21,29)
bent(91,57,18,27)
# Elevated vertical arrays share a two axis drive and tilt toward the sun.
def solar(p,h,span,tiers,major):
    box(p+Z*.42,(4.9,4.9,1.48),ceramic,.124)
    # The near bays use a flanged mast with an external inspection run.
    # The remaining older bays retain their open base frame.
    base_id=int(p.x)
    if base_id in {-226,-158,-97,204,-213,-203,-181,-192,171,-29}:
        taper(p+.95*Z,1.534,.973,h-1.23,oxide,16)
        round_bin(p,.91,1.391,1.803,steel,16)
        for j in range(1,5):
            q=p+Z*(1+(h-1)*j/5)
            round_bin(q,-.096,.104,1.646-.108*j,alu,16)
        for side in (-1,1):
            a=p+side*X*1.749+.67*Z
            b=p+side*X*1.274+Z*(h-.52)
            axial(a,b,.154,dark,10)
            for f in (.14,.45,.68,.85):
                q=a.lerp(b,f)
                axial(q,q-side*X*.42,.099,steel,8)
        ladder(p-Y*1.711+.91*Z,p-Y*1.711+(h-.88)*Z,X)
    else:
        lattice(p+1.06*Z,p+h*Z,2.48,2.48,4,.169,alu)
    for j in [-1,1]:
        for k in [-1,1]:
            q=p+X*j*4.5+Y*k*4.5
            round_bin(q,-.33,.496,.876,ceramic,12)
            chord(q+.428*Z,p+(q-p)*.26+Z*9.3,.38,.37,steel)
        v=p+X*j*1.63
        axial(v+Z,v+Z*h,.137,dark)
    q=p+h*Z
    round_bin(q,-.418,.424,1.954,steel)
    round_bin(q,.417,.735,1.786,ochre)
    round_bin(q,.728,1.768,.772,alu)
    center=q+Z*1.434+sun*1.39
    u=Z.cross(sun).normalized()
    v=sun.cross(u)
    rot=Matrix((u,v,sun)).transposed()
    # Each cutout coincides with a serviceable section. Connector stubs
    # and a temporary work rail remain after a damaged cassette is removed.
    gaps={(-185,1):[4],(-203,-1):[0,1],(-181,1):[4],(203,-1):[0],
          (204,1):[0],(-158,-1):[3],(171,1):[0],(-79,1):[0,1]}
    lattice(center-u*span*.5-sun*.64,center+u*span*.5-sun*.64,.83,.78,3.3,.089,steel,False)
    for j in [-1,1]:
        a=center+u*j*span*.25
        for k in range(tiers):
            c=a+v*(k-(tiers-1)*.5)*3.127
            if k in gaps.get((base_id,j),[]):
                for side in (-1,1):
                    box(c+v*1.497*side,(span*.487,.123,.189),oxide,0,rot)
                    d=c+u*side*span*.204
                    box(d,(.166,3.096,.184),alu,0,rot)
                    box(d-v*1.168+sun*.168,(.531,.491,.38),ochre,0,rot)
                    line([d+v*1.39,d+u*.42+v*.94-sun*.19,d-u*.263-v*.297-sun*.392,d-v*.919+sun*.112],.061,dark)
                continue
            box(c,(span*.486,3.098,.132),steel,0,rot)
            for i in range(8):
                sub=c+u*(i-3.5)*span*.0606+sun*.083
                box(sub,(span*.0595,3.016,.043),cell,0,rot)
                if major:
                    for dx in [-.016,.016]:
                        box(sub+u*dx*span+sun*.025,(.013,2.997,.015),bus,0,rot)
            for a1 in [0,.494,-.494,.988,-.988]:
                box(c+sun*.11+v*a1,(span*.48,.014,.019),bus,0,rot)
            box(c+v*1.524,(span*.49,.064,.184),alu,0,rot)
        for i in range(5):
            d=a+u*(i-2)*span*.117
            chord(d-v*tiers*1.576-sun*.156,d+v*tiers*1.576-sun*.156,.117,.101,alu)
            for k in [-1,1]:
                axial(d+v*k*tiers*1.521-sun*.156,d-sun*.89,.047,alu,6)
        box(a-sun*.559,(.87,1.57,.817),coating,0,rot)
    # A segmented buried skirt, exposed tie-downs and feeder slack.
    for side in (-1,1):
        a=p+side*X*2.017
        round_bin(a,1.113,1.268,.369,steel,12)
        round_bin(a,1.246,1.497,.202,oxide,6)
        line([a+1.242*Z,a+X*side*1.649+Z*.842,a+X*side*2.14+Z*.31,a+X*side*3.75-Z*.062],.123,dark)
    finish("Rotary PV")
# Retained legacy generation by the feeder heads. The high-output
# batteries have been relocated to the two ridges.
for x,y,h,span,tiers in [(-226,-128,24,36,5),(-196,-150,20,31,4),
                        (-148,-84,37,38,6),(-97,-82,23,24,4),
                        (171,-34,26,27,5),(180,119,35,40,6)]:
    solar(V((x,y,0)),h,span,tiers,True)

def rackway(path,z,count=4):
    pts=[V((x,y,z)) for x,y in path]
    for a,b in zip(pts,pts[1:]):
        d=(b-a).normalized()
        u=Z.cross(d).normalized()
        length=(b-a).length
        rot=axis_frame(d)
        n=max(1,int(length/11))
        for k in range(n+1):
            p=a.lerp(b,k/n)
            if any(roadway(V((p.x,p.y,0))+j*u*(count*.24+.124)) for j in [-1,1]):
                continue
            if z==7.21 and p.x==-43.5 and p.y==129:
                continue
            if abs(p.x+31)<1.1 and (abs(p.y-66)<5 or abs(p.y-9)<4):
                continue
            for j in [-1,1]:
                v=p+u*j*(count*.24+.124)
                f=V((v.x,v.y,0))
                box(f+Z*.184,(1.2,1.02,.894),ceramic,0,rot)
                box((f+v)*.5,(.264,.283,z),steel,0,rot)
                chord(v-u*j*.81,v-Z*1.27,.14,.14,alu)
                # Anchors are carried into the pier through a replaceable shim.
                box(f+.648*Z,(.861,.742,.057),oxide,0,rot)
                box(f+.694*Z,(.623,.597,.054),alu,0,rot)
                for side in (-1,1):
                    for edge in (-1,1):
                        seat=f+side*.239*d+edge*.217*u
                        axial(seat+.697*Z,seat+.755*Z,.057,steel,6)
                        axial(seat+.751*Z,seat+.802*Z,.029,alu,8)
                    chord(f+.286*side*d+.724*Z,f+.128*side*d+1.113*Z,.083,.077,oxide)
                    chord(v-d*side*.81-Z*.277,v-Z*.883,.105,.117,steel)
                # Small collars of disturbed fines around the precast blocks.
                # The open edges sink into the surveyed grade beyond the foot.
                verts,faces=[],[]
                for layer,(size,h) in enumerate(((.912,.147),(1.118,.207),(1.39,.096),(1.72,-.162))):
                    for m in range(24):
                        t=tau*m/24
                        c,s=cos(t),sin(t)
                        w=1/max(abs(c),abs(s))
                        uneven=sin(3*t+f.x)+.47*cos(7*t+f.y)+.371*cos(11*t+f.x*.4)
                        width=w*(size+.106*uneven)
                        verts.append(f+width*(d*.604*c+u*.518*s)+Z*(h+.083*uneven+.027*sin(7*layer+m)))
                        if layer:
                            start=24*(layer-1)+m
                            end=24*(layer-1)+(m+1)%24
                            faces.append((start,start+24,end+24,end))
                solid(verts,faces,basalt)
                if count==5 and j<0:
                    # Gear protection and the instrument drop share a support.
                    q=f-.247*u+1.731*Z
                    box(q,(.559,.243,.721),oxide,.016,rot)
                    box(q-.126*u,(.504,.042,.671),tube,.009,rot)
                    decal('id'+str((3*k+int(f.y))%26),q-.152*u+.107*Z,-u,.368)
                    for t in (-1,0,1):
                        low=q+.291*Z+.174*t*d
                        upper=v-d*.178-.145*u-.334*Z+.088*t*d
                        axial(low,low+.147*Z,.059,alu,10)
                        line([low+.104*Z,low+.209*Z,low+.498*Z+.062*u,
                              upper-.982*Z,upper-.219*Z,upper,upper+u*.234],.029 if t!=1 else .042,dark if t else alu)
                    for h in (2.72,4.03,5.69):
                        box(f+.237*j*u+h*Z,(.614,.128,.042),alu,0,rot)
            box(p,(.329,count*.56+.55,.293),alu,0,rot)
        for i in range(count):
            off=u*(i-(count-1)/2)*.472+Z*.364
            axial(a+off-d*.16,b+off+d*.16,.194,[tube,alu,oxide,wrap,steel,alu][i],20 if count==5 else 12)
            for k in range(n):
                p=a.lerp(b,(k+.41)/n)+off
                axial(p,p+d*.171,.235,ochre if i==2 else oxide,20 if count==5 else 12)
                # Jacket overlaps, clamp halves and the bonding jumper.
                if count==5:
                    axial(p-.058*d,p+.015*d,.22,alu,20)
                    axial(p+.169*d,p+.206*d,.221,steel,20)
                    for sign in [-1,1]:
                        q=p+sign*.211*u+.081*d+.034*Z
                        box(q,(.226,.067,.046),alu,0,rot)
                        for end in (-1,1):
                            seat=q+d*end*.076
                            axial(seat-.051*Z,seat+.044*Z,.023,steel,6)
                    if (k+i)%3==1:
                        q=p+.203*Z
                        line([q-.247*d,q-.177*d+.071*Z,q+.019*Z+.164*d+.115*u,
                              q+.071*Z+.266*d,q+.36*d],.013,dark)
                    # Ribbed expansion sleeve supported on two bearing rings.
                    if (2*k+i)%5==2:
                        q=p+d*(1.769+.197*i)
                        axial(q,q+.714*d,.219,steel,20)
                        for index in range(9):
                            f=q+d*(.027+.076*index)
                            axial(f,f+.035*d,.232 if index not in (0,8) else .245,alu,18)
                        for sign in [-1,1]:
                            u0=q+sign*.193*u+.114*Z
                            axial(u0-.063*d,u0+.798*d,.018,oxide,8)
                            axial(u0+.73*d,u0+.799*d,.034,ochre,6)
                    q=p+d*(.824+.209*i)
                    axial(q,q+.043*d,.198,steel if i%2 else ochre,18)
                    axial(q+.088*d,q+.118*d,.198,oxide if i%2 else tube,18)
            if count==5:
                # Shallow spiral seams in the replaceable insulation jackets.
                if i in (0,3):
                    seam=[]
                    for m in range(int(length*13)+1):
                        phi=m*.391+.862*i
                        seam.append(a+off+d*(m/13)+.195*(Z*cos(phi)+u*sin(phi)))
                    for p0,p1 in zip(seam,seam[1:]):
                        axial(p0,p1,.008,steel,5)
        if count==5:
            for side in (-1,1):
                tray=u*side*1.311-.163*Z
                for index in (-1,0,1):
                    path=[a.lerp(b,m/(n*8))+tray+.083*index*u-
                          Z*(.029*index+.107*sin(m*pi/8)**2) for m in range(n*8+1)]
                    line(path,.052 if index!=1 else .034,dark if index!=1 else tube)
                for m in range(n*4+1):
                    q=a.lerp(b,m/(n*4))+tray
                    box(q-.197*Z,(.063,.567,.054),oxide,0,rot)
                    box(q+.214*side*u-.023*Z,(.081,.063,.393),steel,0,rot)
                    if m%2==1:
                        box(q+.257*side*u,(.151,.069,.119),alu,0,rot)
        for j in [-1,1]:
            p=(a+b)/2+u*(count*.24)*j-.26*Z
            box(p,(length,.178,.42),steel,0,rot)
    for p in pts[1:-1]:
        box(p+Z*.37,(count*.58,count*.58,1.034),alu,.106)
    finish('Manifold corridor')
rackway([(-31,125.5),(-31,-53)],9.48,3)
rackway([(-31,-53),(-31,-62),(-14,-62),(-14,-77)],6.39)
for y,z in [(125.5,7.21),(-53,6.39)]:
    p=V((-31,y,z))
    for k in range(3):
        round_bin(p+X*(k-1)*.479,.26,10.04-z,.196,alu if k else tube)
        round_bin(p+X*(k-1)*.479,.66,.83,.219,steel)
    for zz in [z+.345,9.85]:
        box(V((-31,y,zz)),(1.72,.94,.944),steel,.097)
finish("Riser manifolds")
rackway([(-159,-92),(-21,-92),(-21,-71),(59,-71),(107,-71),(107,4),(177,4),(177,90),(161,90)],6.27)
rackway([(45,34),(45,46),(95,46),(95,26),(157,26),(157,67),(160.5,67),(160.5,124),(38,124),(38,153)],6.58,5)
rackway([(-225,-128),(-225,-100),(-193,-100),(-193,-92),(-159,-92)],6.44,3)
rackway([(-191,-151),(-191,-116),(-149,-116),(-149,-92)],5.86,2)
rackway([(-152,-146),(-153,-152),(-104,-152),(-104,-92)],5.86,2)
rackway([(171,-34),(190,-34),(190,116),(180,116)],5.56,2)
# The thermal trunk crosses above the B15 pressure link. A raised return
# keeps the link clear of both haul routes instead of dipping into the road.
rackway([(-216,110),(-216,129),(-43.5,129)],10.646,3)
rackway([(-43.5,129),(-43.5,125.5),(36,125.5),(36,124)],7.21,3)
for x,y in [(-216,110),(-43.5,129)]:
    p=V((x,y,0))
    for j in (-1,0,1):
        q=p+X*j*.472
        round_bin(q,7.451,11.123,.193,tube if j else alu)
        for z in (8.682,9.624):
            round_bin(q,z,z+.184,.222,steel)
    for z in (7.588,10.974):
        box(p+z*Z,(1.84,1.749,.864),steel,.085)
finish("Rising thermal header")

section("23   /   Heat rejection")
for idx,(x,y,height,span,azimuth) in enumerate([(-227,-4,24,38,90),(-221,58,36,51,85),(-136,49,21,36,89),(-36.2,128,32,45,8),(78,-31,26,42,67),(176,65,36,49,68),(128,117,22,32,-14)]):
    p=V((x,y,0))
    rot=rotate(radians(azimuth))
    u=rot@X
    d=rot@Y
    q=p+Z*height
    for i in [-1,1]:
        a=p+u*i*span*.344
        box(a,(4.69,5.11,1.73),ceramic,.22,rot)
        lattice(a+Z*.79,a+Z*(height+.8),2.52,3.1,3.82,.168,steel)
        for j in [-1,1]:
            off=d*j*1.78
            axial(a+off,a+off+Z*height,.232,alu)
        chord(a+Z*1.1,a-u*i*span*.24+Z*(height*.34),.544,.458,steel)
    trays=11
    for row in range(2):
        b=q-Z*(row*height*.317)
        lattice(b-u*span*.5,b+u*span*.5,1.54,1.2,3,.094,alu,False)
        for j in range(trays):
            v=b+u*span*((j+.5)/trays-.5)+d*1.91
            box(v-Z*height*.145,(span/trays-.08,.16,height*.294),wrap if j%5 else mirror,0,rot)
            for i in [-1,1]:
                a=v+u*i*(span/trays*.48)
                axial(a,a-Z*height*.296,.078,alu,8)
            for k in range(9):
                a=v-Z*(k+.5)*height*.032+d*.094
                box(a,(span/trays-.08,.038,.058),alu,0,rot)
            axial(v,v-d*1.91,.122,steel,8)
    finish('Vane bay '+str(idx))
