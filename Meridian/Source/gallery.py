"""M03. Replace the central pressure train with a two-level survey and control hall.
Uses the same metric fittings and decals as the preparation lab and N7.
"""
import math
scene = bpy.context.scene
bpy.context.view_layer.update()
atrium = bpy.data.collections.new("M03  |  Thermal and survey atrium")
scene.collection.children.link(atrium)
section = atrium

# The scan bench, sample archive and operating station now share one sightline.
# Rotate the complete sample cell as a unit so the stowed rocks stay in their seats.
sample_move = Matrix.Translation((0,29.62,0)) @ Matrix.Rotation(pi,4,'Z')
# Genuine angled mounting rails. Each fixture, glass stack, lamp and loose
# sample uses the same rigid transform as its mechanical support.
sample_rail=(Matrix.Translation((1.052,12.617,0)) @ Matrix.Rotation(math.radians(48),4,'Z')
             @ Matrix.Translation((-1.061,-12.885,0)))
ops_rail=(Matrix.Translation((1.066,17.113,0)) @ Matrix.Rotation(math.radians(53),4,'Z')
          @ Matrix.Translation((-1.315,-16.95,0)))
remove = []
def trim_span(obj, axis, start, end):
    # Cut only assemblies crossing an interface. Both ends finish inside
    # the solid gasket of the new pressure bulkhead.
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    for distance in (start,end):
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],
                               plane_co=axis*distance,plane_no=axis,dist=.00001)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if start<axis.dot(v.co)<end],context='VERTS')
    bm.transform(obj.matrix_world.inverted())
    bm.to_mesh(obj.data)
    bm.free()

for obj in list(scene.objects):
    c = obj.users_collection[0].name
    name = obj.name
    if c.startswith("Sample archive"):
        obj.matrix_world = sample_rail @ sample_move @ obj.matrix_world
        continue
    if not c.startswith(("M03  /  ","M03   /   Hull","04   /   Distribution",
                         "08   /   External","11   /   Service")):
        continue
    x,y,z = obj.location
    if c.endswith("02  Samples"):
        if "SEALED  /  return lock" in name:
            obj.matrix_world = Matrix.Translation((.487,2.793,0)) @ sample_move @ obj.matrix_world
        elif "SEALED" in name or obj.type=='LIGHT' and x<0:
            obj.matrix_world = sample_rail @ sample_move @ obj.matrix_world
        elif "NITROGEN" not in name and "14.71" not in name:
            remove.append(obj)
    elif c.endswith("03  Operations"):
        if "RELAY" in name or obj.type=="LIGHT":
            if x>0:
                obj.matrix_world = ops_rail @ Matrix.Translation((0,-9.77,0)) @ obj.matrix_world
            else:
                obj.location += Vector((-7.04,-.27,4.76))
        elif "SPARES" in name:
            obj.location.y -= 12.44
        elif "POWER" in name:
            obj.location += Vector((-7.04,-.19,4.76))
        elif "TOOLS" in name:
            obj.location += Vector((7.02,-7.63,0))
        elif "MEDICAL" in name:
            obj.location += Vector((7.02,1.24,0))
        else:
            remove.append(obj)
    elif c.endswith("01  Workshop"):
        if "SPARES" in name:
            obj.location += Vector((7.02,16.75,0))
        elif "Interconnect   11.58" in name or "sling 11.09" in name:
            remove.append(obj)
    elif c.endswith("Linings and deck") and obj.type=='LIGHT':
        if 19<y<31:
            remove.append(obj)
    elif obj.type=="MESH":
        corners = [obj.matrix_world@Vector(b) for b in obj.bound_box]
        if min(p.x for p in corners)>8.7 or max(p.x for p in corners)<-8.7:
            continue
        if "Closed pressure links" in name:
            trim_span(obj,X,1.9,9.01)
            continue
        if "SAMPLE LAB" in name or ("Temporary strap" in name and x>0):
            remove.append(obj)
            continue
        lo,hi = min(p.y for p in corners), max(p.y for p in corners)
        if hi<=19.02 or lo>=30.75 or "UTILITIES" in name:
            continue
        if lo>=18.88 and hi<=31.02:
            remove.append(obj)
        else:
            trim_span(obj,Y,19.02,30.88)
bpy.data.batch_remove(ids=remove)
print('M03 new interfaces',len(remove),flush=True)

# Restore moisture traps, glove ports and deformed gauntlets inside the bench.
# Each glove is a changing elliptic section following the bend of the wrist.
gauntlet = material('Butyl glove',(.125,.14,.13),.01,.61,.55)
cuff = material("Flocked seal bead",(.32,.295,.21),.01,.56,.33)
g = Part('Sample return  |  half-suits and platen')
for j in range(4):
    y = 29.62-16.735+.782-.519*j
    p = Vector((1.004,y,2.172))
    for m,r,d in [(oxide,.169,.012),(cuff,.133,.021),(black,.118,.034)]:
        ring(m,p-X*d,X,r-.021,r,.024,40)
    # The end gloves rest on side saddles above the platen. The inner two
    # bend under the specimen rail. Butyl folds widen towards the palm.
    points,faces=[],[]
    reach=(.304,.445,.421,.288)[j]
    raised=j in (0,3)
    for k in range(33):
        t=k/32
        v=.036*(-1)**j*sin(t*pi*1.41)
        z=.067*sin(t*pi*1.23)-.021*t
        if raised:
            z=.33*(t*t*(3-2*t))+.047*t+.016*sin(11*t)
        center=p+Vector((-.049+reach*t,v,z))
        taper=.091-.032*t+.009*cos(41*t+j)*sin(t*pi)
        palm=max(0.,(t-.722)/.278)
        for q in range(24):
            a=q*pi/12
            r=taper+.009*sin(3*a+11*t+j)*(.25+sin(t*pi))+.006*cos(7*a-16*t)
            points.append(center+Y*((r+.01*palm)*cos(a))+Z*(r*(.924-.306*palm)*sin(a)))
            if k>0:
                u=(k-1)*24+q
                v=(k-1)*24+(q+1)%24
                faces.append((u,v,v+24,u+24))
    faces.append(tuple(range(len(points)-24,len(points))))
    g.add(gauntlet,points,faces,range(len(faces)-1))
    for k in range(4):
        d=center+Y*((k-1.5)*.026)
        reach=.075+.023*sin((k+1)*.838)
        hand=.013 if raised else -.019
        cable(gauntlet,[d,d+.052*X+hand*Z,d+reach*X-.011*Z,d+(reach-.006)*X-.057*Z],.014,10)
    side=1 if j in (0,2) else -1
    cable(gauntlet,[center+.041*side*Y,center+.073*side*Y+.025*X,
                    center+.081*side*Y+.071*X-.031*Z],.019,10)
    if raised:
        q=center-.056*X-.062*Z
        rod(steel,q,Vector((1.58,y+.231*side,2.306)),.012)
        rod(steel,Vector((1.58,y+.231*side,2.306)),Vector((1.735,y+.231*side,2.306)),.022)
        rod(cuff,q-.062*Y,q+.067*Y,.019)
    # Staggered over-centre catches and a tethered tag on the near cuff.
    for k in range(3):
        a=k*tau/3+.238*j
        v=cos(a)*Y+sin(a)*Z
        t=X.cross(v)
        q=p-.043*X+.156*v
        disc(steel,q,X,.026,.043,12)
        disc(black,q-.024*X,X,.012,.012,6)
        rod(alu,q-.019*X,q-.028*X+t*.078,.009)
    if j==3:
        q=p-.084*X-.122*Y
        cable(blue,[q+.036*X,q-.041*Z,q-.053*X-.162*Z,q-.006*Y-.207*Z],.004)
        box(yellow,q-.256*Z,(.009,.079,.106),.004,(-.163,0,0))
        sticker('id7',q-.006*X-.247*Z,-X,.067,.031,tilt=.16)
    for a in range(3):
        ring(steel,p-.039*X,X,.127,.136,.009,12,a*tau/3+.02,.39)
