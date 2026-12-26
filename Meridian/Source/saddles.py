"""Fitted hardware in the two-level observation hall and inside its east lock."""
import math
section=bpy.data.collections['M03  /  Working deck hardware']
carriage=bpy.data.materials['M03 | Abraded lock carriage']
grip=bpy.data.materials['M03 | Non-slip blasted tubing']
# Restrict scuffing to a thin contact film. The return tubes have a satin
# axial finish and dust collects in the collars, not all over their length.
graph=carriage.node_tree
paint=graph.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node
gain=graph.nodes.new('ShaderNodeMath')
gain.operation='MULTIPLY'
gain.location=(-462,514)
gain.inputs[1].default_value=.237
graph.links.new(paint.inputs[0].links[0].from_socket,gain.inputs[0])
graph.links.new(gain.outputs[0],paint.inputs[0])
paint.inputs[2].default_value=(.224,.201,.174,1)
for node in graph.nodes:
    if node.type=='TEX_NOISE' and node.inputs['Scale'].default_value<10:
        node.inputs['Scale'].default_value=14.8
graph.nodes['Principled BSDF'].inputs['Roughness'].default_value=.492

port=Vector((9.032,24.4,7.56))
g=Part('East lock   /   kinematic mounts and clipped wall cassettes')
for sign in (-1,1):
    side=Y*sign
    for height in (-.288,.423):
        rail=port+side*1.234+height*Z
        for j,d in enumerate((.24,1.365,2.377)):
            p=rail+d*X
            foot=p+side*(math.sqrt(1.515**2-height**2)-1.234)
            normal=(foot-(port+d*X)).normalized()
            t=X.cross(normal)
            disc(oxide,foot,normal,.094,.052,24)
            disc(grip,foot-.017*normal,normal,.062,.056,24)
            for a in range(4):
                tap=foot-.03*normal+.076*(X*cos(a*pi/2)+t*sin(a*pi/2))
                disc(steel,tap,normal,.012,.012,6)
            disc(black,p+.096*side,side,.05,.018,24)
            for k in (-1,1):
                disc(grip,p+.034*k*X,X,.042,.032,24)
                disc(oxide,p+.056*k*X,X,.033,.012,24)
            disc(steel,p-.046*side,side,.019,.018,6)
            disc(black,p-.053*side,side,.011,.009,6)
        for d in (.334,1.298,1.438,2.308):
            p=rail+d*X
            disc(grip,p,X,.028,.039,20)
            disc(black,p-.016*X,X,.029,.006,20)
        if height>0:
            for k in (.617,1.932):
                q=rail+k*X
                disc(oxide,q,X,.028,.31,24)
                for j in range(7):
                    disc(sage,q+(.041*j-.117)*X,X,.029,.031,20)
                disc(tape,q+.137*X,X,.029,.013,20)
    # Narrow removable covers over the main pressure shell. The gasket,
    # keepers and quarter-turn slots are on separate radii.
    for j in range(4):
        c=port+X*(.635+.533*j)
        for k in range(-2,3):
            theta=(pi if sign<0 else 0)+k*pi/8
            u=Y*cos(theta)+Z*sin(theta)
            tangent=X.cross(u)
            rot=(theta,0,0)
            ring(black,c,X,1.519,1.533,.379,13,theta-.183,.366)
            ring(trim if (j+k)%4 else liner,c-.001*X,X,1.511,1.522,.365,13,theta-.175,.35)
            for side0 in (-1,1):
                p=c+.156*side0*X
                ring(carriage,p,X,1.508,1.515,.017,12,theta-.167,.334)
                for off in (-.136,.136):
                    d=Y*cos(theta+off)+Z*sin(theta+off)
                    q=p+1.506*d
                    disc(oxide,q,d,.014,.011,14)
                    box(grip,q-.006*d,(.017,.003,.004),0,(theta+off,0,0))
            if k==0 and j in (0,2):
                q=c+u*1.489
                box(oxide,q,(.219,.051,.104),.009,rot)
                sticker('id'+str(6+sign+j),q-.027*u,-u,.187)
            if k*sign==1 and j in (1,3):
                q=c+1.498*u-.121*tangent
                box(oxide,q,(.174,.033,.104),.011,rot)
                for i in (-1,0,1):
                    box(grip,q-.019*u+.024*i*tangent,(.147,.008,.012),.002,rot)
g.finish()

