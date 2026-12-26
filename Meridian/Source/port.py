"""Northern vehicle overhaul and pressurised logistics apron. Shares the vehicle geometry and shader primitives."""
import math
rng=random.Random(77931)
beacon=finish("Dull amber approach lamp",(.99,.332,.023),.15,.3,glow=168)
paint=finish("Ceramic anticlot paint",(.373,.342,.271),.14,.62,.74)
wirecoat=finish("Heat shield enamel",(.174,.188,.188),.38,.54,.68)
pad_ash=finish("Dust-packed outer lanes",(.097,.094,.087),.01,.936,.6)
charcoal=finish("Excavated rim rock",(.068,.066,.062),0,.935,.6)
redoxide=finish("Gantry oxide identification",(.341,.069,.026),.17,.534,.71)

# Reworked soil on the embankments. Separate boulders interrupt the
# silhouette and successive bump scales survive grazing views.
berm=finish("Rammed aggregate",(.123,.116,.11),0,.931)
g=berm.node_tree
xyz=g.nodes.new("ShaderNodeNewGeometry")
xyz.location=(-1180,75)
bs=g.nodes["Principled BSDF"]
normal=None
for i,(frequency,amplitude) in enumerate(((1.57,.154),(13.25,.023),(114,.002))):
    tex=g.nodes.new("ShaderNodeTexNoise")
    tex.location=(-965,311-i*371)
    tex.inputs["Scale"].default_value=frequency
    tex.inputs["Detail"].default_value=5.18
    tex.inputs["Roughness"].default_value=.717
    g.links.new(xyz.outputs["Position"],tex.inputs[0])
    bump=g.nodes.new("ShaderNodeBump")
    bump.location=(-782+188*i,-435-171*i)
    bump.inputs["Strength"].default_value=.658
    bump.inputs["Distance"].default_value=amplitude
    g.links.new(tex.outputs[0],bump.inputs["Height"])
    if normal:
        g.links.new(normal,bump.inputs["Normal"])
    normal=bump.outputs[0]
    if i==0:
        ramp=g.nodes.new("ShaderNodeValToRGB")
        ramp.location=(-454,423)
        for e,p,c in zip(ramp.color_ramp.elements,[.348,.669],[(.044,.041,.041,1),(.183,.17,.157,1)]):
            e.position=p
            e.color=c
        g.links.new(tex.outputs[0],ramp.inputs[0])
        g.links.new(ramp.outputs[0],bs.inputs["Base Color"])
g.links.new(normal,bs.inputs["Normal"])

# The removable mats have thermal expansion gaps. The wheel lanes are
# worn into the raised tops, while fines collect around the tie-downs.
mat_rng=random.Random(419935)
def road_mat(a,centre,lane,row,stand,material):
    nx,ny=43,15
    across=2.748
    half=.924
    h=.102+mat_rng.uniform(-.0034,.0029)
    tilt=mat_rng.uniform(-.0021,.0023)
    wear=mat_rng.uniform(.39,1.04)
    points=[]
    faces=[]
    lane_x=2.717+.127*sin(centre.y*.331)
    for j in range(ny+1):
        v=2*j/ny-1
        for i in range(nx+1):
            u=2*i/nx-1
            corner=abs(u)>.991 and abs(v)>.991
            edge=i in (0,nx) or j in (0,ny)
            x=u*(across-(.028 if corner else 0))
            y=v*(half-(.036 if corner else 0))
            world=centre+X*x+Y*y
            groove=abs(abs(world.x)-lane_x)
            load=exp(-((groove-1.062)/.228)**2)*wear
            nick=mat_rng.random()**12 if edge else 0
            z=h-.008*load+tilt*u+.0023*cos(3*u+v*.72+row*.13)
            z+=mat_rng.uniform(-.001,.001)-.019*nick
            if edge:
                x-=u*(.011+.018*nick)
                y-=v*(.012+.029*nick)
            points.append(centre+X*x+Y*y+Z*z)
            if i and j:
                k=len(points)-1
                faces.append((k-nx-2,k-nx-1,k,k-1))
    perimeter=[*range(nx),*(nx+j*(nx+1) for j in range(ny)),
               *(len(points)-1-i for i in range(nx)),*((ny-j)*(nx+1) for j in range(ny))]
    for ring in range(2):
        after=[]
        for k in perimeter:
            point=points[k].copy()
            if ring==0:
                q=point-centre
                side=V((q.x if abs(q.x)>across-.065 else 0,q.y if abs(q.y)>half-.081 else 0,0)).normalized()
                point+=side*.009-Z*.016
            else:
                point.z=-.086
            after.append(len(points))
            points.append(point)
        for j,k in enumerate(perimeter):
            faces.append((perimeter[j-1],after[j-1],after[j],k))
        perimeter=after
    a.add(points,faces,material)
    for side in (-1,1):
        for sign in (-1,1):
            q=centre+side*X*2.529+sign*.722*Y+Z*(h+side*tilt+.0046)
            a.tube(q-.009*Z,q+.001*Z,.081,charcoal,14)
            a.tube(q,q+.004*Z,.054,steel_blue,14)
            a.tube(q+.003*Z,q+.007*Z,.034,titanium,6,phase=mat_rng.random())
            a.tube(q+.007*Z,q+.008*Z,.012,gasket,6)
        if row!=10:
            # Paired dog latches in two different stages of replacement.
            q=centre+X*side*1.876-Y*.902+Z*(h+tilt*side)
            a.box(q,(.319,.161,.014),steel_blue,.004)
            a.box(q+.008*Z,(.183,.101,.019),titanium if (stand+row)%4 else brass,.005)
            for j in (-1,1):
                r=q+X*j*.129
                a.tube(r,r+.013*Z,.013,alu,6)
    if row%2:
        for j in range(12):
            if mat_rng.random()<.161:
                continue
            q=centre+lane*2.273*X+(j-5.5)*Y*.101+Z*(h+.0037+tilt*lane)
            a.box(q,(mat_rng.uniform(.092,.142),.103,.006),paint,0)
    # Shallow tooling scratches and grooves, nearly tangential to the turn.
    for i in range(19):
        x=mat_rng.uniform(-2.496,2.496)
        y=mat_rng.uniform(-.697,.697)
        angle=mat_rng.uniform(-.316,.46)
        length=mat_rng.uniform(.041,min(.674,.862-y))
        depth=mat_rng.uniform(.003,.011)
        q=centre+X*x+Y*y+Z*(h+.0025+tilt*x/across)
        trace=Y*length+X*angle*length
        a.add([q-X*depth,q+X*depth,q+trace+X*.002,q+trace-X*.004],[(0,1,2,3)],
              pad_ash if i%4 else charcoal)