g.finish()
g=Part("Utility endplates  |  keyed sockets and isolate")
for p in [(1.112,10.52,2.29),(1.112,15.045,2.29)]:
    box(trim,p,(.159,.65,2.27),.036)
    box(oxide,(1.021,p[1],2.371),(.053,.502,1.01),.012)
    if p[1]<11:
        for k in range(7):
            box(alu,(.989,p[1],2.144+.067*k),(.042,.421,.021),.004,(0,.31,0))
        sticker('id17',(.99,p[1],2.73),-X,.267)
    else:
        # Isolated power and analogue test points. The power key has a
        # sprung cover, and one diagnostic jumper is still installed.
        a=Vector((.979,p[1],2.41))
        box(alu,a,(.046,.454,.812),.022)
        box(graphite,a-.026*X,(.018,.419,.766),.014)
        sticker('id8',a-.038*X+.304*Z,-X,.224)
        for side in (-1,1):
            for end in (-1,1):
                v=a-.039*X+side*.194*Y+end*.344*Z
                disc(chrome,v,X,.012,.013,16)
                box(black,v-.008*X,(.003,.014,.003),0,((side+end*.637),0,0))
        for k in range(3):
            v=a+Z*.108+(k-1)*.118*Y
            disc(steel,v-.049*X,X,.054,.026,12)
            ring(alu,v-.068*X,X,.04,.049,.037,16)
            disc(black,v-.069*X,X,.039,.029,16)
            if k==0:
                disc(blue,v-.096*X,X,.036,.046,12)
                cable(blue,[v-.105*X,v-.199*X,v-.21*X-.14*Z,
                      v-.171*X-.308*Z+.127*Y,v-.098*X-.34*Z+.231*Y],.008,10)
            else:
                for j in range(3):
                    d=cos(j*tau/3)*Y+sin(j*tau/3)*Z
                    disc(brass,v-.087*X+.019*d,X,.0048,.013,10)
        for k in range(4):
            v=a-.057*X-.072*Z+(k-1.5)*.086*Y
            disc(black,v,X,.026,.038,16)
            disc([hold,oxide,ok,oxide][k],v-.022*X,X,.014,.013,16)
        v=a-.069*X+.106*Y-.208*Z
        disc(steel,v,X,.064,.047,16)
        disc(black,v-.026*X,X,.049,.061,32)
        box(ivory,v-.067*X,(.037,.026,.092),.004,(-.71,0,0))
        v=a-.062*X-.099*Y-.206*Z
        box(oxide,v,(.066,.141,.122),.021)
        disc(alu,v-.042*X,X,.028,.024,16)
        rod(steel,v-.049*X,v-.102*X-.042*Z,.009)
        box(red,v-.078*X+.088*Z,(.128,.12,.024),.009,(0,.562,0))
    for k in range(3):
        q=Vector((.971,p[1]+(k-1)*.129,2.053))
        disc(black,q,X,.043,.076)
        disc([blue,red,steel][k],q-.039*X,X,.028,.029)
        cable([black,liner,black][k],[q-.042*X,q-.121*X-.104*Z,q-.105*X-Z*(.34+.127*k),
                                      q-.044*X-Z*(.58+.082*k),q+.22*X-.78*Z],.018)
        r=q+.22*X-.78*Z
        box(oxide,r+.06*X,(.17,.116,.131),.019)
        disc(steel,r-.027*X,X,.036,.044,12)
        disc(black,r-.054*X,X,.021,.017,16)
    box(alu,(1.287,p[1],1.59),(.203,.475,.429),.031)
    box(steel,(1.258,p[1],2.442),(.195,.283,1.438),.016)
g.finish()

# Contact surfaces on the pressure-glazing stack. Two separated structural
# panes and a replaceable shield. Reflection and transmission at every face.
crystal = glass.copy()
crystal.name = "M03 | Solar-control optical flats"
def coated_plate(mat, trans, reflectivity, roughness):
    tree=mat.node_tree
    nodes,links=tree.nodes,tree.links
    nodes.clear()
    # The Fresnel node handles both air/glass and glass/air transitions.
    # Scale only normal-incidence losses, retaining grazing reflections.
    fresnel=nodes.new('ShaderNodeFresnel')
    fresnel.location=(-1061,313)
    index=1.466
    r0=((index-1)/(index+1))**2
    fresnel.inputs['IOR'].default_value=index
    reflection=nodes.new('ShaderNodeMath')
    reflection.operation='MULTIPLY_ADD'
    reflection.location=(-602,342)
    links.new(fresnel.outputs['Fac'],reflection.inputs[0])
    reflection.inputs[1].default_value=(1-reflectivity)/(1-r0)
    reflection.inputs[2].default_value=(reflectivity-r0)/(1-r0)
    reflection.use_clamp=True
    smudge=nodes.new('ShaderNodeTexImage')
    smudge.image=handling
    smudge.projection='BOX'
    smudge.location=(-836,-261)
    coord=nodes.new('ShaderNodeTexCoord')
    coord.location=(-1060,-211)
    links.new(coord.outputs['Object'],smudge.inputs[0])
    finish=nodes.new('ShaderNodeMapRange')
    finish.location=(-495,-251)
    finish.inputs['To Min'].default_value=roughness
    finish.inputs['To Max'].default_value=roughness+.034
    links.new(smudge.outputs[0],finish.inputs['Value'])
    film=nodes.new('ShaderNodeBsdfPrincipled')
    film.location=(-202,-215)
    film.inputs['Base Color'].default_value=(.843,.884,.906,1)
    film.inputs['Metallic'].default_value=1
    links.new(finish.outputs[0],film.inputs['Roughness'])
    # Each of the six physical surfaces bends specular rays. Direct shadow
    # estimates transmit the same filtered spectrum through the laminate.
    straight=nodes.new("ShaderNodeBsdfTransparent")
    straight.inputs["Color"].default_value=(*trans,1)
    straight.location=(-224,711)
    bend=nodes.new("ShaderNodeBsdfRefraction")
    bend.location=(-225,452)
    bend.inputs["IOR"].default_value=index
    bend.inputs["Color"].default_value=(*trans,1)
    bend.inputs["Roughness"].default_value=.0023
    path=nodes.new('ShaderNodeLightPath')
    path.location=(-641,839)
    clear=nodes.new("ShaderNodeMixShader")
    clear.location=(97,582)
    links.new(path.outputs['Is Shadow Ray'],clear.inputs[0])
    links.new(bend.outputs[0],clear.inputs[1])
    links.new(straight.outputs[0],clear.inputs[2])
    laminate=nodes.new('ShaderNodeMixShader')
    laminate.location=(167,207)
    links.new(reflection.outputs[0],laminate.inputs[0])
    links.new(clear.outputs[0],laminate.inputs[1])
    links.new(film.outputs[0],laminate.inputs[2])
    output=nodes.new('ShaderNodeOutputMaterial')
    output.location=(417,208)
    links.new(laminate.outputs[0],output.inputs['Surface'])
coated_plate(crystal,(.497,.51,.516),.021,.009)
coated_plate(glass,(.155,.174,.183),.044,.021)
coated_plate(bpy.data.materials["M03 | Glovebox silica"],(.959,.968,.955),.012,.012)
# Service basement, plates, fasteners, cable access.
g = Part('M03-5  |  shear deck, expansion joints and trenches')
box(basalt,(0,24.96,.232),(18.51,12.26,.93),.14)
box(oxide,(0,24.96,.797),(18.22,12.06,.314),.048)
for i in range(12):
    for j in range(10):
        p=Vector(((i-5.5)*1.503,19.6+j*1.19,.971))
        box(used if i in (5,6) and j<6 else deck,p,(1.493,1.181,.065),.008)
        for s in (-1,1):
            q=p+.631*s*X+.036*Z
            box(oxide,q,(.102,.284,.012),.004)
            box(alu,q+.007*Z,(.025,.166,.009))
        if i in (3,8) and j not in (4,5):
            for k in range(8):
                box(oxide,p+(k-3.5)*Y*.098+.036*Z,(.83,.043,.011))
        elif (i*7+j)%19==1:
            sticker("id"+str(i+j),p+.04*Z-.334*Y,Z,.23,tilt=1.57)
