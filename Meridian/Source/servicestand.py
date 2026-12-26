"""S1 ground scale. Dimensions are metres relative to the paved surface."""
layer=collection("85b   /   S1   ·   elevator access and handling")
origin=group("K-1   /   south access", (136,-727,.18))
access=Part()
# Twin switchbacks. At the first level the lower exit leads under the
# utility rack. The upper half-landing is clear of the LOX elbow.
for x in (-.87,3.27):
    for y in (-5.539,-3.512):
        base=V((x,y,0))
        access.box(base+.073*Z,(.514,.514,.188),tread,.041)
        access.bolts(base+.171*Z,Z,.199,6,.032,titanium)
        access.bar(base+.117*Z,base+Z*13.134,.172,.172,steel_blue,.022)
        for z in (.61,5.17,9.626,13.107):
            access.bar(base+Z*z,base+Y*(-2.027 if y>-4 else 2.027)+Z*z,.141,.155,brushed,.015)
for floor,level in enumerate((.63,5.192,9.644,13.129)):
    a=V((-.5,-4.529,level))
    access.box(a-.062*Z,(1.109,2.392,.134),tread,.018)
    edge_rail(access,a-X*.477-1.093*Y,a-X*.477+1.093*Y,1.14)
    access.bar(a+.861*Y,a+1.776*Y,.969,.145,heated,.017)
    if floor==0:
        continue
    low=decks[floor-1]
    land=(low+level)*.5
    p=V((2.92,-4.529,land))
    access.box(p-.079*Z,(1.121,2.392,.157),tread,.018)
    edge_rail(access,p+X*.493-1.083*Y,p+X*.493+1.083*Y,1.14)
    access.bar(p-.985*Y,p-2.19*Z-.985*Y,.129,.149,titanium,.018)
    for direction in (1,-1):
        left=V((0,-4.529-.563*direction,low if direction==1 else level))
        right=V((2.39,left.y,land))
        count=round((land-low)/.179)
        beam=right-left
        for side in (-1,1):
            start=left+.487*Y*side
            end=right+.487*Y*side
            access.bar(start-.133*Z,end-.133*Z,.089,.19,tank2,.012)
            for i in range(4):
                q=start.lerp(end,i/3)
                access.tube(q-Z*.083,q+1.069*Z,.028,titanium,10)
            for z,r,mat in [(1.068,.035,sulphur),(.54,.023,titanium)]:
                access.tube(start+Z*z,end+Z*z,r,mat,10)
        for i in range(count):
            q=left+beam*((i+.5)/count)
            access.box(q,(2.39/count+.034,.962,.052),steel_blue,.008)
            access.box(q-X*direction*1.075/count+.03*Z,(.038,.958,.021),sulphur,.004)
    for side in (-1,1):
        q=V((1.22,-4.529+1.034*side,land))
        access.tube(q-1.706*X-1.88*Z,q+1.821*X+1.824*Z,.05,heated,10)
# The low stair, graduated post and extinguisher rack are visible from the FPV lane.
for n in range(4):
    q=V((-.495,-6.633+n*.27,(n+1)*.1575))
    access.box(q-.044*Z,(1.001,.277,.088),tread,.011)
    access.box(q-.119*Y,(.986,.045,.018),sulphur,.004)
for x in (-.966,-.027):
    a=V((x,-6.754,.141))
    b=V((x,-5.653,.63))
    access.bar(a-.143*Z,b-.075*Z,.072,.108,tank2,.014)
    access.tube(a-Z*.075,a+Z*1.015,.029,titanium)
    access.tube(b-Z*.071,b+Z*1.015,.029,titanium)
    access.tube(a+Z*1.015,b+Z*1.015,.036,sulphur)
for i,(x,y,title) in enumerate([(3.256,-5.659,"K 1"),(12.644,-12.066,"S 1")]):
    base=V((x,y,-.024))
    access.box(base+Z*.067,(.556,.598,.151),graphite,.022)
    access.tube(base+.074*Z,base+Z*1.966,.056,titanium,12)
    for j in range(8):
        access.tube(base+Z*(.183+j*.15),base+Z*(.258+j*.15),.061,scarlet,12)
    q=base-.089*Y+Z*1.697
    access.box(q,(.775,.103,.565),navy,.033)
    access.box(q-.055*Y+.183*Z,(.709,.022,.084),sulphur,.01)
    mark(title,q-.055*Y-.017*Z,-Y,.232,white)
    mark(("ACCESS  01","STAND  CLEAR")[i],q-.055*Y-.196*Z,-Y,.071,white)
    if i==0:
        for x0 in (-.733,-.453):
            a=base+x0*X-.043*Y
            access.box(a+.719*Z,(.324,.238,1.101),titanium,.032)
            access.lathe(a-.153*Y,Z,[(.246,.021),(.285,.103),(1.092,.103),
                                     (1.138,.081),(1.18,.033)],scarlet,16)
            for z in (.393,.884):
                access.loop(a-.153*Y+z*Z,Z,.105,.017,navy,16)
            access.tube(a-.153*Y+1.149*Z,a-.153*Y+1.28*Z,.034,brushed,12)
