"""North residential reserve. A load bearing vault covers two pressure drums.
The outlying isolation and food halls connect to B15 via a below-pipe crossing.
"""
section("71   /   D ring • habitation reserve")
ward_rng=random.Random(157601)
lithic=material('Reduced regolith facing',(.081,.073,.066),.049,.844,35)
grit=material('Kiln-cut aggregate',(.126,.114,.101),.033,.845,68)
shell_finish=material('Alumina cover cloth',(.52,.48,.406),.182,.632,91)
tank_seal=material('Aluminised radiation jacket',(.488,.463,.442),.849,.354,27)
oxblood=material('Fe oxide transfer enamel',(.319,.088,.024),.303,.492,53)
registry=[
    (-76.4,160.,8.4,10.6,2),(-76.4,267.5,20.9,16.82,1),
    (-76.4,309.2,13.,12.73,2),(12.,267.5,20.44,20.6,0),
    (72.5,267.5,14.44,12.4,1),(63.,331.8,19.91,15.4,2),
    (-2.4,328.5,16.42,12.8,1)]
sockets=[[] for item in registry]
sockets[0].append(-north_link)
bridge(V((-51,111,4.8))+north_link*10.38,
       V((-76.4,160,4.8))-north_link*7.28,2.105)
for i,j in [(0,1),(1,2),(1,3),(3,4),(4,5),(5,6),(6,3)]:
    a,b=[V((*registry[k][:2],4.8)) for k in (i,j)]
    direction=(b-a).normalized()
    sockets[i].append(direction)
    sockets[j].append(-direction)
    bridge(a+direction*(registry[i][2]-1.12),b-direction*(registry[j][2]-1.12),
           2.305 if i in (0,1) else 2.164)
for i,(x,y,r,h,style) in enumerate(registry):
    c=V((x,y,0))
    if i==0:
        pressure_hub(x,y,r,h,'D00',style,sockets[0])
        continue
    # The same pressure standard as the original campus, within independently
    # built radiation shields. No solid primitives across the room axes.
    round_bin(c,-.49,1.27,r+.54,lithic,56)
    round_bin(c,.94,1.55,r+.38,soil_binder,56)
    occupied(c,r,h,'D0'+str(i),style,sockets[i])
    for z,w,th,m in [(1.45,.34,.48,alu),(2.65,.16,.18,steel),(7.83,.29,.51,steel),
                     (8.42,.12,.31,alu),(h-.321,.553,.27,steel)]:
        axial(c+z*Z,c+(z+w)*Z,r+th,m,64,r-.12)
    for j in range(32):
        d=rotate(tau*j/32)@X
        if any((d-v).length*r<3.42 for v in sockets[i]):
            continue
        pos=c+d*(r+.14)
        box(pos+Z*(h*.5+.4),(.54,.251,h-.74),steel,0,axis_frame(d))
        if i in (1,2):
            continue
        side=Z.cross(d)
        if j%5==2:
            for sign in (-1,1):
                v=pos+.485*sign*side+d*.311
                axial(v,v+(h+.84)*Z,.158,alu if sign<0 else oxide,10)
                for z in (1.85,4.247,7.01,h-1.62):
                    axial(v+z*Z,v+(z+.126)*Z,.222,neutral,12)
        elif j%5!=0:
            q=pos+d*.315+Z*5.25
            box(q,(.412,.135*r,4.453),blue_grey if not j%3 else neutral,0,axis_frame(d))
            for sign in (-1,1):
                v=q+Z*sign*1.88
                box(v,(.52,.141*r,.137),alu,0,axis_frame(d))
        else:
            q=pos+d*.384+4.973*Z
            undulating_skin(q,side,Z,.148*r,4.417,.113,tank_seal if j%2 else woven_foil)
    finish('D0'+str(i)+' • pressure barrel')
scene["Transfer waypoints"]=json.dumps(traverses)

def lithic_block(quad,depth,m,bevel=.061):
    # Cast-face prism with an aggregate return and a bevel at the lifting face.
    mid=sum(quad,V())*.25
    n=(quad[1]-quad[0]).cross(quad[3]-quad[0]).normalized()
    front=[p+(mid-p).normalized()*bevel for p in quad]
    border=[p-n*bevel*.71 for p in quad]
    rear=[p-depth*n for p in quad]
    f=[(0,1,2,3),(11,10,9,8)]
    for k in range(4):
        j=(k+1)%4
        f.extend([(k,k+4,j+4,j),(k+4,k+8,j+8,j+4)])
    solid(front+border+rear,f,m)