for a in (-1,1):
    box(yellow,(a*.926,20.17,1.006),(.034,2.187,.007))
    box(alu,(a*4.676,24.97,1.014),(.095,11.83,.028),.004)
g.finish()
# The envelope is rectangular, with three inspection fanlights in the
# north wall. The facing EVA hatch penetrates the upper eastern shell.
def viewing_port(center,normal,width,height,park):
    u=Z.cross(normal)
    a=atan2(normal.y,normal.x)
    r=(0,0,a)
    for side in (-1,1):
        p=center+u*side*width*.5
        for m,w,d,t in ((trim,.271,.64,.088),(steel,.222,.331,-.137),
                        (black,.177,.196,-.095),(alu,.101,.113,-.263)):
            box(m,p+normal*t,(d,w,height+.21),.011,r)
        for k in range(16):
            q=p+Z*(height*(k+.5)/16-height*.5)
            disc(steel,q-normal*.327,normal,.025,.039,6)
        q=center+side*Z*height*.5
        box(oxide,q,(.68,width,.201),.019,r)
        box(alu,q-normal*.257,(.188,width,.176),.031,r)
        for t in (-.141,.073,.211):
            box(black,q+normal*t,(.071,width,.241),.008,r)
    for d,gauge in ((-.133,.042),(.074,.047),(.212,.019)):
        box(crystal,center+normal*d,(gauge,width-.116,height-.091),.005,r)
    # Sliding protective shutters, top hinge and two actuators with clevises.
    head=center+Z*(height*.5+.073)+normal*.37
    rod(steel,head-u*width*.474,head+u*width*.474,.065,16)
    back=normal*sin(park)-Z*cos(park)
    box(insulator,head+back*height*.49,(.121,width-.131,height*.98),.038,(0,-park,a))
    for i in range(6):
        c=head+back*height*(i+.53)/6-normal*.067
        rod(oxide,c-u*(width*.42),c+u*(width*.42),.038)
    for side in (-1,1):
        p=head+u*side*(width*.5-.156)
        q=p+back*height*.58
        rod(alu,p-Z*height*.54,q,.042)
        rod(steel,p-Z*height*.54,p-Z*height*.27+(q-p)*.5,.083)
    # Socket plates with latches, flexible tether and an inspection number.
    sill=center-Z*height*.5-normal*.372
    for sign in (-1,1):
        p=sill+sign*u*width*.358
        box(graphite,p,(.086,.333,.137),.027,r)
        rod(steel,p+u*.122,p-u*.122,.037)
        rod(orange,p-.08*normal,p-.07*normal+.157*Z,.023)
        cable(black,[p,p+.136*u-.112*Z,p+.189*u-.179*Z,p+.247*u-.139*Z,p+.228*u-.052*Z],.006)
    sticker("id"+str(int(abs(center.x*2+center.y))%26),sill-normal*.01,-normal,.229)

g=Part("M03-5  |  glazed pressure hull and N7 through-lock")
for side,cy in [(-1,19.05),(1,30.91)]:
    q=Vector((0,cy,2.65))
    flange(q,side*Y,Z,1.38,2.47,1.73,2.55,trim)
    flange(q+.211*Y*side,side*Y,Z,1.38,2.47,1.73,2.55,steel)
    ring(oxide,q+.109*Y*side,Y,1.385,1.528,.249)
    for sign in (-1,1):
        box(trim,(5.735*sign,cy,2.93),(6.535,.391,4.61),.018)
        for k in range(3):
            p=Vector((sign*(3.56+2.17*k),cy,3.205))
            box(steel,p-side*.244*Y,(2.04,.121,3.83),.014)
            box(liner,p-side*.319*Y,(1.982,.063,3.71),.026)
            box(insulator,p+side*.232*Y,(2.083,.144,4.246),.048)
    if side>0:
        box(basalt,(0,cy,10.832),(18.28,.413,1.743),.012)
        for j in range(5):
            viewing_port(Vector(((j-2)*3.58,cy,7.59)),Y,3.58,4.78,2.12+.058*j)
    else:
        box(basalt,(0,cy,8.38),(18.28,.417,6.43),.012)
        for j in range(7):
            p=Vector(((j-3)*2.52,cy,8.42))
            box(liner,p+.319*Y,(2.491,.229,6.14),.043)
            box(insulator,p-.273*Y,(2.471,.147,6.13),.054)
    for s in (-1,1):
        p=q+s*X*1.69-side*.217*Y
        box(oxide,p,(.279,.119,1.232),.032)
        rod(orange,p-side*.171*Y-.518*Z,p-side*.171*Y+.518*Z,.028)
        for h in (-.511,.511):
            rod(alu,p+h*Z,p+h*Z-side*.179*Y,.042)
        disc(hold if side>0 else ok,p+.804*Z,side*Y,.06,.14)
    sticker("UTILITIES" if side>0 else 'SAMPLE LAB',q+1.701*Z-side*.034*Y,-side*Y,.91)
box(basalt,(-9.094,24.995,5.977),(.356,11.96,11.483),.021)
for j in range(6):
    box(trim,(-8.849,20+j*2.,5.87),(.191,1.986,10.929),.012)
    box(liner,(-8.661,20+j*2.,7.935),(.188,1.942,4.47),.039)
box(trim,(9.102,24.987,2.967),(.486,12.09,4.618),.019)
box(oxide,(9.102,24.987,10.82),(.486,12.09,1.742),.025)
for center,width,park in [(20.779,3.57,1.973),(27.394,2.475,1.981),(29.806,2.349,2.013)]:
    viewing_port(Vector((9.06,center,7.59)),X,width,4.78,park)

port=Vector((9.032,24.4,7.56))
for shift in (.0,.267):
    flange(port+X*shift,X,Z,1.306,1.823,2.419,2.482,steel if shift else porcelain)
ring(black,port+.101*X,X,1.32,1.383,.296,96)
g.finish()

# Small upper EVA lock. Its guides align with the roof access of the L02 stores.
g=Part("M03-E  |  egress cylinder and removable contamination barrier")
ring(insulator,port+1.37*X,X,1.569,1.751,2.34,96)
ring(trim,port+1.37*X,X,1.529,1.573,2.34,96)
for i in range(5):
    p=port+(.346+.533*i)*X
    ring(steel,p,X,1.49,1.811,.081,96)
    ring(oxide,p+.081*X,X,1.49,1.743,.03,96)
    for j in range(16):
        direction=Y*cos(j*tau/16)+Z*sin(j*tau/16)
        d=p+1.504*direction
        box(alu,d,(.098,.083,.152),.013,(j*tau/16,0,0))
        disc(black,d-.051*X,X,.024,.012,6)
        if i%2==0:
            rod(liner,d+.044*X,d+.409*X,.024)
    if i in (1,3):
        box(lamp_warm,p+1.413*Z,(.217,.623,.051),.012)
        panel_light(p+1.348*Z,(.244,.52),16,(.93,.898,.827))
for sign in (-1,1):
    rail=port+1.234*sign*Y
    for height in (-.288,.423):
        p=rail+height*Z
        rod(orange if height<0 else steel,p+.192*X,p+2.409*X,.024)
        for d in (.24,1.365,2.377):
            q=p+d*X
            rod(alu,q,q+sign*.229*Y,.044,12)
            disc(black,q,X,.049,.046)
    for k in range(4):
        q=port+sign*.824*Y+1.157*Z+k*.041*Z
        cable([black,porcelain,black,blue][k],[q+.137*X,q+.783*X-(k+.4)*.026*Z,
              q+1.84*X+.067*Y,q+2.302*X,q+2.451*X-.367*Z+sign*.201*Y],.018)