access.build("K-1   /   stairs, human-height boards and emergency kit")

# Share the certified field chassis and wheels. No unattended sample tray
# or loose geology tools are installed on the logistics variant.
fleet=next(o for o in bpy.data.objects if o.name.startswith('LT-04   |'))
origin=group("S1   /   LT-17 logistics rover",(153.183,-742.41,.176))
origin.rotation_euler.z=1.296
origin['Wheelbase m']=3.4
origin['Track m']=2.2
for component in fleet.children:
    if component.type=='MESH' and component.name[:2] in ('01','02','03','04','05','06','07'):
        replica=component.copy()
        replica.parent=origin
        replica.name="LT-17   /   "+component.name
        layer.objects.link(replica)
mark("LT   17",(0,2.37,.839),Y,.135,black)
mark("LT 17",(0,-2.346,1.321),-Y,.13,black)
mark("PAD   OPS",(0,-2.346,1.214),-Y,.044,black)
cart=Part()
hitch=V((0,-2.485,.601))
cart.bar((0,-1.88,.471),hitch,.139,.117,titanium,.012)
cart.tube(hitch-.133*Z,hitch+.084*Z,.063,heated)
cart.loop(hitch,Z,.105,.028,brushed,20)
cart.box(hitch+.089*Z,(.248,.081,.073),scarlet,.016)
for sign in (-1,1):
    cart.bar(hitch+Y*(-.037),(.669*sign,-3.743,.612),.109,.105,tank2,.012)
cart.box((0,-4.756,.596),(1.597,2.584,.188),navy,.033)
cart.box((0,-4.756,.706),(1.566,2.56,.041),tread,.01)
cart.tube((-1.034,-4.816,.383),(1.034,-4.816,.383),.089,titanium,16)
for side in (-1,1):
    d=X*side
    wheel_axis=V((side*.935,-4.816,.383))
    cart.lathe(wheel_axis,d,[(-.14,.147),(-.154,.307),(-.072,.386),(.081,.386),
                    (.156,.315),(.156,.233),(.136,.154),(-.14,.147)],graphite,36)
    for k in range(36):
        a=tau*k/36
        v=Y*cos(a)+Z*sin(a)
        w=Y*sin(a)-Z*cos(a)
        for j in (-1,1):
            cart.bar(wheel_axis+.386*v,wheel_axis+d*j*.127+.34*v+.061*w,.022,.021,titanium,.003,d)
    cart.tube(wheel_axis-.161*d,wheel_axis+.179*d,.174,aged,24)
    cart.tube(wheel_axis+.176*d,wheel_axis+.204*d,.097,heated,18)
    cart.bolts(wheel_axis+.18*d,d,.131,8,.021,brushed)
    for j in (-1,1):
        cart.bar(wheel_axis-.208*d,wheel_axis-.218*d+Y*j*.563+.233*Z,.082,.077,steel_blue,.009)
    for i in range(4):
        p=V((side*.792,-5.944+i*.784,.741))
        cart.tube(p-.163*Z,p+.395*Z,.038,titanium)
        cart.box(p+.37*Z,(.091,.122,.088),sulphur,.011)
    cart.tube((side*.8,-5.952,1.1),(side*.8,-3.568,1.1),.029,aged)
    cart.box((side*.576,-6.056,.601),(.259,.054,.093),scarlet,.017)
for y,w,h,skin in [(-5.54,.711,.526,aged),(-4.732,.727,.731,ivory),(-3.981,.618,.498,steel_blue)]:
    hardcase(cart,(0,y,.735+h*.5),(1.293,w,h),skin,True)
mark("T 03",(0,-6.055,.606),-Y,.121,white)
cart.build("S1   /   LT-17 drawbar and unpressurised parts trailer")
