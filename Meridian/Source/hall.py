"""Observation and integration high bay. Shared material and mesh vocabulary with M03."""
hall = bpy.data.collections.new("HUB N7   /   Observatory high bay")
bpy.context.scene.collection.children.link(hall)
zones={}
for name in ("Structure","Ports","Mezzanine","Optical integration","Outfitting"):
    zones[name]=bpy.data.collections.new("N7 | "+name)
    hall.children.link(zones[name])

rng=Random(776)
O=Vector((0,66,0))
wall=15.76
half_bay=wall*sin(pi/24)/cos(pi/24)
basalt=material("Shield plates",(.213,.195,.167),.27,.74,.84)
insulator=material("Outer thermal protection",(.59,.585,.531),.14,.63,.58)
sulphur=material("Crane enamel",(.835,.447,.074),.27,.51,.37)
cyan=material("Instrument coating",(.005,.041,.049),.85,.114,.14)
navy=material("Protective fabric",(.039,.056,.089),.04,.78,.65)
mirrors=material("Aluminized surface",(.795,.783,.71),.97,.087)
blanket=material("Embossed foil",(.712,.534,.253),.946,.374,.35)
# Two actual pressure panes, tinted to keep the external terrain readable.
# Front reflections rise at grazing angles, and traces left on both panes
# vary the highlight width. The inter-pane separation is 144 mm.
glass=material("Observation port / coated laminate",(.71,.768,.79),1,.034,.08)
handling_marks(glass,1.29,.194,.186,(.59,.58,.56))
tree=glass.node_tree
bs=tree.nodes["Principled BSDF"]
bs.location=(233,351)
clear=tree.nodes.new("ShaderNodeBsdfTransparent")
clear.inputs[0].default_value=(.241,.26,.277,1)
clear.location=(303,105)
angle=tree.nodes.new("ShaderNodeFresnel")
angle.inputs['IOR'].default_value=1.517
angle.location=(33,703)
glint=tree.nodes.new("ShaderNodeMath")
glint.operation="MULTIPLY_ADD"
tree.links.new(angle.outputs[0],glint.inputs[0])
glint.inputs[1].default_value=.925
glint.inputs[2].default_value=.047
glint.location=(311,698)
laminate=tree.nodes.new("ShaderNodeMixShader")
laminate.location=(678,380)
tree.links.new(glint.outputs[0],laminate.inputs[0])
tree.links.new(clear.outputs[0],laminate.inputs[1])
tree.links.new(bs.outputs[0],laminate.inputs[2])
tree.nodes["Material Output"].location=(981,379)
tree.links.new(laminate.outputs[0],tree.nodes['Material Output'].inputs['Surface'])


# Rigid circular bulkhead with a machined fillet and a square flange.
def flange(center, normal, up, r, hw, low, high, m):
    u=normal.cross(up)
    points,faces=[],[]
    for i in range(64):
        c=cos(i*pi/32)
        s=sin(i*pi/32)
        ray=u*c+up*s
        edge=1/max(abs(c)/hw,s/high,-s/low)
        points.extend((center+ray*r,center+ray*edge))
        faces.append((2*i,2*i+1,(2*i+3)%128,(2*i+2)%128))
    g.add(m,points,faces)
    for depth,ri,ro,metal in ((.34,r,r+.073,steel),(.073,r+.089,r+.122,black),(.099,r+.131,r+.182,alu)):
        ring(metal,center,normal,ri,ro,depth,64)
    for i in range(32):
        ray=u*cos(i*pi/16)+up*sin(i*pi/16)
        disc(oxide,center+(r+.154)*ray,normal,.019,.125,6)

section=zones["Structure"]
g=Part("Footing and ribbed subfloor")
disc(basalt,O+.24*Z,Z,16.17,.79,96)
disc(oxide,O+.79*Z,Z,16,.313,96)
disc(deck,O+.961*Z,Z,15.97,.074,96)
for r in [2.4,3.8,5.5,7.82,10.2,12.48,14.62]:
    ring(oxide,O+.996*Z,Z,r,r+.034,.012,96)
for x in range(-7,8):
    for y in range(-7,8):
        p=O+1.91*x*X+1.91*y*Y
        if (p-O).length<14.17:
            box(steel,p+Z*.999,(1.903,1.903,.013))
            box(deck if (x+2*y)%13 else trim,p+Z*1.008,(1.876,1.879,.014))
            for k in (-1,1):
                box(oxide,p+.854*k*X+Z*1.017,(.054,.194,.006))
                box(alu,p+.854*k*X+Z*1.021,(.019,.141,.006))
for r in [4.2,4.33,10.15]:
    ring(yellow,O+Z*1.018,Z,r,r+.057,.006,96)
g.finish()

# Vertical bays are flat pressure panels. Light can pass through the glazed ones.
for i in range(24):
    a=tau*i/24
    U=X*cos(a)+Y*sin(a)
    V=Z.cross(U)
    p=O+wall*U
    rot=(0,0,a)
    g=Part(f"Pressure module   {i+1:02}")
    if i in (18,0,12,21):
        z,r=(2.65,1.42) if i==18 else ((5.4,1.45) if i==0 else (4.8,1.42))
        flange(p+z*Z,U,Z,r,half_bay,z,10.29-z,trim)
        flange(p+.29*U+z*Z,U,Z,r,half_bay,z,10.29-z,insulator)
        ring(steel,p+.143*U+z*Z,U,r,r+.134,.303)
    elif i in (3,4,5,6,7,8,9,10,14,22):
        box(steel,p+.146*U+2.606*Z,(.293,2*half_bay,5.212),0,rot)
        box(steel,p+.146*U+9.719*Z,(.293,2*half_bay,1.172),0,rot)
        box(liner,p-.026*U+9.719*Z,(.076,2*half_bay-.24,1.023),.023,rot)
        for s in (-1,1):
            box(trim,p+.154*U+s*1.929*V+7.176*Z,(.38,.321,3.984),0,rot)
            box(oxide,p+.109*U+s*1.766*V+7.176*Z,(.43,.082,3.976),0,rot)
            box(black,p+.031*U+s*1.713*V+7.176*Z,(.132,.025,3.970),0,rot)
            for zz in [5.44,6.11,6.99,7.77,8.34,8.93]:
                disc(alu,p-.128*U+s*1.766*V+zz*Z,U,.017,.058,6)
        for zz in (5.231,9.109):
            box(alu,p+zz*Z,(.617,3.69,.117),.021,rot)
            box(black,p+.068*U+zz*Z,(.164,3.666,.163),0,rot)
        # Knock-out impact shutter held above the window.
        q=p+.335*U+9.167*Z
        b=.92 if i in (9,14,22) else 1.43
        offset=U*sin(b)-Z*cos(b)
        box(insulator,q+1.542*offset,(.107,3.627,3.084),.031,(0,-b,a))
        for s in (-1,1):
            v=q+1.484*s*V
            rod(steel,v,v+3.085*offset,.081)
            rod(alu,v-1.46*Z,v+1.735*offset,.038)
            rod(oxide,v-1.46*Z,(v-1.46*Z).lerp(v+1.735*offset,.68),.058)
        # Folding shield: two skins, corrugation stiffeners, pin hinges and
        # a manual visual position witness. The extension rods lock to the ribs.
        outer=cos(b)*U+sin(b)*Z
        for j in range(-5,6):
            reach=1.78*j/5.44
            seat=q+reach*V
            for t in (0,1):
                d=.073 if t==0 else -.082
                v=seat+outer*d
                rod(oxide if t else alu,v+.148*offset,v+2.97*offset,.029,8)
            if j%2==0:
                disc(alu,seat,U.cross(Z),.118,.368,18)
                disc(oxide,seat,U.cross(Z),.127,.153,18)
                for sign in (-1,1):
                    pin=seat+sign*.183*V
                    disc(steel,pin,V,.064,.073,12)
                    disc(oxide,pin+.041*sign*V,V,.039,.023,6)
        for face in (.153,.826,1.556,2.229,2.95):
            v=q+offset*face-outer*.109
            rod(alu,v-1.776*V,v+1.776*V,.032,8)
            for j in (-1,1):
                stop=v+1.751*j*V
                disc(steel,stop-.026*outer,outer,.032,.051,8)
        for j in (-1,1):
            edge=q+V*j*1.781
            rod(steel,edge+.086*offset,edge+3.087*offset,.069,12)
            rod(black,edge+.099*offset-outer*.077,edge+3.019*offset-outer*.077,.024,8)
            v=q+V*j*1.484
            for lug in (v-1.46*Z,v+1.735*offset):
                disc(oxide,lug,V,.148,.18,16)
                disc(steel,lug,V,.092,.219,18)
                disc(alu,lug,V,.064,.257,8)
            # Bubble seal and retaining frame on the cabin side.
            pos=p-.137*U+1.766*j*V+5.329*Z
            rod(black,pos-.056*j*V,pos-.056*j*V+3.693*Z,.018,8)
            for k in range(9):
                foot=pos+(.152+.412*k)*Z
                disc(oxide,foot,U,.032,.031,16)
                disc(alu,foot-.023*U,U,.021,.019,6)
            pencil=pos-.012*U-1.241*j*V-.055*Z
            rod(black,pencil-.11*V,pencil+.11*V,.017,10)
            cable(oxide,[pencil+.11*V,pencil+.146*V-.056*U,pencil+.196*V-.086*U-.015*Z,
                         pencil+.291*V-.046*U-.04*Z],.007,6)
        # Adjacent pressure lights meet a lower replaceable sacrificial pane.
        cross=p-.057*U+6.259*Z
        box(oxide,cross,(.202,3.482,.104),.018,rot)
        box(black,cross+.084*U,(.047,3.459,.158),.009,rot)
        for side in [-1,1]:
            box(steel,cross-.071*U+1.631*side*V,(.087,.198,.191),.015,rot)
            for direction in [-1,1]:
                disc(alu,cross-.137*U+1.63*side*V+.057*direction*Z,U,.014,.036,6)
        if i in (3,5,8,10,14):
            box(oxide,p-.092*U+7.161*Z,(.219,.106,3.93),.018,rot)
            box(black,p+.018*U+7.161*Z,(.026,.141,3.84),.004,rot)
        # Fine embedded heater traces and an identification plate on the rim.
        for k in (-1,1):
            a0=p+.037*U+V*1.624*k+Z*5.34
            rod(brass,a0,a0+Z*3.659,.0024,5)
        panel=p-.166*U-1.129*V+6.259*Z
        sticker('id'+str(i),panel,-U,.217,.072)

        for d in (.052,.196):
            q=p+d*U+7.172*Z
            g.add(glass,[q+u*V+v*Z for u,v in ((-1.76,-1.941),(1.76,-1.941),(1.76,1.941),(-1.76,1.941))],[(0,1,2,3)])
        for t in [1.15,2.5,3.85]:
            box(insulator,p+.313*U+t*Z,(.083,3.953,1.32),.027,rot)
    else:
        box(steel,p+.146*U+5.148*Z,(.292,2*half_bay+.08,10.34),0,rot)
        for t in range(3):
            q=p+(1.91+3.176*t)*Z
            if i!=12:
                box(liner if (i+t)%4 else trim,q-.075*U,(.142,3.899,3.112),.048,rot)
                box(insulator,q+.354*U,(.135,3.927,3.135),.044,rot)
                for k in [-1,1]:
                    box(alu,q+.425*U+.983*k*V,(.051,.085,3.16),0,rot)
    q=p+half_bay*V
    for d,m in [(-.197,alu),(.411,trim)]:
        box(m,q+d*U+5.233*Z,(.34,.206,10.14),0,rot)
    for zz in [1.124,4.22,9.747,10.17]:
        if zz==4.22 and i in (0,12,21):
            continue
        box(steel,p+.415*U+zz*Z,(.234,4.303,.24),0,rot)
    for d in [-.752,.14]:
        q=p+half_bay*V+d*U
        rod(oxide,q+.5*Z,q+10.113*Z,.118)
        for zz in [1.12,4.19,8,9.66]:
            disc(alu,q+zz*Z,Z,.143,.166,12)
    for j in range(6):
        q=p+half_bay*V
        rod(steel,q-.752*U+Z*(1+1.5*j),q-.087*U+Z*(1.73+1.5*j),.061,8)
        rod(steel,q-.087*U+Z*(1.73+1.5*j),q-.752*U+Z*(2.5+1.5*j),.061,8)
    g.finish()