section("72   /   D01 • twin shell biological reserve")
# Successive temporary ribs support courses until force closure at the ridge.
# The sintered granular raft is outside the pressure skins and continues
# through the narrow shoulders between the vertical service cassettes.
rib_x=-76.4
sill_y=240.71
end_y=333.41
rib_profile=[(50.16,-.974),(48.24,10.86),(47.19,15.16),(45.23,27.23),
             (43.11,34.68),(38.64,43.79),(31.22,51.38),(20.65,57.6),
             (10.14,60.07),(5.19,60.85)]
block_stock=[grit,grit,soil_binder,soil_binder,grit,lithic]
for sign in (-1,1):
    e=sign*X
    for row,((w,z),(w2,z2)) in enumerate(zip(rib_profile,rib_profile[1:])):
        n=math.ceil(math.hypot(z2-z,w-w2)/1.881)
        for band in range(n):
            t0,t1=band/n,(band+1)/n
            lo=V((rib_x+sign*(w+(w2-w)*t0),0,z+(z2-z)*t0))
            hi=V((rib_x+sign*(w+(w2-w)*t1),0,z+(z2-z)*t1))
            v=hi-lo
            out=Y.cross(v).normalized()*sign
            # Overhead service duct crosses to D03 through an actual slot.
            runs=[(sill_y,263.81),(271.19,end_y)] if z<10 and sign>0 else [(sill_y,end_y)]
            for left,right in runs:
                divisions=round((right-left)/4.75)
                edges=[left]+[left+(i+.451*(band%2)-.228)*(right-left)/divisions+
                              ward_rng.uniform(-.258,.273) for i in range(1,divisions)]+[right]
                skin=[lo+Y*left,lo+Y*right,hi+Y*right,hi+Y*left][::sign]
                lithic_block([q-out*.215 for q in skin],1.008,lithic,.011)
                for i,(a,b) in enumerate(zip(edges,edges[1:])):
                    dy=ward_rng.uniform(.017,.042)
                    off=out*(ward_rng.uniform(-.067,.075)-.057*(band%2))
                    q=[lo+Y*(a+dy)+v*.007,lo+Y*(b-dy)+v*.007,
                       hi+Y*(b-dy)-v*.007,hi+Y*(a+dy)-v*.007][::sign]
                    stock=block_stock if row not in (2,7) else [light_course,light_course,soil_binder,grit]
                    lithic_block([p+off for p in q],.63,ward_rng.choice(stock),.099)
                    if (i+band+row)%5==1:
                        p=(q[0]+q[2])*.5+off
                        for end in (-1,1):
                            bolt=p+Y*.81*end
                            axial(bolt-out*.06,bolt+out*.086,.109,steel,8)
    for j in range(9):
        # Cast ribs run down to buttress feet. Service doors and pressure
        # penetrations remain open between ribs three and four.
        y=242.15+j*11.21-(2.78 if j==2 else 0)
        width=1.326 if j in (0,4,8) else .722
        st=[V((rib_x+sign*w,y,z)) for w,z in rib_profile]
        for idx,(p,q) in enumerate(zip(st,st[1:])):
            v=(q-p).normalized()
            out=Y.cross(v).normalized()*sign
            for offset,size,m in [(.02,width,course),(.526,width*.885,light_course)]:
                a=p+out*offset-v*.13
                b=q+out*offset+v*.13
                # Maintain a rectangular rather than a round cast profile.
                mat=Matrix((Y*sign,v,out)).transposed()
                box((a+b)*.5,(size,(b-a).length,.618),m,0,mat)
            if idx in (3,6):
                for t in (-1,1):
                    at=p.lerp(q,.7)+.826*out+t*.38*Y
                    axial(at-.13*out,at+.219*out,.178,steel,8)
        leg=V((rib_x+sign*54.468,y,-.49))
        box(leg+Z*1.022,(6.28,4.65,3.39),lithic)
        box(leg+Z*2.68,(5.432,4.021,.814),soil_binder)
        q=st[2]+e*.065
        chord(leg+Z*2,q,2.742,2.392,grit)
        chord(leg+Z*2.846+e*1.014,q-.775*Z+e*1.457,1.82,1.493,light_course)
        if j in (0,3,5,8):
            p=leg+3.11*Z+1.476*e
            box(p,(1.916,3.281,.347),steel)
            for k in range(3):
                v=p+Y*(k-1)*.902
                axial(v,v+.422*Z,.194,alu,8)
        spoil(leg+.36*Z,3.196,1.427,2.413,0 if sign>0 else pi)
    finish('D01 printed springing • '+('east' if sign>0 else 'west'))
