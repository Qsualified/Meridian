"""Relay spur and astronomical platforms at the northern crest."""
import bpy
from mathutils import Vector,Matrix
from math import sin,cos,tau,radians
from collections import defaultdict

relay=bpy.data.collections.new("GEO / R-07 high site")
bpy.context.scene.collection.children.link(relay)
sites=bpy.context.scene["Ridge pads / XYZ"]
sites=[Vector(sites[i:i+3]) for i in range(0,len(sites),3)]
X,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
basis=Matrix.Identity(3)
pieces=defaultdict(lambda:([],[]))

def stock(name,color,metal,rough):
    mat=bpy.data.materials.new("R07 / "+name)
    mat.diffuse_color=(*color,1)
    bs=mat.node_tree.nodes['Principled BSDF']
    bs.inputs["Base Color"].default_value=mat.diffuse_color
    bs.inputs["Metallic"].default_value=metal
    bs.inputs["Roughness"].default_value=rough
    return mat

alloy=stock("ribs",(.35,.34,.31),.77,.38)
matte=stock("woven ceramic",(.541,.536,.493),.16,.52)
oxidized=stock("sintered base",(.13,.127,.118),.13,.69)
carbon=stock("mount",(.028,.031,.033),.48,.52)
amber=stock("alignment",(.72,.17,.036),.27,.5)
pv=stock("cell",(.023,.033,.054),.46,.28)
optical=stock("primary mirror",(.52,.53,.53),.94,.18)

def add(m,coords,faces):
    v,f=pieces[m]
    offset=len(v)
    v.extend(coords)
    f.extend(tuple(offset+j for j in face) for face in faces)

def tube(a,b,r,m,n=10):
    d=(b-a).normalized()
    u=d.orthogonal().normalized()
    v=d.cross(u)
    coords=[q+r*(u*cos(tau*i/n)+v*sin(tau*i/n)) for q in [a,b] for i in range(n)]
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    faces.extend([tuple(range(n-1,-1,-1)),tuple(range(n,n*2))])
    add(m,coords,faces)

def case(c,w,d,h,m,r=basis):
    p=[c+r@Vector((w*i*.5,d*j*.5,h*k*.5)) for k in [-1,1] for j in [-1,1] for i in [-1,1]]
    add(m,p,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)])