# These are ground workshops. All powered landings occur at the south port.
for idx,(x,carried) in enumerate([(0,"Consolidation"),(79,"Lander service"),(158,"Rigging")]):
    layer=collection("P"+str(idx+1)+"   /   "+carried)
    origin=group("Northern Logistics   /   stand "+str(idx+1),(x,190,0))
    basalt=paver.copy()
    basalt.name="P"+str(idx+1)+"   /   swept basalt"
    for tex in basalt.node_tree.nodes:
        if tex.type=='TEX_COORD':
            tex.object=origin
    dat=basalt.node_tree.nodes["Service datum"]
    dat.inputs[1].default_value=((-1 if idx==2 else 1)/56,1/72,0)
    dat.inputs[2].default_value=(.5+(.018,0,-.023)[idx],.5+8/72,0)
    marks=basalt.node_tree.nodes["Offload tracks"]
    marks.image=bpy.data.images.load(str(Path(__file__).parent/'maps'/'service_P02.png'),check_existing=True)
    marks.image.colorspace_settings.name='Non-Color'
    if idx==2:
        # This working yard has no radial thruster wash. Vary the burnished
        # basalt by ground position, across the continuous rectangles.
        tree=basalt.node_tree
        link=tree.links.new
        coords=dat.inputs[0].links[0].from_socket
        wash=next(n for n in tree.nodes if n.type=='TEX_NOISE' and abs(n.inputs['Scale'].default_value-28)<.01)
        link(coords,wash.inputs['Vector'])
        wash.inputs['Scale'].default_value=.289
        wash.inputs['Roughness'].default_value=.72
        wear=tree.nodes.new('ShaderNodeTexNoise')
        wear.location=(1028,1733)
        wear.inputs['Scale'].default_value=.146
        wear.inputs['Detail'].default_value=6.15
        wear.inputs['Roughness'].default_value=.747
        wear.inputs['Distortion'].default_value=.31
        link(coords,wear.inputs['Vector'])
        cover=tree.nodes.new('ShaderNodeMapRange')
        cover.location=(1328,1783)
        cover.inputs[1].default_value=.278
        cover.inputs[2].default_value=.74
        cover.inputs[3].default_value=.046
        cover.inputs[4].default_value=.453
        link(wear.outputs['Fac'],cover.inputs[0])
        dust=tree.nodes.new('ShaderNodeMixRGB')
        dust.location=(1650,1270)
        surface_input=tree.nodes['Principled BSDF'].inputs['Base Color']
        link(cover.outputs[0],dust.inputs[0])
        link(surface_input.links[0].from_socket,dust.inputs[1])
        dust.inputs[2].default_value=(.134,.124,.112,1)
        link(dust.outputs[0],surface_input)
    a=Part()
    # Three adjoining aprons with asymmetric loading bays. Open expansion
    # slots and dusty turnouts serve the existing heavy transporter axles.
    first,last=[(-28,39.5),(-39.5,39.5),(-39.5,31.75)][idx]
    north=[16.6,28.7,21.3][idx]
    pitch=(north+22.856)/[7,9,8][idx]
    rows=[7,9,8][idx]
    for j in range(rows):
        y=-22.856+pitch*(j+.5)
        start=first + (5.2 if idx==0 and j in (0,1,6) else 0)
        width=last-start - (12.1 if idx==2 and j==7 else 0)
        count=round(width/6.42)
        dx=width/count
        a.box((start+.5*width,y,-.098),(width,pitch,.252),pad_ash)
        for k in range(count):
            p=V((start+(k+.5)*dx,y,.052))
            a.box(p,(dx-.046,pitch-.044,.063),basalt)
            for sign in (-1,1):
                q=p+X*(dx*.5-.228)*sign-.29*pitch*Y
                if abs(q.x)>7.71 and (j+k)%3:
                    a.box(q+Z*.034,(.223,.317,.017),graphite)
                    a.tube(q+Z*.042,q+Z*.083,.064,steel_blue,8)
            if abs(p.x)>9 and (k*7+idx+j*3)%5==1:
                for h in (-1,1):
                    a.box(p+Y*(pitch*.348)*h+.036*Z,(dx*.693,.057,.009),paint)
    mark(("N1  /  RECEIVING","N2  /  SERVICE","N3  /  RIGGING")[idx],(-5.841,-20.65,.095),Z,.52,paint,Y)
    # Road mats with breaks for differential thermal expansion
    for j in range(11):
        y=-23.77-j*1.874
        for lane in (-1,1):
            q=Y*y+X*lane*2.763
            road_mat(a,q,lane,j,idx,basalt)
    for side in (-1,1):
        points,faces=[],[]
        for j in range(159):
            y=-23.42-j*.132
            drift=sin(y*.748+idx*2.993)+.61*sin(y*1.681+side*1.715)
            width=.397+.291*drift+mat_rng.uniform(-.089,.061)
            # The tractor crosses the shoulder at the two southern turnouts.
            traffic=min(1,max(0,(y+36.11)/4.11))
            h=(.068+.036*drift+mat_rng.uniform(-.036,.047))*(.174+.826*traffic)
            for i,(x,z) in enumerate([(5.491-width,.088),(5.507-width*.494,.103+h*.442),
                                      (5.642,.117+h),(5.994,.081+h*.839),(6.31,.041+h*.482),(6.76,-.079)]):
                points.append(V(((x+mat_rng.uniform(-.03,.03))*side,y,z)))
                if i and j:
                    k=len(points)-1
                    face=(k-7,k-6,k,k-1)
                    faces.append(face if side<0 else face[::-1])
            if mat_rng.random()<.314:
                p=V(((5.677+mat_rng.uniform(-.197,.142))*side,y,h+.106))
                r=mat_rng.uniform(.014,.089)*(.241+.759*traffic)
                a.box(p,(r*1.56,r*.736,r),charcoal,0,Matrix.Rotation(j*.496,3,'Z'))
        a.add(points,faces,berm,True)
    a.build("01   /   Heat affected paving · interrupted wheel lanes")
    # Field covers shield the supply loops routed along the service rail.
    a=Part()
    for k in range(4):
        q=V((first+6.3+k*3.02,north-2.92,.085))
        a.box(q+Z*.182,(2.733,2.535,.386),graphite,.048)
        a.box(q+Z*.39,(2.749,2.618,.091),alu,.011)
        for side in (-1,1):
            a.box(q+X*.936*side+.482*Z,(.071,2.226,.109),orange)
    a.build("02   /   Rail bond spares")
    # Rail bogies and triangulated double-girder portal. The hoist is
    # parked to the left of the access lane, behind a hinged cargo gate.
    if idx in (1,2):
        a=Part()
        y=-20.47 if idx==1 else 11.43
        span=17.35 if idx==1 else 14.4
        height=16.07 if idx==1 else 12.72
        top=height+2.793
        for sign in (-1,1):
            xleg=span*sign
            start=-25.2 if idx==1 else -19.24
            for h,w,d,mat in [(.059,.621,.191,graphite),(.194,.166,.117,titanium),(.269,.249,.046,alu)]:
                p=V((xleg,(start+17.456)/2,h))
                a.box(p,(w,17.456-start,d),mat,.015)
            for yy in range(int(start),18):
                for side in (-1,1):
                    a.box((xleg+side*.242,yy,.159),(.103,.139,.056),alu)
            for side in (-1,1):
                q=V((xleg,y+side*2.944,.447))
                a.box(q+Z*.192,(1.055,2.833,.382),wirecoat,.051)
                a.box(q+.52*Z,(.936,2.641,.362),paint,.038)
                for dx in (-.78,0,.78):
                    p=q+dx*Y
                    a.tube(p-.56*X,p+.56*X,.209,graphite,16)
                    a.tube(p-.576*X,p+.576*X,.151,titanium,16)
                    a.tube(p-.587*X,p+.587*X,.067,redoxide,12)
                a.box(q+.41*Z-.29*Y,(1.09,.221,.782),redoxide,.047)
                pivot=q+.775*Z
                cap=V((xleg,y+side*1.326,height))
                for orientation in [-1,1]:
                    u=pivot+X*orientation*.371
                    v=cap+X*orientation*.487
                    a.bar(u,v,.202,.238,paint,.02)
                    for j in range(14):
                        mid=u.lerp(v,j/14)
                        other=u.lerp(v,(j+1)/14)
                        a.bar(mid,other-X*orientation*(.742+.232*(j+1)/14),.089,.089,alu,.01)
                for k in range(4):
                    p=pivot.lerp(cap,.075+.215*k)
                    a.box(p,(1.233,.407,.192),steel_blue,.022)
            for j in range(8):
                z=1.39+(height-1.39)*j/8
                width=2.94-1.614*j/8
                c=V((xleg,y,z))
                a.bar(c-width*Y,c+width*Y,.123,.13,alu)
                a.bar(c+width*(-1)**j*Y,c-(width-.2)*(-1)**j*Y+(height-1.39)/8*Z,.104,.104,wirecoat)
            a.box((xleg,y,height-.341),(2.21,4.062,.719),wirecoat,.066)
            a.box((xleg,y,height+.081),(2.496,3.922,.207),paint,.028)
            # Local control rack and climb ladder, with a cage above 3 m.
            q=V((xleg+sign*1.4,y,1.259))
            a.box(q,(2.177,4.863,.31),titanium,.024)
            hardcase(a,q+1.213*Z,(1.255,2.662,2.103),ivory)
            for k in range(2):
                p=q+X*(sign*.644)+Y*(k-.5)*1.23+.83*Z
                a.box(p,(.044,1.057,.746),graphite)
                for n in range(9):
                    a.box(p+(n-4)*.072*Z+sign*X*.032,(.027,.907,.022),alu)
            for h in [1.617,3.77,height-.477]:
                a.bar((xleg,y,h),(xleg-sign*.982,y,h),.238,.167,alu)
                a.bar((xleg,y-2.754,h),(xleg,y+2.754,h),.189,.19,paint)
            for side in (-1,1):
                a.tube((xleg-sign*.893,y+side*.279,1.09),(xleg-sign*.893,y+side*.279,height+.62),.031,alu,8)
            for n in range(int((height-.32)/.333)):
                p=V((xleg-sign*.893,y,1.274+n*.333))
                a.tube(p-.288*Y,p+.288*Y,.026,alu,6)
            for h in range(4,int(height)):
                p=V((xleg-sign*.905,y,h))
                a.cable([p-X*sign*.444*sin(k*pi/9)+Y*.452*cos(k*pi/9) for k in range(10)],.018,alu,5)
                for side in (-1,1):
                    a.tube(p+.457*side*Y,p+.272*side*Y,.024,alu,6)
        for side in (-1,1):
            a.box((0,y+side*1.325,height+.166),(span*2+2.565,.46,.529),paint,.047)
            a.box((0,y+side*1.325,top),(span*2+2.565,.339,.354),wirecoat,.022)
            a.box((0,y+side*1.325,top+.218),(span*2+2.565,.169,.123),alu,.017)
            for j in range(14):
                p=V((-span+(j+.5)*span/7,y+side*1.325,height+.396))
                a.bar(p-X*(span/14),p+X*(span/14)+(top-height-.396)*Z,.193,.194,paint,.023)
                a.bar(p+X*(span/14),p-X*(span/14)+(top-height-.396)*Z,.141,.139,steel_blue,.012)
                a.bar(p-X*(span/14),p-X*(span/14)+(top-height-.396)*Z,.123,.122,alu)
                if j%4==0:
                    a.box(p-Z*.219,(1.132,.471,.527),redoxide,.024)
                for h in ((-.213,top-height-.441) if side==1 else ()):
                    a.bar(p-X*(span/14)+h*Z,p-X*(span/14)+h*Z-2.65*Y*side,.142,.138,steel_blue)
            # Hoist power festoons follow the moving trolley.
            for j in range(9):
                p=V((span*(.93-.166*j),y+side*1.59,height+.223))
                a.cable([p-X*(.166*span*i/10)-Z*((1.09+.166*sin(j))*sin(i*pi/10)) for i in range(11)],.043,gasket,6)
                a.box(p,(.273,.192,.216),titanium,.02)
            p=p-X*(.166*span)
            a.box(p,(.273,.192,.216),titanium,.02)
            for xend in (-span,span):
                p=V((xend,y+side*1.32,top))
                a.tube(p,p+1.72*Z,.046,alu,10)
                a.tube(p+1.46*Z,p+1.718*Z,.119,beacon,16)
                a.box(p-.788*Z,(.929,.863,.611),graphite,.041)
                a.box(p-.788*Z+Y*side*.442,(.8,.034,.437),ivory,.024)
        # Trolley motors, drum, two independent lifting slings.
        tx=-11.3 if idx==1 else 3.184
        q=V((tx,y,top+.64))
        a.box(q,(4.893,3.244,.617),steel_blue,.082)
        for side in (-1,1):
            axis=q+1.269*side*X
            a.tube(axis-1.044*Y+.791*Z,axis+1.044*Y+.791*Z,.402,redoxide,24)
            for k in range(9):
                p=axis+Y*(k-4)*.198+.791*Z
                a.tube(p-.034*Y,p+.034*Y,.437,graphite,24)
            a.box(axis+.34*Z,(1.418,2.46,.32),titanium,.01)
        hook=V((tx,y,7.411 if idx==1 else 4.307))
        for k in (-1,1):
            for sign in (-1,1):
                p=hook+X*k*1.859+Y*sign*.875
                a.tube(p,q+X*k*1.098+Y*sign*.79,.031,gasket,8)
                a.box(p,(.412,.245,.91),steel_blue,.034)
            a.box(hook+k*X*1.852,(.287,2.344,.246),redoxide,.025)
        for sign in (-1,1):
            a.box(hook+Y*sign*.846,(4.418,.251,.369),paint,.029)
        # A walkable service deck, rail clamps, access chain and service trunk.
        walkway=Y*(y-2.13)+Z*(height+.186)
        a.box(walkway,(span*2+1.77,1.066,.145),steel_blue,.016)
        for offset in (-.28,.29,1.11):
            a.bar(walkway-X*(span+.695)+Z*offset-Y*.451,
                  walkway+X*(span+.695)+Z*offset-Y*.451,.042,.046,alu)
        for j in range(25):
            p=walkway+X*(j-12)*span/12-Y*.451
            a.tube(p-.293*Z,p+Z*1.121,.026,alu,8)
            if j%4==0:
                a.bar(p-.287*Z,p+.723*Y,.067,.063,alu)
                a.box(p+.585*Z,(.478,.069,.214),paint,.023)
                a.box(p+.585*Z-.04*Y,(.378,.033,.159),beacon if j in (0,24) else ivory,.014)
        for side in (-1,1):
            q=V((side*span,y,height-.326))
            for xoffset in (-1.084,-.647,.647,1.084):
                a.tube(q+X*xoffset-2.018*Y,q+X*xoffset-2.167*Y,.069,titanium,6)
            for j in range(4):
                v=V((side*(span+.734+j*.095),y-2.815,1.22))
                w=V((side*(span+.758+j*.107),y-1.41,height-.457))
                a.cable([v+.723*Y,v+.131*Y,v+.36*Z,
                         v.lerp(w,.37)-Z*.263+X*side*.119,w-.331*Z,w+.32*Y],.029,gasket,7)
        for j in (-1,1):
            p=V((j*(span-2.732),y-1.59,height+1.447))
            a.box(p,(4.121,.132,1.193),paint,.041)
            mark("P0"+str(idx+1)+"    /    TRANSFER" if j==-1 else "SWL    12  t",p-.075*Y,-Y,.331,black)
            a.box(p-.073*Y-.428*Z,(3.97,.034,.123),redoxide)
            a.bar(p-.962*X,p-.962*X+.8*Z,.12,.11,titanium)
            a.bar(p+.962*X,p+.962*X+.8*Z,.12,.11,titanium)
        a.build("03   /   Rail portal · travelling hoist")

    if idx==1:
        # Centred freight carrier with eight outboard insulated reservoirs and
        # a six-point leg array. Extend across the thrust frame in load paths.
        a=Part()
        for base,top,r,m in [(1.624,2.041,3.53,graphite),(2.041,2.215,3.983,steel_blue),
                             (2.215,6.21,1.294,wirecoat),(6.17,6.58,4.569,graphite),
                             (6.58,6.79,4.657,alu),(6.79,6.84,4.546,steel_blue)]:
            a.tube((0,0,base),(0,0,top),r,m,12,phase=pi/12)
        for i in range(8):
            t=(i+.5)*tau/8
            d=V((cos(t),sin(t),0))
            p=d*2.765+Z*4.191
            a.lathe(p,Z,[(-1.987,.437),(-1.874,.716),(-1.481,.96),(-1.313,1.01),
                         (1.28,1.01),(1.51,.94),(1.865,.702),(1.986,.416)],titanium,32)
            a.lathe(p,Z,[(j*.1446-1.58,1.025-.093*(abs(j-11)/11)**12) for j in range(23)],
                    silver if i in [1,4,7] else foil,36,.039)
            for h in (-1.59,-.92,.08,1.41):
                a.tube(p+h*Z,p+(h+.088)*Z,1.046,brass if i%2 else alu,24)
            for j in range(9):
                v=V((cos(t+j*tau/9),sin(t+j*tau/9),0))*1.026
                a.tube(p+v-1.474*Z,p+v+1.421*Z,.019,web,7)
            a.cable([p+1.022*d+1.404*Z,p+1.192*d+1.31*Z,p+1.197*d+1.114*Z,
                     p+1.211*d-1.1*Z,p+1.174*d-1.472*Z,p+.862*d-1.788*Z,p+.357*d-2*Z],.055,alu)
        for i in range(12):
            t=i*pi/6
            d=V((cos(t),sin(t),0))
            v=Z.cross(d)
            root=d*3.791+Z*2.143
            pivot=d*4.269+Z*6.328
            a.bar(root,pivot,.239,.194,paint,.024,v)
            a.bar(root+Z*.116,pivot+Z*.029+v*1.18,.108,.098,titanium)
            for k in (-1,1):
                a.bar(pivot+d*.069,pivot+d*.069+k*v*1.187,.184,.166,paint,.012)
            if i%2:
                core=d*7.439+.083*Z
                a.tube(core,core+.219*Z,1.145,titanium,36,.79)
                a.tube(core+.196*Z,core+.535*Z,.42,steel_blue,24,.236)
                low=core+.45*Z
                a.tube(low,pivot,.149,alu,24)
                a.tube(low.lerp(pivot,.149),pivot,.218,wirecoat,24)
                axis=(pivot-low).normalized()
                a.lathe(low,axis,[(1.617+k*.174,.249) for k in range(24)],silver,19,.02)
                for h in (.41,.705,1.331,1.603,3.614,5.602):
                    a.tube(low+h*axis,low+(h+.091)*axis,.28,graphite,12)
                for k in [-1,1]:
                    start=low+Z*.419+k*.121*v
                    m=root+k*1.137*v
                    a.tube(start,m,.11,steel_blue)
                    a.tube(start.lerp(m,.27),m,.139,paint,16)
                    a.tube(m-.175*v,m+.172*v,.16,graphite,12)
                a.tube(pivot-.401*v,pivot+.401*v,.27,titanium,24)
                a.bolts(pivot+.4*v,v,.189,10,.034,graphite)
                # Dust-coated perimeter ring, radial crush ribs and a two-axis
                # ankle. The pad bears on the actual basalt pavers at z=.083.
                a.loop(core+.071*Z,Z,1.082,.048,steel_blue,48)
                a.loop(core+.105*Z,Z,.971,.031,alu,48)
                for rib in range(12):
                    th=(rib+.23)*tau/12
                    u=d*cos(th)+v*sin(th)
                    q=core+u*.93+.199*Z
                    inner=core+u*.348+.338*Z
                    a.bar(q-.049*Z,inner,.049,.092,titanium)
                    if rib%2==0:
                        a.tube(inner-.045*Z,inner+.087*Z,.047,alu,6)
                        a.tube(q-.061*Z,q+.039*Z,.049,steel_blue,8)
                a.tube(low-v*.38,low+v*.38,.146,titanium,18)
                for k in (-1,1):
                    ankle=low+v*k*.319
                    a.bar(ankle-.262*Z,ankle+.049*Z,.219,.093,steel_blue,.014,v)
                    a.tube(ankle+k*.018*v,ankle+k*.084*v,.116,alu,16)
                    a.tube(ankle+k*.079*v,ankle+k*.107*v,.068,graphite,6)
                    a.tube(ankle+k*.101*v,ankle+k*.115*v,.029,redoxide,8)
                    # The shear links land in lugs at the outer ends of the beam.
                    joint=root+k*1.137*v
                    a.bar(root,joint,.254,.297,paint,.013)
                    a.bar(joint,pivot+.823*k*v,.062,.075,titanium,.009)
                    a.tube(joint+k*.151*v,joint+k*.235*v,.117,titanium,18)
                    a.tube(joint+k*.212*v,joint+k*.257*v,.08,wirecoat,6)
                    foot=low+Z*.419+k*.121*v
                    for u in (.03,.176,.671,.797,.958):
                        a.tube(foot.lerp(joint,u),foot.lerp(joint,u+.024),.152,alu,12)
                    q=pivot+k*.323*v
                    a.bar(q-.117*Z,q+.376*Z,.513,.123,wirecoat,.033,v)
                outside=v.cross(axis).normalized()
                for dist in (1.56,2.915,5.061):
                    q=low+axis*dist
                    a.tube(q-.016*axis,q+.022*axis,.279,steel_blue,20)
                    a.bar(q+outside*.271-v*.098,q+outside*.271+v*.098,.164,.079,alu,.018,outside)
                for k in [-1,1]:
                    # Stroke encoder wires, service loop and the lower boot.
                    route=[low+axis*z+outside*r+v*k*.046 for z,r in
                           ((.29,.148),(.363,.356),(.683,.402),(1.21,.328),(1.54,.315),
                            (3.21,.326),(5.09,.315),(5.761,.294),(6.191,.071))]
                    a.cable(route,.027 if k<0 else .018,gasket if k<0 else brass,7)
                q=low+axis*.834-outside*.193
                a.bar(q,q+axis*.956,.228,.206,steel_blue,.031,outside)
                a.tube(q+.083*axis,q+.817*axis,.126,alu,18)
                for j in range(8):
                    q=low+axis*(1.814+.046*j)
                    a.tube(q,q+axis*.024,.274,wirecoat if j!=5 else redoxide,16)
                # A two-piece MLI cuff laps the leg without hiding the pivot.
                rings=[]
                for j in range(19):
                    h=4.321+.043*j
                    rings.append([low+h*axis+(.278+.018*sin(2.61*j+.553*(k%23))+.023*cos(1.292*(k%23)-.361*j))
                                   *(outside*cos(k*tau/23)+v*sin(k*tau/23)) for k in range(24)])
                soft_web(rings,silver if i%4==1 else foil)
                a.cable([row[4] for row in rings],.018,web,6)
                for ring in [rings[0],rings[-1]]:
                    a.cable(ring,.015,alu,7)
            else:
                p=d*4.004+Z*4.254
                axes=Matrix((v,Z,d)).transposed()
                a.box(p,(1.232,2.718,.479),ivory,.079,axes)
                a.box(p+d*.249,(1.089,2.167,.046),steel_blue,.037,axes)
                for k in range(19):
                    a.box(p+d*.281+Z*(k-9)*.104,(1.004,.037,.056),alu,0,axes)
                for k in (-1,1):
                    a.tube(p+d*.161+v*k*.585-Z*1.382,p+d*.183+v*k*.585+Z*1.382,.057,alu)
                mark(f"N3 / 0{i//2+1}",p+1.224*Z+d*.247,d,.165,black)
        # Pressurised pallet fixed in a tie-down cage, plus back-up telemetry.
        for k in range(3):
            y=-1.973+1.973*k
            hardcase(a,(0,y,7.944),(5.847,1.871,2.213),ivory if k==0 else fabric,True)
            if k>0:
                hardcase(a,(0,y,9.904),(5.519,1.783,1.656),wirecoat if k==1 else ivory,True)
        for k in (-1,1):
            for j in (-1,1):
                p=V((3.061*k,2.995*j,6.771))
                a.tube(p,p+4.16*Z,.09,titanium)
                if k==1:
                    a.tube(p+4.16*Z,p+4.16*Z-6.11*k*X,.091,alu)
                if j==1:
                    a.tube(p+4.16*Z,p+4.16*Z-5.99*j*Y,.091,alu)
                a.tube(p,p+4.16*Z-5.99*j*Y,.043,steel_blue)
                a.tube(p,p+4.16*Z-6.112*k*X,.033,web)
                a.tube(p+4.17*Z,p+4.31*Z,.123,redoxide)
        a.tube((-2.23,1.44,10.69),(-2.23,1.44,11.32),.104,alu)
        antenna(a,(-2.23,1.44,11.3),(-.55,-.53,.785),.713)
        # Restrained insulated hoses, trunk cross-ties and stowage straps.
        # The open side of the shipping frame reveals the connector shelf.
        for sign in [-1,1]:
            p=V((sign*2.87,-2.969,7.744))
            a.bar(p-Z*.822,p+Z*1.287,.151,.196,steel_blue,.014)
            for j in range(6):
                q=p+Z*(j-.94)*.278
                a.tube(q,q-Y*.123,.051,alu,8)
                a.tube(q-Y*.123,q-Y*.147,.026,gasket,6)
            for j in range(2):
                c=V((sign*1.652,-2.962,7.716+.434*j))
                a.box(c,(1.177,.121,.38),wirecoat,.014)
                a.box(c-Y*.064,(1.053,.05,.298),graphite,.01)
                for k in range(5):
                    v=c+X*(k-2)*.187-Y*.091
                    a.tube(v,v-.092*Y,.076,alu,12)
                    a.tube(v-.09*Y,v-.117*Y,.061,gasket,12)
                    end=V((sign*(1.042+.226*k),-3.196,6.857))
                    a.cable([v-.107*Y,v-.219*Y-.067*Z,v-.254*Y-.162*Z,
                             end-.069*Y+.097*Z,end],.024 if k%2 else .032,steel_blue if j else gasket)
            for j in range(9):
                q=V((sign*2.611,-2.968,7.094+j*.176))
                a.box(q,(.31,.124,.069),alu,.013)
            for h in (7.145,8.373):
                q=V((sign*1.51,-3.155,h))
                a.bar(q-X*.71,q+X*.71,.061,.066,redoxide,.008)
            q=V((sign*2.251,-1.358,9.709))
            a.box(q,(.875,.842,1.171),titanium,.031)
            a.box(q-Y*.426,(.694,.026,.873),graphite,.015)
            for k in range(13):
                a.box(q-Y*.449+(k-6)*.063*Z,(.659,.035,.03),alu)
        q=V((0,-2.958,7.96))
        a.box(q,(1.786,.071,1.103),wirecoat,.025)
        a.box(q-.037*Y,(1.539,.051,.846),paint,.018)
        mark("P 0 2",q-.067*Y+.145*Z,-Y,.371,black)
        mark("RACK   /   D-11",q-.068*Y-.204*Z,-Y,.148,black)
        for i in range(5):
            p=V((i*.69-1.381,-1.326,9.577))
            a.tube(p-.49*Z,p+.728*Z,.242,steel_blue,16)
            a.lathe(p,Z,[(h*.075-.429,.254) for h in range(15)],silver if i%2 else foil,16,.018)
            a.tube(p+.705*Z,p+.893*Z,.125,alu,8)
            a.tube(p+.856*Z,p+.929*Z,.077,redoxide,12)
            a.cable([p+Z*.931,p+Z*1.065,p+Y*.206+Z*1.086,p+Z*1.001+Y*.379],.027,steel_blue)
        for h in (9.187,9.965):
            a.bar((-1.747,-1.581,h),(1.747,-1.581,h),.073,.091,brass,.009)
        for j in range(28):
            a.bar((-2.597+j*.201,-2.792,9.081),(-2.597+j*.201,-1.659,9.081),.062,.074,alu)
        # The shipping shroud has been cut back over bay 1. Edges tuck under
        # tie plates. A folded tail lies in the open pallet. Only a short
        # flap is free, with no billowing in vacuum.
        shroud=[]
        for j in range(42):
            f=j/41
            row=[]
            for k in range(59):
                t=k/58
                x=-2.876+2.341*t
                tension=.16+.84*sin(3*pi*t+.11)**2
                pleat=(.038*sin(x*31+f*9)+.014*sin(x*73-f*7)+.028*sin(18*f+3*x))*tension
                if f<.32:
                    y=1.907-3.83*f
                    z=10.964+pleat+.041*sin(5.1*t)
                elif f<.69:
                    y=.68-4.691*(f-.32)
                    z=10.966+pleat-.087*sin(pi*(f-.32)/.37)
                else:
                    ratio=(f-.69)/.31
                    y=-1.056-1.582*ratio-.109*sin(pi*ratio)+pleat
                    loose=.358*sin(3.1*t)+.129*sin(10.19*t)
                    z=10.966-.977*ratio+loose*ratio**2+pleat
                    y+=.16*ratio*sin(2.84*x)
                    x+=ratio*.253*cos(t*4.8)
                row.append(V((x,y,z)))
            shroud.append(row)
        soft_web(shroud,fabric)
        a.cable(shroud[-1],.022,wirecoat,7)
        for col in [0,7,29,50,58]:
            line=[row[col]+Z*.013 for row in shroud]
            a.cable(line,.026 if col in (7,50) else .014,web if col in (7,50) else wirecoat,7)
            if col in (7,50):
                q=line[-1]
                v=V((q.x,-2.944,9.097))
                a.cable([q,q-Y*.198-Z*.23,v+Z*.282,v],.025,gasket,7)
                a.box(q,(.119,.105,.141),titanium,.014)
                a.box(q-Y*.06,(.087,.035,.099),steel_blue,.005)
        for side in (-1,1):
            p=V((3.061*side,-2.99,10.925))
            for j in range(3):
                q=p-X*(.25+.34*j)*side
                a.tube(q-X*.071,q+X*.071,.111,wirecoat,12)
                a.tube(q-X*.013,q+X*.027,.123,graphite,10)
            q=p-.819*Z
            for i in range(4):
                v=q+.151*i*Z
                a.tube(v,v+.063*Z,.121,alu,10)
                a.box(v-Y*.097,(.161,.104,.098),steel_blue,.013)
                a.tube(v-.137*Y,v-.179*Y,.033,titanium,6)
            # A ribbed power harness and a short earth braid across the joint.
            path=[p-X*side*1.42+Z*.068,p-X*side*.246+Z*.162,p-Y*.154-Z*.221,
                  p-Y*.244-Z*1.251,p-X*.516*side-Y*.433-Z*1.946,
                  p-X*.599*side-Y*.172-Z*3.61,p-X*side*.583-Y*.119-Z*4.05]
            a.cable(path,.044,gasket,8)
            a.cable([w+X*.101*side-Z*.055 for w in path],.019,orange if side<0 else alu,7)
            for j in range(7):
                w=p-Y*(.147+.0147*j)-Z*(.344+j*.115)
                a.tube(w,w-.029*Z,.061,alu if j in (0,6) else steel_blue,8)
        # Captured strip lights between the flanges and the skinned doors.
        for i in range(12):
            theta=i*tau/12
            n=V((cos(theta),sin(theta),0))
            tangent=Z.cross(n)
            v=n*4.527+Z*6.46
            rot=Matrix.Rotation(theta,3,'Z')
            for k in range(7):
                q=v+tangent*(k-3)*.302
                a.box(q,(.124,.212,.328),steel_blue if k%3 else titanium,.01,rot)
                for h in (-1,1):
                    t=q+h*Z*.107+n*.063
                    a.tube(t,t+n*.022,.025,alu,6)
            if i%3:
                p=v+n*.108+Z*.064
                a.box(p,(.133,.794,.265),wirecoat,.012,rot)
                a.box(p+n*.067,(.04,.621,.148),graphite,.006,rot)
                for k in range(6):
                    q=p+n*.102+tangent*(k-2.5)*.094
                    a.tube(q,q+n*.024,.036,gasket,10)
                    a.tube(q+n*.023,q+n*.029,.024,glass if k!=4 else red,10)
                a.cable([p-tangent*.31,p-tangent*.454+n*.141-Z*.056,
                         v-tangent*.791+n*.053-Z*.189,v-tangent*.943-Z*.209],.027,gasket,7)


        # Flight pallets 17 through 21. ISO-style corner hardpoints and
        # recessed covers use different seal widths on the two size classes.
        for rack,(lane,tier) in enumerate([(0,0),(1,0),(2,0),(1,1),(2,1)],17):
            x=(2.9235,2.7595)[tier]
            y=1.973*(lane-1)
            z=(7.944,9.904)[tier]
            h=(1.1065,.828)[tier]
            for side in [-1,1]:
                n=side*X
                tang=Z.cross(n)
                hub=n*x+Y*y+Z*z
                inset=hub-.074*h*Z
                cap=(titanium,wirecoat,paint)[(rack+side)%3]
                a.box(inset+n*.023,(.022,.786,h*.461),cap,.006)
                for sign in (-1,1):
                    catch=inset+.349*sign*tang+n*.039
                    a.bar(catch-.126*h*Z,catch+.122*h*Z,.054,.028,steel_blue,.004,n)
                    a.tube(catch-.062*Z,catch+.062*Z,.037,alu,10)
                    for j in (-1,1):
                        q=hub+tang*.752*sign+Z*h*.849*j
                        a.box(q+.017*n,(.056,.192,.168),steel_blue,.016)
                        a.tube(q+n*.041,q+n*.059,.065,alu,14)
                        a.tube(q+n*.058,q+n*.063,.041,gasket,8)
                    q=hub+tang*.561*sign
                    a.bar(q-h*.799*Z,q+h*.481*Z,.076,.042,titanium,.009,n)
                    latch=q+n*.044+h*.519*Z
                    a.box(latch,(.071,.144,.214),graphite,.009)
                    a.tube(latch-.087*Y+.064*Z,latch+.087*Y+.064*Z,.035,alu,12)
                    a.bar(latch+n*.064-.079*Z,latch+n*.051+.061*Z,.078,.025,paint,.003,n)
                    a.box(latch+n*.078-.057*Z,(.012,.079,.039),redoxide)
                # Hinged access flap, insulated finger bar and stencil.
                p=hub+.064*n
                a.bar(p-.298*tang,p+.298*tang,.044,.031,alu,.007,n)
                for k in (-1,1):
                    q=p+.281*tang*k
                    a.tube(q-.046*n,q+.017*n,.037,gasket,10)
                q=hub-.537*h*Z+n*.027
                a.box(q,(.033,.813,.21),ivory,.005)
                mark("SL   "+str(rack)+"    /    "+("A" if side<0 else "B"),q+.018*n,n,.144,black)
                q=hub+.365*h*Z+n*.016
                a.box(q,(.027,.763,.188),steel_blue if rack%3 else web,.006)
                if (side+lane)%3:
                    for k in range(6):
                        a.tube(q+.004*n+(k-2.5)*.107*tang,q+.049*n+(k-2.5)*.107*tang,.037,alu,8)
                        a.tube(q+.047*n+(k-2.5)*.107*tang,q+.057*n+(k-2.5)*.107*tang,.024,gasket,10)
                else:
                    for k in range(3):
                        a.bar(q+.027*n-.319*tang+(k-1)*.053*Z,q+.027*n+.319*tang+(k-1)*.053*Z,.031,.038,alu,0,n)
                # Thin reflective tape across the corner extrusion.
                for k in (-1,1):
                    v=hub-.754*h*Z+(.886 if tier else .934)*k*Y
                    a.box(v-.074*n,(.181,.032,.121),web if lane==1 else redoxide,.004)
        # Lifting load travels into captive deck shoes at the bottom,
        # through the free-standing uprights, clear of the cargo doors.
        for side in (-1,1):
            n=side*X
            line=3.061*n
            for k in (-1,1):
                post=line+k*.962*Y
                a.bar(post+6.759*Z,post+10.936*Z,.114,.123,alu,.012,n)
                for h in (6.878,9.067,10.918):
                    q=post+h*Z
                    a.box(q,(.158,.331,.216),steel_blue,.021)
                    for j in (-1,1):
                        u=q+.102*j*Y
                        a.tube(u+.068*n,u+.105*n,.062,titanium,6)
                    if h>10:
                        a.loop(q+.197*Z,n,.096,.035,redoxide,18)
            for z in (6.85,9.061):
                a.bar(line+2.963*Y+z*Z,line-2.971*Y+z*Z,.122,.141,steel_blue,.009,n)
            q=line+n*.091-Y*1.023+6.982*Z
            line_points=[q,q+n*.029+1.777*Z,q+2.021*Z+.132*n,
                         q+2.181*Z-.009*n+.473*Y,q+2.119*Z-.137*n+1.63*Y,
                         q+1.984*Z-.16*n+3.67*Y,q+1.976*Z-.47*n+3.915*Y]
            a.cable(line_points,.062,gasket,9)
            a.cable([p+.104*Y-.012*Z for p in line_points],.032,brass,7)
            for k in range(5):
                p=q+Z*(.242+.318*k)+n*.015
                a.box(p,(.173,.341,.083),wirecoat,.008)
        # Single cargo blanket over the aft stowage bank with thermal
        # seams, slack at the corners and a separate load restraint.
        blanket=[]
        for j in range(32):
            y=1.121+j*.055
            row=[]
            for k in range(56):
                x=-.321+.055*k
                slack=.029*sin(19*x+2.2*y)+.024*sin(12*y-2*x)+.008*cos(53*x+j*.61)
                z=10.778+slack*min(1,k/5,(55-k)/6)+.041*cos(.837*x-.815*y)
                row.append(V((x,y,max(10.756,z))))
            blanket.append(row)
        soft_web(blanket,silver)
        for k in [0,12,28,55]:
            a.cable([row[k]+.012*Z for row in blanket],.019,web,6)
        for j in [0,13,31]:
            a.cable([p+.012*Z for p in blanket[j]],.013,wirecoat,6)
        for k in (3,44):
            strap=[row[k]+.047*Z for row in blanket]
            tail=strap[-1]+.176*Y
            a.cable([strap[0]-.117*Y-.39*Z,*strap,tail,tail-1.783*Z],.047,web,7)
            a.box(tail-1.719*Z,(.177,.088,.248),titanium,.012)
        a.build("04   /   Shielded cargo carrier · load frame")

    # Cargo flatracks, open upper rails and retrievable thermal covers.
    a=Part()
    for i,(x,y,h) in enumerate([
            [(-15,1,2),(-15,6.2,1),(-10.65,1,3),(-10.65,-6,1),(9.86,-6.3,1)],
            [(-11.3,-20.47,1),(-11.3,-14.633,2),(-11,6,3),(-10.923,11.45,1),(13.33,-9.687,1)],
            [(3.184,11.43,1),(-1.31,11.43,2),(7.8,11.43,1),(3.14,4.87,2),(3.14,-2.07,2),(-2,-2.07,2),(-7,-2.07,2),(3.14,-8.11,1),(-2,-8.11,1)]][idx]):
        p=V((x,y,.225))
        if idx==2:
            # A raised skid leaves a narrow, shaded gap above the bearing
            # rails. The rails themselves enter the 83.5 mm slab surface.
            a.box(p+Z*.078,(3.931,4.491,.156),steel_blue,.027)
            for side in (-1,1):
                runner=p+X*side*1.616
                a.box(runner-.081*Z,(.402,4.645,.158),graphite,.024)
                a.box(runner+.006*Z,(.447,4.583,.036),wirecoat,.008)
                for sign in (-1,1):
                    lug=runner+Y*(sign*2.242)
                    a.box(lug-.072*Z,(.558,.354,.158),gasket,.019)
                    a.box(lug+.026*Z,(.427,.302,.069),steel_blue,.014)
                    a.tube(lug+sign*.112*Y+.034*Z,lug+sign*.112*Y+.127*Z,.079,titanium,6)
            for side in (-1,1):
                a.box(p+Y*(side*2.192)-Z*.031,(3.191,.186,.101),graphite,.009)
        else:
            a.box(p,(3.931,4.491,.311),steel_blue,.041)
        for k in (-1,1):
            for j in (-1,1):
                u=p+k*X*1.823+j*Y*2.011
                a.box(u+.793*h*Z,(.22,.23,1.671*h),alu,.026)
                a.box(u+(1.592*h+.018)*Z,(.238,.245,.171),redoxide,.026)
                a.bar(u,u-3.644*k*X,.214,.146,paint,.024)
                a.bar(u,u-4.019*j*Y,.166,.153,paint,.029)
            a.bar(p+2.186*k*Y+1.024*X,p+2.186*k*Y-1.024*X,.218,.27,graphite)
        for j in range(h):
            c=p+Z*(.939+1.573*j)
            if (i+j+idx)%3:
                hardcase(a,c,(3.392,3.846,1.556),paint if (i+j)%3 else wirecoat,True)
                a.box(c-Y*1.934-Z*.059,(.839,.022,.296),white,.006)
                mark(f"F{idx+1} · 0{i+1}",c-Y*1.951-Z*.059,-Y,.189,black)
            else:
                for k in (-1,0,1):
                    center=c+k*Y*1.19
                    a.tube(center-1.696*X,center+1.696*X,.591,alu,16)
                    a.lathe(center,X,[(-1.655+n*.197,.604) for n in range(18)],silver,16,.014)
                    for l in (-1,1):
                        a.tube(center+1.51*l*X,center+1.69*l*X,.629,steel_blue,16)
                        a.tube(center+1.689*l*X,center+1.743*l*X,.319,titanium,16,.086)
                for l in (-1,1):
                    a.box(c-.682*Z+1.287*l*X,(.316,3.819,.283),wirecoat,.015)
                    a.box(c+.66*Z+1.287*l*X,(.316,3.819,.147),paint,.015)
    a.build("05   /   Ground stores · intermodal skids")

    # Low-profile transporter with a raised bridge for the power head.
    a=Part()
    centre=[V((1.14,-8.442,.925)),V((-10.23,-7.69,.926)),V((9.462,-7.448,.926))][idx]
    a.box(centre,(4.04,8.52,.559),steel_blue,.101)
    a.box(centre+.34*Z,(4.239,8.389,.18),paint,.033)
    for sign in (-1,1):
        p=centre+X*sign*2.036
        a.box(p,(.148,8.32,.393),redoxide,.013)
        for j in range(5):
            pt=p+Y*(j-2)*1.514-Z*.135+X*.198*sign
            a.tube(pt-X*.341,pt+X*.341,.696,graphite,24)
            for k in range(20):
                v=Z*cos(k*pi/10)+Y*sin(k*pi/10)
                a.bar(pt+v*.692-.319*X,pt+v*.692+.319*X,.081,.045,wirecoat,0,v)
            a.tube(pt+.331*sign*X,pt+.378*sign*X,.423,alu,16)
            a.tube(pt+.353*sign*X,pt+.449*sign*X,.263,steel_blue,12)
        for k in (-1,1):
            p=centre+Y*sign*3.832+X*k*1.628
            a.box(p+.584*Z,(.323,.427,1.383),alu,.038)
            a.box(p+1.014*Z,(.389,.479,.231),redoxide,.022)
    for i in range(9):
        a.box(centre+Z*.468+Y*(i-4)*.76,(3.829,.171,.096),alu,.025)
    c=centre+Y*3.521+Z*1.32
    a.box(c,(3.218,1.287,1.715),paint,.091)
    a.box(c-Y*.676,(2.316,.081,.645),graphite,.016)
    for k in range(16):
        a.box(c-Y*.721+(k-7.5)*.138*X,(.03,.042,.6),alu,.006)
    for k in (-1,1):
        p=c+k*X*1.066
        a.tube(p+.84*Z,p+1.768*Z,.053,steel_blue)
        a.tube(p+1.586*Z,p+1.744*Z,.108,beacon)
        a.tube(p+1.037*Z,p+1.192*Z,.137,alu)
    a.build("06   /   Self-levelling ten-wheel mover")