# A real swage on each cable, a recessed socket, the split hinge and
# adhesive witness bands on grips. The guide wires keep their 6 mm radius.
g=Part('Transit   /   barrier swages and return grabs')
for a,b in [((-5.05,28.14,5.76),(5.05,28.14,5.76)),((5.05,26.26,5.76),(5.05,28.14,5.76)),
            ((5.05,19.41,5.76),(5.05,22.71,5.76)),((-5.05,22.62,5.76),(-5.05,28.14,5.76))]:
    a,b=Vector(a),Vector(b)
    axis=(b-a).normalized()
    back=Z.cross(axis)
    count=round((b-a).length/1.14)
    for j in range(count+1):
        p=a.lerp(b,j/count)
        for sign in (-1,1):
            if j==0 and sign<0 or j==count and sign>0:
                continue
            direction=axis*sign
            for h in (.18,.34,.721,.891):
                socket=p+h*Z+direction*.039
                rod(oxide,socket-direction*.017,socket+direction*.029,.016,10)
                rod(grip,socket+direction*.025,socket+direction*.106,.012,8)
                disc(graphite,socket+direction*.081,direction,.014,.027,6)
            for h,r in ((.511,.026),(1.066,.041)):
                socket=p+h*Z
                disc(grip,socket+.063*direction,direction,r+.005,.069,20)
                disc(black,socket+.101*direction,direction,r,.009,20)
                if h>1 and (j+sign)%3==0:
                    disc(tape,socket+.138*direction,direction,r-.003,.049,20)
        for h in (.502,1.072):
            q=p+h*Z-back*.052
            disc(oxide,q,back,.015,.018,10)
            disc(grip,q-back*.008,back,.009,.008,6)
        if (j+2*count)%3==0:
            q=p+.409*Z
            disc(oxide,q,Z,.046,.102,20)
            rod(grip,q,q-.089*back,.019,12)
            cord=[q-.072*back,q-.129*back+.024*axis,q-.154*back+.013*Z,
                  q-.131*back-.046*axis-.026*Z,q-.078*back-.045*Z]
            rod(grip,q-.045*Z,q-.078*back-.045*Z,.014,12)
            cable(sage,cord,.012,10)
g.finish()

# Replace just the second of the two consecutive identical headers. Both
# architectural openings and all the other atlas UVs stay intact.
rear=bpy.data.objects['M03 | Truss   /   UTILITIES']
label,=[p for p in rear.data.polygons if
        rear.material_slots[p.material_index].material==decals and
        abs((rear.matrix_world@p.center).y-30.945)<.004 and
        abs((rear.matrix_world@p.center).z-3.747)<.151 and
        abs((rear.matrix_world@p.center).x)<.114]
src=graphics['UTILITIES']
dst=graphics['SERVICE']
uv=rear.data.uv_layers['Print'].uv
for index in label.loop_indices:
    x,y=uv[index].vector
    uv[index].vector=(dst[0]+(x-src[0])*dst[2]/src[2],
                      1-dst[1]-(1-y-src[1])*dst[3]/src[3])

# The cold camera receives an actual curved coated entrance optic. The gold
# filter is still behind the crown, seen through it at a shallow angle.
objective=bpy.data.materials.new("M03 | N7 fused silica   /   coated objective")
objective.diffuse_color=(.106,.139,.146,1)
bs=objective.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value=(.787,.892,.944,1)
bs.inputs["Transmission Weight"].default_value=.971
bs.inputs["IOR"].default_value=1.486
bs.inputs["Coat Weight"].default_value=.296
bs.inputs["Coat Roughness"].default_value=.142
bs.inputs["Roughness"].default_value=.064
bs.inputs["Thin Film Thickness"].default_value=385
bs.inputs["Thin Film IOR"].default_value=1.391
g=Part("N7 exchange   /   lens, remount index and safety locks")
axis=Vector((-.636,-.749,.188)).normalized()
across=Z.cross(axis).normalized()
up=axis.cross(across)
front=Vector((3.112,24.618,2.548))+.737*axis
c=front+.128*axis
vertices=[c+.057*axis]
faces=[]
for i in range(1,21):
    f=i/20
    for j in range(96):
        a=j*tau/96
        v=across*cos(a)+up*sin(a)
        vertices.append(c+.057*(1-f*f)*axis+.246*f*v)
        p=1+(i-1)*96+j
        q=1+(i-1)*96+(j+1)%96
        faces.append((0,p,q) if i==1 else (p-96,p,q,q-96))
for j in range(96):
    a=j*tau/96
    vertices.append(c-.008*axis+.246*(across*cos(a)+up*sin(a)))
    p=1+19*96+j
    q=1+19*96+(j+1)%96
    faces.append((p,p+96,q+96,q))