# A short ridge keystone, reversible service hoists and a boxed heat trunk.
box((rib_x,(sill_y+end_y)/2,59.997),(10.98,end_y-sill_y,1.632),lithic)
for j in range(17):
    q=V((rib_x,sill_y+2.713+j*5.446,60.64))
    box(q,(10.58,5.396,.933),ward_rng.choice([neutral,soil_binder,light_course]))
    for s in (-1,1):
        box(q+s*3.684*X+Z*.664,(.422,5.468,.44),steel)
        v=q+s*3.684*X+Z*.943
        box(v,(.491,5.468,.12),alu)
    if j in (1,2,10,11,15):
        box(q+Z*1.678,(4.232,5.261,2.512),structure)
        for k in (-1,0,1):
            box(q+Z*3.08+X*1.342*k,(1.301,5.05,.302),neutral if j!=11 else tank_seal)
            for s in (-1,1):
                t=q+Z*1.743+X*2.143*s+Y*1.674*k
                box(t,(.113,1.134,1.567),steel)
                for h in range(5):
                    box(t+X*s*.078+Z*.218*(h-2),(.094,.954,.072),alu)
    else:
        for k in (-2,-1,0,1,2):
            p=q+1.019*k*X+Z*1.107
            axial(p-Y*2.735,p+Y*2.735,.37 if k else .481,alu if k%2 else tube,16)
            axial(p+Y*1.562,p+Y*1.763,.456 if k else .523,dark,16)
    if j%4==1:
        for k in (-1,1):
            p=q+X*3.628*k
            box(p+Z*3.317,(.638,.647,4.631),cadmium)
            chord(p+1.004*Z+Y*1.643,p+Z*4.65,.367,.313,steel)
        box(q+Z*5.42,(7.847,1.08,.671),cadmium)
        box(q+Z*5.67,(7.916,1.135,.169),alu)
        box(q+Z*4.785,(1.927,1.541,.835),steel)
finish("D01 ridge closing course and lifting gear")