p=port+2.51*X
for m,ri,ro,w in [(steel,1.181,1.809,.246),(black,1.11,1.389,.32),
                   (trim,1.072,1.164,.36),(alu,1.167,1.343,.363)]:
    ring(m,p,X,ri,ro,w,96)
for j in range(48):
    q=p+(Y*cos(j*tau/48)+Z*sin(j*tau/48))*1.307
    disc(oxide,q,X,.031,.409,6)
    if j%4==1:
        box(alu,q+X*.259,(.133,.194,.305),.026,(j*tau/48,0,0))
        disc(black,q+X*.332,X,.051,.024)
for i in range(24):
    box(used,(port.x+.26+.087*i,24.4,6.356),(.069,1.759,.087),.007)
# Parked plug swings out of the traffic lane, supported by twin arms.
pivot=port+X*3.629-Y*1.454
disc(insulator,pivot,Y,1.201,.139,72)
for side in (-1,1):
    q=pivot+.079*Y*side
    ring(alu,q,Y,1.07,1.256,.068,72)
    ring(black,q,Y,.993,1.051,.039,72)
    disc(oxide,q+.073*Y*side,Y,.241,.132)
    ring(orange,q+.202*Y*side,Y,.252,.28,.029,40)
    for k in range(8):
        d=X*cos(.785398*k)+Z*sin(.785398*k)
        rod(steel,q+.211*Y*side,q+1.002*d+.063*Y*side,.033)
for sign in (-1,1):
    q=pivot+sign*.523*Z
    rod(steel,q-X*.713,q-X*1.117,.092)
    disc(oxide,q-X*1.061,Z,.112,.276)
box(used,(11.538,24.393,5.989),(4.487,2.88,.158),.048)
for dy in (-1,1):
    q=Vector((13.42,24.4+dy*1.22,6.06))
    rod(steel,q,q-.614*Z-.5*X,.096)
    box(oxide,q-.672*Z-.5*X,(.768,.312,.235),.043)
g.finish()

# The upper level is horseshoe shaped. Floor and beams stop at a real
# central opening; a steel stair on the west wall reaches the lower deck.
g=Part('Mezzanine  |  landing, stairs and kick plates')
for x,y,w,d in [(-6.917,26.145,3.867,8.916),(6.909,24.98,3.896,11.293),
                (0,29.324,9.945,2.552)]:
    box(steel,(x,y,5.567),(w,d,.178),.012)
    n,m=round(w/1.34),round(d/1.31)
    for i in range(n):
        for j in range(m):
            q=Vector((x-w*.5+(i+.5)*w/n,y-d*.5+(j+.5)*d/m,5.706))
            box(tread_plate if (i+3*j)%5 else deck,q,(w/n-.009,d/m-.007,.102),.0065)
            for side in (-1,1):
                for sign in (-1,1):
                    p=q+side*(w/n*.5-.091)*X+sign*(d/m*.5-.09)*Y
                    disc(oxide,p+.053*Z,Z,.021,.014,8)
    for s in (-1,1):
        q=Vector((x+(w*.5-.071)*s,y,5.399))
        box(oxide,q,(.176,d,.244),.011)
        # Black compression strip and separate rolled angle block the thin
        # view through the rim between the tread and the supporting channel.
        edge=Vector((x+(w*.5-.009)*s,y,5.666))
        box(black,edge,(.042,d-.006,.094),.004)
        box(oxide,edge+.019*s*X,(.019,d-.013,.073),.004)
        for k in range(m):
            p=edge+.032*s*X+((k+.44)*d/m-.5*d)*Y
            disc(steel,p,X,.014,.011,8)
    for sign in (-1,1):
        box(oxide,(x,y+sign*(d*.5-.005),5.661),(w-.033,.033,.088),.004)
for x in (-5.13,5.13):
    for y in (22.02,27.81,30.23):
        if 0<x and y>29:
            continue
        p=Vector((x,y,1.008))
        disc(steel,p+.10*Z,Z,.29,.20,16)
        rod(alu,p,p+4.564*Z,.148)
        for h in (1.73,3.88,4.26):
            disc(oxide,p+h*Z,Z,.202,.087,16)
        rod(steel,p+3.688*Z,p+4.382*Z+.914*(X if x>0 else -X),.074)
        for j in range(3):
            f=p-X*(.172 if x>0 else -.172)+(j-1)*.055*Y
            cable([black,liner,blue][j],[f+.096*Z,f+1.346*Z,f+3.1*Z-Y*.038,f+4.4*Z],.016)
def barrier(a,b,level=5.76):
    a=Vector((*a,level))
    b=Vector((*b,level))
    u=(b-a).normalized()
    gap=(b-a).length
    for i in range(1+round(gap/1.14)):
        q=a+(b-a)*i/round(gap/1.14)
        disc(oxide,q+.066*Z,Z,.092,.138,16)
        rod(alu,q,q+1.116*Z,.033)
        for h in [.129,.502,1.072]:
            disc(steel,q+h*Z,Z,.048,.089)
    rod(orange,a+1.066*Z,b+1.066*Z,.036,16)
    rod(steel,a+.511*Z,b+.511*Z,.02)
    for h in (.18,.34,.721,.891):
        rod(oxide,a+h*Z,b+h*Z,.006,6)
    box(trim,(a+b)/2+.114*Z,(gap,.028,.2),.005,(0,0,atan2(u.y,u.x)))
for a,b in [((-5.05,22.62),(-5.05,28.14)),((-5.05,28.14),(5.05,28.14)),
            ((5.05,19.41),(5.05,22.71)),((5.05,26.26),(5.05,28.14)),
            ((-7.06,21.89),(-8.66,21.89)),((-5.05,21.87),(-5.05,22.55))]:
    barrier(a,b)
for j in range(26):
    p=Vector((-1.433-(j+.5)*.226,20.347,1.102+j*.182))
    if j>23:
        p.y+=.063
    box(steel,p,(.252,1.447,.074),.007)
    for k in range(4):
        box(tread_plate,p+X*(k-1.5)*.06+.052*Z,(.054,1.438,.041),.005)
    if j%4==0:
        box(yellow,p+.113*X+.077*Z,(.023,1.373,.009))
    if j in [0,5,10,15,20,25]:
        q=p+.681*Y
        rod(alu,q-.06*Z,q+1.078*Z,.027)
        disc(oxide,q+.937*Z,Z,.047,.051)
for s in (-1,1):
    foot=Vector((-1.467,20.347+.689*s,1.071))
    head=Vector((-7.26,foot.y,5.755))
    rod(oxide,foot-.145*Z,head-.139*Z,.096)
    rod(orange,foot+1.052*Z,head+1.054*Z,.029)
box(steel,(-7.892,20.546,5.642),(1.902,2.43,.21),.013)
g.finish()

# Enclosed cable bridges and heat recovery occupy different faces of the void.
g=Part('Atrium  |  tube service risers and thermal ceiling')
box(basalt,(0,24.96,11.734),(18.69,12.37,.576),.061)
for i in range(7):
    x=(i-3)*2.53
    for j in range(4):
        y=20.577+j*2.931
        box(liner if (i+3*j)%5 else trim,(x,y,11.308),(2.482,2.881,.259),.046)
    for d in (-.132,.132):
        box(steel,(x+d,24.96,10.954),(.066,11.443,.417),.009)
    for k in range(10):
        y=19.421+k*1.187
        rod(alu,(x-.117,y,11.101),(x+.117,y+.87,10.819),.042)
for y in (19.78,24.214,30.222):
    for h in (10.419,10.788):
        rod(alu,(-8.878,y,h),(8.907,y,h),.093)
    for i in range(22):
        x=-8.751+.79*i
        rod(oxide,(x,y,10.419),(x+.396,y,10.787),.039)
        rod(oxide,(x+.396,y,10.787),(x+.79,y,10.419),.039)
    for s in (-1,1):
        q=Vector((s*7.938,y,10.148))
        box(oxide,q,(1.329,.807,.265),.043)
        box(lamp_warm if y>25 else lamp_white,q-.102*Z,(1.172,.668,.121),.023)
        panel_light(q-.196*Z,(1.228,.567),169,(1,.854,.661) if y>25 else (.738,.855,1))