for k,p in enumerate(sites):
    size=[8.6,4.2,8.3,4.8][k]
    tube(p-.65*Z,p+.45*Z,size,oxidized,24)
    tube(p+.44*Z,p+.66*Z,size-.14,alloy,24)
    for i in range(8):
        q=p+(size-.65)*(X*sin(tau*i/8)+Y*cos(tau*i/8))
        tube(q+.62*Z,q+Z,.18,alloy,6)
    c=p+X*(size+3.28)
    case(c+Z*1.89,5.37,8.5,3.96,matte)
    case(c+Z*3.9,5.66,8.81,.31,alloy)
    case(c+Z*.48,5.46,8.58,1.02,oxidized)
    case(c-Y*4.29+Z*1.91,1.53,.16,2.39,carbon)
    for j in range(6):
        q=c+Y*(j-2.5)*1.57
        case(q+Z*2.12,5.47,.158,3.76,alloy)
        case(q+Z*4.11,5.12,.855,.13,carbon)
    for j in [-1,1]:
        q=c-Y*4.53+X*j*1.1
        tube(q+Z*.98,q+Z*2.76,.056,amber)
        q=p+X*j*(size*.8)
        tube(q+Z*.7,c+Z*.7,.16,alloy)
    inc=Vector((-.602,-.799,.36)).normalized()
    u=Z.cross(inc).normalized()
    v=inc.cross(u)
    array_normal=Matrix((u,v,inc)).transposed()
    post=p-Y*(size+4.8)
    tube(post-.38*Z,post+Z*4.53,.28,alloy)
    tube(post-.36*Z,post+Z*.76,.95,oxidized)
    tube(post+.62*Z,p+.61*Z,.143,alloy)
    mount=post+Z*4.5
    case(mount,8.85,.165,.255,alloy,array_normal)
    for i in range(12):
        for j in range(6):
            solar=mount+u*(i-5.5)*.739+v*(j-2.5)*.717+inc*.14
            case(solar,.709,.692,.062,pv,array_normal)
    for side in [-1,1]:
        q=mount+v*side*2.155
        tube(q-u*4.4,q+u*4.4,.062,matte)
        for across in [-1,1]:
            tube(mount,q+u*across*4.4,.052,alloy)
    if k in [0,2]:
        # Twin-arm yoke on an azimuth race. Secondary has a clear skyward field.
        for a,b,r,m in [(.66,2.3,6.37,oxidized),(2.3,2.57,5.99,carbon),
                        (2.57,3.23,6.18,matte),(3.23,4.39,5.74,alloy)]:
            tube(p+a*Z,p+b*Z,r,m,48)
        n=Vector((.49,-.63,.56) if k==0 else (-.41,-.26,.87)).normalized()
        u=Z.cross(n).normalized()
        v=n.cross(u)
        vertex=p+Z*(17.2 if k==0 else 13.8)
        aperture=12.04 if k==0 else 8.22
        for side in [-1,1]:
            at=vertex+u*side*4.69
            for d in [-1,1]:
                low=p+u*side*3.23+Z*4.08+v.xy.to_3d().normalized()*d*3.66
                tube(low,at,.684,matte,16)
                tube(low,vertex+Z*-.65,.252,alloy)
            tube(at,vertex+u*side*6.3,.997,alloy,18)
            tube(at,vertex-u*side*.62,.739,carbon,18)
        vertex+=2.67*n
        tube(vertex-2.79*n,vertex+.32*n,1.389,carbon,24)
        sectors=64
        for i in range(sectors):
            phi=tau*i/sectors
            a=u*cos(phi)+v*sin(phi)
            b=u*cos(phi+tau/sectors)+v*sin(phi+tau/sectors)
            A=vertex
            for j in range(12):
                t=aperture*j/12
                s=aperture*(j+1)/12
                B=vertex+s*a+n*(.31*s*s/aperture)
                C=vertex+s*b+n*(.31*s*s/aperture)
                D=vertex+t*b+n*(.31*t*t/aperture)
                add(matte if not k else optical,[A,B,C,D],[(0,1,2,3)] if j else [(0,1,2)])
                if not i%4:
                    tube(A-.081*n,B-.081*n,.101,alloy,6)
                A=B
            tube(B,C,.137,matte)
            if not i%4:
                tube(B,vertex-2.26*n,.108,alloy,8)
            if not i%16:
                tube(B,vertex+n*(.845*aperture),.11,carbon)
        tube(vertex+n*(.74*aperture),vertex+n*(.876*aperture),1.11,alloy,32)
        tube(vertex+n*(.736*aperture),vertex+n*(.76*aperture),1.34,carbon,32)
    else:
        # Tapered, bolted truss rises from the crest above the screening berm.
        h=44 if k==1 else 30
        pts=[X*(-1 if i in (0,3) else 1)+Y*(-1 if i in (0,1) else 1) for i in range(4)]
        for j in range(12):
            ring1=[p+d*(2.42-j*.146)+Z*(.55+j*h/12) for d in pts]
            ring2=[p+d*(2.42-(j+1)*.146)+Z*(.55+(j+1)*h/12) for d in pts]
            for i in range(4):
                tube(ring1[i],ring2[i],.162,amber if j in (3,7,10) else matte)
                tube(ring1[i],ring1[(i+1)%4],.091,alloy)
                tube(ring1[i],ring2[(i+1)%4],.083,matte)
                tube(ring1[(i+1)%4],ring2[i],.083,alloy)
            if j%4==3:
                q=p+Z*(.55+j*h/12)
                case(q,4.6,4.6,.26,alloy)
                for side in [-1,1]:
                    a=q+X*2.12*side
                    tube(a,a+Z*2.85,.09,alloy)
                    case(a+Z*1.32,.526,.93,1.8,matte)
        q=p+Z*(h+.55)
        tube(q,q+Z*5.47,.115,alloy)
        for i in range(5):
            tube(q+Z*(.43*i)-X*1.28,q+Z*(.43*i)+X*1.28,.068,matte)

    for m,(vertices,faces) in pieces.items():
        mesh=bpy.data.meshes.new("R7 • "+"RSTU"[k])
        mesh.from_pydata(vertices,[],faces)
        mesh.materials.append(m)
        relay.objects.link(bpy.data.objects.new(mesh.name+" • "+m.name,mesh))
    pieces.clear()