for front in (True,False):
    n=-Y if front else Y
    side=Z.cross(n)
    R=axis_frame(side)
    datum=V((rib_x,sill_y+3.421 if front else end_y-3.34,0))
    # Retaining plates are narrower than the ribs. The recessed end of
    # the high bay carries its own undercut pressure spools and shutters.
    for row,((w,z),(wr,zt)) in enumerate(zip(rib_profile,rib_profile[1:])):
        segments=math.ceil((zt-z)/2.525)
        for k in range(segments):
            a=k/segments
            b=(k+1)/segments
            w0=w+(wr-w)*a
            w1=w+(wr-w)*b
            z0=z+(zt-z)*a
            z1=z+(zt-z)*b
            if front and row==0:
                gap=4.455
            else:
                gap=0
            for sign in (-1,1):
                runs=max(1,round((w0-gap)/5.13))
                for j in range(runs):
                    left=j/runs
                    right=(j+1)/runs
                    quad=[datum+(gap+(width-gap)*t)*side*sign+base*Z
                          for t,base,width in ((left,z0,w0),(right,z0,w0),(right,z1,w1),(left,z1,w1))]
                    reverse=quad[::sign]
                    if 2<=row<=4:
                        m=structure
                        lift=-.72
                    else:
                        m=ward_rng.choice(block_stock if row<6 else [light_course,soil_binder,neutral])
                        lift=ward_rng.uniform(-.07,.086)
                    lithic_block([p+n*lift for p in reverse],1.73,m,.106)
        if row in (0,1,3,5,7):
            p=datum+zt*Z+n*.487
            box(p,(2*wr,2.873,.811),grit if row!=3 else steel,0,R)
            box(p+n*1.39+Z*.069,(2*wr+.383,.358,.448),neutral,0,R)
            if row in (1,3,5):
                deckrail(p-(wr-.85)*side+n*1.217+Z*.356,p+(wr-.85)*side+n*1.217+Z*.356,1.16,steel)
    # Thermal shutters sit well forward of the actual small-diameter ports.
    for j in range(-4,5):
        x=8.874*j
        q=datum+x*side
        a=q+Z*21.243
        axial(a-2.34*n,a+1.282*n,4.226,neutral if j%3 else tank_seal,36)
        axial(a+1.241*n,a+1.648*n,3.927,steel,40)
        axial(a+1.568*n,a+1.911*n,3.604,alu,40)
        axial(a+1.874*n,a+2.123*n,3.189,structure if j%4 else blue_grey,40)
        for k in range(12):
            ray=side*cos(k*pi/6)+Z*sin(k*pi/6)
            axial(a+1.866*n+ray*3.373,a+2.047*n+ray*3.373,.103,alu,8)
        if front and j in (-3,-2,-1,0,2,3):
            for t in (-1,0,1):
                c=a+2.131*n+1.53*t*side+.28*Z
                box(c,(1.342,.271,1.746),neutral,0,R)
                box(c+n*.116,(1.107,.143,1.451),glass,0,R)
            box(a+n*2.668+Z*1.286,(5.069,1.819,.234),alu,0,R)
            for t in (-1,1):
                box(a+2.508*t*side+n*2.47+.11*Z,(.148,1.363,2.371),steel,0,R)
        else:
            undulating_skin(a+n*2.208,side,Z,4.558,4.579,.194,woven_foil if j in (-4,1,4) else tank_seal)
        p=q+31.071*Z+n*.449
        box(p,(8.572,2.425,6.457),blue_grey if j%3==1 else shell_finish,0,R)
        if j in (-3,-2,1,2,3):
            p+=n*1.36
            for i in range(3):
                v=p+side*2.674*(i-1)
                box(v,(2.625,.49,5.16),structure,0,R)
                for k in range(11):
                    box(v+n*.37+Z*(k-5)*.406,(2.311,.422,.128),alu if i!=1 else steel,0,R)
        else:
            undulating_skin(p+1.32*n,side,Z,7.6,5.72,.227,tank_seal)
        if j<4:
            p=q+side*4.433+1.281*n
            for t in (-1,1):
                a=p+side*.231*t+Z*14.86
                axial(a,a+19.69*Z,.179,alu if t>0 else oxide,12)
                for z in (3.44,11.461,15.316):
                    axial(a+z*Z,a+(z+.29)*Z,.211,dark,12)
        # Retaining wall buttress, its two-part plinth and ejecta fill.
        if j and (not front or abs(j)>1):
            off=side*.179*ward_rng.uniform(-1,1)
            q+=3.81*n+off
            box(q+.775*Z,(3.334,4.67,2.518),course,0,R)
            chord(q+1.898*n+Z,q-n*3.16+Z*11.671,2.2,2.51,grit)
            chord(q+2.117*n+Z,q-n*1.914+Z*10.8,1.2,1.461,light_course)
            spoil(q+.26*Z,2.325,1.238,1.735,-pi/2 if front else pi/2)
    for stripe in (-1,1):
        end=datum+side*stripe*41.26+Z*36.33
        base=datum+side*stripe*16.826+Z*55.382
        chord(end+.461*n,base+.461*n,.788,.961,neutral)
    if front:
        box(datum+Z*12.905+n*1.665,(15.063,1.836,3.72),oxblood)
        mark(datum+Z*12.905+n*2.593,'D01',2.869,chalk)
        for t in (-1,1):
            p=datum+4.537*t*X
            box(p+n*1.152+Z*4.983,(1.417,3.512,12.12),grit)
            box(p+n*2.755+Z*5.02,(.732,.512,9.487),alu)
        # The flexible collar closes around the raised transfer tube.
        a=datum+n*1.78+Z*5.16
        axial(a-2.536*n,a+1.41*n,4.85,structure,48,3.113)
        axial(a+1.36*n,a+1.604*n,4.441,alu,48,3.118)
        for i in range(4):
            q=a+n*(1.697+.32*i)
            axial(q-.111*n,q+.12*n,3.435,steel,48,3.116)
    finish('D01 south task end' if front else 'D02 north task end')