faces.append(tuple(reversed(range(len(vertices)-96,len(vertices)))))
g.add(objective,vertices,faces,range(96*20))
ring(grip,c,axis,.242,.337,.019,96)
for d,r,m in ((.213,.384,oxide),(.319,.394,grip),(.369,.368,graphite),(.374,.289,grip)):
    ring(m,front+d*axis,axis,r-.008,r,.009,96)
for j in range(12):
    a=tau*j/12+.188
    normal=across*cos(a)+up*sin(a)
    tangent=axis.cross(normal)
    p=front+.362*axis+.334*normal
    disc(grip,p,axis,.02,.013,16)
    disc(black,p+.008*axis,axis,.011,.006,6)
    if j in (1,4,7,10):
        for i in range(7):
            v=across*cos(a+i*.032)+up*sin(a+i*.032)
            begin=front+.367*axis+v*.38
            rod(tape,begin,begin+v*(.039 if i%3==0 else .023),.0026,6)
    if j in (2,5,9):
        p=front+.171*axis+.443*normal
        disc(oxide,p,axis,.038,.206,16)
        disc(grip,p+.107*axis,axis,.041,.038,24)
        disc(steel,p+.127*axis,axis,.025,.029,8)
        cable(sage,[p+.091*axis,p+.087*axis+.097*normal,p-.005*axis+.143*normal,
                    p-.116*axis+.103*normal,p-.136*axis+.08*normal],.011,10)
        rod(oxide,p+.057*normal-.101*axis,p-.064*axis,.026,12)
g.finish()

# Load-bearing slides capture each lower stack and the two upper cases. A
# removable document wallet goes on the end facing the working aisle.
g=Part("Transit   /   slide catches, stores and log pockets")
for j,(x,y,w,h,count,deck) in enumerate([(7.935,y,w,h,2+(i%3==1),1.299)
           for i,(y,w,h) in enumerate([(23.41,.792,.616),(24.07,.472,.59),(26.67,.557,.611),
           (27.31,.674,.452),(28.13,.825,.587),(29.03,.789,.594)])]+[(7.397,28.11,1.226,.516,2,5.987)]):
    high=j==6
    base=Vector((x,y,deck))
    for sign in (-1,1):
        u=base+sign*(w*.5-.026)*Y
        stop=u+.586*X
        cap=stop+count*h*Z
        box(oxide,u+.253*X,(.694,.067,.079),.011)
        rod(grip,stop,cap,.022,12)
        for k in range(count):
            foot=u+h*k*Z
            pin=foot+.592*X
            disc(oxide,pin,Z,.041,.096,12)
            disc(grip,pin+.036*Z,Z,.042,.018,12)
            if k:
                box(carriage,foot+.291*X,(.639,.049,.036),.007)
                rod(oxide,foot+.041*X,foot+.691*X-.135*Z,.013)
        catch=u-.065*X+.043*Z
        box(grip,catch,(.082,.073,.133),.013)
        disc(oxide,catch-.039*X,X,.018,.021,8)
        if j%2:
            box(yellow,catch-.044*X+.047*Z,(.006,.043,.011),.002)
        if high or (j,sign) in [(0,-1),(1,1),(2,-1),(5,1)]:
            v=u+.258*X+(.53 if high else .438)*h*Z+.064*sign*Y
            box(sage,v,(.293,.028,.207),.012,(0,.056,0))
            box(oxide,v+sign*.014*Y,(.268,.017,.162),.005,(0,.056,0))
            sticker('id'+str(13+j),v+.025*sign*Y,sign*Y,.234,.124,.056*sign)
            for m in (-1,1):
                q=v+.115*m*X
                rod(black,q,q-sign*.092*Y,.01,10)
                rod(oxide,q+sign*.011*Y-.073*Z,q+sign*.011*Y-.207*Z,.007,10)
            for k in range(count):
                p=u+.044*sign*Y+h*(k+.13)*Z
                tie=[p-.017*X-.021*sign*Y,p+.056*X,p+.192*X+.039*sign*Y,
                     p+.423*X+.021*sign*Y,p+.54*X,p+.592*X-.068*sign*Y]
                webbing(nylon if (j+k)%4==1 else sage,tie,[Z*.026]*6)
    for k in range(1,count):
        p=base+.334*X+h*k*Z
        box(oxide,p-.315*X,(.067,w*.982,.061),.014)
        for sign in (-1,1):
            q=p-.348*X+sign*w*.391*Y
            box(grip,q,(.029,.071,.072),.011)
            disc(steel,q-.014*X,X,.012,.009,6)
g.finish()