g=Part("Compression ribs and insulated roof")
for i in range(24):
    a=i*pi/12
    ray=X*cos(a+pi/24)+Y*sin(a+pi/24)
    adjacent=X*cos(a-pi/24)+Y*sin(a-pi/24)
    for j in range(8):
        u0=.5*pi*j/10
        u1=.5*pi*(j+1)/10
        for outer in [0,1]:
            t=outer*.47
            side=lambda angle,d: O+d*((16.16+t)*cos(angle))+Z*(10.22+(5.45+t)*sin(angle))
            m=(basalt if i%4==3 and j<4 else insulator) if outer else liner
            patch=[side(u0,adjacent),side(u0,ray),side(u1,ray),side(u1,adjacent)]
            g.add(m,patch,[(0,1,2,3) if outer else (3,2,1,0)])
            for h in (0,2):
                rod(alu if outer else oxide,patch[h],patch[3-h],.093 if h==0 else .063,8)
            rod(steel,patch[0],patch[1],.07,8)
            if not outer:
                first=patch[0]-.503*Z
                last=patch[3]-.503*Z
                rod(alu,first,last,.091,8)
                rod(steel,first,patch[3],.044,8)
                rod(alu,first,patch[0],.066,8)
            if outer and j in [1,4,6]:
                mid=(patch[0]+patch[1])/2
                rod(steel,mid,(patch[2]+patch[3])/2,.044,8)
for r,z,m in [(5.39,15.395,alu),(4.9,15.59,liner),(5.23,15.997,basalt),(4.95,16.285,insulator)]:
    disc(m,O+z*Z,Z,r,.422,96)
for z in [9.892,10.347,10.679]:
    ring(alu,O+Z*z,Z,15.36,16.675,.128,96)
for i in range(8):
    a=tau*i/8
    p=O+3.44*(X*cos(a)+Y*sin(a))+16.463*Z
    box(oxide,p+Z*.32,(1.991,1.294,.69),.061,(0,0,a))
    box(insulator,p+Z*.701,(1.84,1.156,.144),.046,(0,0,a))
    for k in range(6):
        q=p+(-.419+.167*k)*(Y*cos(a)-X*sin(a))
        box(alu,q+.791*Z,(1.699,.038,.074),0,(0,0,a))
g.finish()