# Continuous biological reserve hall. The shield bears on inset ribs, while
# clean and return lines run in pairs to each sealed drum below the work decks.
for x in (-107.8,-44.98):
    for y in (252.,282.1,316.1):
        p=V((x,y,0))
        box(p,(5.13,5.234,3.6),grit)
        box(p+18.533*Z,(1.79,2.014,34.49),steel)
        for z in (3.13,14.6,24.2,35.74):
            box(p+z*Z,(2.415,2.487,.799),alu)
        chord(p+29*Z,p+43*Z+math.copysign(5.77,x-rib_x)*X,1.81,1.237,steel)
    for z in (10.96,18.57,28.47):
        p=V((x,285.186,z))
        box(p,(4.539,83.4,.53),steel)
        for s in (-1,1):
            deckrail(p+s*X*2.094-41.628*Y+.271*Z,p+s*X*2.094+41.628*Y+.271*Z)
    for k,m in enumerate([steel,tube,alu,blue_grey,alu]):
        q=V((x+math.copysign(3.97,x-rib_x),244.961,13.551+k*.831))
        axial(q,q+84.483*Y,.324,m,12)
        for y in range(1,85,6):
            axial(q+(y-.097)*Y,q+(y+.094)*Y,.38,structure,12)
for y in (251.,275.25,300.,319.4):
    box((rib_x,y,35.7),(64.6,1.53,1.819),steel)
    for k in range(8):
        x=rib_x+(k-3.5)*7.091
        a=V((x,y,35.7))
        box(a+Z*9,(1.274,.874,18.672-abs(k-3.5)*1.107),alu)
        if k%2:
            ceiling_light(a-1.576*Z,1858,4.597)
            box(a-1.226*Z,(2.613,1.677,.421),strip)
for x in (-94.06,-82.23,-70.413,-58.68):
    p=V((x,248.5,25.246))
    axial(p,p+Y*74.88,5.39,wrap,48)
    for j in range(22):
        a=p+3.519*j*Y
        axial(a-Y*.148,a+Y*.173,5.51,steel if j%5 else cadmium,48)
        if j%4==0:
            for s in (-1,1):
                v=a+s*3.64*X
                chord(v+3.885*Z,v+Z*10.391,.591,.616,steel)
finish('Paired process drums and upper galleries')

section('73   /   Eastern terraces • isolation and water recovery')
# High albedo cellular jacket around the return water reserve. End-on views
# reveal an insulated drum at the centre of the circular ballast terrace.
p=V((12,267.5,0))
for z,w,r,r2,m in [(19.9,1.61,21.3,23.43,steel),(21.51,3.16,23.43,21.924,neutral),
                   (24.67,4.41,21.924,16.54,grit),(29.08,.97,16.54,16.457,alu),
                   (30.05,1.44,16.457,14.22,steel)]:
    taper(p+z*Z,r,r2,w,m,72)
for k in range(4):
    shield_ring(p,23.5-1.391*k,24.132+1.331*k,3.494,
                .5*(k%2),1.391,42-2*k,[light_course,soil_binder,neutral,light_course])
round_bin(p,30.907,31.774,15.342,grit,64)
round_bin(p,31.769,33.172,11.784,structure,64)
for k in range(13):
    a=k*tau/13+.13
    n=rotate(a)@X
    side=Z.cross(n)
    q=p+n*21.098
    box(q+Z*16.796,(1.683,8.04,6.922),blue_grey if k%4==1 else neutral,0,axis_frame(n))
    for s in (-1,1):
        at=q+s*side*3.441
        box(at+Z*16.797,(2.174,.247,7.423),alu,0,axis_frame(n))
        if not any((n-d).length*21<7 for d in sockets[3]):
            bottom=at+n*4.667
            box(bottom+.779*Z,(3.651,2.679,2.621),soil_binder,0,axis_frame(n))
            chord(bottom+Z*1.33,at+Z*14.92,1.484,1.541,grit)
            chord(bottom+Z*1.33+n*.819,at+Z*14.92+n*.663,.873,.765,light_course)
    if k in (0,3,6,8,9):
        undulating_skin(q+n*.91+Z*16.673,side,Z,6.442,5.583,.133,tank_seal if k%2 else woven_foil)
    else:
        for i in (-1,0,1):
            t=q+n*.971+2.104*i*side+Z*16.142
            box(t,(.51,1.97,2.83),structure,0,axis_frame(n))
            box(t+n*.234,(.13,1.614,2.472),glass,0,axis_frame(n))
            box(t+n*.633+1.635*Z,(1.963,2.088,.138),alu,0,axis_frame(n))
    v=p+n*8.994
    round_bin(v,32.273,39.1 if k%3 else 37.725,1.911,tank_seal if k%3 else shell_finish,28)
    for z in (33.496,36.016,37.672):
        round_bin(v,z,z+.202,1.992,steel,28)
    t=v+Z*(39.05 if k%3 else 37.68)
    taper(t,1.828,.21,1.041,alu,28)
    chord(t+1.039*Z,p+n*3.963+Z*40.72,.268,.363,steel)