for i in range(9):
    y=20.052+.19*i
    z=10.399-.038*(i%2)
    p=Vector((-8.562,y,8.945))
    q=Vector((7.705,y,z))
    r=[.092,.059,.061,.052,.034,.044,.074,.065,.053][i]
    mat=[steel,liner,ivory,nylon,black,blue,liner,oxide,trim][i]
    cable(mat,[p,p+.961*Z,p+1.192*Z+.326*X,(-4.,y,z-.155),(-.096,y,z-.282),
               (4.,y,z-.148),q,q+.374*X-.187*Z,q+.495*X-1.628*Z],r,12,7)
    for k in range(8):
        x=-6.8+1.92*k
        h=z-.274+.0036*x*x
        disc(black,(x,y,h),X,r+.015,.083,16)
for j in range(4):
    y=20.22+j*2.667
    q=Vector((6.767,y,5.332))
    for i in range(5):
        p=q+(i-2)*.143*X
        rod(alu if i%2 else liner,p-1.29*Y,p+1.37*Y,.068)
        disc(steel,p-1.229*Y,Y,.079,.051)
    if j in (1,3):
        box(oxide,q-.176*Z,(1.398,.466,.12),.027)
        box(lamp_white,q-.261*Z,(1.219,.321,.084),.016)
        panel_light(q-.337*Z,(1.141,.351),61.4)
g.finish()
# Different jobs on the two decks. The clear strip ahead of the east
# hatch is kept free, including the camera's swept volume as it rises.
g=Part("Science  |  soft transfer cases and microscope pallet")
for j,(y,w,h) in enumerate([(23.41,.792,.616),(24.07,.472,.59),(26.67,.557,.611),
                             (27.31,.674,.452),(28.13,.825,.587),(29.03,.789,.594)]):
    p=Vector((8.177,y,1.167))
    box(oxide,p,(1.077,w+.019,.264),.017)
    for i in range(2+(j%3==1)):
        facing=(linen,sage,liner,fabric,linen,nylon)[(j+2*i)%6]
        bag(1,7.935,y,1.304+(i+.5)*h,w-.039,h+.004,j*5+i,.597,1+(j%3==1)-i,facing)
for x,y,z,w,d in [(5.57,23.477,1.41,.916,.691),(6.487,23.494,1.354,.718,.599),
                  (5.708,24.14,1.265,.673,.499)]:
    p=Vector((x,y,z))
    box(oxide,p,(w,d,(z-1)*2),.063)
    box(trim,p+(z-1.05)*Z,(w+.026,d+.026,.12),.013)
    for side in (-1,1):
        box(alu,p+Y*d*.31*side-X*w*.506,(.022,.068,.312),.005)
    sticker("id"+str(round(x*3)),p-X*w*.503,-X,.22)
    box(orange,p-X*(w*.5+.032)+.061*Z,(.038,.136,.028),.012)
for side in (-1,1):
    q=Vector((side*3.621,29.317,1.447))
    box(trim,q,(1.768,1.276,.841),.045)
    box(oxide,q+.413*Z,(1.792,1.326,.074),.012)
    box(teal,q+.455*Z,(1.361,.981,.018),.009)
    for i in range(5):
        p=q+Z*((i-2)*.141)-.653*Y
        box(porcelain,p,(1.371,.043,.127),.013)
        rod(steel,p-.044*Y-.153*X,p-.044*Y+.153*X,.018)
        sticker('id'+str(10+i),p-.027*Y-.46*X,-Y,.207)
    disc(steel,q+.552*Z,Z,.298,.144,48)
    disc(oxide,q+1.071*Z,Z,.209,.944,48)
    ring(alu,q+1.207*Z,Z,.23,.268,.079,48)
    p=q+Z*1.534+.237*X
    rod(alu,p-.423*X,p+.269*X,.076)
    box(alu,p+.216*X,(.249,.282,.352),.038)
    for h in (-1,1):
        d=p+.239*X+h*.083*Y
        rod(black,d,d-.269*Z-.113*Y,.047)
        disc(steel,d-.243*Z-.099*Y,Z,.069,.038)
    p=q-X*.53+1.143*Z
    box(graphite,p,(.717,.137,.482),.028)
    sticker('lcd4' if side<0 else 'lcd18',p-.071*Y,-Y,.663,.395)
    cable(black,[p+.07*Y,p+.17*Y-.15*Z,p+.16*Y-.41*Z,p+.26*X-.47*Z,q+.423*Z],.015)
g.finish()

g=Part("Flight control  |  consoles on the upper level")
for cidx,(x,y,page) in enumerate([(-4.06,29.858,18),(-1.832,29.71,8),(.593,29.825,16)]):
    p=Vector((x,y,5.781))
    box(trim,p+.345*Z,(1.587,.665,.689),.047)
    for sign in (-1,1):
        q=p+sign*.619*X
        box(graphite,q+.35*Z,(.403,.829,.68),.034)
        for k in range(8):
            box(alu,q+(.184+.046*k)*Z-.427*Y,(.244,.038,.016))
        disc(hold if sign<0 and cidx==0 else ok,q-.436*Y+.592*Z,Y,.022,.052)
    box(oxide,p-.105*Y+.708*Z,(1.969,.993,.059),.013)
    box(teal,p-.169*Y+.743*Z,(1.831,.736,.011),.004)
    for k in range(1+(cidx!=1)):
        q=p+X*(.488*(-1)**k if cidx!=1 else 0)+Z*1.207
        width=1.09 if cidx==1 else .881
        rod(alu,q+.063*Y,q+.131*Y-.488*Z,.048)
        box(graphite,q,(width+.065,.077,width*.61+.046),.017)
        sticker('lcd'+str(page-k),q-.042*Y,-Y,width,width*.596)
        for j in range(5):
            box(ok if j==0 else oxide,q-.042*Y+X*(width*.37-.035*j)-Z*(width*.302+.009),(.015,.01,.008))
        cable(black,[q+.061*Y,q+.155*Y-.141*Z,q+.147*Y-.321*Z,q+.181*Y-.469*Z],.014)
    box(black,p+.761*Z-.364*Y,(.558,.194,.038),.013)
    for i in range(13):
        for j in range(5):
            box(trim if i<11 else black,p+.791*Z+X*((i-6)*.039)-Y*(.302+.033*j),(.036,.03,.017),.003)
    sticker("list"+str(cidx),p+.757*Z+.619*X-.321*Y,Z,.24,tilt=.334*cidx)
    if cidx!=2:
        # Fire-resistant headrest, base runners and a loose harness.
        q=p-.997*Y+.486*Z+.203*X
        disc(oxide,q-.22*Z,Z,.092,.436)
        disc(alu,q-.386*Z,Z,.278,.041)
        box(navy,q,(.586,.522,.139),.062)
        box(navy,q-.261*Y+.333*Z,(.578,.149,.744),.067,(.119,0,0))
        box(black,q-.313*Y+.768*Z,(.374,.144,.203),.057)
        for side in (-1,1):
            u=q+.15*side*X
            webbing(sage,[u-.246*Y+.674*Z,u-.169*Y+.423*Z,u-.09*Y+.154*Z,
                       u+.052*Y+.114*Z,u+.238*Y+.112*Z,u+.294*Y-.063*Z],[.027*X]*6)
            box(steel,u+.299*Y-.069*Z,(.071,.019,.049),.004)
    for side in (-1,1):
        a=p+side*.576*X
        rod(steel,a+2.48*Z,a+4.388*Z,.023,10)
        disc(oxide,a+2.623*Z,Z,.071,.178,18)
    box(oxide,p+2.523*Z,(1.442,.636,.119),.023)
    box(lamp_white,p+2.452*Z,(1.277,.484,.031),.016)
    panel_light(p+2.406*Z,(1.24,.438),19,(.845,.914,1))