section=zones["Ports"]
# Transition sleeve from south lock.
g=Part("M03 lock extension")
ring(steel,(0,42.019,2.65),Y,1.2,2.376,.039,96)
ring(alu,(0,42.123,2.65),Y,1.2,1.506,.217,96)
ring(liner,(0,46.141,2.65),Y,1.542,1.704,8.18,96)
ring(insulator,(0,46.108,2.65),Y,1.698,1.825,8.09,96)
for j in range(6):
    y=42.188+1.557*j
    q=Vector((0,y,2.65))
    ring(steel,q,Y,1.474,1.897,.103,64)
    ring(alu,q+.065*Y,Y,1.467,1.832,.036,64)
    for k in range(5):
        a=pi*(.2*k+.1)
        p=q+1.47*(X*cos(a)+Z*sin(a))
        box(oxide,p,(.148,.181,.121),.017,(0,pi/2-a,0))
        if k in (0,4):
            disc(lamp_warm,p-.068*(X*cos(a)+Z*sin(a)),(cos(a),0,sin(a)),.055,.021,16)
    if j%2==0:
        for s in [-1,1]:
            q=Vector((s*1.221,y,.02))
            disc(basalt,q,Z,.45,.204,24)
            disc(alu,q+Z*.318,Z,.157,.62)
            rod(steel,q+.51*Z,q+1.614*Z,.113)
    if j<5:
        box(tread_plate,(0,y+.792,1.531),(1.841,1.565,.069),.012)
        for s in [-1,1]:
            rod(orange,(1.277*s,y,2.363),(1.277*s,y+1.557,2.363),.03)
            rod(alu,(1.277*s,y,2.363),(1.49*s,y,2.363),.043)
            for t in range(3):
                z=3.146+t*.116
                x=s*sqrt(1.45**2-(z-2.65)**2)
                rod([oxide,alu,blue][t],(x,y,z),(x,y+1.557,z),.044)
            # Double-wall access liners held back by quarter-turn clips.
            for k in (-1,1):
                p=Vector((1.385*s,y+.803,2.921+.143*k))
                cable(alu if k>0 else black,[p-.72*Y,p-.36*Y-.01*Z,p+.39*Y+.008*Z,p+.701*Y],.014,7,3)
                p=Vector((1.352*s,y+.78+.479*k,2.359))
                disc(steel,p,Y,.054,.062,18)
                rod(alu,p,p+.132*s*X,.028)
                disc(black,p-.075*s*X,Y,.043,.042,20)
                p=Vector((s*1.134,y+.821+.543*k,1.962))
                box(alu,p,(.235,.139,.093),.007)
                disc(oxide,p-X*s*.122,X,.032,.019,6)
            p=Vector((s*1.413,y+.797,2.648))
            if (j==2 and s>0) or (j==4 and s<0):
                box(oxide,p,(.234,1.101,.446),.021)
                box(graphite,p-.123*s*X,(.026,1.042,.41),.003)
                for k in range(19):
                    v=p-.154*s*X+Y*(k-9)*.037
                    box(steel,v,(.025,.013,.343),.002,(0,0,.36*s))
                sticker("HEPA",p-.17*s*X+Y*.415,-s*X,.206)
            elif j in (0,1,3):
                box(trim,p,(.093,.88,.336),.016)
                box(ivory,p-.053*s*X,(.032,.851,.302),.011)
                v=p-.075*s*X
                sticker("id"+str(j+(12 if s>0 else 6)),v+Y*.22,-s*X,.245)
                sticker("TRANSFER" if j==1 else "LOOP B",v-Y*.183,-s*X,.331)
                for k in (-1,1):
                    for t in (-1,1):
                        disc(steel,v+Y*.398*k+Z*.124*t,X,.011,.011,6)
            for k in range(5):
                p=Vector((s*(.468+.114*k),y+.812,2.65+sqrt(1.432**2-(.468+.114*k)**2)))
                rod([black,oxide,alu,steel,black][k],p-.813*Y,p+.741*Y,.041 if k!=0 else .056)
                for h in (-1,1):
                    disc(trim,p+h*.627*Y,Y,.057,.064,12)
                    rod(steel,p+h*.627*Y,p+h*.627*Y+.088*Z,.018)
            for k in (-1,1):
                v=Vector((s*1.275,y+.772+.584*k,2.36))
                disc(steel,v,Y,.049,.082,20)
                disc(oxide,v+.044*Y,Y,.039,.011,20)
                rod(alu,v,v+s*X*.161,.021)


        if j%2==0:
            box(steel,(0,y+.81,4.082),(.374,1.414,.121),.022)
            box(black,(0,y+.81,4.018),(.317,1.37,.047),.014)
            box(lamp_warm if j!=2 else lamp_white,(0,y+.81,4.001),(.234,1.296,.046),.009)
            for k in (-1,1):
                box(alu,(0,y+.81+k*.634,3.987),(.323,.052,.054),.006)
                for h in (-1,1):
                    disc(oxide,(h*.128,y+.81+k*.634,3.959),Z,.014,.016,6)
            for h in range(12):
                box(steel,(0,y+.81+(h-5.5)*.096,3.974),(.239,.004,.011))
            panel_light((0,y+.81,3.936),(.25,1.26),[23,0,12,0,19][j],(.91,.95,1) if j==2 else (1,.726,.489))
for j in range(3):
    box(steel,(0,50.391+.346*j,1.537-.179*j),(1.984,.345,.082),.009)
    box(yellow,(0,50.521+.346*j,1.583-.179*j),(1.918,.058,.015))
for s in [-1,1]:
    rod(orange,(s*.924,50.267,2.461),(s*1.269,51.446,1.97),.035)
    rod(alu,(s*1.269,51.446,1.97),(s*1.269,51.446,1),.041)
g.finish()

g=Part("Cross station / pressure dock")
for a in (pi,7*pi/4):
    ray=X*cos(a)+Y*sin(a)
    side=Z.cross(ray)
    c=O+ray*15.74+Z*4.8
    for r,depth,off,m in [(1.884,.113,.114,steel),(1.78,.186,.282,alu),(1.587,.074,.395,oxide),(1.511,.109,.422,ivory)]:
        ring(m,c-ray*off,ray,1.382,r,depth,64)
    for sign in [-1,1]:
        v=c+side*sign*1.29-Z*.773
        rod(orange,v-ray*.28,v-ray*.79,.042)
        rod(steel,v-ray*.79,v-ray*.79-.526*Z,.047)
    box(steel,c-.287*ray-Z*1.312,(1.411,1.227,.073),.017,(0,0,a))
    box(lamp_warm,c-.488*ray+Z*1.811,(.164,1.14,.088),.018,(0,0,a))
    panel_light(c-.89*ray+Z*1.758,(.423,1.35),22,(1,.81,.6))
g.finish()

# Eastern open EVA vestibule with storage bins, dust demarcation and swung pressure plug.
g=Part("Egress   /   05")
c=Vector((15.76,66,5.4))
ring(alu,c+X*3.14,X,1.779,1.891,6.224,96)
ring(insulator,c+X*3.14,X,1.889,2.001,6.224,96)
for j in range(5):
    q=c+X*(.157+1.485*j)
    ring(steel,q,X,1.706,2.051,.129,64)
    ring(alu,q+.103*X,X,1.704,2.011,.077,64)
    if j==4:
        ring(insulator,q+.065*X,X,1.35,1.892,.164,88)
        ring(steel,q+.129*X,X,1.35,1.545,.177,88)
        for k in range(40):
            v=q+.241*X+1.476*(Y*cos(k*pi/20)+Z*sin(k*pi/20))
            disc(oxide,v,X,.027,.073,6)
    else:
        box(used,q+X*.739-Z*1.228,(1.47,2.309,.081),.012)
        for k in range(14):
            box(steel,q+X*(k+.5)*.106-Z*1.18,(.043,2.15,.018))
        for s in [-1,1]:
            v=q+s*Y*1.466
            box(trim,v+.731*X-Z*.165,(1.337,.391,1.168),.046)
            for k in range(3):
                box(oxide,v+.71*X-s*Y*.197+Z*(k*.346-.48),(1.27,.014,.331),.006)
                box(ivory,v+.71*X-s*Y*.211+Z*(k*.346-.48),(1.25,.024,.306),.007)
                box(steel,v+.216*X-s*Y*.236+Z*(k*.346-.48),(.098,.037,.062))
            # Recessed service lights with heat sink, clamps and louvered cover.
            housing=v+.714*X+Z*.787
            box(oxide,housing,(1.241,.205,.191),.022)
            box(alu,housing-s*Y*.106,(1.191,.022,.155),.009)
            box(lamp_white if j!=2 else lamp_warm,housing-s*Y*.127,(1.104,.025,.101),.009)
            for k in (-1,1):
                p=housing+.556*k*X
                box(steel,p,(.071,.283,.214),.009)
                disc(black,p-.146*s*Y,Y,.029,.012,12)
                disc(alu,p-.156*s*Y,Y,.014,.008,6)
                rod(alu,p,p+s*Y*.069-.142*Z,.041)
            for k in range(7):
                box(oxide,housing-s*.143*Y+X*.139*(k-3),(.008,.024,.113),.003)
            for k in range(3):
                p=housing+.161*Z-s*Y*(.131+k*.056)
                cable(blue if k==0 and s<0 else black,[p-X*.69,p-X*.53,p-.012*Z,p+X*.621,p+X*.731],.017,7,3)
                for h in (-1,1):
                    disc(steel,p+.42*h*X,X,.026,.026,12)
            panel_light(housing-s*Y*.198,(1.051,.157),[8,14,5,17][j],(.809,.876,1) if j!=2 else (1,.715,.43),(0,-s,-.738))
            for k in range(3):
                p=v+.71*X-s*Y*.234+Z*(k*.346-.48)
                for h in (-1,1):
                    b=p-X*.348-.031*s*Y+Z*h*.044
                    disc(steel,b,Y,.029,.067,14)
                    disc(oxide,b-.041*s*Y,Y,.016,.023,6)
                if (j+k+(s>0))%3:
                    sticker("id"+str(3*j+k+(12 if s>0 else 0)),p+X*.361,-s*Y,.223)
                else:
                    sticker(["CHARGE","ISOLATE","EMERGENCY"][k],p+X*.287,-s*Y,.315)
                b=p+X*.029-.012*s*Y
                box(oxide,b,(.313,.019,.102),.004)
                rod(steel,b+.121*X-.05*s*Y,b-.121*X-.05*s*Y,.012)
                for h in (-1,1):
                    rod(steel,b+.121*h*X,b+.121*h*X-.057*s*Y,.012)


            rod(orange,v-.284*Y*s-.719*Z,v-.284*Y*s-.719*Z+1.49*X,.034)
for y in [64.562,67.438]:
    q=Vector((20.71,y,.01))
    disc(basalt,q,Z,.721,.211,32)
    rod(steel,q,q+Z*4.51,.195)
    rod(alu,q+.123*Z,q+X*1.026+Z*4.144,.089)
    rod(alu,q+.123*Z,q-X*1.36+Z*4.144,.089)