round_bin(p,31.66,42.994,5.11,neutral,40)
for z in (33.149,38.55,42.104):
    round_bin(p,z,z+.491,5.223,alu,40)
round_bin(p,42.89,43.63,4.313,structure,40)
lightning(p+43.52*Z,8.832)
finish('D03 • recovery terrace')

# Sled-borne covers. Two independently rolling halves protect each exchange
# head; guide rails are carried by pilasters and stop at both lifting lugs.
for idx,heading,extra,skin,label in [(4,0,8.93,neutral,'D04'),(5,.231,11.47,grit,'D05'),
                                     (6,-.271,9.65,light_course,'D06')]:
    x,y,r,h,style=registry[idx]
    R=rotate(heading)
    u,v=R@X,R@Y
    c=V((x,y,0))
    half=r*.821
    round_bin(c,h-.33,h+.914,r+.765,steel,56)
    round_bin(c,h+.81,h+1.33,r+.74,lithic,56)
    for side in (-1,1):
        for offset in (-.72,.72):
            q=c+side*half*u+offset*half*v
            box(q+Z*(h*1.064),(2.411,2.682,2.641),grit,0,R)
            if not any((q-c).normalized().dot(d)>.923 for d in sockets[idx]):
                a=q+(q-c).normalized()*2.063
                box(a+Z*.611,(3.924,4.051,2.827),lithic,0,R)
                chord(a+Z*1.65,q+Z*(h+.467),2.38,2.327,light_course)
        q=c+side*half*u
        box(q+Z*(h+1.532),(1.621,half*2.31,.791),structure,0,R)
        box(q+Z*(h+1.982),(.764,half*2.42,.211),alu,0,R)
        for j in range(6):
            start=q+v*half*((j-3)/3)
            end=start+v*(half/3-.044)
            crown=extra*(.945+ward_rng.uniform(-.018,.012))
            profile=[(0,1.918),(.23,crown*.72),(.54,crown*.919),(.97,crown)]
            for k,((s,z),(s2,z2)) in enumerate(zip(profile,profile[1:])):
                a=-s*half*u*side+(z+h)*Z
                b=-s2*half*u*side+(z2+h)*Z
                mat=ward_rng.choice([skin,skin,soil_binder,light_course]) if idx!=4 else tank_seal
                lithic_block([start+a,end+a,end+b,start+b][::side],1.411,mat,.122)
                chord(start+a,start+b,.361,.536,neutral if idx!=4 else steel)
                if j in (0,5):
                    p=start if j==0 else end
                    base=p+Z*(h+.676)
                    f=[base+u*half*(-s)*side,base+u*half*(-s2)*side,p+b,p+a]
                    lithic_block(f[::side*(1 if j==5 else -1)],.697,structure if idx==4 else grit)
        # A central thermally insulated break closes the longitudinal joint.
        box(c+side*half*.026*u+(extra*.936+h)*Z,(.919,half*2.06,1.219),steel,0,R)
        for sign in (-1,1):
            p=q+v*sign*half*1.089
            box(p+(h+2.094)*Z,(1.738,1.436,1.479),cadmium,0,R)
    for k in range(8):
        p=c-v*half*1.029+(k-3.5)*u*half*.157+Z*(h+extra*.457)
        box(p,(half*.147,1.167,extra*.518),blue_grey if idx==4 else shell_finish,0,R)
        if k in (0,4,7):
            for j in range(6):
                box(p-v*.622+Z*extra*(j-2.5)*.066,(half*.128,.212,.129),steel,0,R)
        else:
            box(p-v*.598,(half*.119,.151,extra*.288),glass,0,R)
    finish(label+' • dry exchange canopy')