# Slope survey targets and optical beacons are fixed to the cut bench. Place
# the footing against the final triangles, including the observatory turnouts.
bpy.context.view_layer.update()
ground=next(o for o in bpy.data.objects if o.name.startswith("Lunar highlands"))
ground=ground.evaluated_get(bpy.context.evaluated_depsgraph_get())
for idx,station in enumerate(np.arange(17,climb_at[-1]-20,29.5)):
    i=np.searchsorted(climb_at,station)-1
    a,b=Vector(climb[i]),Vector(climb[i+1])
    along=(b-a).xy.to_3d().normalized()
    side=Z.cross(along)
    rot=Matrix((along,side,Z)).transposed()
    center=a.lerp(b,float((station-climb_at[i])/(climb_at[i+1]-climb_at[i])))
    for j in [-1,1]:
        if j<0 and idx%3:
            continue
        p=center+j*3.88*side
        hit,p,normal,face=ground.ray_cast(p+Z*17,-Z)
        assert hit
        tube(p-.33*Z,p+.146*Z,.259,oxidized,8)
        tube(p+.144*Z,p+.231*Z,.173,alloy,6)
        tube(p+.229*Z,p+Z*1.44,.053,alloy)
        for k in [0,1]:
            tube(p+Z*(.46+k*.319),p+Z*(.61+k*.319),.058,amber,8)
        case(p+1.334*Z,.138,.218,.171,carbon,rot)
        case(p+1.323*Z,.152,.161,.148,matte,rot)
        if idx in (2,9,18,25) and j>0:
            # The repeater set back from the road includes a battery, small
            # self-powered panel, grounding braid and a three-element aerial.
            q=p+.976*along
            case(q+.742*Z,1.572,1.081,1.936,oxidized,rot)
            case(q+.924*Z,1.51,1.213,1.442,matte,rot)
            for k in (-1,1):
                case(q+.566*k*along+Z*.887,.083,1.257,1.556,alloy,rot)
                case(q+Z*1.677+.503*k*side,1.559,.093,.114,carbon,rot)
            case(q+Z*1.747,1.728,1.316,.122,alloy,rot)
            for k in range(5):
                case(q+Z*.85+.093*k*Z-.644*side,.767,.069,.042,carbon,rot)
            tube(q+Z*1.717,q+Z*5.773,.124,alloy)
            for k in range(3):
                v=q+Z*(5.111+.291*k)
                tube(v-along*.784,v+along*.784,.044,alloy)
            c=q+3.417*Z+.312*inc
            case(c,2.614,2.007,.113,alloy,array_normal)
            for h in range(8):
                for k in range(6):
                    v=c+array_normal@Vector(((h-3.5)*.319,(k-2.5)*.321,.078))
                    case(v,.304,.308,.052,pv,array_normal)
            tube(p+Z*.168,q+Z*.303,.041,carbon,8)
for m,(vertices,faces) in pieces.items():
    mesh=bpy.data.meshes.new("R07 / survey and comms")
    mesh.from_pydata(vertices,[],faces)
    mesh.materials.append(m)
    relay.objects.link(bpy.data.objects.new(mesh.name+" / "+m.name,mesh))
pieces.clear()