for s in (-1,1):
    for j in range(2 if s<0 else 1):
        p=Vector((6.23+j*.944 if s<0 else 7.668,21.23 if s<0 else 28.11,5.878))
        box(oxide,p,(.891,1.417,.219),.036)
        for k in range(2+j):
            bag(1,p.x-.271,p.y,6.244+.516*k,1.212,.52,16+3*j+k+s,.632,1+j-k,(nylon,linen,sage)[k])
        for side in (-1,1):
            q=p+.615*side*Y
            rod(steel,q+.406*X,q+.406*X+1.784*Z,.021)
    q=Vector((6.816,24.4+1.445*s,6.037))
    rod(steel,q,q+2.576*Z,.039)
    box(trim,q+.836*Z,(.311,.141,.653),.016)
    sticker('HATCH HOLD',q+.987*Z-X*.158,-X,.129,.083)
    disc(hold,q-X*.161+.761*Z,X,.028,.034)
# Small utility source near the west overhang and soft deck fill.
panel_light((-3.61,25.71,9.89),(3.398,2.314),318,(.804,.898,1.0))
panel_light((2.311,21.379,9.29),(2.912,1.854),244,(1,.823,.629))
panel_light((-3.565,27.872,5.135),(1.627,.438),67)
panel_light((1.719,20.112,4.702),(1.264,.352),42,(.763,.902,1.))
g.finish()
bpy.context.view_layer.update()

# The front ops desk has detachable controls and tied service looms. The workstation
# to the rear of the upper gallery is physically separate and does not duplicate them.
g=Part('Surface link   /   recorder boot and harness')
y=16.95
p=Vector((1.157,y+.992,1.899))
box(nylon,p,(.241,.281,.085),.032,(0,0,-.084))
box(black,p+.033*Z,(.221,.264,.048),.019,(0,0,-.084))
for j in (-1,1):
    handle(1,1.029,p.y+.089*j,1.905,.067,steel)
    for side in (-1,1):
        v=p+.094*j*Y+.082*side*X+.061*Z
        disc(alu,v,Z,.007,.008,8)
base=p+.059*Z
disc(oxide,base,Z,.075,.027,32)
ring(alu,base+Z*.012,Z,.066,.074,.013,32)
for j in range(6):
    disc(black,base+Z*(.018+.011*j),Z,.059-.005*j,.013,28,.05-.005*j)
rod(steel,base+.066*Z,base+.111*Z,.014)
rod(oxide,base+.104*Z,base-.023*X+.181*Z,.029,20)
disc(red,base-.023*X+.183*Z,Z,.019,.017,18)
for i,m in enumerate((black,blue,oxide)):
    a=p+X*.14+Y*(i-1)*.082
    disc(steel,a,X,.022,.047,8)
    disc(m,a+.029*X,X,.016,.04,12)
    rear=Vector((1.784,y+1.21-.063*i,2.028))
    cable(m,[a+.046*X,a+.173*X-.014*Z,a+.232*X-.013*Z+.021*i*Y,
             rear-.192*X-.153*Z,rear-.122*X,rear],.0064)
    disc(brass,rear,X,.03,.066,10)
for i in range(5):
    a=Vector((1.764,y-.872+i*.088,2.895))
    q=Vector((1.501,y-.421,2.239))
    cable([black,black,linen,blue,black][i],[a,a-.091*X-.122*Z,a-.072*X-.306*Z+.052*Y,
          a-.025*X-.57*Z+.033*Y,q+.148*X-.145*Z+i*.018*Y,q-.111*Z,q],.0074+.002*(i%2))
    disc(steel,a,X,.018,.048,10)
# Field log binders share a shelf. Attach the retention buttons to each
# spine in its own frame so the clips follow the partly withdrawn log.
z=1.8725
for j,(depth,width,h,theta,dy) in enumerate([(.26,.338,.049,.062,0),
                                        (.236,.302,.031,-.043,.012),
                                        (.245,.323,.04,.105,-.008)]):
    p=Vector((1.187-(.018 if j==1 else 0),y-1.091+dy,z+h*.5))
    z+=h
    basis=Matrix.Rotation(theta,3,'Z')
    a,b=basis@X,basis@Y
    box((sage,nylon,graphite)[j],p,(depth,width,h),(.01,.006,.013)[j],(0,0,theta))
    spine=p-a*(depth*.5+.003)
    box(liner,spine,(.008,width-.039,h-.011),.003,(0,0,theta))
    box((orange,ivory,blue)[j],spine-.009*a-.366*width*b,(.019,.041,h-.005),.003,(0,0,theta))
    for t in (-1,1):
        disc(steel,spine-.008*a+.222*width*t*b,a,.007,.011,12)
    sticker('id'+str(11+j),spine-.005*a,-a,.109,.019)
sticker('list3',p+Z*(h*.5+.001),Z,.166,.221,theta)
# Unrolled acetate checklist clipped up beside the map. Blue marks are
# physical pencil strokes on the insulating tab, not a screen overlay.
p=Vector((1.066,y-.728,1.865))
box(tape,p,(.062,.288,.007),.002)
for i in range(6):
    q=Vector((1.061,y-.811+i*.021,1.869))
    rod(blue,q+.018*X,q-.009*Y,.0018,6)
    rod(blue,q-.009*Y,q-.005*X+.013*Y,.0017,6)
box(oxide,(1.45,y-1.237,1.943),(.248,.189,.062),.018)
rod(steel,(1.424,y-1.237,1.944),(1.424,y-1.237,1.861),.019)
box(black,(1.328,y-1.237,2.091),(.079,.28,.292),.011)
box(ivory,(1.289,y-1.237,2.095),(.011,.24,.268),.005)
sticker('list2',(1.282,y-1.237,2.092),-X,.176,.221,tilt=.027)
disc(oxide,(1.295,y-1.237,2.235),Y,.024,.133,16)
box(alu,(1.278,y-1.237,2.245),(.04,.165,.037),.007)
g.finish()

# Temporary cleanroom rig outside the sample cell. Spectra, logbook and
# humidity checks are visible under a task light without hiding the seated rocks.
g=Part("Return sample  |  exposure checks and evidence seals")
for i in range(4):
    y=12.885+(i-1.5)*.252
    q=Vector((1.537,y,2.636))
    rod(oxide,q-.193*Z,q+.211*Z,.012)
    box([trim,ivory,linen,trim][i],q+X*.102,(.031,.219,.36+.027*(i%3)),.011)
    sticker("id"+str(6+i),q+X*.076+.148*Z,-X,.154)
    for k in range(6+i%3):
        box(black,q+X*.082-.115*Y+Z*(k-3.5)*.036,(.012,.032 if k%2 else .054,.006))
p=Vector((1.546,13.691,2.695))
box(black,p,(.046,.414,.268),.017)
sticker("lcd17",p-.026*X,-X,.391,.238)
panel_light((1.183,12.922,2.837),(.113,1.491),6.05,(.819,.921,1.),(.86,.28,-.472))
g.finish()
g=Part("Utility endplates  |  data and vacuum")
for k in range(3):
    q=Vector((.907,13.857,2.079-.066*k))
    box(alu,q,(.092,.224,.046),.007)
    sticker('id'+str(14+k),q-.048*X,-X,.16)
for j in range(3):
    q=Vector((1.46,14.803+.065*j,3.762))
    p=Vector((1.133,15.072+.068*j,2.956))
    cable([black,ivory,blue][j],[q,q-.219*X-.069*Z,q-.31*X-.412*Z,
          q-.187*X-.682*Z,p+.074*Z,p],.017 if j else .028,9)
    disc(alu,p,Z,.034,.099,16)
    disc(black,p-.043*Z,Z,.044,.025)