q=Vector((23.394,64.43,5.4))
disc(insulator,q,Y,1.524,.168,72)
ring(steel,q,Y,1.406,1.598,.214,72)
disc(steel,q-.189*Y,Y,.331,.266,32)
for i in range(10):
    rod(alu,q-.107*Y,q-.107*Y+1.344*(X*cos(i*pi/5)+Z*sin(i*pi/5)),.043)
for s in [-1,1]:
    v=q-1.349*X+.52*Z*s
    disc(alu,v,Z,.113,.44)
    rod(steel,v,v-.491*X,.075)
g.finish()

section=zones['Mezzanine']
g=Part("Transfer steps")
for a,side in [(7*pi/4+pi/24,-1)]:
    u=X*cos(a)+Y*sin(a)
    v=Z.cross(u)*side
    for k in range(4):
        p=O+13.327*u+(.146+.271*k)*v+(4.105-.177*k)*Z
        box(steel,p,(2.269,.291,.138),.013,(0,0,a))
        box(yellow,p+.116*v+.075*Z,(2.183,.031,.014),0,(0,0,a))
g.finish()
for i in [*range(0,15),21,22,23]:
    a=tau*i/24
    U=cos(a)*X+sin(a)*Y
    V=Z.cross(U)
    g=Part(f'Upper gallery {i+1:02}')
    level=3.48 if i in (12,21) else 4.21
    p=O+level*Z
    ring(oxide,p-Z*.142,Z,11.14,15.88,.192,6,a-pi/24,pi/12)
    ring(trim,p-.026*Z,Z,11.15,15.881,.072,8,a-pi/24,pi/12)
    for k in range(3):
        theta=a-pi/24+pi/36*(k+.5)
        ring(deck,p+.016*Z,Z,11.26,15.831,.031,2,theta-pi/72+.003,pi/36-.006)
    q=p+11.29*(U*cos(pi/24)-V*sin(pi/24))
    r=p+11.29*(U*cos(pi/24)+V*sin(pi/24))
    if i==0:
        r+=V*.807
    if i==1:
        q+=Y*.807
    for v in [q,r]:
        rod(steel,v-Z*(level-1.012),v,.101)
        rod(alu,v-.79*Z,v+U*2-.204*Z,.071,8)
        disc(alu,v-.213*Z,Z,.168,.113,12)
        rod(steel,v,v+Z*1.133,.042,8)
    if i not in (0,22):
        for h in [.14,.57,1.112]:
            rod(orange if h>1 else alu,q+h*Z,r+h*Z,.042 if h>1 else .026,8)
        if i not in (3,7,13,14,23):
            for j in range(8):
                t=(j+.5)/8
                rod(oxide,q.lerp(r,t)+Z*.148,q.lerp(r,t)+Z*1.099,.008,5)
    if i in (14,22):
        v=q if i==22 else r
        v=p+(v-p)*1.219
        w=v.lerp(p+(v-p)*1.137,.982)
        for k in [0,1]:
            b=v.lerp(w,k)
            rod(steel,b,b+1.17*Z,.046)
        for h in [.48,1.16]:
            rod(orange if h>1 else alu,v+Z*h,w+Z*h,.039)
    # Soffit services, underslung task lights and lower cable trays.
    for k,m in enumerate((oxide,alu,ivory,blue)):
        x=11.91+.264*k
        v=p+x*U-.437*Z
        w=V*(x*half_bay/wall)
        rod(m,v-w,v+w,.114 if k==0 else .087,10)
        for s in (-1,1):
            disc(steel,v+s*.87*w,V,.12,.092,10)
    for s in [-1,1]:
        box(steel,p+12.31*U+1.037*V*s-.581*Z,(1.351,.081,.052),0,(0,0,a))
        box(alu,p+11.77*U+s*1.037*V-.363*Z,(.046,.048,.429),0,(0,0,a))
    if i%2 or i in (2,4,6,8):
        lamp=O+13.46*U+Z*(level-.332)
        box(oxide,lamp,(.428,2.36,.177),.018,(0,0,a))
        box(lamp_warm,lamp-.091*Z,(.312,2.308,.038),.009,(0,0,a))
        panel_light(lamp-.168*Z,(.55,1.86),57,(1,.711,.488),-.438*U-Z)
    g.finish()

# Two staircases rise into the upper catwalk from the front.
g=Part("Gallery stairs")
for s in (-1,1):
    # Stair stringers on the 45-degree arc
    rise=3.189/17
    low=O+X*s*4.869-Y*8.906
    forward=(X*s*.99+Y*.141).normalized()
    if s>0:
        low=O+X*6.78-Y*5.61
        forward=(X*.994-Y*.106).normalized()
    side=Z.cross(forward)
    rot=(0,0,atan2(forward.y,forward.x))
    for j in range(17):
        q=low+(j+.5)*.31*forward+Z*(1.019+(j+1)*rise)
        box(steel,q-.037*Z,(.308,1.851,.074),.006,rot)
        box(yellow,q-.133*forward,(.041,1.752,.012),0,rot)
        for k in (-1,1):
            if j%4==0:
                v=q+.874*k*side
                rod(alu,v-.141*Z,v+1.039*Z,.034,8)
                disc(steel,v+.681*Z,Z,.047,.091,8)
    for k in [-1,1]:
        for z,m,r in [(.875,steel,.131),(1.627,alu,.024),(2.247,orange,.04)]:
            q=low+.874*k*side+Z*z
            rod(m,q,q+5.288*forward+3.189*Z,r)
    q=low+5.693*forward+Z*4.116
    box(trim,q,(1.32,1.857,.194),.014,rot)
    for k in [-1,1]:
        rod(steel,q+.881*k*side,q+.881*k*side-3.101*Z,.084)
for i in [-1,1]:
    for j in range(4):
        q=O-12.63*X+Y*i*(.985+.317*j)+Z*(3.48+.1825*(j+1))
        box(trim,q-.05*Z,(2.289,.317,.102),.012)
        box(orange,q-Y*i*.131,(2.26,.045,.013))
g.finish()

section=zones["Optical integration"]
g=Part("Altitude bearings and azimuth stage")
for r,z,h,m in [(3.561,1.153,.282,oxide),(3.395,1.37,.181,trim),(3.142,1.581,.292,steel),(2.93,1.752,.114,orange),(2.81,1.938,.32,ivory)]:
    disc(m,O+Z*z,Z,r,h,80)
for k in range(40):
    a=k*tau/40
    U=cos(a)*X+sin(a)*Y
    disc(steel,O+3.258*U+Z*1.479,Z,.056,.062,6)
    if k%2==0:
        box(oxide,O+2.821*U+Z*1.938,(.081,.343,.212),0,(0,0,a))
optic=O+5.523*Z
direction=Vector((-.749,-.512,.421)).normalized()
horizontal=Z.cross(direction).normalized()
vertical=direction.cross(horizontal)
for s in (-1,1):
    p=optic+2.581*horizontal*s
    for j in (-1,1):
        v=O+horizontal*s*2.188+1.177*j*Z.cross(horizontal)+Z*2.004
        rod(steel,p,v,.194,12)
        rod(ivory,p.lerp(v,.35),v,.264,12)
        rod(oxide,p.lerp(v,.76),p.lerp(v,.81),.298,12)
        disc(alu,v+.147*Z,Z,.289,.277,24)
    disc(oxide,p,horizontal,.733,.664,48)
    disc(insulator,p+horizontal*s*.33,horizontal,.665,.202,40)
    ring(steel,p+horizontal*s*.441,horizontal,.389,.568,.172,48)
    disc(orange,p+horizontal*s*.489,horizontal,.254,.183,36)
    for j in range(12):
        d=Z*cos(j*pi/6)+Z.cross(horizontal)*sin(j*pi/6)
        disc(oxide,p+horizontal*s*.531+.477*d,horizontal,.045,.041,6)
    for j,m in enumerate([oxide,black,alu,black]):
        q=p+.462*horizontal*s-.524*Z+.117*j*Z.cross(horizontal)
        v=O+horizontal*s*2.668+Z*1.916+.122*j*Z.cross(horizontal)
        cable(m,[q,q+horizontal*s*.266-Z*.641,q+horizontal*s*.184-Z*1.281+.229*Z.cross(horizontal),v+.422*s*horizontal+.623*Z,v],.035,8,4)
g.finish()

g=Part("Mirror cell   /   segmented primary and protective petals")
disc(oxide,optic-direction*.393,direction,2.44,.802,96)
for radius,offset,m in [(2.417,-.836,steel),(2.322,.028,alu),(2.4,.154,graphite),(2.317,.264,steel)]:
    ring(m,optic+direction*offset,direction,radius-.084,radius,.143,96)
