"""Kepler Ridge | services and pressure envelopes. All dimensions in metres."""
import bpy, math, random
from mathutils import Vector as V, Matrix, Euler
from math import pi, sin, cos, radians, tau
rng = random.Random(803)
scene = bpy.context.scene
root = bpy.data.collections.new("02   /   SURFACE SYSTEMS")
scene.collection.children.link(root)

def material(name, rgb, metal=0, rough=.5, texture=0, glow=0):
    m = bpy.data.materials.new("EV · " + name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    tree = m.node_tree
    bs = tree.nodes.get("Principled BSDF")
    bs.inputs['Base Color'].default_value = (*rgb,1)
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Roughness'].default_value = rough
    if glow:
        bs.inputs['Emission Color'].default_value = (*rgb,1)
        bs.inputs['Emission Strength'].default_value = glow
    if texture:
        def node(kind,x,y,**args):
            n = tree.nodes.new("ShaderNode"+kind)
            n.location=(x,y)
            for k,v in args.items():
                n.inputs[k].default_value=v
            return n
        coords=node("TexCoord",-1130,50)
        noise=node("TexNoise",-880,230,Scale=1.8,Detail=5.4,Roughness=.71)
        tree.links.new(coords.outputs['Object'], noise.inputs[0])
        ramp=node("ValToRGB",-540,240)
        for e,p,s in zip(ramp.color_ramp.elements,[.27,.68],[.48,1.12]):
            e.position=p
            e.color=(*(v*s for v in rgb),1)
        tree.links.new(noise.outputs[0],ramp.inputs[0])
        grain=node("TexNoise",-840,-170,Scale=texture,Detail=4,Roughness=.68,Distortion=.55)
        tree.links.new(coords.outputs['Object'],grain.inputs[0])
        bump=node("Bump",-360,-170,Strength=.51,Distance=.075/texture)
        tree.links.new(grain.outputs[0],bump.inputs["Height"])
        # Adhered fines collect on the lower hull and boot-height hand contacts.
        geo=node("NewGeometry",-1260,-450)
        xyz=node("SeparateXYZ",-1060,-450)
        tree.links.new(geo.outputs["Position"],xyz.inputs[0])
        def calc(op,x,y,a,b):
            n=node("Math",x,y)
            n.operation=op
            for i,val in enumerate([a,b]):
                if isinstance(val,(float,int)):
                    n.inputs[i].default_value=val
                else:
                    tree.links.new(val,n.inputs[i])
            return n.outputs[0]
        # Mill finish, hand abrasion and adhered fines. Metric triplanar coordinates,
        # common to the metal and the protective covers, never in camera space.
        from pathlib import Path
        is_metal=metal>.58
        is_cloth="cloth" in name or "polyimide" in name
        if is_cloth:
            bs.inputs["Sheen Weight"].default_value=.23
        def surface_map(filename,scale,y):
            tex=node("TexImage",-922,y)
            tex.image=bpy.data.images.load(str(Path(__file__).parent/'maps'/filename),check_existing=True)
            tex.image.colorspace_settings.name="Non-Color"
            tex.projection='BOX'
            tex.projection_blend=.239
            n=node("VectorMath",-1230,y)
            n.operation='SCALE'
            tree.links.new(coords.outputs['Object'],n.inputs[0])
            n.inputs['Scale'].default_value=scale
            tree.links.new(n.outputs[0],tex.inputs[0])
            return tex.outputs['Color']
        if is_metal:
            scratch=surface_map("Metal009_1K-JPG_Displacement.jpg",1.73,-1250)
            slope=.81
            ref=.574
        else:
            scratch=surface_map("SurfaceImperfections003_1K-JPG_Opacity.jpg",.772,-1250)
            slope=.78
            ref=.14
        spots=surface_map("SurfaceImperfections015_1K-JPG_Opacity.jpg" if is_metal else "SurfaceImperfections014_1K-JPG_Opacity.jpg",.426,-853)
        gloss=calc('MULTIPLY',-575,-1230,scratch,slope)
        change=calc('ADD',-346,-1254,gloss,rough-slope*ref)
        z=calc('MULTIPLY',-820,-446,xyz.outputs['Z'],-.27)
        near=calc('ADD',-622,-428,z,.69)
        near.node.use_clamp=True
        breakup=calc('MULTIPLY',-604,-724,noise.outputs[0],1.24)
        breakup=calc('ADD',-393,-731,breakup,-.747)
        spot=calc('MULTIPLY',-577,-948,spots,1.228)
        dirt=calc('ADD',-143,-726,breakup,spot)
        # Individual assemblies have independent exposure histories. Masks are
        # fixed to the assembly, so changing camera does not move the wear.
        info=node("ObjectInfo",-1212,-1613)
        history=calc('MULTIPLY',-965,-1631,info.outputs['Random'],.32)
        age=calc('ADD',-763,-1635,history,.126)
        normal=node('SeparateXYZ',-1039,-1884)
        tree.links.new(geo.outputs['True Normal'],normal.inputs[0])
        shelf=calc('MAXIMUM',-748,-1815,normal.outputs['Z'],0)
        amount=calc('MULTIPLY',-519,-1735,shelf,.292)
        cover=calc('ADD',-350,-1687,age,amount)
        floor=calc('ADD',-204,-434,near,cover)
        grime=calc('MULTIPLY',84,-674,dirt,floor)
        grime.node.use_clamp=True
        # The upper shell is exposed to handling and occasional blast fallout too.
        dusty=calc('MULTIPLY',302,-743,grime,.46 if is_metal else .312)
        roughness=calc('ADD',576,-925,dusty,change)
        roughness.node.use_clamp=True
        tree.links.new(roughness,bs.inputs['Roughness'])
        coverage=calc('MULTIPLY',318,-465,grime,-.85*metal)
        tree.links.new(calc('ADD',558,-438,coverage,metal),bs.inputs['Metallic'])
        coat=node("MixRGB",518,107)
        tree.links.new(grime,coat.inputs[0])
        # Gentle batch-to-batch changes to mill finish at a larger scale
        # than the clumped dust and local scuff maps.
        batch_tone=node("VectorMath",65,249)
        batch_tone.operation="SCALE"
        gain=calc("MULTIPLY",-351,443,info.outputs["Random"],.239 if not is_metal else .142)
        gain=calc("ADD",-153,451,gain,.831 if not is_metal else .908)
        tree.links.new(ramp.outputs[0],batch_tone.inputs[0])
        tree.links.new(gain,batch_tone.inputs["Scale"])
        tree.links.new(batch_tone.outputs[0],coat.inputs[1])
        coat.inputs[2].default_value=(.078,.071,.064,1)
        tree.links.new(coat.outputs[0],bs.inputs["Base Color"])
        abrasion=node("Bump",146,-1143,Strength=.34,Distance=.00057 if is_metal else .00114)
        tree.links.new(scratch,abrasion.inputs["Height"])
        tree.links.new(bump.outputs[0],abrasion.inputs["Normal"])
        relief=node("Bump",439,-1372,Strength=.53,Distance=.00073 if is_metal else .00131)
        tree.links.new(spots,relief.inputs["Height"])
        tree.links.new(abrasion.outputs[0],relief.inputs["Normal"])
        tree.links.new(relief.outputs[0],bs.inputs['Normal'])
        bs.location=(871,107)
        tree.nodes.get("Material Output").location=(1260,107)


    return m

chalk=material('ceramic white',(.54,.533,.49),.094,.412,150)
cloth=material('Beta cloth',(.564,.52,.439),.036,.628,38)
alu=material('machined Al',(.422,.433,.44),.889,.287,280)
dark=material('graphite fluoropolymer',(.028,.032,.035),.23,.53,85)
steel=material('titanium',(.151,.164,.177),.836,.422,120)
dust=material('abraded skirts',(.23,.205,.18),.26,.65,50)
gold=material('aluminized polyimide',(.78,.377,.082),.79,.31,17)
orange=material('oxide marker',(.532,.102,.021),.142,.491,85)
yellow=material('safety rail',(.635,.301,.032),.22,.417,122)
cell=material('triple junction',(.005,.010,.027),.31,.326,36)
bus=material('silver grid',(.33,.34,.38),.65,.35)
led=material('area flood',(.79,.89,1),glow=650)
green=material('interlock',(.075,1,.44),glow=280)
red=material('warning',(1,.08,.012),glow=320)
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
I=Matrix.Identity(3)

def section(name):
    global group
    group=bpy.data.collections.new(name)
    root.children.link(group)

def part(name,vertices,faces,m,bevel=0,smooth=False):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    mesh.materials.append(m)
    obj=bpy.data.objects.new(name,mesh)
    group.objects.link(obj)
    if smooth:
        for poly in mesh.polygons:
            poly.use_smooth=True
    if bevel:
        b=obj.modifiers.new("Edge radius",'BEVEL')
        b.width=bevel
        b.segments=3
        b.harden_normals=True
        obj.modifiers.new("Panel normals",'WEIGHTED_NORMAL')
    return obj

# Batch the small hardware by material, leaving assemblies individually selectable.
batch={}
def solid(v,f,m,round_sides=0):
    verts,faces,curved=batch.setdefault(m,([],[],[]))
    before=len(faces)
    k=len(verts)
    verts.extend(v)
    faces.extend([tuple(i+k for i in face) for face in f])
    # Smooth the lateral shell without smoothing across its machined caps.
    if round_sides>=12:
        curved.extend(range(before,before+round_sides))
        if len(f)==4*round_sides:
            curved.extend(range(before+2*round_sides,before+3*round_sides))

def finish(label):
    for m,(v,f,curved) in batch.items():
        obj=part(label+' | '+m.name[5:],v,f,m)
        for index in curved:
            obj.data.polygons[index].use_smooth=True
    batch.clear()

cube=[(x,y,z) for z in (-1,1) for y in (-1,1) for x in (-1,1)]
quads=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
def box(p,d,m,b=0,r=I,name="Enclosure"):
    v=[V(p)+r@V((x*d[0]/2,y*d[1]/2,z*d[2]/2)) for x,y,z in cube]
    if b:
        return part(name,v,quads,m,b)
    solid(v,quads,m)

def axial(a,b,r,m,n=16,inner=0):
    a,b=V(a),V(b)
    axis=(b-a).normalized()
    u=axis.orthogonal().normalized()
    v=axis.cross(u)
    ring=[cos(i*tau/n)*u+sin(i*tau/n)*v for i in range(n)]
    verts=[p+d*w for p,d in ([(a,r),(b,r),(b,inner),(a,inner)] if inner else [(a,r),(b,r)]) for w in ring]
    faces=[]
    for j in range(4 if inner else 1):
        k=j*n
        q=((j+1)%4)*n
        faces.extend((k+i,k+(i+1)%n,q+(i+1)%n,q+i) for i in range(n))
    if not inner:
        faces.extend([tuple(reversed(range(n))),tuple(range(n,2*n))])
    solid(verts,faces,m,n)

def line(points,r,m):
    curve=bpy.data.curves.new('Loom','CURVE')
    curve.dimensions='3D'
    curve.resolution_u=8
    curve.bevel_depth=r
    curve.bevel_resolution=2
    s=curve.splines.new('BEZIER')
    s.bezier_points.add(len(points)-1)
    for bp,co in zip(s.bezier_points,points):
        bp.co=co
        bp.handle_left_type=bp.handle_right_type='AUTO'
    curve.materials.append(m)
    group.objects.link(bpy.data.objects.new("Harness",curve))

def mark(p,string,size,m,back=False,rot=None):
    c=bpy.data.curves.new("Transfer",'FONT')
    c.body=string
    c.align_x='CENTER'
    c.align_y='CENTER'
    c.size=size
    c.offset=size*.009
    c.materials.append(m)
    ob=bpy.data.objects.new(string,c)
    group.objects.link(ob)
    ob.location=p
    ob.rotation_euler=rot or (pi/2,0,pi if back else 0)

def foot(x,y,h):
    p=V((x,y,0))
    for z0,z1,r,m in [(-.08,.09,.435,dust),(.09,.14,.32,steel),(.14,h,.112,alu),(.2,h*.82,.162,dark),(.18,.23,.19,steel)]:
        axial(p+Z*z0,p+Z*z1,r,m,28)
    for i in range(8):
        off=.26*V((cos(i*pi/4),sin(i*pi/4),0))
        axial(p+off+.14*Z,p+off+.17*Z,.026,alu,6)

def rack(p,w,h,side):
    p=V(p)
    box(p,(w,.68,h),chalk,.045,name="Power conditioning")
    for j in (-1,1):
        box(p+X*j*(w*.5-.065),( .09,.724,h+.025),alu,.012)
    face=p+Y*side*.35
    box(face,(w-.25,.045,h-.22),steel,.022)
    box(face+Y*side*.03,(w-.29,.028,h-.26),chalk,.012)
    for i in range(7):
        box(face+Z*(i*.037-h*.29)+Y*side*.055,(w*.53,.03,.015),dark)
    for i,m in enumerate([green,green,orange,dark]):
        v=face+X*(i-1.5)*.06+Z*h*.23
        axial(v+Y*side*.04,v+Y*side*.058,.017,m)
    for i in [-1,1]:
        v=face+X*i*(w*.5-.18)
        box(v+Y*side*.085,(.029,.033,.17),steel)
        for j in [-1,1]:
            box(v+Z*.08*j+Y*side*.07,(.042,.073,.032),steel)

# Flexible insulating panel between rigid frame rings.
def blanket(x,y,z,r,length,m):
    count,rows=216,34
    vertices=[]
    faces=[]
    for j in range(rows+1):
        t=j/rows
        for i in range(count):
            a=i*tau/count
            seam=sin(9*a)**2
            dr=.051*seam*sin(pi*t)+.009*sin(a*48+t*9+sin(a*19))+.006*sin(97*a-t*22)+rng.uniform(-.004,.004)
            vertices.append((x+(r+dr)*sin(a),y+t*length,z+(r+dr)*cos(a)))
            if j<rows:
                q=j*count+i
                nxt=j*count+(i+1)%count
                faces.append((q,nxt,nxt+count,q+count))
    part("Removable quilt",vertices,faces,m,smooth=True)

for x,base,length,r,z,name in [
    (0,0,42,2.48,2.65,"M03"),(-14,5,28,2.59,2.84,"H01"),(14,10,21,2.18,2.44,"L02")]:
    section(name+"   /   Hull & cradle")
    c=V((x,base,z))
    axial(c,c+length*Y,r,steel,120,r-.09)
    for j in range(length//7):
        y=base+7*j
        for k in range(4):
            blanket(x,y+1.75*k+.03,z,r+.028,1.68,cloth if j!=2 else chalk)
            axial((x,y+1.75*k,z),(x,y+1.75*k+.072,z),r+.085,alu,120,r-.02)
        for angle in [-65,-32,0,32,65]:
            a=radians(angle)
            off=V((sin(a),0,cos(a)))
            box(V((x,y+3.5,z))+off*(r+.117),(.077,6.97,.08),alu,.013,Matrix.Rotation(a,3,'Y'),"Blanket seam")
        for s in (-1,1):
            box((x+s*(r+.096),y+3.5,z-.07),(.15,6.94,.47),chalk,.042)
            for k in range(3):
                a=V((x+s*(r+.19),y,z-.22+k*.145))
                axial(a,a+Y*7,.056,[steel,alu,dark][k])
                for q in range(5):
                    axial(a+Y*(q*1.4),a+Y*(q*1.4+.075),.077,orange if k==1 else steel)
        finish(name+' / bay '+str(j+1))
    for j in range(length//7+1):
        v=c+Y*7*j
        axial(v-.13*Y,v+.13*Y,r+.145,chalk,128,r-.02)
        axial(v-.035*Y,v+.035*Y,r+.158,steel,128,r+.1)
        for s in (-1,1):
            q=V((x+s*2.18,v.y,0))
            foot(q.x,q.y,.86)
            box(q+.89*Z,(.53,.45,.13),steel,.026)
            for h in (-1,1):
                axial(q+h*.14*Y+.91*Z,q+h*.14*Y+1.71*Z,.079,alu)
                axial(q+.89*Z,q+h*1.32*Y+Z*1.6+X*s*.067,.061,steel)
    if x:
        for y,s in [(base,-1),(base+length,1)]:
            q=V((x,y,z))
            for d,t,radius,m in [(0,.15,r,chalk),(.15,.19,r-.24,steel),(.19,.36,r-.33,cloth),(.36,.5,1.34,alu),(.5,.55,1.18,dark),(.55,.6,1.1,chalk)]:
                axial(q+Y*s*d,q+Y*s*t,radius,m,96,1.02 if d<.5 else 0)
            mark(q+Y*s*.61,name,.42,dark,s==1)
            for i in range(16):
                a=tau*i/16
                v=q+Y*s*.39+1.28*V((sin(a),0,cos(a)))
                axial(v,v+.19*s*Y,.044,steel,6)
    finish(name+' / flanges')

from pathlib import Path
import json
cabin=Path(__file__).parent/"cabin"
rectangles=json.loads((cabin/"uv.json").read_text())
ink=material("Photopolymer transfers",(.52,.52,.52),.07,.51)
t=ink.node_tree
tex=t.nodes.new('ShaderNodeTexImage')
tex.image=bpy.data.images.load(str(cabin/"placards.png"),check_existing=True)
tex.location=(-510,280)
t.links.new(tex.outputs[0],t.nodes["Principled BSDF"].inputs["Base Color"])
def decal(name,p,n,width):
    x,y,w,h=rectangles[name]
    u=Z.cross(n).normalized()
    height=width*(.39 if name.startswith("id") else .26)
    corners=[(0,0),(1,0),(1,1),(0,1)]
    ob=part(name,[p+u*(i-.5)*width+Z*(j-.5)*height for i,j in corners],[(0,1,2,3)],ink)
    uv=ob.data.uv_layers.new()
    for loop,(i,j) in zip(uv.uv,corners):
        loop.vector=(x+i*w,1-y-(1-j)*h)

for end,s,tag in [(0,-1,'A')]:
    section("M03   /   Port "+tag)
    c=V((0,end,2.65))
    out=s*Y
    for d,t,r,inside,m in [(0,.19,2.52,1.2,chalk),(.19,.23,2.49,2.36,alu),(.19,.26,2.34,1.58,cloth),(.26,.28,2.23,2.17,orange),(.19,.31,1.59,1.2,steel),(.31,.38,1.5,1.2,alu),(.38,.399,1.42,1.37,dark),(.38,.41,1.295,1.24,dark),(.38,.395,1.23,1.2,chalk)]:
        axial(c+d*out,c+t*out,r,m,160,inside)
    for r,d,n in [(2.42,.235,56),(1.465,.382,48),(1.33,.382,32)]:
        for i in range(n):
            a=tau*i/n
            v=c+out*d+r*V((sin(a),0,cos(a)))
            axial(v-out*.01,v+out*.018,.026,dark,6)
            axial(v+out*.018,v+out*.026,.016,alu,6)
    for i in range(16):
        a=tau*(i+.5)/16
        v=c+out*.335+1.55*V((sin(a),0,cos(a)))
        box(v,(.156,.145,.118),steel,.015,Matrix.Rotation(a,3,'Y'))
        box(v+out*.076,(.089,.008,.07),yellow,0,Matrix.Rotation(a,3,'Y'))
    mark(c+out*.264+Z*1.96,"M03   /   "+tag,.265,dark,s>0)
    mark(c+out*.265+Z*1.745,"EXTERNAL    ACCESS    /    03",.058,steel,s>0)
    # Side-hinged plug with captive dogs, compression seal and locking wheel.
    pivot=c+X*1.51+out*.49
    rot=Matrix.Rotation(-s*radians(110),3,'Z')
    h=pivot-rot@X*1.48
    normal=rot@out
    for a,b,r,m in [(-.19,0,1.382,chalk),(0,.06,1.36,alu),(.06,.102,1.23,steel),(.102,.16,1.15,cloth),(-.27,-.19,1.23,alu),(-.29,-.27,1.13,chalk)]:
        axial(h+normal*a,h+normal*b,r,m,96)
    axial(h+normal*.06,h+normal*.092,1.334,dark,96,1.301)
    for j in [-1,1]:
        q=pivot+j*.48*Z
        axial(q-.23*Z,q+.23*Z,.112,steel,28)
        box(q-out*.13,(.28,.38,.295),alu,.02)
        box(q-rot@X*.32,(.72,.11,.16),chalk,.012,rot)
        for k in [-1,1]:
            axial(q+k*.16*Z,q+k*.21*Z,.129,orange)
    for i in range(12):
        a=i*pi/6
        radial=rot@X*sin(a)+Z*cos(a)
        v=h+radial*1.21
        axial(v+normal*.087,v+normal*.145,.065,dark)
        axial(v+normal*.147,h+radial*.27+normal*.22,.026,alu)
        axial(v-normal*.34,v-normal*.22,.054,steel,8)
    for j in [-1,1]:
        q=h+normal*j*.39
        axial(h,q,.171,steel,36)
        axial(q-normal*.021,q+normal*.021,.39,orange,54,.345)
        for k in range(4):
            axial(q,q+.36*(rot@X*sin(k*pi/2)+Z*cos(k*pi/2)),.026,steel)
    # Port furniture
    rack(c+out*.59-X*1.89,.65,.87,s)
    for j in (-1,1):
        q=c+X*1.45*j+Z*1.36+out*.42
        box(q,(.42,.42,.22),steel,.038)
        box(q+out*.214,(.35,.015,.135),led,.006)
        for k in range(6):
            box(q+out*.232+X*(k-2.5)*.057,(.009,.02,.132),alu)
        line([q,c+X*j*1.79+out*.365+Z*1.12,c+X*j*2+out*.336+Z*.67,c+X*j*1.96+out*.36],.025,dark)
        v=c+out*.45+X*j*1.66+Z*.86
        for k,m in enumerate([dark,green]):
            axial(v+Z*k*.105,v+out*.067+Z*k*.105,.046,m,24)
    decal("VENTED",c+out*.268-X*1.706+Z*1.021,out,.34)
    # Deck grate, removable stairs and handrails
    box((0,end+s*.23,1.555),(1.05,.46,.07),steel,.01)
    for i in range(10):
        depth=1.405 if i==0 else .36
        y=.46+depth/2 if i==0 else 1.865+(i-.5)*depth
        z=1.59-i*.158
        p=V((0,end+y*s,z))
        width=2.32 if not i else 1.72
        for j in range(38):
            box(p+X*(j-18.5)*width/38-Z*.032,(.027,depth-.008,.064),alu)
        for j in range(15 if not i else 4):
            box(p+out*((j+.5)*.09-depth/2)-Z*.052,(width,.015,.074),steel)
        box(p+out*(depth*.5-.022)-Z*.035,(width,.041,.07),yellow if i in (0,1,9) else dust,.006)
        for j in [-1,1]:
            q=p+X*j*width*.5
            box(q-.063*Z,(.07,depth,.126),steel,.01)
            if i in (0,1,4,7,9):
                axial(q-.045*Z,q+1.02*Z,.037,alu)
                axial(q+.1*Z,q+.21*Z,.045,orange)
                if i in (0,4):
                    foot(q.x,q.y,z)
    for j in [-1,1]:
        for height in [.55,1.02]:
            line([V((0,end,1.59+height))+X*j*x+out*y-Z*z for x,y,z in [(1.16,1.12,0),(1.16,1.57,0),(.86,2.045,.158),(.86,4.925,1.422),(.86,5.04,1.61)]],.037,yellow if height>1 else steel)
        axial(V((0,end,1.44))+X*j*.855+out*1.78,V((0,end,.02))+X*j*.855+out*5.05,.087,steel)
    # Reinforcing channels, cam followers and witness marks on the external hatch face.
    front=h-normal*.294
    for i in range(12):
        a=tau*i/12
        radial=rot@X*sin(a)+Z*cos(a)
        v=front+radial*1.01
        axial(v,v-normal*.078,.077,alu,20)
        axial(v-normal*.078,v-normal*.099,.048,steel,6)
        if i not in (0,6):
            axial(v-normal*.04,front+radial*.39-normal*.04,.021,steel)
        box(v+radial*.148,(.094,.045,.115),orange if i%3==0 else alu,.01,rot@Matrix.Rotation(a,3,'Y'))
    for radius in [.91,.946,.488]:
        axial(front,front-normal*.023,radius,alu,96,radius-.018)
    decal("CAUTION",front+Z*.707,-normal,.48)
    decal("id9",front-Z*.65,-normal,.346)
    for j in [-1,1]:
        q=front+rot@X*j*.748
        axial(q-Z*.156-normal*.127,q+Z*.156-normal*.127,.027,orange)
        for k in [-1,1]:
            v=q+Z*k*.156
            axial(v,v-normal*.127,.03,steel)
            axial(v,v-normal*.042,.071,alu)
    for j in [-1,1]:
        t=c+X*j*.98+Z*1.59+out*.269
        decal("id3" if j<0 else "ISOLATE",t,out,.281)
        p=c+out*.287+X*j*1.81-Z*.73
        box(p,(.39,.096,.38),alu,.028)
        for k in [-1,1]:
            v=p+X*k*.085+out*.047
            axial(v,v+out*.121,.07,dark,12)
            axial(v+out*.121,v+out*.15,.062,gold,12)
            line([v+out*.16,v+out*.44-Z*.13,v+out*.37-Z*.56,V((j*(2.35+k*.1),end+s*.42,.41)),V((j*2.37,end-s*1.4,.16))],.032,dark if k>0 else dust)
        decal("SERVICE",p+Z*.131+out*.05,out,.27)
    # Articulated power panel to the side of the hatch
    control=c+out*.992-X*1.89
    decal("MANUAL",control+Z*.051,out,.213)
    decal("id5",control+Z*.288,out,.112)
    for i in range(9):
        q=c+out*.403+1.328*V((sin(i*.067-.27),0,cos(i*.067)))
        box(q,(.043,.008,.024),orange,0,Matrix.Rotation(i*.067-.27,3,'Y'))
    finish("Port "+tag)

# Closed transfer spools and twin external thermal loops
section("04   /   Distribution")
for side,y in [(-1,17.5),(1,24.5)]:
    a=V((side*2.417,y,2.65))
    axial(a,a+side*9.2*X,.87,cloth,80)
    for i in range(13):
        q=a+X*side*(.27+.732*i)
        axial(q,q+X*side*.074,.93,steel,80)
        if i in (1,5,10):
            for s in [-1,1]:
                foot(q.x,q.y+s*.52,2.02)
    for k in range(4):
        q=a+Z*(k-.5)*.155-Y*.935
        axial(q,q+X*side*9.45,.067,alu if k else orange)
        for j in range(9):
            axial(q+X*side*(j+.45),q+X*side*(j+.54),.089,steel)
finish("Closed pressure links")

def cable(a,b,count):
    a,b=V(a),V(b)
    diff=b-a
    tangent=diff.normalized().cross(Z)
    for i in range(count):
        offset=tangent*(i-(count-1)/2)*.112
        points=[a+offset]
        for k in range(1,10):
            points.append(a+diff*(k/10)+offset+Z*.068+tangent*(.26*sin(k*.72)+rng.uniform(-.042,.042)))
        points.append(b+offset)
        line(points,.043,orange if i==0 else dark)
    for i in range(2,10,2):
        q=a+diff*(i/10)+tangent*(.26*sin(i*.72))
        box(q+Z*.097,(count*.112+.08,.084,.142),dust,0,Matrix.Rotation(math.atan2(tangent.y,tangent.x),3,'Z'))

# Cabling is kept clear of the access line
for x,y in [(-4,2),(5,4),(5,37),(-5,39),(17,32),(-17,3)]:
    p=V((x,y,0))
    for j in [-1,1]:
        foot(x+j*.62,y,.41)
    rack(p+Z*1.04,1.72,1.3,-1)
    mark(p-Y*.398+Z*1.04,'PDU   '+str(y).zfill(2),.111,dark)
    for k in range(3):
        q=p+X*(k-1)*.23+Z*.695-Y*.365
        axial(q,q-Y*.16,.074,alu)
        line([q-.15*Y,q-.35*Y-.12*Z,q-.26*Y-.55*Z,p+X*(k-1)*.21+.076*Z],.042,dark)
    line([p+.67*Z,p+.65*Y+.22*Z,p+.92*Y+.084*Z,V(((0 if abs(x)<10 else (14 if x>0 else -14)),y+1,.55))],.081,steel)
    finish('Conditioner '+str(y))

# High latitude azimuth tracking wings
sun=V((-.602,-.799,.36)).normalized()
u=Z.cross(sun).normalized()
v=sun.cross(u)
orient=Matrix((u,v,sun)).transposed()
# Gimballed high gain antennas. Parabolic skins and triangulated tower legs.
for x,y,h,target in [(9,-4,7.7,(-.52,-.78,.36)),(-28,96,9.4,(.49,-.76,.63)),(20,39,5.2,(-.52,-.78,.36))]:
    section("06   /   RF "+str(y))
    p=V((x,y,0))
    cable((5 if x==9 else -5 if x<0 else 17,4 if y<0 else 39 if x<0 else 32,0),(x,y,0),2)
    for k in range(4):
        a=V((sin(pi/4+k*pi/2),cos(pi/4+k*pi/2),0))
        b=V((sin(pi/4+(k+1)*pi/2),cos(pi/4+(k+1)*pi/2),0))
        foot(x+1.5*a.x,y+1.5*a.y,.53)
        levels=[p+Z*(.45+(h-1.49)*j/7)+a*(1.5-j*.152) for j in range(8)]
        axial(levels[0],levels[-1],.081,alu)
        for j in range(7):
            q=levels[j]+(b-a)*(1.5-j*.152)
            axial(levels[j],q,.041,steel)
            axial(levels[j+1],q,.036,chalk)
        axial(levels[-1],p+Z*(h-.86),.096,alu)
    rack(p+Z*.96,1.32,1.46,-1)
    axial(p+Z*(h-1.17),p+Z*h,.32,steel,36)
    axial(p+Z*(h-.76),p+Z*(h-.61),.42,orange,36)
    finish("Pedestal")
    count_before_head=len(group.objects)
    d=V(target).normalized()
    u=Z.cross(d).normalized()
    v=d.cross(u)
    center=p+Z*h+d*.61
    axial(p+Z*h,center,.28,alu,36)
    verts=[center]
    faces=[]
    for i in range(1,25):
        r=2.18*i/24
        for k in range(96):
            a=k*tau/96
            verts.append(center+r*(u*cos(a)+v*sin(a))+d*(.136*r*r))
            current=1+(i-1)*96+k
            nxt=1+(i-1)*96+(k+1)%96
            faces.append((0,current,nxt) if i==1 else (current-96,current,nxt,nxt-96))
    dish=part('Reflector',verts,faces,alu,smooth=True)
    dish.data.materials.append(material('RF white '+str(y),(.356,.35,.319),.29,.46,90))
    for i,face in enumerate(dish.data.polygons):
        face.material_index=int(i>=96)
    for k in range(12):
        a=k*tau/12
        rad=u*cos(a)+v*sin(a)
        for j in range(10):
            r1=.218*j
            r2=.218*(j+1)
            axial(center+rad*r1+d*(.136*r1*r1+.006),center+rad*r2+d*(.136*r2*r2+.006),.013,steel,8)
    axial(center+d*.61,center+d*.666,2.2,steel,96,2.16)
    for k in range(24):
        a=k*tau/24
        radial=u*cos(a)+v*sin(a)
        q=center+radial*2.17+d*.63
        axial(center-d*.29,q,.032,alu)
        if not k%6:
            axial(q,center+d*1.89,.028,steel)
    axial(center+d*1.67,center+d*2.08,.165,gold,32)
    axial(center+d*1.69,center+d*1.74,.221,dark,32)
    line([center-d*.3,p+Z*(h-.032)+d*.446,p+Z*h],.049,dark)
    finish('Tracking mount')
    bearing=bpy.data.objects.new("Relay bearing "+str(y),None)
    bearing.location=p+Z*h
    group.objects.link(bearing)
    for child in list(group.objects)[count_before_head:-1]:
        child.parent=bearing
        child.location-=p+Z*h
    for moment,shift in [(1,-53),(147,0),(276,24),(512,38),(715,0),(1127,-17),(2019,33),(2769,13),(3256,-47),(3600,-57)]:
        bearing.rotation_euler.z=radians(shift*(1 if x==9 else -.41))
        bearing.keyframe_insert('rotation_euler',frame=moment)
    line([p+Z*(h-.231),p+.68*X+Z*(h-.81),p+.93*X+Z*2,p+.6*X+Z*1.3],.049,dark)


section("07   /   Heat rejection")
for x,y in [(-20,12),(-20,23),(20,10),(20,21)]:
    cable((x-6*(1 if x>0 else -1),y+1,0),(x,y,0),2)
    for j in range(6):
        p=V((x,y+j*1.64,0))
        foot(x,p.y,.87)
        box(p+Z*2.52,(.124,1.593,3.36),chalk,.032,name="Radiator")
        for k in range(12):
            q=p+Z*(1.05+.267*k)
            for s in [-1,1]:
                axial(q+X*s*.06-Y*.76,q+X*s*.06+Y*.76,.017,alu,8)
        for h in [.84,4.2]:
            axial(p+Z*h-Y*.82,p+Z*h+Y*.82,.085,steel)
        axial(p+Y*.8+Z*.84,p+Y*.8+Z*4.2,.056,alu)
    finish('Ammonia loops')

section("08   /   External payloads")
# Multilayer blanket covering a rectangular avionics box with sewn-in relief.
def covered(p,w,d,h,m):
    box(p,(w-.018,d-.018,h-.018),dark,.065)
    for normal,u,v,width,height,depth in [(Y,-X,Z,w,h,d),(-Y,X,Z,w,h,d),(X,Y,Z,d,h,w),(-X,-Y,Z,d,h,w),(Z,X,Y,w,d,h)]:
        n=32
        verts=[]
        faces=[]
        for j in range(n+1):
            for i in range(n+1):
                x,y=i/n,j/n
                puff=sin(pi*x)*sin(pi*y)
                relief=.046*puff+.013*sin(x*39+y*14+sin(13*y))*sin(pi*x)+rng.uniform(-.011,.011)
                verts.append(p+u*width*(x-.5)+v*height*(y-.5)+normal*(depth*.5+relief))
                q=i+(n+1)*j
                if i<n and j<n:
                    faces.append((q,q+1,q+n+2,q+n+1))
        part('Thermal wrap',verts,faces,m,smooth=True)
    for side in (-1,1):
        for j in (-1,1):
            q=p+X*side*w*.5+Y*j*d*.5
            axial(q-Z*h*.5,q+Z*h*.5,.022,steel)
            for a,b in [(X,w),(Y,d)]:
                v=p+Z*j*h*.5+(Y*d if a==X else X*w)*side*.5
                axial(v-a*b*.5,v+a*b*.5,.024,alu)

for x,y,z,n in [(0,6,5.32,2),(0,29,5.32,3),(-14,12,5.63,4),(-14,28,5.63,2),(14,13,4.8,1),(14,26,4.8,2)]:
    p=V((x,y,z))
    box(p,(2.52,2.74,.135),steel,.03)
    for s in [-1,1]:
        for j in [-1,1]:
            q=p+X*s*1.13+Y*j*1.12
            axial(q,q-Z*.69,.105,alu)
        q=p+X*s*1.28
        axial(q-1.32*Y,q+1.32*Y,.06,alu)
        for k in range(3):
            v=q+Y*(k-1)*.79
            line([v,v+.33*X*s-.1*Z,v+X*s*1-Z*.83,v+X*s*1.39-Z*2.48],.045,steel if k==0 else dark)
    covered(p+.6*Z-.44*X,1.14,2.36,1.02,gold if n<=2 else cloth)
    for k in range(n):
        q=p+X*.68+Y*(k-(n-1)/2)*.6
        axial(q,q+Z*.73,.227,alu,32)
        axial(q+Z*.73,q+Z*.79,.251,dark,32)
        axial(q+Z*.79,q+Z*.84,.194,chalk,32)
    if n==2:
        q=p+X*.68
        axial(q,q+Z*2.3,.055,steel)
        axial(q+Z*2.1,q+Z*2.54,.106,chalk,32)
        for a in [-1,1]:
            axial(q+Z*1.47,q+Z*1.85+X*a*.67,.021,alu)
    finish("Roof bus")

# Equipment pallets / umbilicals at blind endcaps.
for x,y,z,s in [(-14,5,2.84,-1),(14,10,2.44,-1),(-14,33,2.84,1),(14,31,2.44,1)]:
    c=V((x,y,z))
    d=Y*s
    for k in [-1,1]:
        p=c+X*k*1.41+d*.67-Z*.73
        box(p,(.8,.63,1.14),steel,.054)
        covered(p+d*.39,.722,.32,1.012,cloth if k<0 else gold)
        for j in [-1,1]:
            q=p+X*j*.22
            axial(q-Z*.47,q-Z*(z-.92),.082,alu)
            foot(q.x,q.y,.31)
            v=q+Z*.41
            line([v,v+Z*.42+d*.24,c+X*k*1.56+Z*.57+d*.66,c+X*k*1.29+Z*1.03+d*.32],.044,dark)
        q=c+X*k*.725+d*.63
        for j in [-1,1]:
            axial(q+.32*Z*j,q+.32*Z*j+d*.14,.106,alu)
        axial(q+.32*Z+d*.14,q-.32*Z+d*.14,.04,orange)
    decal("SEALED",c+d*.61-Z*.4,d,.68)
    decal("id12",c+d*.61+Z*.43,d,.36)
    deck=c+1.45*d-Z*.992
    box(deck,(2,1.8,.127),steel,.021)
    for i in range(8):
        v=deck+d*(1.055+.294*i)-Z*((z-.935)*(i+1)/9)
        box(v,(1.53,.294,.083),alu,.012)
        box(v+d*.138,(1.54,.026,.08),orange)
    for k in [-1,1]:
        q=deck+X*k*.816+d*.83
        foot(q.x,q.y,q.z-.025)
        axial(q,q+d*2.47-Z*(q.z-.05),.085,steel)
        for j in range(3):
            v=q+d*j*1.22-Z*((q.z-.08)*j/2)
            axial(v,v+Z*.98,.035,alu)
        axial(q+Z*.98,q+d*2.44+Z*(1.06-q.z),.042,yellow)
    finish('Lock hardware')

# A return carrier just outside lock A. Sunward faces have scuffed keeper
# plates. The lifting palms fold into their recesses for stacking.
section("09   /   EVA staging")
webbing = material("Kevlar cloth restraint",(.365,.197,.052),.045,.625,217)
bead = material("PFA cloth recovery cover",(.493,.456,.321),.191,.563,157)
for x, y, contents in [(-3.7,-4.1,("TOOLS","GEOLOGY")), (3.55,-2.8,("SPARES",)),
                       (3.9,-4.03,("HEPA",)),(7.4,44.1,("COOLANT","PUMP 01","RELAY")),
                       (-6.3,44.7,("POWER","ISOLATE"))]:
    p = V((x,y,.165))
    for j in (-1,1):
        foot_pad = p+X*j*.557-Z*.073
        box(foot_pad,(.187,1.13,.215),dust,.013)
        box(foot_pad-Z*.093,(.246,1.19,.063),steel,.012)
        for k in (-1,1):
            shoe = foot_pad+.56*Y*k
            box(shoe,(.135,.022,.123),dark,.009)
            axial(shoe+X*.094,shoe-X*.094,.046,steel,12,.029)
    box(p,(1.65,1.1,.112),alu,.014)
    for i,content in enumerate(contents):
        q=p+Z*(.375+.653*i)
        coating=(cloth,steel,chalk)[(i+int(x>0)+int(y>0))%3]
        box(q,(1.505,.91,.584),coating,.052)
        box(q+Z*.267,(1.55,.975,.104),dust,.019)
        box(q+Z*.307,(1.47,.935,.064),chalk,.019)
        box(q+Z*.209,(1.503,.929,.019),dark)
        for j in (-1,1):
            for a in (-1,1):
                box(q+X*a*.745+Y*j*.415,(.064,.083,.612),steel,.012)
                v=q+X*a*.616+Y*j*.357
                box(v-Z*.298,(.169,.154,.055),dark,.011)
                box(v-Z*.322,(.182,.162,.013),steel)
                v=q+X*a*.619+Y*j*.483
                box(v,(.111,.063,.58),alu,.009)
                box(v+Z*.14+Y*j*.033,(.134,.044,.185),steel,.011)
                box(v+Z*.118+Y*j*.061,(.081,.029,.128),orange,.007)
                for z0 in (-.19,.164):
                    peg=v+Z*z0+Y*j*(.026 if z0<0 else .061)
                    axial(peg,peg+Y*j*.018,.017,alu,6)
                u=v+Y*j*.079+Z*.097
                axial(u-.056*X,u+.056*X,.012,alu,10)
            box(q+X*j*.624+Z*.342,(.107,.908,.017),steel)
            for a in range(4):
                v=q+X*(a-1.5)*.23+Y*j*.457-Z*.169
                box(v,(.192,.012,.031),steel,.006)
            v=q+X*j*.754
            box(v,(.029,.429,.238),steel,.015)
            box(v+X*j*.014,(.031,.353,.193),dark,.013)
            a=v+X*j*.057+Z*.057
            line([a-Y*.126,a+X*j*.033-Y*.157-Z*.075,a-Y*.103-Z*.128,
                  a+Y*.103-Z*.128,a+X*j*.033+Y*.157-Z*.075,a+Y*.126],.012,alu)
            for k in (-1,1):
                grip=a+Y*.128*k
                axial(grip,grip-X*j*.046,.029,alu,10)
            decal("id"+str((abs(round(3*x))+7*i)%27),q+Y*j*.458-X*.287,j*Y,.243)
            decal(content,q+Y*j*.458+X*.216,j*Y,.406)
    finish("EVA pallet / "+contents[0])

# Tensioned woven straps. The lock-side rear legs are hidden from the
# approach camera but follow the same corner radii as the sunlit returns.
for x,y,offset,top in [(-3.7,-4.1,-.091,1.552),(3.55,-2.8,.443,.899),
                       (3.9,-4.03,-.476,.899),(3.9,-4.03,.444,.899)]:
    path=[(-.544,.17),(-.569,.247),(-.559,.341),(-.517,top-.201),
          (-.505,top-.067),(-.488,top-.017),(-.444,top),(-.27,top+.002),
          (.326,top),(.452,top),(.496,top-.032),(.513,top-.161),(.537,.265),(.54,.189)]
    corners=[]
    for row,(dy,z) in enumerate(path):
        for k in (-1,1):
            corners.append(V((x+offset+.006*sin(row)+.036*k,y+dy,z)))
    straps = part("Freight restraint",corners,
                  [(j,j+1,j+3,j+2) for j in range(0,len(corners)-2,2)],webbing,0,True)
    straps.modifiers.new("Ply","SOLIDIFY").thickness=.004
    for k in (0,1):
        line(corners[k::2],.0028,dust)
    for j in (-1,1):
        origin=V((x+offset,y+j*.55,.18))
        axial(origin-X*.053,origin+X*.053,.022,steel,12)
        for dx in (-.055,.055):
            box(origin+X*dx,(.019,.069,.076),steel)
    t=V((x+offset,y-.537,top-.277))
    for k in (-1,1):
        box(t+k*.044*X,(.014,.058,.164),steel,.004)
        axial(t+k*.058*Z-.05*X,t+k*.058*Z+.05*X,.013,alu,12)
    box(t-.031*Y,(.102,.027,.049),orange,.004)
finish("Cam locks and tie-down eyes")

# A soft insulating cover is still folded back under the left retaining tape.
# Excess material at the unsupported corners breaks up the flat lid silhouette.
cover_verts,cover_faces=[],[]
nx=63
for j in range(70):
    d=j/69
    for k in range(nx+1):
        u=k/nx
        wrinkle=.008*sin(47*u-19*d)+.006*sin(61*u+13*d)+.003*sin(117*u+74*d)
        x=-3.7-.81+.733*u+.017*sin(d*9)*(1-u)
        drop=.098*(1-u)**8
        if j<31:
            s=j/31
            y=-4.1-.546-.063*(1-s)-wrinkle*(1.39-u)-.011*sin(21*u+s*7)
            z=1.49-(.62+.126*sin(5*u+.6)+.017*sin(13*u))*(1-s)-drop
        else:
            s=(j-31)/38
            y=-4.1-.537+.92*s+.023*sin(13*u)*s
            z=1.572-.027*u**9-.058*max(1-9*s,0)**2-drop+wrinkle*(1-.933*u)+.017*(1-u)*sin(8*u+4*s)**2
        cover_verts.append(V((x,y,z)))
        if j*k:
            n=len(cover_verts)-1
            cover_faces.append((n-nx-2,n-nx-1,n,n-1))
cover=part("EVA / sample bag thermal flap",cover_verts,cover_faces,bead,0,True)
cover.data.materials.append(gold)
cover.data.materials.append(steel)
for j,face in enumerate(cover.data.polygons):
    row,col=divmod(j,nx)
    if row<4 or col<2:
        face.material_index=1
    elif row==5 or col in (4,58):
        face.material_index=2
for k in (0,nx):
    line(cover_verts[k::nx+1][::3],.0047,dust)
line(cover_verts[:nx+1:2],.004,alu)
for j in range(5,nx-5,2):
    a,b=cover_verts[6*(nx+1)+j:6*(nx+1)+j+2]
    axial(a,b,.0023,cloth,6)
for j in (11,43,55):
    a=cover_verts[3*(nx+1)+j]
    axial(a-Y*.008,a+Y*.006,.016,steel,14,.008)
finish("Sample bag binding")

# An open, unpressurised sample-tool tote on the geology case. The screw
# canisters have real hollow rims and their own capture plates.
tote=V((-3.411,-4.148,1.562))
deck=Matrix.Rotation(radians(-8),3,'Z')
dx,dy=deck@X,deck@Y
box(tote,(.591,.667,.061),alu,.009,deck)
for k in (-1,1):
    box(tote+dx*(k*.286)+Z*.104,(.018,.661,.199),steel,.007,deck)
    box(tote+dy*(k*.316)+Z*.082,(.551,.031,.161),dust,.006,deck)
    a=tote+dx*(k*.293)+Z*.131
    axial(a-.04*dx,a+.04*dx,.041,alu,16)
    axial(a+.039*k*dx,a+.039*k*dx+.321*Z,.015,steel,12)
    axial(tote+.195*Z+k*.286*dx-.33*dy,tote+.195*Z+k*.286*dx+.33*dy,.014,alu,12)
    for j in (-1,1):
        b=tote+dx*k*.236+dy*j*.337+Z*.126
        axial(b,b-.027*j*dy,.013,alu,8)
a=tote+Z*.452
axial(a-dx*.339,a+dx*.339,.017,steel,16)
axial(a-dx*.136,a+dx*.136,.026,orange,16)
v=tote-.339*dy+.092*Z
box(v,(.296,.005,.09),chalk,.003,deck)
decal("RETURN",v-.004*dy,-dy,.253)
for i,(x,y,h,r) in enumerate([(-.118,.148,.295,.112),(.139,.183,.222,.083),
                               (.173,-.06,.234,.076),(-.168,-.122,.156,.082)]):
    p=tote+dx*x+dy*y+.029*Z
    axial(p,p+Z*h,r,alu,28,r-.007)
    axial(p,p+Z*.033,r+.015,dark,24)
    axial(p+Z*(h-.057),p+Z*(h-.032),r+.004,(orange,steel,webbing,dust)[i],28,r-.002)
    axial(p+Z*(h-.013),p+Z*(h+.004),r+.006,steel,28,r-.007)
    if i<3:
        a=p+Z*(h+.006)
        axial(a-.004*Z,a+.028*Z,r+.011,bead if not i else alu,32)
        for k in range(6):
            b=a+(r+.011)*(dx*sin(tau*k/6)+dy*cos(tau*k/6))
            axial(b,b+Z*.026,.007,steel,8)
        axial(a+.02*Z,a+.053*Z,r*.326,dark,6)
        line([a+r*dx, a+1.27*r*dx-.051*Z,a+dx*r-.087*Z],.0047,steel)
    else:
        # A tether keeps the unscrewed lid in the tray.
        b=tote+.054*Z-dy*.204+dx*.004
        axial(b-.016*Z,b+.021*Z,r+.008,steel,28,r-.002)
        axial(b-.018*Z,b-.014*Z,r+.008,alu,28)
        line([b-.043*dx,b+.121*Z+dx*.014,p+.148*Z+dx*.083],.003,alu)
finish("EVA / core tubes and carrier hardware")