g.finish()
g=Part("Field operations  |  access plates, energy isolation and patch rack")
for j,(x,w,m) in enumerate([(1.926,.734,graphite),(2.899,.966,ivory),(5.34,1.156,trim),(6.916,1.622,oxide)]):
    p=Vector((x,30.433,3.584))
    box(m,p,(w,.274,1.784),.066)
    for s in (-1,1):
        for t in (-1,1):
            disc(steel,p+X*s*w*.418+Z*t*.819-.151*Y,Y,.029,.047,6)
    if j in (1,3):
        box(oxide,p-.157*Y+.314*Z,(w*.797,.046,.546),.022)
        sticker('lcd'+str([11,13,15,12][j]),p-.186*Y+.314*Z,-Y,w*.702,.445)
    else:
        for k in range(11):
            q=p+Z*(.615-k*.067)-Y*.145
            box(black,q,(w*.623,.031,.026),.003)
    for k in range(4):
        q=p+(k-1.5)*.164*X-.176*Y-.34*Z
        disc(chrome,q,Y,.051,.105,24)
        disc([blue,orange,black,steel][k],q-.076*Y,Y,.037,.084,12)
        if (j,k) in [(0,0),(1,2),(1,3),(2,0),(2,1),(2,2),(3,2)]:
            disc(black,q-.132*Y,Y,.039,.036,12)
            if k%2==1:
                cable(liner,[q-.13*Y,q-.184*Y-.086*Z,q-.037*X-.125*Y-.154*Z,q-.05*X-.061*Y],.006,6)
            continue
        slack=.21*sin(1.098*j+k*.6)
        cable([black,ivory,black,sage][k],[q-Y*.087,q-Y*(.288+slack)-Z*.11,
             q-Y*(.352+slack)-Z*(.441+.085*k)+.134*j*X,
             q-(.181+slack)*Y-Z*1.182+X*(.286+.123*j),q+.319*X-.125*Y-Z*1.62,
             q+.31*X-.012*Y-1.732*Z],.018+.002*(k%2),9,5)
    sticker(["RETURN","POWER","SERVICE","GEOLOGY"][j],p-.156*Y-.658*Z,-Y,w*.66)

for yy in [21.774,25.035,27.393,29.532]:
    q=Vector((8.536,yy,4.36))
    for k in range(5):
        p=q+.092*k*Z
        rod([steel,ivory,liner,oxide,blue][k],p-1.446*Y,p+1.441*Y,.036)
        for j in (-1,1):
            disc(alu,p+Y*j*1.019,Y,.047,.087,16)
    box(steel,q+.191*Z,(.184,.081,.515),.009)
for i in range(6):
    p=Vector((8.278-.091*(i%2),22.166+.058*i,5.231))
    q=Vector((8.336,22.325+.055*i,2.938))
    cable([black,blue,black,liner,liner,black][i],[p,p-.239*Z-.131*X,p-.333*X-.682*Z,
          q-X*(.21+.06*sin(i))+.639*Z,q+.254*Z,q],.022,9)
    disc(steel,q,Z,.041,.127,12)
g.finish()