for j in range(24):
    a=j*tau/24
    U=horizontal*cos(a)+vertical*sin(a)
    V=direction.cross(U)
    p=optic+U*2.437
    rod(alu,p-direction*.826,p+direction*.094,.059)
    rod(steel,p-direction*.632,p-direction*.271+V*.582,.037)
    rod(black,p-.571*direction,p-.522*direction+V*.586,.043)
    if j%3==0:
        rod(steel,p-.854*direction,optic-.911*direction,.086)
disc(steel,optic-direction,direction,.939,.509,64)
disc(navy,optic-direction*1.281,direction,.786,.206,48)
for j in range(-2,3):
    for k in range(-2,3):
        if max(abs(j),abs(k),abs(j+k))>2 or j==k==0:
            continue
        offset=.848*((j+.5*k)*horizontal+.8660254*k*vertical)
        v=optic+offset+direction*(.139+offset.length**2*.028)
        n=(direction-.055*offset).normalized()
        b=(horizontal-n*horizontal.dot(n)).normalized()
        c=n.cross(b)
        for d,r,m in [(0,.488,oxide),(.039,.476,mirrors if (j,k)!=(2,-2) else cyan)]:
            vertices=[v+n*d+r*(b*cos(i*pi/3+pi/6)+c*sin(i*pi/3+pi/6)) for i in range(6)]
            g.add(m,vertices,[tuple(range(6))])
        rod(steel,v-direction*.201,v,.114)
for t in [0,2.0944,4.1888]:
    ray=horizontal*cos(t)+vertical*sin(t)
    q=optic+2.334*ray
    for j in [-1,1]:
        rod(oxide,q+.316*j*direction.cross(ray),optic+2.77*direction+.266*ray,.038)
disc(oxide,optic+2.824*direction,direction,.376,.362,32)
ring(sulphur,optic+2.934*direction,direction,.326,.417,.065,48)
disc(black,optic+.209*direction,direction,.409,.481,48)
g.finish()

g=Part("Clean lift   /   bridge crane")
for s in [-1,1]:
    x=s*8.62
    for y in [55.9,76.1]:
        # Legs stand behind the perimeter gallery rather than in the flight lane.
        rod(steel,(x,y,1),(x,y,10.6),.211)
        disc(alu,(x,y,4.319),Z,.298,.279,16)
        rod(alu,(x,y,8.477),(x,y+(1 if y<66 else -1)*1.887,10.51),.128)
    box(steel,(x,66,10.597),(.446,20.58,.541),.024)
    box(alu,(x,66,10.902),(.539,21.11,.081),.018)
    box(oxide,(x,66,10.337),(.532,20.916,.085),.016)
    box(sulphur,(0,64.251+s*.61,11.584),(17.922,.482,1.14),.032)
    for j in range(16):
        box(steel,(j*1.116-8.37,64.251+s*.61,11.581),(.064,.499,1.096))
    box(oxide,(x,64.251,11.217),(.715,2.489,.428),.039)
    for k in [-1,1]:
        disc(steel,(x,64.251+k*.799,11.111),X,.241,.765,16)
for j in range(8):
    a=Vector((-8.391+j*1.031,63.366,11.483))
    cable(black,[a,a+.282*X-Z*.398,a+.52*X-Z*.522,a+.793*X-Z*.391,a+1.031*X],.043,8,3)
box(oxide,(2.48,64.251,12.319),(2.213,2.111,.362),.052)
disc(steel,(2.48,64.251,12.606),X,.332,1.77,32)
for s in [-1,1]:
    for j in [-1,1]:
        rod(steel,(2.48+s*.568,64.251+j*.23,12.617),(2.48+s*.293,64.251+j*.16,9.311),.021,8)
    disc(sulphur,(2.48+s*.282,64.251,9.292),Y,.283,.538,16)
box(graphite,(2.48,64.251,9.051),(.98,.48,.215),.036)
rod(steel,(2.48,64.251,9.132),(2.48,64.251,8.746),.064)
ring(sulphur,(2.48,64.251,8.558),Y,.176,.293,.153,32,pi*.39,pi*1.586)
g.finish()

# Active work lights, wall wash and adjustable optical alignment lights.
g=Part("Lighting gantry")
for i in range(12):
    a=tau*i/12
    U=cos(a)*X+sin(a)*Y
    V=Z.cross(U)
    q=O+9.27*U+10.041*Z
    for h in [-.69,.69]:
        v=q+h*V
        rod(steel,v,v+3.673*Z,.038,8)
    rod(steel,q-.986*V,q+.986*V,.053,8)
    for j in range(3):
        v=q+(j-1)*.662*V
        box(steel,v-.154*Z,(.489,.627,.271),.034,(0,0,a))
        box(lamp_warm if i in (2,3,8) else lamp_white,v-.299*Z,(.418,.557,.031),.009,(0,0,a))
    panel_light(q-.347*Z,(1.314,1.446),[432,197,757,99,645,516,787,66,510,444,333,549][i],(1,.813,.613) if i in (2,3,8) else (.833,.908,1),-.428*U-Z)
    if i%2==0:
        v=O+14.664*U+9.678*Z
        box(oxide,v,(.428,3.449,.212),.021,(0,0,a))
        box(lamp_white,v+.114*Z,(.32,3.391,.033),.011,(0,0,a))
        panel_light(v+.166*Z,(1.32,1.289),114,(.681,.84,1),-U+Z)
g.finish()

section=zones['Outfitting']
pages={1:(13,),3:(14,12),5:(17,15),6:(16,),7:(18,),8:(18,19),9:(12,),
       10:(19,),11:(15,17),13:(12,),22:(14,),23:(6,13)}
for i in [*range(1,12),13,14,15,16,19,20,21,22,23]:
    a=tau*i/24
    U=cos(a)*X+sin(a)*Y
    V=Z.cross(U)
    rot=(0,0,a)
    p=O+U*14.512
    g=Part(f"Lower cargo sector   {i:02}")
    # Each lower bay has its own work order. Build local to the rack and
    # rotate the finished geometry, including its sew lines and label UVs.
    if i in (2,7,10,19):
        # Unequal shelf loads with a partially emptied tier.
        for z in (1.065,1.757,2.465,3.169):
            box(alu,(0,0,z),(1.13,3.38,.051),.009)
        for side in [-1,1]:
            for j in [-1,1]:
                rod(oxide,(j*.503,side*1.62,1.02),(j*.503,side*1.62,3.31),.053,8)
        for row in range(3):
            cols=3+(row+i)%2
            pitch=3.055/cols
            for col in range(cols):
                if row==2 and col==(i%cols):
                    continue
                location=(col-(cols-1)*.5)*pitch
                bag(1,-.463,location,1.413+row*.699,pitch-.033,.628,i*7+col*3+row,.864)
        if i in (2,10):
            restraint_net(1,-.693,0,1.793,3.22,1.419,6)
    elif i in (4,6,9,14,22):
        # Bottle change station. A missing cylinder leaves its V cradle bare.
        count=5 if i in (6,14) else 4
        for j in range(count):
            y=.68*(j-(count-1)*.5)
            for z in (1.47,2.417):
                box(oxide,(.485,y,z),(.24,.664,.114),.015)
                for sign in (-1,1):
                    rod(alu,(.44,y+sign*.171,z),(-.083,y+sign*.315,z),.03,8)
            if i in (4,9,14) and j==i%count:
                cable(black,[(.38,y,2.921),(.12,y+.07,2.46),(-.21,y,1.779),(-.207,y-.175,1.72),(.337,y-.171,2.03)],.024)
                continue
            height=1.812+.121*cos(i*2+j)
            cylinder_set(1,.036,y,1.06,height,.258,(insulator,steel,trim,ivory)[(i*j+j)%4],i+j)
            sticker('id'+str((i+j)%27),(-.227,y,2.111),-X,.185)
        for z in (1.47,2.417,3.303):
            rod(steel,(.521,-1.726,z),(.521,1.726,z),.051,10)
        for j in (-1,1):
            rod(steel,(.52,1.641*j,1.023),(.52,1.641*j,3.35),.065,10)
    elif i in (3,8,13,16,21):
        # A servicing reel, maintenance panel, hose tails and tester.
        y=.655 if i in (3,13,21) else -.691
        q=Vector((-.09,y,1.949))
        for k in (-1,1):
            rod(steel,q+.413*X,q+.47*X+Z*k*.87,.089)
            rod(oxide,q+.414*X+k*.87*Z,q-.561*X+k*.87*Z,.064)
        disc(steel,q,X,.304,.931,32)
        for sign in (-1,1):
            hub=q+X*sign*.407
            ring(orange if i in (3,16) else trim,hub,X,.625,.68,.047,48)
            for j in range(6):
                spoke=Y*cos(j*pi/3)+Z*sin(j*pi/3)
                rod(oxide,hub+spoke*.232,hub+spoke*.648,.045,8)
        for j in range(10):
            radius=.463+.036*sin(j+.52*i)
            ring(black if i in (3,21) else steel,q+X*(j-4.5)*.072,X,radius-.071,radius,.068,42)
        tip=q-.446*X-.428*Y
        end=q-.519*X-.704*Y+.279*Z
        cable(black,[tip,tip-.168*X-.23*Z,tip-.224*X-.49*Z-.225*Y,end-.019*Z-.194*Y,end],.034,8)
        disc(brass,end,Y,.056,.154,8)
        panel=Vector((.01,-y*1.59,1.942))
        box(oxide,panel,(.961,1.183,1.827),.038)
        box(trim,panel-.497*X,(.056,1.094,1.725),.026)
        display=panel-.543*X+.435*Z
        box(black,display,(.051,.878,.487),.015)
        sticker('lcd'+str((i+5)%18),display-.028*X,-X,.814,.425)
        for j in range(6):
            socket=panel-.566*X+.149*(j-2.5)*Y
            disc(alu,socket,X,.057,.087,14)
            disc(blue if j%3 else black,socket-.055*X,X,.041,.033,10)
            if (i+j)%3==1:
                cable(black,[socket,socket-.139*X,socket-.215*X-.413*Z,
                             socket-.156*X-.644*Z,socket-.109*X-.654*Z+.163*Y,
                             socket-.554*Z+.166*Y],.019,7)
        box(steel,(.36,0,1.062),(.307,3.383,.102),.01)
        box(steel,(.36,0,2.897),(.307,3.383,.113),.01)
    else:
        for k in [-1,0,1]:
            q=Vector((0,k*1.202,0))
            n=5+(i+k)%5
            pitch=2.034/n
            box(oxide,q+2.076*Z,(1.117,1.165,2.072),.016)
            for j in range(n):
                opened=.169 if (j==n-3 and k==i%3-1) else 0
                v=q-(.576+opened)*X+Z*(1.061+(j+.5)*pitch)
                if opened:
                    box(steel,v+.117*X,(.239,1.038,pitch-.049),.009)
                box(trim if j not in (2,6) else graphite,v,(.064,1.084,pitch-.026),.009)
                sticker('id'+str((i*3+j)%27),v-.035*X+.327*Y,-X,.188)
                for l in [-1,1]:
                    rod(steel,v-.082*X+.44*l*Y-.067*Z,v-.082*X+.44*l*Y+.067*Z,.019,8)
    orientation=Matrix.Rotation(a,3,'Z')
    g.verts=[p+orientation@Vector(v) for v in g.verts]
    if i in (1,3,5,6,7,8,9,10,11,13,22,23):
        # Instrument consoles set back from the window mullions.
        h=p+4.222*Z
        box(oxide,h+.372*Z,(.919,2.891,.742),.046,rot)
        box(trim,h+.823*Z,(1.246,3.068,.165),.029,rot)
        box(teal,h+.918*Z,(1.119,2.942,.032),.011,rot)
        for k in ((1,) if i in (6,10,13,22) else (-1,) if i in (1,7,9) else (-1,1)):
            v=h+.679*k*V+.141*U+(1.298+.044*sin(i))*Z
            box(graphite,v,(.114,1.187,.67),.021,rot)
            rod(steel,v+.107*U,v+.107*U-.476*Z,.048)
            page=pages[i][0 if k<0 or len(pages[i])==1 else 1]
            sticker('lcd'+str(page),v-.061*U,-U,1.148,.604)
            # The units have a recessed gasket and a narrow lower input rail.
            for side in [-1,1]:
                edge=v+side*.587*V
                box(oxide,edge-.054*U,(.026,.017,.656),.004,rot)
                for dz in [-.316,.318]:
                    disc(steel,edge-.067*U+dz*Z,U,.004,.004,8)
                for j in range(14):
                    slot=edge+U*.011+(j-6.5)*Z*.031
                    box(black,slot+.007*side*V,(.066,.008,.017),.002,rot)
            for j in range(6):
                pos=v-.061*U+(.489-.029*j)*V-.317*Z
                box(oxide if j%2 else trim,pos,(.008,.021,.015),.002,rot)
            disc(ok if page%4 else hold,v-.061*U-.519*V-.318*Z,U,.006,.006,8)
            arm=v+.153*U
            box(steel,arm+.024*U-.261*Z,(.083,.298,.202),.015,rot)
            for side in [-1,1]:
                disc(oxide,arm+side*.149*V-.229*Z,V,.068,.029,16)
                disc(alu,arm+side*.163*V-.229*Z,V,.033,.012,8)
            cable(oxide,[v+.066*U-.163*V,v+.253*U-.228*V-.087*Z,
                         v+.31*U-.177*V-.288*Z,v+.298*U-.041*V-.389*Z],.009,6)
            keyboard=h+.679*k*V-.314*U+.952*Z
            box(graphite,keyboard,(.241,.608,.039),.013,rot)
            for row in range(5):
                for col in range(16):
                    if row==4 and 4<=col<10:
                        continue
                    switch=keyboard+U*(.074-.037*row)+V*(col-7.5)*.0368
                    cap=trim if (col>12 and row<2) or row==0 else black
                    box(cap,switch+Z*.023,(.032,.032,.014),0,rot)
            box(oxide,keyboard-.074*U-.033*V+.023*Z,(.032,.212,.014),.003,rot)
            cable(black,[keyboard+U*.077-V*.276,keyboard+.19*U-.24*V,
                         keyboard+.33*U-.246*V,keyboard+.71*U-.236*V-.032*Z],.007,6)
            cable(black,[v+.067*U,v+.187*U+.262*V-.24*Z,v+.179*U+.366*V-.402*Z,v+.048*U+.319*V-.438*Z],.014,6,3)
        # Loose working items stay behind low restraints. Small differences
        # between benches reflect the experiment and the last operator.
        writing=h-.243*U-1.113*V+.949*Z
        if i in (3,5,8,11,13,23):
            tilt=a+.132*sin(i)
            orientation=(0,0,tilt)
            board=writing+.018*Z
            box(navy,board,(.401,.292,.039),.016,orientation)
            box(linen,board+.022*Z,(.369,.269,.018),.004,orientation)
            sticker('list'+str((i+1)%4),board+.032*Z,Z,.248,.35,tilt=tilt-pi/2)
            box(steel,board+.139*U+.041*Z,(.041,.136,.019),.005,orientation)
            v=board-.018*U+.187*V+.021*Z
            rod(black,v-.083*U,v+.074*U,.008,10)
            rod(alu,v+.074*U,v+.085*U,.009,10)
            rod(blue,v-.096*U,v-.054*U,.009,12)
            cable(navy,[v-.092*U,v-.199*U+.041*V-.016*Z,
                        v-.223*U-.166*V-.048*Z,v-.121*U-.221*V-.024*Z],.0025,6)
        if i in (1,6,7,9,10,22):
            q=h-.14*U-(.472 if i in (6,10,22) else -.472)*V+.956*Z
            for j in range(2+i%2):
                v=q+(j-1)*.163*V
                box(oxide,v,(.249,.146,.037),.008,rot)
                box(sage,v+Z*.023,(.24,.133,.021),.003,rot)
                for k in [-1,1]:
                    p0=v+.087*U*k+.041*Z
                    disc(trim,p0,Z,.021,.011,12)
                    disc(black,p0+.006*Z,Z,.011,.012,12)
                for k in range(3):
                    p0=v+(k-1)*V*.041+.038*Z
                    box(black,p0,(.112,.033,.014),.002,rot)
                    for m in range(7):
                        box(alu,p0+U*(m-3)*.013+.009*Z,(.003,.029,.004),0,rot)
        if i in (1,3,7,8,9,10,13,22):
            # An open cell carrier, folded anti-static mat and anchored probe.
            holder=h-.191*U+1.167*V+.967*Z
            box(oxide,holder,(.337,.294,.066),.013,rot)
            box(black,holder+.037*Z,(.317,.273,.016),.008,rot)
            for k in [-1,0,1]:
                pin=holder+k*.081*V+.069*Z
                if k!=0 or i%3:
                    rod(alu,pin-.126*U,pin+.126*U,.029,18)
                    rod(brass,pin+.09*U,pin+.124*U,.032,14)
                    rod(liner,pin-.074*U,pin+.029*U,.031,18)
            bar0=holder+.172*U+.018*Z
            bar1=bar0+.223*U+.208*Z
            for k in [-1,1]:
                rod(alu,bar0+V*k*.132,bar1+V*k*.132,.009,8)
            box(oxide,(bar0+bar1)*.5,(.312,.287,.023),.008,(0,-.751,a))
            box(black,(bar0+bar1)*.5-.013*U+.014*Z,(.297,.258,.018),.003,(0,-.751,a))
        for j in range(3):
            p0=h-.461*U+(j-1)*.783*V+.193*Z
            box(graphite,p0,(.036,.71,.251),.006,rot)
            for k in range(5):
                box(oxide,p0-.022*U+(k-2)*.043*Z,(.032,.594,.026),0,rot)
            sticker("id"+str((i+j)%27),p0-.024*U+.16*Z,-U,.171)
        for k in [-1,1]:
            box(orange,h+k*1.389*V+.891*Z,(1.19,.041,.064),0,rot)
        if i in (3,7,10):
            q=h-.984*U
            disc(oxide,q+.252*Z,Z,.123,.509,16)
            box(navy,q+.491*Z,(.466,.487,.093),.041,rot)
            box(navy,q-.242*U+.773*Z,(.103,.483,.557),.042,rot)
            disc(steel,q+.097*Z,Z,.29,.116,16)
    g.finish()