g=Part("Egress  |  upper landing equipment and handholds")
for s in (-1,1):
    a=Vector((8.798,24.4+1.543*s,7.44))
    box(oxide,a,(.364,.261,1.725),.046)
    rod(orange,a-.27*X-.51*Z,a-.27*X+.514*Z,.029)
    for k in (-1,1):
        q=a+k*.512*Z
        rod(alu,q-X*.281,q,.042)
        disc(black,q-.21*X,X,.062,.068)
    box(black,a+Z*.948,(.317,.189,.174),.014)
    disc(hold if s==1 else ok,a-.186*X+.957*Z,X,.071,.088,24)
    q=Vector((8.672,24.4+.982*s,8.894))
    box(oxide,q,(.181,.574,.354),.032)
    sticker("MANUAL" if s<0 else "ISOLATE",q-X*.093,-X,.459)
    for i in range(4):
        disc(alu,q-.094*X+.208*(-1)**i*Y+.115*(-1)**(i//2)*Z,X,.012,.026,6)
for i in range(7):
    q=Vector((7.382+.175*i,24.406,5.761))
    for k in range(5):
        box(used,q+(k-2)*.34*Y,(.148,.319,.02),.004)
for i in range(3):
    q=Vector((8.336+.193*i,24.406,5.858+.109*i))
    box(steel,q,(.28,1.703,.198),.008)
    box(tread_plate,q+.101*Z,(.276,1.695,.022),.006)
    box(yellow,q-.116*X+.114*Z,(.032,1.588,.008))
sticker('AIRLOCK  B',port-.094*X+1.673*Z,-X,1.309,.249)
panel_light((8.349,24.41,9.552),(1.156,2.146),46,(1,.824,.63))
g.finish()
bpy.context.view_layer.update()

# Make room for the operator on the left. Retain the reach of the handles
# and shorten only the backs of the tall storage lockers to follow the hull.
bpy.context.view_layer.update()
for ob in scene.objects:
    name=ob.name
    c=ob.users_collection[0].name
    if ob.type=='LIGHT' and abs(ob.location.y-12.922)<.0001:
        ob.matrix_world=sample_rail @ ob.matrix_world
    elif name.startswith(('M03 | Sample return  |','M03 | Return sample  |')):
        ob.matrix_world=sample_rail @ ob.matrix_world
    elif name.startswith('M03 | Surface link   /'):
        ob.matrix_world=ops_rail @ ob.matrix_world
    elif name.startswith('M03 | Utility endplates'):
        ob.location.x+=.565
    elif (ob.type=='MESH' and name.startswith('M03 |') and -2.3<ob.location.x<-.52
          and 5.1<ob.location.y<18.876 and ob.location.z<3.483):
        inverse=ob.matrix_world.inverted()
        for vertex in ob.data.vertices:
            p=ob.matrix_world@vertex.co
            p.x-=.364*min(1,max(0,(p.x+1.982)/.604))
            vertex.co=inverse@p
        ob.data.update()
bpy.context.view_layer.update()

# The inner door opens towards the mezzanine and parks on the south side.
# The outer plug opens outside. Both seals are clear in the vented condition.
g=Part("M03-E  |  parked pressure leaf and equalisation manifold")
leaf=Vector((7.034,22.424,7.56))
for m,inner,outer,dy,width in [
        (oxide,.212,1.419,0,.146),(ivory,.21,1.202,.091,.061),
        (alu,1.18,1.418,.079,.032),(steel,1.341,1.364,.109,.036),
        (black,1.306,1.329,.103,.036),(black,1.372,1.391,.103,.036),
        (trim,.222,1.283,-.088,.041),(steel,.187,.278,.118,.046),
        (black,.175,.209,.09,.061),(alu,.166,.217,-.094,.032)]:
    ring(m,leaf+Y*dy,Y,inner,outer,width,108)
for dy in (.083,-.062):
    disc(glass,leaf+Y*dy,Y,.195,.021,48)
for j in range(20):
    a=tau*(j+.5)/20
    u=cos(a)*X+sin(a)*Z
    v=cos(a)*Z-sin(a)*X
    disc(oxide,leaf+.149*Y+.248*u,Y,.014,.023,6)
    disc(steel,leaf+.101*Y+1.236*u,Y,.022,.017,6)
    if j%2==0:
        q=leaf+1.107*u
        box(alu,q+.155*Y,(.244,.082,.119),.016,(0,-a,0))
        rod(steel,q+.106*u+.157*Y,q+.162*u+.157*Y,.036)
        disc(oxide,q+.055*u+.199*Y,Y,.04,.025,12)
        rod(steel,q-.113*u+.179*Y,leaf+.483*u+.205*Y,.017,12)
        rod(alu,q-.027*u+.179*Y,q-.258*u+.192*Y,.035)
        for side in (-1,1):
            disc(black,q+.203*Y+.038*side*v-.096*u,Y,.009,.008,6)
    if j%5==2:
        ring(oxide,leaf+Y*.126,Y,.835,.901,.049,17,-a-.241,.392)
        t=leaf+.869*u+.158*Y
        rod(alu,t,t+.074*Y,.022)
        rod(orange,t+.075*Y-.151*v,t+.075*Y+.131*v,.021,16)
ring(alu,leaf+.202*Y,Y,.431,.551,.061,72)
ring(oxide,leaf+.244*Y,Y,.496,.539,.031,72)
for j in range(6):
    a=tau*(j+.19)/6
    q=leaf+.222*Y+.472*(X*cos(a)+Z*sin(a))
    disc(steel,q,Y,.023,.046,6)
    if j in (0,3):
        rod(steel,q,q+.117*Y,.023)
        rod(red,q+.103*Y,q+.101*Y+Z*.194,.026,16)
# Offset twin hinge pins carry the door clear of the inboard handrail.
for dz in (-.492,.492):
    p=leaf+dz*Z+1.287*X
    q=Vector((8.562,22.456,7.56+dz))
    for j in (-1,1):
        box(steel,q+j*.082*Z,(.233,.218,.047),.012)
        rod(steel,q+.247*X+j*.07*Z,q+j*.07*Z,.042)
    box(alu,p+.101*X,(.338,.148,.127),.018)
    disc(oxide,q,Z,.088,.271)
    disc(steel,q+.148*Z,Z,.064,.028,8)
    box(trim,q+.268*X,(.349,.289,.348),.039)
rod(steel,(8.528,22.445,6.992),(8.528,22.445,8.113),.032,16)
q=leaf-.368*X+.631*Z+.129*Y
box(graphite,q,(.394,.026,.166),.009)
sticker("VENTED",q+.015*Y,Y,.37,.129)
q=leaf+.68*X-.557*Z+.122*Y
box(ivory,q,(.24,.095,.301),.022)
for k in (-1,1):
    v=q+.074*k*Z+.055*Y
    disc(steel,v,Y,.056,.058,24)
    disc(blue if k<0 else black,v+.031*Y,Y,.035,.028,8)
cable(black,[q+.146*X,q+.283*X-.094*Z,q+.431*X-.329*Z,q+.614*X-.286*Z,
             Vector((8.326,22.583,7.036)),Vector((8.708,22.506,7.241))],.013)
g.finish()

g=Part("M03-E  |  inner knife edges, catches and guide shoes")
for m,ri,ro,offset,w in [(oxide,1.267,1.448,.068,.062),(alu,1.25,1.362,.107,.029),
                         (black,1.349,1.374,.131,.03),(steel,1.317,1.339,.131,.036),
                         (black,1.285,1.307,.127,.033),(alu,1.251,1.275,.126,.053),
                         (steel,1.386,1.408,.108,.035)]:
    ring(m,port-X*(offset+.082),X,ri,ro,w,128)
for j in range(40):
    a=tau*(j+.5)/40
    u=Y*cos(a)+Z*sin(a)
    v=Z*cos(a)-Y*sin(a)
    q=port+u*1.428-.186*X
    disc(steel,q,X,.019,.023,6)
    if j%4!=0 or abs(u.z)<.41 or u.z<-.84 or u.z>.924:
        continue
    q=port+1.489*u-.186*X
    box(oxide,q,(.156,.224,.145),.022,(a,0,0))
    box(alu,q-.079*X-.012*u,(.071,.209,.094),.009,(a,0,0))
    for k in (-1,1):
        disc(black,q-.11*X+.077*k*u,X,.019,.031,6)
        rod(steel,q+v*.064*k,q+v*.101*k,.039,12)
    box(orange,q-.116*X+.038*u,(.009,.024,.044),.002,(a,0,0))
# Returned dust on the ridged threshold. A removable grating spans the gap.
for k in range(8):
    q=port+X*(-.267+k*.064)-Z*1.245
    box(steel,q,(.052,1.188,.058),.006)
    for j in (-1,1):
        box(oxide,q+j*.563*Y-.038*Z,(.071,.081,.087),.006)
for j in range(2):
    q=port+X*.511-Z*1.11+Y*(j-.5)*1.513
    rod(oxide,q,q+1.655*X,.032)
# Service lead and sockets at the pressure boundary. Each belled end
# returns to a carrier instead of vanishing into a thin wall.
for side in (-1,1):
    p=port+X*.247+side*Y*.892+Z*1.147
    q=port+X*2.366+side*Y*1.009+Z*.985
    for t in (p,q):
        box(oxide,t,(.217,.316,.234),.026,(side*.67,0,0))
        for k in (-1,1):
            disc(alu,t+Y*.068*k,X,.056,.239,10)
            disc(black,t+Y*.068*k,X,.036,.271,12)
    for k in range(3):
        a=side*(.467+.066*k)
        radial=Y*sin(a)+Z*cos(a)
        q=port+1.44*radial
        for dist in (.663,1.423,2.106):
            box(steel,q+X*dist,(.056,.11,.138),.008,(-a,0,0))
    for offset,z in [(.379,-.252),(1.806,.388)]:
        p=port+offset*X+1.236*side*Y+z*Z
        disc(black,p,X,.038,.062,16)
        disc(alu,p-.029*X,X,.041,.012,14)
    # Flexible return over the dust collection trough below the lower rail.
    a=port+.29*X+side*1.193*Y-.742*Z
    b=a+X*1.988
    for t in (a,b):
        box(oxide,t,(.132,.157,.159),.013,(-side*.49,0,0))
        disc(alu,t,X,.073,.174,20)
    for j in (-1,1):
        q=a+.038*Z*j
        cable(black if j==-1 else liner,[q,q+.222*X-.116*Z,q+.418*X-.194*Z-.111*side*Y,
              q+.777*X-.113*Z-.081*side*Y,q+1.345*X+.018*Z,q+1.883*X,q+1.988*X],.022)
g.finish()

# Visible inner face of the outer plug. Put the operating wheel, clutch,
# dogs and relief line on the side that can be reached from the lock.
g=Part("M03-E  |  plug drive and gasket witness marks")
pivot=port+X*3.629-Y*1.454
for ri,ro,depth,dy,m in [(1.047,1.074,.041,.106,oxide),(.782,.859,.053,.105,trim),
                          (.921,.957,.039,.093,black),(.306,.426,.062,.132,alu)]:
    ring(m,pivot+dy*Y,Y,ri,ro,depth,96)
disc(steel,pivot+.219*Y,Y,.181,.159,32)
disc(black,pivot+.302*Y,Y,.122,.036,24)
disc(brass,pivot+.343*Y,Y,.079,.082,6)
for k in range(16):
    theta=k*pi/8
    u=cos(theta)*X+sin(theta)*Z
    v=-sin(theta)*X+cos(theta)*Z
    disc(oxide,pivot+Y*.133+u*.824,Y,.018,.028,6)
    disc(steel,pivot+Y*.121+u*1.137,Y,.027,.027,6)
    if k%2:
        t=pivot+1.048*u+.139*Y
        box(trim,t,(.213,.078,.121),.011,(0,-theta,0))
        box(oxide,t-.031*u+.047*Y,(.061,.026,.106),.009,(0,-theta,0))
        disc(alu,t+.059*u+.046*Y,Y,.027,.035,12)
        rod(steel,t-.118*u,t-.624*u+.031*Y,.015)
        rod(red,t-.311*u+.011*Y,t-.241*u+.007*Y,.023)
    elif k in (2,6,10,14):
        p=pivot+.314*Y+.253*u
        rod(orange,p-.113*u,p+.114*u,.025)
        rod(steel,p,p-.052*Y,.021)
q=pivot-.467*X+.273*Z+.134*Y
box(oxide,q,(.304,.116,.131),.018)
sticker('HATCH HOLD',q+.059*Y,Y,.274,.104)
q=pivot+.413*X+.489*Z+.113*Y
disc(steel,q,Y,.128,.103,32)
disc(oxide,q+.057*Y,Y,.11,.021,32)
disc(black,q+.072*Y,Y,.061,.038,16)
rod(red,q+.104*Y-.077*Z,q+.104*Y+.077*Z,.021,16)
cable(black,[q+.104*X,q+.324*X+.095*Z,q+.412*X-.027*Z,q+.452*X-.433*Z,q+.529*X-.458*Z],.014)
g.finish()