bevel_profile.cache_clear()

section=zones['Structure']
# Service feedthroughs emerge between the shield tiles and the catwalk bus.
for i in [0,1,2,4,7,9,10,11,12,15,16,18,20,21,23]:
    a=tau*i/24
    U=X*cos(a)+Y*sin(a)
    V=Z.cross(U)
    p=O+U*14.729
    r=(0,0,a)
    g=Part(f'Feedthrough   {i+1:02d}')
    h=9.44
    for j in range(5):
        rad=13.907+.237*j
        v=p+(rad-14.729)*U+Z*(h+.256*j)
        rod([oxide,insulator,alu,trim,steel][j],v-2.077*V,v+2.077*V,.111+j*.014,12)
        for s in [-1,1]:
            disc(steel,v+1.692*s*V,V,.167+j*.013,.136,16)
            disc(black,v+1.59*s*V,V,.139+j*.013,.058,16)
            if i in (2,4,11,15,16,18):
                v2=p+(rad-14.729)*U+Z*(h+.256*j)
                rod(steel,v2+1.951*s*V,v2+1.951*s*V+.741*Z,.151+j*.014,12)
    for s in [-1,1]:
        box(steel,p+1.946*s*V+10.264*Z,(1.986,.361,1.977),.066,r)
        box(trim,p-1.018*U+1.946*s*V+10.264*Z,(.111,.241,1.839),.012,r)
    if i not in (0,4,7,9,10,12,18,22):
        q=p+Z*7.382
        box(oxide,q+.61*U,(.81,3.212,3.88),.043,r)
        if i%3:
            for k in range(3):
                v=q+.124*U+V*(k-1)*.978
                box(alu,v,(.181,.938,3.682),.026,r)
                box(insulator if k!=1 else trim,v-.092*U,(.037,.884,3.352),.021,r)
                sticker('id'+str((i+k)%27),v-.114*U+.566*Z,-U,.355)
                for j in range(6):
                    box(oxide,v-.131*U-Z*(.742+.067*j),(.039,.591,.029),0,r)
                rod(steel,v-.17*U-.342*V+.109*Z,v-.17*U-.342*V-.491*Z,.039)
        else:
            for k in range(8):
                v=q+.046*U+V*(k-3.5)*.348
                rod([steel,ivory,alu,blue][k%4],v-1.751*Z,v+1.939*Z,.113)
                for z in [-1.441,1.002]:
                    disc(steel,v+z*Z,Z,.132,.098,12)
            for z in [-1.156,.072,.757]:
                box(steel,q-.11*U+Z*z,(.107,2.996,.131),0,r)
        for j in range(6):
            v=p-1.132*U+1.613*V+Z*(9.339+.064*j)
            w=q-.066*U+V*(1.458-.079*j)-Z*1.643
            cable([black,alu,linen,black,oxide,blue][j],[v,v-.229*Z,w*.28+v*.72-.348*U,w*.68+v*.32-U*(.338+.186*sin(j)),w-.275*U-.027*Z,w],.028+j*.004,8,4)
            disc(alu,w,U,.067,.145,10)
    g.finish()

section=zones['Outfitting']
# Temporary carts, lift slings, qualification cases and mobile power cabinets.
for j,(x,y,a) in enumerate([(-4.128,54.05,1.06),(-9.284,63.311,.362),(-9.364,70.181,.773),(-4.521,74.041,.284),(1.204,71.338,2.91),(8.747,65.231,1.114),(8.172,60.914,1.518),(-4.908,64.227,1.571)]):
    p=Vector((x,y,1.019))
    U=X*cos(a)+Y*sin(a)
    V=Z.cross(U)
    rot=(0,0,a)
    g=Part(f'Cleanroom GSE   {j+1:02}')
    for h in [-1,1]:
        for k in [-1,1]:
            v=p+U*.627*h+V*.391*k
            disc(black,v+Z*.109,V,.107,.093,16)
            disc(alu,v+Z*.109,V,.056,.111,12)
            rod(oxide,v+.109*Z,v+.332*Z,.034,8)
    box(alu,p+.341*Z,(1.582,1.021,.086),.026,rot)
    for h in [-1,1]:
        v=p-U*.741+V*.425*h
        rod(steel,v+.342*Z,v+Z*1.183,.033)
    rod(orange,p-.741*U-.425*V+1.183*Z,p-.741*U+.425*V+1.183*Z,.032)
    for k in range(1+(j%3)):
        q=p+Z*(.636+.532*k)
        box(linen if j%3 else navy,q,(1.352,.905,.51),.068,rot)
        for s in [-1,1]:
            box(sage,q+.462*s*V,(1.352,.024,.061),0,rot)
            box(steel,q+.684*s*U,(.032,.113,.152),0,rot)
            box(nylon,q+.481*s*U,(.053,.926,.527),.009,rot)
            sticker('id'+str(j*3+k),q+.464*s*V+.109*Z,V*s,.246)
    g.finish()


section=zones['Structure']
# Wrapped ceiling supply trunks. Foil seams wrap around the flexible bellows at each panel join.
for i in (0,1,3,5,6,8,10,11,12,14,16,17,20,22):
    a=i*pi/12
    U=cos(a)*X+sin(a)*Y
    V=Z.cross(U)
    g=Part(f'Overhead   /   zone {i+1:02}')
    for k in range(2):
        d=(k-.5)*.814
        prev=None
        for j in range(17):
            t=.134+.943*j/16
            v=O+U*(15.41*cos(t))+V*d+Z*(9.867+5.037*sin(t))
            n=(-U*(15.41*sin(t))+Z*(5.037*cos(t))).normalized()
            width=.224 if k==0 else .147
            if prev is not None:
                rod(liner if (i+k)%4 else alu,prev,v,width,12)
            if j%2==0:
                disc(steel,v,n,width+.013,.095,12)
                disc(black,v+.075*n,n,width+.003,.058,12)
                disc(alu,v-.055*n,n,width+.014,.042,12)
                w=U*cos(t)+Z*sin(t)
                rod(steel,v,v+w*.924,.034,8)
            prev=v
    for k in range(4):
        points=[]
        for j in range(9):
            t=.172+.88*j/8
            v=O+U*(15.41*cos(t))+V*(-.754+.042*k)+Z*(9.491+5.157*sin(t))
            points.append(v-.109*(j%2)*Z-.016*k*Z)
        cable([oxide,black,alu,orange][k],points,.025+k*.002,6,3)
    g.finish()

# Cable rack curving along the upper crane rail. Drop leads serve the inspection catwalk.
g=Part("Upper lighting bus")
for q,m in enumerate([steel,black,liner,red,oxide,alu,steel]):
    radius=10.75+.098*q
    ring(m,O+Z*11.217,Z,radius,radius+.074,.076,128)
for j in range(32):
    a=tau*j/32
    U=X*cos(a)+Y*sin(a)
    V=Z.cross(U)
    v=O+11.08*U+Z*11.111
    box(alu,v,(.982,.125,.099),0,(0,0,a))
    for h in [-1,1]:
        w=v+U*.429*h
        rod(steel,w,w+Z*3.373,.028,8)
    if j%4==1:
        for k in range(4):
            w=v+V*.086*k
            cable(black if k%3 else oxide,[w,w-Z*.647-U*.099,w-Z*(.967+.047*k)-.718*U,w-Z*.996-1.747*U,w-Z*.969-2.144*U-.3*V],.024,6,3)
g.finish()

section=zones['Optical integration']
g=Part("Assembly fixture   /   travel limit, drives and encoder")
# Accessible moving cable race, removable motor housings and pads at the foot of each fork.
for i in range(22):
    a=i*tau/22
    U=cos(a)*X+sin(a)*Y
    V=Z.cross(U)
    r=(0,0,a)
    v=O+3.167*U+Z*1.658
    box(alu if i%3 else oxide,v,(.144,.566,.371),.017,r)
    box(graphite,v+U*.081,(.031,.429,.218),.007,r)
    if i%4:
        for k in range(4):
            box(steel,v+U*.112+Z*(k-1.5)*.039,(.056,.336,.012),0,r)
    else:
        sticker('id'+str(i),v+.105*U,U,.311)
    if i%3==1:
        q=v+.514*U-.341*Z
        box(oxide,q,(.404,.541,.499),.021,r)
        box(trim,q+.216*U,(.034,.447,.389),.011,r)
        sticker('CAUTION',q+.236*U+.077*Z,U,.273)
        for k in range(3):
            w=q+V*.09*(k-1)+Z*.226
            disc(alu,w,Z,.039,.093,10)
            cable([black,oxide,blue][k],[w,w+Z*.152,w+Z*.276-U*.066,v+V*.09*(k-1)+U*.109],.018,6,3)
for s in (-1,1):
    p=optic+horizontal*s*2.581
    r=(0,0,atan2(horizontal.y*s,horizontal.x*s))
    for j in range(22):
        radial=Z*cos(j*tau/22)+Z.cross(horizontal)*sin(j*tau/22)
        q=p+.537*s*horizontal+.581*radial
        disc(alu,q,horizontal,.023,.071,6)
    for j in [-1,1]:
        u=O+horizontal*s*2.188+1.177*j*Z.cross(horizontal)+Z*2.004
        axis=(p-u).normalized()
        for k in [.189,.241,.706,.771]:
            v=p.lerp(u,k)
            disc(steel,v,axis,.221 if k<.35 else .301,.109,18)
            disc(orange,v-.067*axis,axis,.21 if k<.35 else .278,.031,18)
        v=p.lerp(u,.492)+s*.275*horizontal
        box(oxide,v,(.194,.493,.835),.023,r)
        box(linen,v+.117*s*horizontal,(.064,.416,.731),.016,r)
        sticker('id'+str((s+2)*4+j),v+.155*s*horizontal+.164*Z,s*horizontal,.363)
        for k in [-1,1]:
            w=v-.155*Z+.109*k*Z.cross(horizontal)+.154*s*horizontal
            disc(steel,w,horizontal,.071,.127,16)
            disc(oxide,w+.081*s*horizontal,horizontal,.047,.046,6)
            cable(black,[w+.082*s*horizontal,w+.209*s*horizontal,w+.24*s*horizontal-.344*Z,w+.11*s*horizontal-.581*Z,u+.356*s*horizontal+.711*Z,u+.208*s*horizontal+.12*Z],.016,8,5)
g.finish()
g=Part("Primary mirror jacket")
# Flexible insulation on the feed tube is gathered at each radial web.
for j in range(12):
    points,faces=[],[]
    for h in range(10):
        z=h/9
        for k in range(12):
            a=(j+k/11)*tau/12
            ray=horizontal*cos(a)+vertical*sin(a)
            radius=2.461+.039*sin(z*pi)+.021*sin(k*1.916+h*.96)+rng.uniform(-.01,.01)
            points.append(optic+ray*radius+direction*(-.674+.627*z))
            if h*k:
                l=h*12+k
                faces.append((l-13,l-12,l,l-1))
    g.add(blanket if j%4 else liner,points,faces,range(len(faces)))
g.finish()

# Slow alignment movement with an actual pivot through both trunnions.
for name in ("Mirror cell   /   segmented primary and protective petals","Primary mirror jacket"):
    moving=section.objects["M03 | "+name]
    moving.data.transform(Matrix.Translation(moving.location-optic))
    moving.location=optic
    moving.rotation_mode='AXIS_ANGLE'
    moving["Alignment travel rad"]=.033
    for frame,angle in [(1,0),(1449,0),(1516,-.023),(1596,.033),(1662,.029),(1757,0),(3600,0)]:
        moving.rotation_axis_angle=(angle,*horizontal)
        moving.keyframe_insert("rotation_axis_angle",frame=frame)
section=zones["Ports"]
g=Part("Egress   /   captive handle and dust interlock")
c=Vector((15.74,66,5.4))
for r,m,d in [(1.55,steel,.059),(1.702,oxide,.113),(1.748,alu,.042),(1.88,orange,.019)]:
    ring(m,c-X*d,X,r,r+.043,d*1.921,88)
for j in range(28):
    a=j*tau/28
    v=c+1.627*(Y*cos(a)+Z*sin(a))
    disc(alu,v-X*.092,X,.075,.198,16)
    disc(oxide,v-X*.211,X,.039,.041,6)
for s in (-1,1):
    q=c+Y*s*1.878
    box(steel,q-X*.201,(.43,.53,1.249),.041)
    box(oxide,q-X*.445,(.077,.453,1.107),.021)
    sticker('VENTED',q-X*.487+Z*.397,-X,.399)
    sticker('lcd7',q-X*.487+Z*.106,-X,.398,.235)
    for j,m in enumerate([ok,black,hold]):
        v=q-.502*X+Y*(j-1)*.127-Z*.193
        disc(alu,v,X,.058,.057,12)
        disc(m,v-.038*X,X,.047,.064,16)
    for j,m in enumerate([black,oxide,alu,blue]):
        w=q-X*.171+Y*(j-1.5)*.093+Z*.529
        cable(m,[w,w+.221*Z,w+.499*Z-.111*Y*s,c+.184*X+Z*1.88+Y*(s*1.028+.099*j),c+.564*X+Z*2.156+Y*s*.371],.032,8,4)
box(graphite,c+.01*X+Z*2.249,(.267,2.235,.451),.032)
sticker('AIRLOCK  B',c-.13*X+2.249*Z,-X,1.38)
g.finish()

section=zones['Outfitting']
# Mixed transfer bundles strapped at the upper service landings.
for i in [2,4,6,8,10,13,14,22]:
    a=tau*i/24
    U=cos(a)*X+sin(a)*Y
    V=Z.cross(U)
    p=O+U*12.133+4.232*Z
    rot=(0,0,a)
    g=Part(f'Upper payload train {i:02}')
    for s in [-1,1]:
        q=p+s*.881*V
        rod(steel,q,q+Z*1.341,.029)
    for j in range(3 if i in (2,8,13) else 2):
        center=p+Z*(.277+.552*j)
        for k in [-1,1]:
            q=center+V*.438*k
            m=navy if (i+3*j+k)%5==1 else linen if j!=1 else fabric
            box(m,q,(.826,.844,.541),.081,rot)
            pts,faces=[],[]
            for b in range(19):
                x=b/18-.5
                for h in range(13):
                    y=h/12-.5
                    fold=.027*sin(x*29+y*11+j)+.012*sin(x*6-y*32+i)
                    dr=(.071+fold)*cos(x*pi)*cos(y*pi)*min(1,abs(abs(x)-.338)*13)
                    pts.append(q+V*(.791*x)+Z*(.492*y)-U*(.414+dr))
                    if b*h:
                        c=b*13+h
                        faces.append((c,c-13,c-14,c-1))
            g.add(m,pts,faces,range(len(faces)))
            for h in [-1,1]:
                v=q+h*.267*V
                box(sage if i%4 else navy,v-.416*U,(.021,.054,.516),0,rot)
                box(steel,v-.434*U-Z*.126,(.019,.072,.067),.006,rot)
                box(black,v-.447*U-Z*.127,(.011,.059,.048),0,rot)
                box(sage if i%4 else navy,v+.268*Z,(.815,.054,.019),0,rot)
            w=q-.478*U+.059*Z
            box(liner,w,(.067,.28,.116),.01,rot)
            sticker('id'+str((i+5*j+k)%27),w-.035*U,-U,.25)
            cable(oxide,[q+V*v-U*(.431+.073*cos(v*8.7))-Z*(.086+.073*cos(v*8.7)) for v in [-.18,-.126,0,.134,.18]],.012,6,3)
    for s in [-1,1]:
        rod(orange,p+s*.875*V+Z*1.266,p+s*.875*V-U*.581+Z*1.266,.032)
    rod(orange,p-.581*U-.875*V+Z*1.266,p-.581*U+.875*V+Z*1.266,.032)
    g.finish()




