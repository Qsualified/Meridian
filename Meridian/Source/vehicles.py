"""Surface mobility and initial deployment hardware. All dimensions in metres."""
import random
from pathlib import Path
from math import pi, tau, sin, cos, sqrt, exp
import bpy
from mathutils import Matrix, Vector

V = Vector
X, Y, Z = V((1,0,0)), V((0,1,0)), V((0,0,1))
I = Matrix.Identity(3)
rng = random.Random(64142)


def collection(name):
    target = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(target)
    return target


def group(name, location):
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = 'PLAIN_AXES'
    obj.empty_display_size = .25
    obj.location = location
    layer.objects.link(obj)
    return obj


def finish(name, color, metal=0, rough=.54, dust=0, foil=False, glow=0):
    mat = bpy.data.materials.new("OPS  /  "+name)
    mat.diffuse_color = (*color, 1)
    graph = mat.node_tree
    surface = graph.nodes.get("Principled BSDF")
    base = surface.inputs
    base["Base Color"].default_value = (*color, 1)
    base["Metallic"].default_value = metal
    base["Roughness"].default_value = rough
    if glow:
        base["Emission Color"].default_value = (*color, 1)
        base["Emission Strength"].default_value = glow
    if not (dust or foil):
        return mat

    def node(kind, x, y):
        obj = graph.nodes.new("ShaderNode"+kind)
        obj.location = (x, y)
        return obj

    link = graph.links.new
    pos = node("NewGeometry", -1450, 100).outputs["Position"]
    broad = node("TexNoise", -1200, 450)
    broad.inputs["Scale"].default_value = 4.2 if foil else 5
    broad.inputs["Detail"].default_value = 4.5
    broad.inputs["Roughness"].default_value = .63
    broad.inputs["Distortion"].default_value = .4
    link(pos, broad.inputs["Vector"])
    micro = node("TexNoise", -1150, -480)
    micro.inputs["Scale"].default_value = 154 if foil else 490
    micro.inputs["Detail"].default_value = 2.5
    link(pos, micro.inputs["Vector"])
    normal = node("Bump", -590, -500)
    normal.inputs["Strength"].default_value = .135 if foil else .22
    normal.inputs["Distance"].default_value = .00158 if foil else .00045
    link(micro.outputs["Fac"], normal.inputs["Height"])
    if foil:
        # A fine polygonal network breaks up specular highlights on hard
        # creases. The larger buckles and tension folds are explicit geometry.
        offset = node("VectorMath", -1140, -197)
        offset.operation = 'SCALE'
        link(broad.outputs["Color"], offset.inputs[0])
        offset.inputs["Scale"].default_value = .014
        coords = node("VectorMath", -957, -185)
        coords.operation = 'ADD'
        link(pos, coords.inputs[0])
        link(offset.outputs[0], coords.inputs[1])
        # The normal field of a compressed thin sheet replaces a polygonal
        # cell pattern. Distributions are in metres, independent of camera.
        image=bpy.data.images.load(str(Path(__file__).parent/'maps'/'Membrane.png'),check_existing=True)
        image.colorspace_settings.name='Non-Color'
        for row,frequency,depth,strength in [(0,1.319,.021,.203),(1,6.63,.0053,.166)]:
            scale=node('VectorMath',-910,-1025-row*329)
            scale.operation='SCALE'
            scale.inputs['Scale'].default_value=frequency
            link(coords.outputs[0],scale.inputs[0])
            relief=node('TexImage',-673,-1035-row*329)
            relief.image=image
            relief.projection='BOX'
            relief.projection_blend=.115
            relief.interpolation='Cubic'
            link(scale.outputs[0],relief.inputs[0])
            crease=node('Bump',-336+row*188,-804-row*211)
            crease.inputs['Strength'].default_value=strength
            crease.inputs['Distance'].default_value=depth
            link(relief.outputs[0],crease.inputs['Height'])
            link(normal.outputs[0],crease.inputs['Normal'])
            normal=crease
        # The thin dielectric film over the aluminium adds neutral glints.
        base["Coat Weight"].default_value = .124
        base["Coat Roughness"].default_value = .168
        link(normal.outputs[0], base["Coat Normal"])
        colour = node("ValToRGB", -765, 1192)
        values = colour.color_ramp.elements
        values[0].position, values[1].position = .268,.728
        if color[0] > 2*color[1]:
            values[0].color = (.328,.107,.017,1)
            values[1].color = (.844,.525,.192,1)
        else:
            values[0].color = (*(k*.54 for k in color),1)
            values[1].color = (*(k*1.18 for k in color),1)
        link(broad.outputs[0], colour.inputs[0])
        polish = node("MapRange", -459, 1033)
        polish.inputs["From Min"].default_value = .28
        polish.inputs["From Max"].default_value = .68
        polish.inputs["To Min"].default_value = rough*.62
        polish.inputs["To Max"].default_value = rough*1.54
        link(broad.outputs[0], polish.inputs[0])
    link(normal.outputs[0], base["Normal"])
    if dust:
        # Dust adheres in patches, strongest at low elevations. It obscures the
        # specular metal as well as its colour and adds a granular surface.
        z = node("SeparateXYZ", -1200, 60)
        link(pos, z.inputs[0])
        falloff = node("MapRange", -950, 80)
        falloff.inputs["From Max"].default_value = 2.17
        falloff.inputs["To Min"].default_value = 1.0
        falloff.inputs["To Max"].default_value = .445
        link(z.outputs[2], falloff.inputs[0])
        mask = node("MapRange", -930, 485)
        # Oblique debris and electrostatic adhesion leave compact clumps,
        # especially on upward-facing shelves, in addition to broad staining.
        deposits = node("TexNoise", -1490, 920)
        deposits.inputs["Scale"].default_value = 64
        deposits.inputs["Detail"].default_value = 4.1
        deposits.inputs["Roughness"].default_value = .738
        link(pos, deposits.inputs[0])
        clusters = node("Math", -1190, 895)
        clusters.operation = 'MULTIPLY_ADD'
        clusters.inputs[1].default_value = .77
        clusters.inputs[2].default_value = -.385
        link(deposits.outputs[0],clusters.inputs[0])
        dirt = node("Math", -991, 782)
        dirt.operation = 'ADD'
        link(broad.outputs[0],dirt.inputs[0])
        link(clusters.outputs[0],dirt.inputs[1])
        up = node("SeparateXYZ",-1400,-879)
        link(pos.node.outputs["True Normal"],up.inputs[0])
        ledges = node("Math",-1060,-885)
        ledges.operation='MAXIMUM'
        ledges.inputs[1].default_value=0
        link(up.outputs[2],ledges.inputs[0])
        cover=node("Math",-683,13)
        cover.operation='MULTIPLY_ADD'
        cover.use_clamp=True
        cover.inputs[1].default_value=.384
        link(ledges.outputs[0],cover.inputs[0])
        link(falloff.outputs[0],cover.inputs[2])
        mask.inputs["From Min"].default_value = .319
        mask.inputs["From Max"].default_value = .666
        mask.inputs["To Max"].default_value = dust
        link(dirt.outputs[0], mask.inputs[0])
        opacity = node("Math", -520, 270)
        opacity.operation = 'MULTIPLY'
        link(mask.outputs[0], opacity.inputs[0])
        link(cover.outputs[0], opacity.inputs[1])
        if foil:
            # Sleeve handling leaves islands of fines embedded in the folds.
            # Both specular layers should disappear beneath those deposits.
            scuff=node("TexImage",-1543,1473)
            scuff.image=bpy.data.images.load(str(Path(__file__).parent/"maps"/"SurfaceImperfections014_1K-JPG_Opacity.jpg"),check_existing=True)
            scuff.image.colorspace_settings.name="Non-Color"
            scuff.projection="BOX"
            scuff.projection_blend=.189
            link(coords.outputs[0],scuff.inputs[0])
            smears=node("Math",-1290,1487)
            smears.operation="MULTIPLY_ADD"
            smears.inputs[1].default_value=.61
            smears.inputs[2].default_value=-.087
            link(scuff.outputs[0],smears.inputs[0])
            rubbed=node("Math",-1022,1481)
            rubbed.operation="ADD"
            link(dirt.outputs[0],rubbed.inputs[0])
            link(smears.outputs[0],rubbed.inputs[1])
            link(rubbed.outputs[0],mask.inputs[0])
            varnish=node("Math",-171,1091)
            varnish.operation="MULTIPLY_ADD"
            varnish.use_clamp=True
            link(opacity.outputs[0],varnish.inputs[0])
            varnish.inputs[1].default_value=-.193
            varnish.inputs[2].default_value=.123
            link(varnish.outputs[0],base["Coat Weight"])
        else:
            scuffs=node("TexImage",-1704,-1393)
            key='Metal009_1K-JPG_Displacement.jpg' if metal>.68 else 'SurfaceImperfections015_1K-JPG_Opacity.jpg'
            scuffs.image=bpy.data.images.load(str(Path(__file__).parent/'maps'/key),check_existing=True)
            scuffs.image.colorspace_settings.name='Non-Color'
            scuffs.projection='BOX'
            scuffs.projection_blend=.164
            mill=node("VectorMath",-1967,-1358)
            mill.operation='SCALE'
            mill.inputs['Scale'].default_value=1.872 if metal>.68 else .673
            link(pos,mill.inputs[0])
            link(mill.outputs[0],scuffs.inputs[0])
            abrasion=node("Math",-1394,-1386)
            abrasion.operation="MULTIPLY_ADD"
            abrasion.inputs[1].default_value=1.271 if metal>.68 else .836
            abrasion.inputs[2].default_value=-.716 if metal>.68 else -.223
            link(scuffs.outputs[0],abrasion.inputs[0])
            bias=node("Math",-1020,-1318)
            bias.operation="ADD"
            link(dirt.outputs[0],bias.inputs[0])
            link(abrasion.outputs[0],bias.inputs[1])
            link(bias.outputs[0],mask.inputs[0])
            relief=node("Bump",-567,-1325)
            relief.inputs["Strength"].default_value=.35
            relief.inputs["Distance"].default_value=.000926
            link(normal.outputs[0],relief.inputs["Normal"])
            link(scuffs.outputs[0],relief.inputs["Height"])
            link(relief.outputs[0],base["Normal"])


        for index, (prop, clean, soiled) in enumerate((
                ("Base Color", color, (.076,.071,.066)),
                ("Metallic", (metal,)*3, (0,)*3),
                ("Roughness", (rough,)*3, (.91,)*3))):
            mix = node("MixRGB", -380, 580 - index*240)
            link(opacity.outputs[0], mix.inputs[0])
            mix.inputs[1].default_value = (*clean, 1)
            mix.inputs[2].default_value = (*soiled, 1)
            if foil and prop == "Base Color":
                link(colour.outputs[0], mix.inputs[1])
            if foil and prop == "Roughness":
                link(polish.outputs[0], mix.inputs[1])
            link(mix.outputs[0], base[prop])
    return mat


ivory = finish("Ceramic white · exposed", (.534,.526,.495), .145, .51, .92)
fabric = finish("Beta cloth · sewn", (.58,.56,.512), .02, .72, .78)
gasket = finish("Black braid", (.017,.019,.021), .08, .56, .35)
graphite = finish("Hard anodised", (.044,.049,.055), .63, .42, .61)
titanium = finish("Titanium · satin", (.37,.354,.327), .79, .37, .54)
alu = finish("Bare aluminium", (.51,.502,.473), .89, .327, .409)
mirror = finish("Strut piston", (.65,.65,.64), .94, .135)
foil = finish("Aluminised polyimide", (.716,.331,.068), .968, .162, .413, True)
silver = finish("Metallised film", (.65,.633,.59), .91, .259, .392, True)
charfoil = finish("Carbon black film", (.037,.033,.03), .72, .315, .576, True)
heated = finish("Heat affected Ti", (.144,.113,.088), .68, .475, .835)
sleeve = finish("Ceramic jacketing", (.271,.259,.224), .31, .53, .782)
brass = finish("Insulation tape", (.377,.204,.074), .665, .378, .27)
orange = finish("EVA grip · orange", (.72,.141,.029), .14, .55, .64)
web = finish("Woven aramid", (.417,.261,.09), .04, .71, .57)
tread = finish("Titanium lug · regolith", (.235,.224,.212), .53, .67, .98)
wire = finish("Spring wire · dust", (.143,.141,.125), .44, .66, .86)
black = finish("Identification paint", (.012,.015,.018), .05, .6)
white = finish("White stencil", (.64,.633,.62), .08, .48, .53)
glass = finish("Sensor optic", (.006,.022,.041), .67, .126)
pv = finish("Photovoltaic", (.011,.018,.034), .59, .34)
red = finish("Red reflector", (.201,.011,.004), .46, .223, .47)
display = finish("Instrument", (.023,.077,.083), .18, .22, glow=9)
legend = finish("Backlit printing", (.49,.805,.81), .09, .19, glow=51)


steel_blue = finish("Oxidised fittings", (.142,.153,.164), .76, .407, .485)
regolith = finish("Adhered fines", (.103,.095,.092), .013, .906, .77)


def frame(axis, vertical=Z):
    z = V(axis).normalized()
    x = vertical.cross(z)
    if x.length < 1e-5:
        x = Y.cross(z)
    x.normalize()
    return Matrix((x, z.cross(x), z)).transposed()


def mark(body, point, normal, size, material, up=Z):
    data = bpy.data.curves.new(body, type='FONT')
    data.body = body
    data.size = size
    data.align_x = 'CENTER'
    data.align_y = 'CENTER'
    data.resolution_u = 3
    data.materials.append(material)
    obj = bpy.data.objects.new(body, data)
    obj.parent = origin
    obj.location = point
    obj.rotation_euler = frame(normal, up).to_euler()
    layer.objects.link(obj)


class Part:
    """Batch separately editable assemblies instead of making one object per fastener."""
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.materials = {}
        self.indices = []
        self.smooth = []

    def add(self, vertices, faces, material, smooth=False):
        offset = len(self.vertices)
        self.vertices.extend(vertices)
        slot = self.materials.setdefault(material, len(self.materials))
        for face in faces:
            self.faces.append(tuple(i + offset for i in face))
            self.indices.append(slot)
            self.smooth.append(smooth)

    def build(self, name, at=(0,0,0)):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        for mat in self.materials:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set("material_index", self.indices)
        mesh.polygons.foreach_set("use_smooth", self.smooth)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        obj.parent = origin
        obj.location = at
        layer.objects.link(obj)
        return obj

    def box(self, p, size, mat, b=0, rotation=I):
        x, y, z = V(size)*.5
        p = V(p)
        if not b:
            vertices = [p+rotation@V((i*x,j*y,k*z))
                        for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
            self.add(vertices, ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                                (2,3,7,6),(3,0,4,7)), mat)
            return
        b = min(b, x*.96, y*.96, z*.96)
        vertices = []
        for dx, dy, h, r in ((x-b,y-b,-z,b*.38),(x,y,b-z,b*1.28),
                              (x,y,z-b,b*1.28),(x-b,y-b,z,b*.38)):
            r = min(r,dx*.91,dy*.91)
            for a,c in ((-dx+r,-dy),(dx-r,-dy),(dx,-dy+r),(dx,dy-r),
                        (dx-r,dy),(-dx+r,dy),(-dx,dy-r),(-dx,-dy+r)):
                vertices.append(p+rotation@V((a,c,h)))
        faces = [tuple(reversed(range(8))), tuple(range(24,32))]
        for base in (0,8,16):
            for i in range(8):
                j = (i+1)%8
                faces.append((base+i,base+j,base+j+8,base+i+8))
        self.add(vertices, faces, mat)

    def bar(self, a, b, width, height, mat, bevel=0, up=Z):
        a, b = V(a), V(b)
        self.box((a+b)*.5, (width,height,(b-a).length), mat, bevel, frame(b-a, up))

    def tube(self, a, b, r, mat, n=12, end=None, phase=0):
        a, b = V(a), V(b)
        axes = frame(b-a)
        u, v = axes.col[0].copy(), axes.col[1].copy()
        ring = [u*cos(tau*i/n+phase)+v*sin(tau*i/n+phase) for i in range(n)]
        end = r if end is None else end
        vertices = [a+d*r for d in ring] + [b+d*end for d in ring]
        sides = [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        self.add(vertices, sides, mat, n>8)
        self.add(vertices, (tuple(reversed(range(n))),tuple(range(n,2*n))), mat)

    def lathe(self, p, axis, profile, mat, n=48, wrinkles=0):
        axes = frame(axis)
        u, v, w = (axes.col[i].copy() for i in range(3))
        vertices = []
        faces = []
        for j,(z,r) in enumerate(profile):
            for i in range(n):
                angle = tau*i/n
                crinkle = 0
                if wrinkles:
                    crinkle = wrinkles*(rng.uniform(-.5,.5)+.43*sin(17*angle+z*5)+.28*sin(9*angle-z*7))
                vertices.append(V(p)+w*z+(u*cos(angle)+v*sin(angle))*(r+crinkle))
                if j:
                    a,b = n*(j-1)+i,n*(j-1)+(i+1)%n
                    faces.append((a,b,b+n,a+n))
        self.add(vertices, faces, mat, not wrinkles)

    def loop(self, p, axis, radius, r, mat, n=48):
        profile = [(sin(tau*i/8)*r,radius+cos(tau*i/8)*r) for i in range(9)]
        self.lathe(p, axis, profile, mat, n)

    def cable(self, path, r, mat, n=7):
        path = list(map(V,path))
        vertices = []
        faces = []
        side = frame(path[1]-path[0]).col[0].copy()
        for j,p in enumerate(path):
            axis = (path[min(j+1,len(path)-1)]-path[max(0,j-1)]).normalized()
            up = axis.cross(side).normalized()
            side = up.cross(axis)
            for i in range(n):
                vertices.append(p+(side*cos(tau*i/n)+up*sin(tau*i/n))*r)
                if j:
                    a,b = n*(j-1)+i,n*(j-1)+(i+1)%n
                    faces.append((a,b,b+n,a+n))
        self.add(vertices, faces, mat, True)

    def bolts(self, p, normal, radius, number, head=.014, mat=alu):
        axes = frame(normal)
        for i in range(number):
            a = i*tau/number
            point = V(p)+axes@V((radius*cos(a),radius*sin(a),0))
            self.tube(point-V(normal)*.002,point+V(normal)*(head*.76),head,mat,6)


layer = collection("07   •   LTV   /   field geology")
origin = group("LT-04   |   2.2 m track · 3.4 m wheelbase", (-6,-14,0))
a = Part()
# Wire carcass. Two families of helices run between the wheel beads.
section = [(-.133,.352),(-.154,.358),(-.187,.384),(-.204,.429),
           (-.209,.489),(-.203,.528),(-.189,.551),(-.154,.558),(-.081,.56)]
section += [(0,.56)]+[(-x,r) for x,r in reversed(section)]
for i in range(112):
    for direction in (-1,1):
        path = []
        for j,(x,r) in enumerate(section):
            t = tau*i/112+direction*(j-9)*.049
            rad = r+.0015*direction*(-1)**j
            path.append((x,rad*sin(t),-rad*cos(t)))
        a.cable(path,.00254,wire,5)
for x,r in section[::2]:
    a.loop((x,0,0),X,r-.005,.005,wire,96)
for i in range(30):
    t = tau*i/30
    outward = V((0,sin(t),-cos(t)))
    tangent = V((0,cos(t),sin(t)))
    for side in (-1,1):
        tip = outward*.564 + tangent*.034
        outer = outward*.559 - tangent*.034 + X*(side*.194)
        a.bar(tip-X*side*.006,outer,.031,.013,tread,.0025,outward)
        for d in (.19,.85):
            pin = tip.lerp(outer,d)
            a.tube(pin+.006*outward,pin+.009*outward,.006,titanium,6)
    a.cable([(x, sin(t)*r,-cos(t)*r) for x,r in section],.006,titanium)
a.tube((-.148,0,0),(.148,0,0),.154,graphite,48)
a.lathe((0,0,0),X,[(-.157,.356),(-.146,.368),(-.123,.355),(-.11,.344),
                    (.11,.344),(.123,.355),(.146,.368),(.157,.356),
                    (.141,.324),(-.141,.324),(-.157,.356)],titanium,64)
for side in (-1,1):
    normal = X*side
    a.loop(.147*normal,normal,.334,.011,alu)
    a.tube(.125*normal,.155*normal,.173,titanium,48)
    a.tube(.155*normal,.184*normal,.129,graphite,48,.118)
    a.tube(.183*normal,.188*normal,.087,ivory,40)
    a.tube(.188*normal,.197*normal,.061,titanium,8)
    a.bolts(.155*normal,normal,.15,12,.013)
    for i in range(12):
        t = i*tau/12
        v1 = V((0,sin(t),-cos(t)))
        v2 = V((0,sin(t+.176),-cos(t+.176)))
        p = .107*normal+.142*v1
        q = .12*normal+.343*v2
        a.bar(p,q,.043,.048,titanium,.006,normal)
        a.bar(p+.028*normal,q+.028*normal,.025,.008,graphite,.003,normal)
        a.tube(.136*normal+.29*v2,.147*normal+.29*v2,.011,alu,6)
wheel = a.build("01   |   Flexible wheel · titanium chevrons",(-1.1,-1.7,.556))
for x,y in ((1.1,-1.7),(1.1,1.7),(-1.1,1.7)):
    obj = wheel.copy()
    layer.objects.link(obj)
    obj.location = (x,y,.556)

for s in (-1,1):
    for k in (-1,1):
        a = Part()
        hub = V((1.1*s,1.7*k,.556))
        inside = hub-X*s*.319
        a.tube(inside,inside+X*s*.18,.137,graphite,28)
        for off in (-.082,.082):
            pivot = inside+Z*off
            for t in (-1,1):
                anchor = V((s*.58,k*1.7+t*.328,.63+off))
                a.bar(anchor,pivot,.047,.053,titanium,.006)
                a.tube(anchor-Y*.042,anchor+Y*.042,.048,graphite)
            a.tube(pivot-Y*.13,pivot+Y*.13,.042,alu)
        start,end = inside-Z*.09,V((s*.57,k*1.7,.954))
        a.tube(start,end,.034,mirror)
        a.tube(start.lerp(end,.28),end,.064,graphite,20)
        a.tube(start.lerp(end,.26),start.lerp(end,.345),.074,orange)
        a.cable([(.49*s,1.7*k,.62),(.56*s,1.7*k,.525),
                 (.654*s,1.7*k,.445),(.787*s,1.7*k,.511),inside],.019,gasket)
        # Arced dust fenders with rolled sides and recessed cross ribs.
        def arch(t, x, r=.661):
            return hub+V((x,r*sin(t),r*cos(t)))

        verses = []
        quads = []
        for j in range(43):
            t = (j/42-.5)*2.43
            for m,(x,r) in enumerate(((-.27,.592),(-.27,.654),(-.255,.667),
                                       (0,.675),(.255,.667),(.27,.654),(.27,.592))):
                verses.append(arch(t,x,r))
                if m and j:
                    i = j*7+m
                    quads.append((i-8,i-7,i,i-1))
        a.add(verses,quads,ivory,True)
        for x in (-.267,.267):
            a.cable([arch((j/42-.5)*2.43,x,.594) for j in range(43)],.011,titanium)
            a.cable([arch((j/42-.5)*2.43,x,.647) for j in range(43)],.0075,graphite)
        for t in (-1.205,-.76,-.21,.21,.76,1.205):
            a.cable([arch(t,-.27,.612),arch(t,-.269,.668),arch(t,0,.679),
                     arch(t,.269,.668),arch(t,.27,.612)],.012,titanium)
        for t in (-.54,.54):
            a.bar(arch(t,-s*.258,.62),V((s*.57,1.7*k,.843)),.048,.034,alu,.004)
            a.tube(arch(t,-s*.337,.634),arch(t,-s*.263,.634),.031,graphite)
        for t in (-1.145,1.145):
            for x in (-.18,0,.18):
                a.bar(arch(t-.044,x,.682),arch(t+.044,x,.682),.116,.007,
                      orange if k>0 else red,.002,V((0,sin(t),cos(t))))
        a.build("02   |   Double wishbone · dust guard")

a = Part()
for s in (-1,1):
    a.box((.552*s,0,.706),(.105,4.39,.214),graphite,.016)
    a.box((.552*s,0,.817),(.076,4.4,.02),alu,.006)
    for k in (-1,1):
        a.box((s*.539,k*1.692,.862),(.142,1.01,.161),titanium,.014)
        a.box((s*.519,k*1.696,.95),(.18,.88,.057),ivory,.011)
        a.tube((s*.632,k*1.3,.815),(s*.632,k*2.037,.815),.031,alu)
        for i in range(6):
            y = k*(1.33+i*.143)
            a.tube((s*.6,y,.909),(s*.624,y,.909),.017,graphite,6)
for t in (-2.163,-1,-.5,0,.5,1,2.163):
    a.box((0,t,.686),(1.23,.075,.152),titanium,.011)
a.box((0,0,.683),(1.003,3.92,.422),gasket,.036)
a.box((0,0,.859),(1.82,2.005,.112),ivory,.019)
a.box((0,0,.929),(1.79,1.973,.035),graphite,.007)
for s in (-1,1):
    for i in range(2):
        x,z = (.97+.263*i)*s,.692-.265*i
        a.box((x,0,z),(.308,1.017,.042),titanium,.007)
        for j in range(12):
            a.box((x,j*.082-.45,z+.026),(.288,.025,.012),graphite)
        for t in (-1,1):
            a.bar((x+s*.127,t*.489,z),(s*.747,t*.489,.86),.036,.048,alu,.005)
        a.box((x+s*.144,0,z),(.021,.584,.038),orange,.003)
    for i in range(15):
        a.box((s*.443,.278+i*.042,.952),(.635,.013,.014),titanium)
    # Deck rails bow over the cabin with grip sleeves at both open sides.
    for k in (-1,1):
        a.cable([(s*.778,k*.811,.861),(s*.934,k*.838,1.056),
                 (s*.934,k*.838,1.427),(s*.926,k*.792,1.724),
                 (s*.89,k*.645,2.215),(s*.852,k*.602,2.3),
                 (s*.76,k*.586,2.336),(0,k*.586,2.336)],.035,alu,12)
        a.tube((s*.934,k*.838,1.128),(s*.934,k*.838,1.409),.045,orange)
        a.box((s*.917,k*.83,1.458),(.114,.115,.155),graphite,.017)
        a.bar((s*.919,k*.826,1.453),(s*.675,k*1.314,1.072),.057,.066,alu,.009)
        a.bar((s*.658,k*1.4,1.071),(s*.598,k*1.4,.829),.084,.067,titanium,.014)
    a.tube((s*.811,-.598,2.316),(s*.811,.598,2.316),.037,alu)
    a.cable([(s*.541,-1.499,1.27),(s*.701,-.89,1.461),(s*.867,-.811,1.764),
             (s*.857,-.644,2.22),(s*.809,-.6,2.347),(s*.803,.596,2.347)],.013,gasket)
    a.box((s*.63,.586,2.33),(.203,.105,.095),graphite,.011)
    a.tube((s*.63,.637,2.33),(s*.63,.68,2.33),.037,titanium)
    a.tube((s*.63,.68,2.33),(s*.63,.686,2.33),.029,glass,24)
a.build("03   |   Keel · steps · EVA frame")


a = Part()
for s in (-1,1):
    x = .432*s
    a.box((x,-.207,1.012),(.648,.642,.139),titanium,.017)
    a.box((x,-.218,1.137),(.648,.637,.138),fabric,.051)
    # Side supports leave space for a life-support pack behind each seat.
    for t in (-1,1):
        p = x+t*.277
        a.bar((p,-.475,1.055),(p,-.693,1.811),.068,.078,alu,.013)
        a.bar((p,-.412,1.157),(p,-.636,1.894),.131,.111,fabric,.028)
        a.bar((p,-.147,1.16),(p,-.147,1.327),.059,.054,graphite,.009)
        a.box((p,-.17,1.345),(.1,.446,.061),gasket,.024)
        a.box((p,-.17,1.38),(.077,.41,.019),titanium,.008)
        a.box((p,-.248,1.393),(.086,.11,.024),orange,.007)
        # Unlatched lap belts lie on the cushions.
        q = -.035+t*.063 + s*.027
        a.bar((p,-.334,1.204),(x+t*.087,q,1.21),.061,.012,web,.003)
        a.box((x+t*.087,q,1.219),(.069,.089,.029),graphite,.008)
        a.box((x+t*.087,q,1.237),(.041,.048,.009),orange,.002)
    a.bar((x-.284,-.688,1.812),(x+.284,-.688,1.812),.071,.061,titanium,.008)
    for i in range(11):
        z = 1.235+i*.05
        a.box((x,-.534-i*.014,z),(.524,.023,.032),web if i in (0,10) else gasket)
    for j in range(9):
        u = x-.19+j*.0475
        a.bar((u,-.529,1.212),(u,-.687,1.815),.008,.025,graphite)
    # Hand controller and boot retention.
    a.box((x-s*.224,.228,1.097),(.149,.175,.315),ivory,.018)
    a.tube((x-s*.224,.228,1.194),(x-s*.224,.228,1.28),.06,gasket)
    a.tube((x-s*.224,.228,1.259),(x-s*.224,.177,1.388),.022,alu)
    a.box((x-s*.224,.168,1.406),(.088,.073,.073),graphite,.018)
    a.box((x-s*.224,.166,1.444),(.044,.03,.015),orange,.004)
    for t in (-1,1):
        a.box((x+t*.164,.541,.986),(.217,.314,.067),gasket,.012)
        a.cable([(x+t*.164+d,.637,z) for d,z in ((-.11,.96),(-.11,1.051),
                   (-.086,1.084),(.086,1.084),(.11,1.051),(.11,.96))],.012,alu)
a.box((0,.907,1.231),(1.503,.188,.492),ivory,.04)
a.box((0,.808,1.296),(1.402,.036,.248),graphite,.012)
a.box((0,.772,1.444),(1.422,.159,.04),titanium,.007)
for s in (-1,1):
    a.box((s*.327,.781,1.298),(.427,.023,.185),display,.005)
    mark("STBY   /   96 %" if s==1 else "LINK   04   |   HOLD",
         (s*.327,.767,1.329),-Y,.037,legend)
    for i in range(10):
        a.box((s*.327-.155+.0345*i,.768,1.26),(.027,.004,.017),
              legend if i<9 else graphite)
    for i in range(3):
        a.tube((s*.609,.77,1.228+.063*i),(s*.609,.794,1.228+.063*i),
               .017,orange if i==2 else alu)
    a.box((s*.75,.869,1.418),(.047,.26,.293),ivory,.016)
    a.bar((s*.733,.966,1.274),(s*.614,1.468,.859),.047,.052,titanium)
a.build("04   |   Crew stations · restraint webbing")

a = Part()
a.box((0,1.665,1.054),(1.324,1.189,.221),ivory,.039)
a.box((0,1.686,1.188),(1.113,.865,.055),graphite,.017)
for t in range(12):
    a.box((0,1.315+.0675*t,1.228),(1.074,.037,.029),alu,.005)
a.box((0,2.257,.864),(1.248,.168,.399),graphite,.022)
a.box((0,2.344,.837),(.608,.044,.226),ivory,.013)
mark("LT   04",(0,2.37,.839),Y,.135,black)
for s in (-1,1):
    for off in (-.096,.096):
        q = V((s*.475+off,2.333,.912))
        a.tube(q,q+.063*Y,.088,titanium,24)
        a.tube(q+.062*Y,q+.067*Y,.073,white,24)
        a.tube(q+.063*Y,q+.074*Y,.041,alu,20)
        a.loop(q+.067*Y,Y,.082,.008,gasket,24)
    a.bar((s*.518,2.164,.605),(s*.529,2.435,.707),.044,.041,alu)
    a.box((s*.516,2.262,1.066),(.19,.053,.072),orange,.008)
    a.cable([(s*.581,2.312,.766),(s*.59,2.425,.728),(s*.537,2.461,.678),
             (s*.461,2.426,.738),(s*.444,2.317,.791)],.021,titanium)
a.tube((-.67,2.421,.694),(.67,2.421,.694),.033,alu)
a.tube((0,1.993,1.196),(0,1.993,1.331),.106,titanium,24)
a.tube((0,1.993,1.293),(0,1.993,1.393),.099,glass,32)
a.tube((0,1.993,1.382),(0,1.993,1.411),.119,ivory,32)
a.build("05   |   Range head · front equipment bay")


def hardcase(a, p, size, body, tie=False):
    x,y,z = p
    u,v,w = V(size)*.5
    lip = min(.048,w*.216)
    a.box(p,size,body,lip*.69)
    a.box((x,y,z+w*.562),(2*u+.008,2*v+.008,.025),gasket,.005)
    a.box((x,y,z+w*.69),(2*u+.018,2*v+.018,.033),titanium,.007)
    for s in (-1,1):
        for i in (-1,1):
            a.box((x+s*(u-lip),y+i*(v-lip),z),(lip*2.15,lip*2.15,w*1.96),titanium,.013)
            a.box((x+s*u*.615,y+i*(v+.009),z+w*.48),(.081,.035,w*.63),graphite,.009)
            a.box((x+s*u*.615,y+i*(v+.031),z+w*.48),(.051,.015,w*.42),alu,.003)
            a.box((x+s*u*.615,y+i*(v+.037),z+w*.3),(.042,.013,.023),orange)
        for k in (-.41,0,.41):
            a.box((x+s*u,y+v*k,z-w*.17),(.018,v*.091,w*1.18),body,.005)
        a.box((x+s*(u+.011),y,z-w*.073),(.019,v*.83,w*.44),gasket,.004)
        a.bar((x+s*(u+.026),y-v*.327,z),(x+s*(u+.026),y+v*.327,z),
              .017,.039,alu,.003)
        for i in (-1,1):
            a.box((x+s*(u+.017),y+i*v*.322,z),(.036,.03,.047),titanium,.003)
        if tie:
            a.box((x+s*u*.421,y,z+w+.008),(.043,v*2+.031,.014),web,.003)
            for i in (-1,1):
                a.box((x+s*u*.421,y+i*(v+.016),z),(.043,.012,2*w+.02),web,.003)
                a.box((x+s*u*.421,y+i*(v+.024),z-.15*w),(.059,.018,.095),graphite,.004)
                a.box((x+s*u*.421,y+i*(v+.038),z-.15*w),(.034,.012,.068),alu)
    for j in (-.76,-.24,.24,.76):
        a.box((x+u*j,y,z+w+.007),(u*.063,v*1.897,.018),body,.006)


def antenna(a, p, normal, r):
    p = V(p)
    axis = V(normal).normalized()
    axes = frame(axis)
    profile = [(r*.31*(i/26)**2,r*i/26) for i in range(1,27)]
    a.lathe(p,axis,profile,ivory,64)
    a.tube(p-.106*r*axis,p+.059*r*axis,.163*r,graphite,24)
    a.loop(p+.31*r*axis,axis,r,r*.018,titanium,64)
    for j in range(12):
        d = axes @ V((cos(tau*j/12),sin(tau*j/12),0))
        a.cable([p+d*radius+axis*(z-.014*r) for z,radius in profile[2::3]],
                .014*r,titanium)
        if j%4==0:
            a.tube(p+r*(d*.952+axis*.27),p+r*axis*.766,.016*r,titanium)
    a.tube(p+.675*r*axis,p+.826*r*axis,r*.077,brass,12)
    a.tube(p+.665*r*axis,p+.746*r*axis,r*.119,titanium,16,r*.072)


a = Part()
a.box((0,-1.695,1.012),(1.326,1.411,.12),titanium,.019)
for s in (-1,1):
    a.box((s*.618,-1.69,1.093),(.074,1.381,.061),alu,.009)
    a.box((s*.473,-2.225,.87),(.248,.256,.211),ivory,.026)
    a.box((s*.473,-2.356,.883),(.199,.026,.075),red,.006)
    for j in range(5):
        a.box((s*.473+(j-2)*.035,-2.376,.883),(.017,.018,.046),orange,.002)
    a.cable([(s*.566,-2.156,.797),(s*.566,-2.365,.738),
             (s*.506,-2.415,.693),(0,-2.415,.693)],.026,titanium)
a.box((0,-2.249,.836),(.657,.214,.296),graphite,.018)
for i in (-1,0,1):
    a.tube((i*.183,-2.342,.857),(i*.183,-2.383,.857),.07,titanium,24)
    a.tube((i*.183,-2.376,.857),(i*.183,-2.398,.857),.052,gasket,24)
    a.loop((i*.183,-2.401,.857),Y,.033,.006,orange if i==1 else alu,32)
hardcase(a,(0,-1.977,1.334),(1.146,.688,.524),ivory,True)
hardcase(a,(.104,-1.295,1.366),(.926,.544,.585),graphite,True)
a.box((0,-2.332,1.281),(.429,.024,.199),white,.004)
mark("LT",(-.118,-2.346,1.314),-Y,.115,black)
mark("04",(.081,-2.346,1.311),-Y,.183,black)
mark("FIELD   /   GEO",(0,-2.346,1.214),-Y,.044,black)
for x in (-.4,.419):
    a.box((x,-2.331,1.218),(.142,.022,.115),white)
    for j in range(17):
        a.box((x-.059+j*.0073,-2.344,1.211),
              (.002+rng.random()*.003,.004,.079*rng.uniform(.72,1.02)),black)
# Sample tubes stowed in a detachable rack, drills on the opposite side.
for s in (-1,1):
    for h in (1.298,1.531):
        a.bar((s*.593,-1.224,h),(s*.823,-1.322,h),.039,.04,titanium)
        a.bar((s*.593,-2.152,h),(s*.823,-2.094,h),.039,.04,titanium)
        a.bar((s*.813,-1.279,h),(s*.813,-2.121,h),.046,.056,graphite,.006)
    for i in ([0,1,3] if s==1 else [1,2]):
        p = V((s*.796,-1.423-i*.188,1.275))
        top = .567+rng.uniform(-.13,.13)
        a.tube(p,p+Z*top,.058,alu,16)
        a.tube(p+Z*(top-.139),p+Z*(top-.051),.063,orange if i%2 else web)
        a.tube(p+Z*(top-.044),p+Z*(top+.015),.069,graphite,12)
        for h in (.06,.25):
            a.loop(p+Z*h,Z,.064,.011,titanium,16)
for i in (-1,1):
    p = V((i*.414,-2.173,.682))
    a.tube(p+.017*Y,p+.146*Y,.107,graphite,16)
    a.lathe(p,Y,[(.029+j*.043,.108) for j in range(22)],silver,26,.008)
    for j in (1,9,17):
        a.loop(p+j*.043*Y,Y,.113,.012,titanium,24)
    a.cable([p,p-.113*Y-Z*.043,p-.167*Y-Z*.065-X*.084*i,
             p-.178*Y-Z*.067-X*.251*i,p-.193*Y+Z*.023-X*.321*i,
             p-.194*Y+Z*.112-X*.341*i],.017,gasket)
    a.box((i*.287,-2.335,1.194),(.028,.03,.19),titanium,.006)
    a.box((i*.287,-2.348,1.158),(.052,.022,.053),orange,.004)
a.box((0,-2.346,1.39),(.429,.011,.026),orange,.002)
a.build("06   |   Survey boxes · sample caddies")

a = Part()
a.box((-.516,-1.197,1.327),(.183,.283,.481),ivory,.021)
mast = V((-.529,-1.211,0))
for h1,h2,r,mat in ((1.3,2.21,.068,ivory),(2.21,3.097,.045,alu),
                      (1.76,1.837,.075,orange),(2.168,2.24,.077,graphite),
                      (2.698,2.755,.057,graphite),(2.986,3.111,.063,graphite)):
    a.tube(mast+h1*Z,mast+h2*Z,r,mat,20)
a.cable([mast+V((.078*cos(i*.4),.078*sin(i*.4),1.65+.01318*i))
         for i in range(100)],.011,gasket)
a.bar(mast+2.007*Z,(-.763,-.612,2.287),.036,.041,alu)
a.box(mast+Z*3.154,(.597,.186,.157),ivory,.024)
for x in (-.209,.209):
    for k in (-1,1):
        p = mast+V((x,k*.087,3.154))
        a.tube(p,p+k*Y*.061,.057,graphite,24)
        a.tube(p+k*Y*.061,p+k*Y*.065,.042,glass,24)
        a.loop(p+k*Y*.06,Y,.046,.005,titanium,24)
a.tube(mast+Z*3.217,mast+Z*3.54,.007,titanium)
a.tube(mast+Z*3.219,mast+Z*3.311,.026,graphite)
a.tube(mast+Z*2.715,mast+Z*2.715+X*.471,.033,alu)
a.tube(mast+Z*2.715+X*.411,mast+Z*2.715+X*.538,.075,graphite)
antenna(a,mast+Z*2.715+X*.523,(.747,-.529,.82),.353)
a.build("07   |   Telemetry mast · stereo pairs")


a = Part()
# Open geology kit on short feet. The back of the lid acts as a sample log.
x0, y0 = 2.081,-1.816
for i in (-1,1):
    for j in (-1,1):
        a.box((x0+i*.331,y0+j*.195,.017),(.067,.066,.11),graphite,.007)
    a.box((x0+i*.359,y0,.156),(.036,.481,.21),ivory,.008)
    a.box((x0,y0+i*.22,.156),(.716,.038,.21),ivory,.009)
    a.box((x0+i*.212,y0-.252,.171),(.061,.033,.099),titanium,.009)
    a.box((x0+i*.212,y0-.277,.143),(.042,.017,.059),orange,.005)
    a.tube((x0+i*.312,y0+.217,.26),(x0+i*.145,y0+.217,.26),.023,titanium)
a.box((x0,y0,.107),(.705,.456,.113),graphite,.015)
a.box((x0,y0,.197),(.694,.42,.072),gasket,.009)
a.cable([(x0-.081,y0-.22,.152),(x0-.081,y0-.289,.151),
         (x0+.081,y0-.289,.151),(x0+.081,y0-.22,.152)],.013,graphite)
lid = Matrix.Rotation(.709,3,'X')
centre = V((x0,y0+.219,.256))+lid@V((0,.215,0))
a.box(centre,(.749,.451,.051),ivory,.015,lid)
a.box(centre+lid@V((0,0,.03)),(.695,.407,.017),gasket,.006,lid)
a.box(centre+lid@V((-.13,0,.042)),(.347,.318,.014),white,.004,lid)
mark("  23     CORE  /  7",centre+lid@V((-.13,.114,.051)),lid@Z,.032,black,lid@Y)
for j in range(8):
    a.box(centre+lid@V((-.13,.066-j*.026,.05)),(.316,.0018,.0016),graphite,0,lid)
    a.box(centre+lid@V((.191,-.124+j*.035,.044)),
          (.161,.018,.012),alu if j%3 else web,.003,lid)
for i in range(5):
    x = x0-.282+i*.094
    a.tube((x,y0-.137,.24),(x,y0+.138,.24),.035,titanium,12)
    a.tube((x,y0+.099,.24),(x,y0+.149,.24),.039,orange if i in (0,3) else ivory)
    a.tube((x,y0-.151,.24),(x,y0-.112,.24),.038,graphite)
a.box((x0+.212,y0+.067,.25),(.179,.157,.074),titanium,.014)
a.box((x0+.217,y0-.117,.249),(.19,.079,.061),orange,.007)
# Dusty, long-handled regolith sampler and a knurled extension.
p = V((x0+.501,-2.224,.0385))
q = V((x0+.510,-1.116,.0285))
a.tube(p,q,.021,titanium)
a.tube(p,p.lerp(q,.151),.029,orange)
a.tube(q-.093*X,q+.093*X,.029,web)
a.tube(p-.075*Y,p+.029*Y,.039,tread,16,.026)
p = V((x0+.426,-2.157,.024))
q = V((x0+.412,-1.198,.041))
a.tube(p-.077*Y,q-.18*Y,.017,alu)
a.tube(p,p+.153*Y,.023,gasket)
for j in range(9):
    a.tube(p+j*.017*Y,p+(j*.017+.007)*Y,.0245,titanium)
a.tube(q-.193*Y,q-.094*Y,.039,tread,12,.014)
a.build("08   |   Open core tray · extension handles")


# Used and under service. A spiral-wrapped plug and a second loom have
# independent diameters and offsets and terminate at the actual power panel.
a=Part()
for k in (-1,1):
    c=V((k*.482,-2.364,.772))
    for i in range(2):
        line=[c+.053*i*X,c-.052*Y-.043*Z+.054*i*X,
              c+.158*k*X-.047*Y-.117*Z,c+.245*k*X+.07*Y-.084*Z,
              c+.29*k*X+.248*Y+.06*Z,c+.291*k*X+.375*Y+.197*Z,
              c+.272*k*X+.424*Y+.35*Z,c+.197*k*X+.431*Y+.547*Z,
              c+.087*k*X+.43*Y+.573*Z]
        for m in range(2,len(line)):
            line[m]+=i*Z*.021-i*Y*.013
        a.cable(line,.011 if i else .018,gasket,8)
        for m in (2,4,6):
            a.tube(line[m].lerp(line[m-1],.087),line[m].lerp(line[m+1],.075),.022,titanium,10)
        a.tube(line[-1]-k*.061*X,line[-1]+k*.077*X,.042,steel_blue,12)
    # Fabric mud flap with a nicked lip and dust caked along the lower edge.
    for end in (-1,1):
        hub=V((1.1*k,1.7*end,.556))
        strips=[]
        faces=[]
        for j in range(13):
            t=j/12
            for i in range(13):
                x=(i-6)*.044
                z=.246-.298*t+rng.uniform(-.014,.014)*t
                y=end*(.612+.156*t+.046*t*t+.014*sin(18*x+5*t))
                strips.append(hub+V((x,y,z)))
                if j and i:
                    n=len(strips)-1
                    faces.append((n-14,n-13,n,n-1))
        a.add(strips,faces,graphite,True)
        a.cable(strips[-13:],.008,regolith)
        a.cable(strips[:13],.012,titanium)
        for i in (1,6,11):
            q=strips[i]
            a.tube(q-end*.037*Y,q+end*.021*Y,.017,alu,6)
        for count in range(34):
            t=rng.uniform(-1.12,1.12)
            x=rng.uniform(-.228,.228)
            r=.678-.008*abs(x)
            ray=V((0,sin(t),cos(t)))
            q=hub+ray*r+X*x
            q2=hub+V((x+rng.uniform(-.02,.02),r*sin(t+.07),r*cos(t+.07)))
            a.bar(q,q2,rng.uniform(.001,.006),.002,regolith if count%4 else alu,0,ray)
        for x in (-.242,.242):
            for i in range(11):
                t=i*.203-1.015
                ray=V((0,sin(t),cos(t)))
                q=hub+X*x+ray*.668
                a.tube(q-.022*ray,q+.008*ray,.011,steel_blue,8)
                a.tube(q+.008*ray,q+.01*ray,.005,alu,6)
# A strapped, slumped sample pouch beyond the left-hand chassis rail.
p=V((-.764,.274,1.219))
vertices=[]
faces=[]
for j in range(19):
    t=j/18
    for i in range(46):
        u=i*tau/46
        radius=.88+.153*sin(t*pi)+.039*sin(u*7+t*4)+.018*sin(u*12-t*17)
        z=t*.442-.213+.024*sin(u*2)*t
        vertices.append(p+V((.173*radius*cos(u),.267*radius*sin(u),z)))
        if j:
            v=(j-1)*46+i
            w=(j-1)*46+(i+1)%46
            faces.append((v,w,w+46,v+46))
a.add(vertices,faces,fabric,True)
a.add(vertices[-46:],[tuple(range(46))],fabric)
a.cable(vertices[-46:]+[vertices[-46]],.012,web)
for i in (-1,1):
    a.cable([p+V((-.077,i*.16,.276)),p+V((-.14,i*.177,.241)),
             p+V((-.154,i*.175,.115)),p+V((-.157,i*.175,-.071)),p+V((-.117,i*.179,-.261))],.015,web)
a.build("08b  |   Mud aprons · electrical servicing · soft bag")


# A removable silica cloth jacket only partly covers the field kit.
# The paper log and orange tie loops remain accessible through a bound edge.
a=Part()
work_rng=random.Random(717)
def soft_web(rows,material):
    nx=len(rows[0])
    faces=[]
    for j in range(len(rows)-1):
        for i in range(nx-1):
            b=j*nx+i
            faces.append((b,b+1,b+1+nx,b+nx))
    a.add([p for row in rows for p in row],faces,material,True)

profile=[]
for i in range(21):
    profile.append((-1.601-i*.0358,1.646+.009*sin(i*.475)))
profile.extend([(-2.339,1.638),(-2.36,1.623),(-2.375,1.601),(-2.38,1.578)])
for i in range(1,10):
    profile.append((-2.38,1.578-i*.0154))
cloth_rows=[]
for k,(y,z) in enumerate(profile):
    row=[]
    for j in range(44):
        f=j/43
        x=-.559+1.119*f
        tension=sin(pi*(j-12)/19)**2
        bend=.039*sin(8.1*f+.14*k)+.014*sin(29*x+.6*k)
        wrinkle=(.019*abs(sin(17*x+.063*k+.28*sin(22*x-.49*k)))+
                 .008*cos(56*x-.17*k)+.004*sin(122*x+.356*k))*tension
        depth=(max(k-23,0)/10)**2
        if k<22:
            row.append(V((x,y+.022*sin(x*4.16+.186*k),z+wrinkle+.56*bend*tension)))
        else:
            row.append(V((x+.008*sin(.55*k+11*x),y-wrinkle-.011*tension,z-depth*(.067*sin(x*8.6+2.4)+.04)+.009*cos(x*16))))
    cloth_rows.append(row)
soft_web(cloth_rows,fabric)
for j in [0,43,12,31]:
    edge=[row[j] for row in cloth_rows]
    a.cable(edge,.009,titanium if j in [0,43] else web)
    if j not in [0,43]:
        a.cable([v+X*.029 for v in edge],.008,web)
        v=edge[-1]
        a.box(v-Y*.018,(.081,.033,.062),alu,.008)
        a.box(v-Y*.034,(.056,.007,.029),graphite)
a.cable(cloth_rows[-1],.0065,web)
for j in range(2,42,3):
    v=cloth_rows[-1][j]
    a.tube(v+.01*Y,v-.009*Y,.007,steel_blue,10)
# Foil reinforcement on the pallet top, gathered under two straps.
for sign in [-1,1]:
    p=V((sign*.496,-2.371,1.416))
    for k in range(5):
        q=p+Z*k*.037-X*sign*.016*k
        a.bar(q+sign*.065*X,q-sign*.061*X,.028,.019,brass if k%2 else silver,.003,Y)
    v=V((.613*sign,-2.115,.883))
    a.cable([v,v+.069*X*sign-.113*Y,v+.061*X*sign-.21*Y+.126*Z,
        v+.061*X*sign-.202*Y+.224*Z,v+.024*X*sign-.149*Y+.272*Z],.017,heated)
# Electrical connector dust caps hang from their individual keeper loops.
for j in [-1,0,1]:
    p=V((j*.183,-2.399,.858))
    for k in range(5):
        v=p+V((.062*sin(k*tau/5),0,.062*cos(k*tau/5)))
        a.tube(v+Y*.018,v-Y*.005,.007,titanium,6)
    for k in range(8):
        v=p+V((.027*sin(k*tau/8),0,.027*cos(k*tau/8)))
        a.tube(v+Y*.014,v-Y*.007,.0036,brass,6)
    if j==1:
        continue
    q=p+V((.059+.033*j,-.055,j*.022-.129))
    a.cable([p+X*.055,p+V((.121,-.051,-.121)),q+V((.052,-.024,-.042)),q],.004,web)
    axis=V((.21,-.916,.342))
    a.tube(q,q+axis*.031,.046,titanium,14)
    a.tube(q+axis*.032,q+axis*.049,.039,graphite,14)
    a.tube(q+axis*.049,q+axis*.051,.018,orange,12)
# Tool carrier fixed to the service side. Fold-out inspection wand with
# sliding clamps, shielded cable and a small three-axis optical head.
bar0=V((1.393,-1.857,1.164))
bar1=V((1.407,.487,1.49))
along=(bar1-bar0).normalized()
a.tube(bar0,bar1,.029,titanium,16)
for j in (0,1):
    q=bar0.lerp(bar1,.136+j*.719)
    a.bar(q,V((.698,q.y,1.154)),.063,.059,graphite,.008)
    a.tube(q-along*.078,q+along*.061,.053,alu,12)
    a.box(q+X*.047,(.039,.06,.089),orange,.006)
for j in range(9):
    p=bar0+along*(.023+.018*j)
    a.tube(p,p+.012*along,.036,gasket)
a.tube(bar1,bar1+.124*along,.046,ivory)
a.tube(bar1+.114*along,bar1+.183*along,.053,graphite)
a.tube(bar1+.166*along,bar1+.226*along,.022,alu)
a.cable([bar0,bar0-.054*Y-.057*Z,bar0-.129*Z-.017*Y,bar0+.411*Y-.212*Z-X*.462],.009,gasket)
# One fender has a nonstandard repair, field-lashed along its rolled edge.
hub=V((1.1,-1.7,.556))
rows=[]
for k in range(11):
    t=-1.06+.061*k
    r=.689+.007*sin(k*.83)
    row=[]
    for j in range(9):
        v=V((-.039+j*.038,r*sin(t),r*cos(t)))
        row.append(hub+v+work_rng.uniform(-.005,.005)*Z)
    rows.append(row)
soft_web(rows,web)
for j in [0,8]:
    a.cable([row[j] for row in rows],.005,brass)
for row in rows[::3]:
    for j in [1,7]:
        v=row[j]
        radial=(v-hub).normalized()
        a.tube(v-radial*.036,v+radial*.011,.011,titanium,6)
# Canvas skirt has scuffs at the lower corners, and the clips project
# over the bound fabric. Every mark follows the actual surface.
for k in [-1,1]:
    hub=V((1.1*k,-1.7,.556))
    for j in range(8):
        x=(j-3.5)*.063
        p=hub+V((x,-.638-.013*sin(j),.228))
        a.bar(p-.03*X,p+.03*X,.052,.048,titanium,.004,Y)
        a.tube(p,p-Y*.044,.009,graphite,6)
    for j in range(13):
        t=-1.07+j*.149
        for sign in [-1,1]:
            q=hub+V((sign*.246,.672*sin(t),.672*cos(t)))
            n=V((0,sin(t),cos(t)))
            a.tube(q-n*.022,q+n*.012,.009,steel_blue,6)
# Loosely coiled salvage lead and its two load-bearing ties.
center=V((.277,-1.296,1.693))
for j in range(7):
    path=[]
    for k in range(45):
        t=k*tau/44
        path.append(center+X*(.213+.012*cos(t*3+j))*cos(t)+Y*(.177+.009*sin(t*4+j))*sin(t)+Z*(.023*j+.004*sin(t*3+j)))
    a.cable(path,.011,graphite if j!=3 else orange)
for sign in [-1,1]:
    v=center+X*.211*sign
    a.box(v+Z*.068,(.059,.049,.203),web,.004)
    a.box(v+Z*.169,(.071,.055,.019),steel_blue,.003)
a.cable([path[-1],center+X*.272+.146*Z,V((.597,-1.11,1.644)),V((.61,-1.253,1.421))],.013,gasket)
a.build("08c  |   Tethered core carriers and service patch")


layer = collection("08   •   Cargo lander   /   legacy pad")
origin = group("D2   |   Closed to traffic · stores", (38,85,0))
paver = finish("Sintered basalt", (.14,.131,.119), .024, .84)
shoulder = finish("Regolith aggregate", (.119,.11,.101), .018, .92, .71)
inlay = finish("Abraded pad inlay", (.39,.349,.293), .05, .91, .85)
graph = paver.node_tree
surface = graph.nodes.get("Principled BSDF")
pos = graph.nodes.new("ShaderNodeNewGeometry")
pos.location = (-1080,200)
grain = graph.nodes.new("ShaderNodeTexNoise")
grain.location = (-820,-210)
grain.inputs["Scale"].default_value = 51
grain.inputs["Detail"].default_value = 5
grain.inputs["Roughness"].default_value = .65
graph.links.new(pos.outputs["Position"],grain.inputs["Vector"])
dent = graph.nodes.new("ShaderNodeBump")
dent.location = (-351,-220)
dent.inputs["Strength"].default_value = .44
dent.inputs["Distance"].default_value = .0065
graph.links.new(grain.outputs["Fac"],dent.inputs["Height"])
graph.links.new(dent.outputs["Normal"],surface.inputs["Normal"])
wear = graph.nodes.new("ShaderNodeVectorMath")
wear.operation = 'DISTANCE'
wear.location = (-870,505)

stain = graph.nodes.new("ShaderNodeTexNoise")
stain.location = (-827,225)
stain.inputs["Scale"].default_value = .44
stain.inputs["Detail"].default_value = 6
stain.inputs["Roughness"].default_value = .685
graph.links.new(pos.outputs["Position"],stain.inputs["Vector"])
shade = graph.nodes.new("ShaderNodeMath")
shade.location = (-585,400)
shade.operation = 'MULTIPLY'
graph.links.new(wear.outputs["Value"],shade.inputs[0])
graph.links.new(stain.outputs[0],shade.inputs[1])
fade = graph.nodes.new("ShaderNodeMapRange")
fade.location = (-420,443)
fade.inputs["From Min"].default_value = .1
fade.inputs["From Max"].default_value = 7.4
graph.links.new(shade.outputs[0],fade.inputs[0])
colour = graph.nodes.new("ShaderNodeMixRGB")
colour.location = (-205,340)
colour.inputs[1].default_value = (.032,.028,.026,1)
colour.inputs[2].default_value = (.18,.169,.154,1)
graph.links.new(fade.outputs[0],colour.inputs[0])
# The pale radial streaks follow the old plume. Random aggregate and
# individual tiles modulate the colour without changing the plane of support.
relative = graph.nodes.new("ShaderNodeTexCoord")
relative.object = origin
graph.links.new(relative.outputs["Object"],wear.inputs[0])
relative.location = (-1080,907)
heading = graph.nodes.new("ShaderNodeVectorMath")
heading.operation = 'NORMALIZE'
heading.location = (-881,889)
graph.links.new(relative.outputs["Object"],heading.inputs[0])
rays = graph.nodes.new("ShaderNodeTexNoise")
rays.location = (-658,935)
rays.inputs["Scale"].default_value = 28
rays.inputs["Detail"].default_value = 4
rays.inputs["Roughness"].default_value = .685
graph.links.new(heading.outputs[0],rays.inputs["Vector"])
fade.inputs["From Max"].default_value = 8.8
shade2 = graph.nodes.new("ShaderNodeMixRGB")
shade2.location = (-390,948)
shade2.blend_type = 'MULTIPLY'
shade2.inputs[0].default_value = .53
graph.links.new(stain.outputs["Fac"],shade2.inputs[1])
graph.links.new(rays.outputs["Fac"],shade2.inputs[2])
shade3 = graph.nodes.new("ShaderNodeMixRGB")
shade3.location = (-165,960)
shade3.blend_type = 'MULTIPLY'
shade3.inputs[0].default_value = .167
graph.links.new(shade2.outputs[0],shade3.inputs[1])
graph.links.new(pos.outputs["Random Per Island"],shade3.inputs[2])
wearcolour = graph.nodes.new("ShaderNodeMixRGB")
wearcolour.location = (61,719)
wearcolour.inputs[2].default_value = (.336,.304,.264,1)
graph.links.new(shade3.outputs[0],wearcolour.inputs[0])
graph.links.new(colour.outputs[0],wearcolour.inputs[1])
graph.links.new(wearcolour.outputs[0],surface.inputs["Base Color"])
surface.location = (305,360)
graph.nodes.get("Material Output").location = (658,360)

# Exposed glassy patches interleaved with rough, more porous regolith.
grain.inputs["Scale"].default_value = 38
dent.inputs["Strength"].default_value = .67
dent.inputs["Distance"].default_value = .013
colour.inputs[1].default_value=(.021,.019,.018,1)
colour.inputs[2].default_value=(.125,.117,.109,1)
wearcolour.inputs[2].default_value=(.182,.166,.152,1)
patches=graph.nodes.new("ShaderNodeValToRGB")
patches.location=(261,1036)
patches.color_ramp.elements[0].position=.334
patches.color_ramp.elements[0].color=(.23,.214,.21,1)
patches.color_ramp.elements[1].position=.633
patches.color_ramp.elements[1].color=(1.214,1.198,1.18,1)
graph.links.new(rays.outputs[0],patches.inputs[0])
fired=graph.nodes.new("ShaderNodeMixRGB")
fired.blend_type='MULTIPLY'
fired.location=(535,900)
fired.inputs[0].default_value=.469
graph.links.new(wearcolour.outputs[0],fired.inputs[1])
graph.links.new(patches.outputs[0],fired.inputs[2])
piece=graph.nodes.new("ShaderNodeMapRange")
piece.location=(333,493)
piece.inputs["To Min"].default_value=.79
piece.inputs["To Max"].default_value=1.21
graph.links.new(pos.outputs["Random Per Island"],piece.inputs[0])
slabs=graph.nodes.new("ShaderNodeMixRGB")
slabs.blend_type='MULTIPLY'
slabs.location=(736,781)
slabs.inputs[0].default_value=.434
graph.links.new(fired.outputs[0],slabs.inputs[1])
graph.links.new(piece.outputs[0],slabs.inputs[2])
graph.links.new(slabs.outputs[0],surface.inputs["Base Color"])
roughness=graph.nodes.new("ShaderNodeMapRange")
roughness.location=(587,290)
roughness.inputs["To Min"].default_value=.64
roughness.inputs["To Max"].default_value=1.0
graph.links.new(stain.outputs["Fac"],roughness.inputs[0])
graph.links.new(roughness.outputs[0],surface.inputs["Roughness"])
surface.location=(1006,865)
graph.nodes.get("Material Output").location=(1391,795)


# Abrasive marks cut through the regular joints. Both marks are evaluated
# in the coordinate system of the stand so other camera directions agree.
def pad_node(kind,x,y):
    n=graph.nodes.new("ShaderNode"+kind)
    n.location=(x,y)
    return n
def pad_math(op,v,w,x,y):
    n=pad_node('Math',x,y)
    n.operation=op
    for i,a in enumerate([v,w]):
        if isinstance(a,(float,int)):
            n.inputs[i].default_value=a
        else:
            graph.links.new(a,n.inputs[i])
    return n.outputs[0]

qcoords=relative.outputs['Object']
uv=pad_node("VectorMath",-851,-762)
uv.operation='SCALE'
graph.links.new(qcoords,uv.inputs[0])
uv.inputs['Scale'].default_value=.232
patina=pad_node("TexImage",-553,-676)
patina.image=bpy.data.images.load(str(Path(__file__).parent/'maps'/'SurfaceImperfections014_1K-JPG_Opacity.jpg'),check_existing=True)
patina.image.colorspace_settings.name='Non-Color'
graph.links.new(uv.outputs[0],patina.inputs[0])
tonal=pad_node("MapRange",-214,-696)
tonal.inputs['From Min'].default_value=.042
tonal.inputs['From Max'].default_value=.697
tonal.inputs['To Min'].default_value=.665
tonal.inputs['To Max'].default_value=1.267
graph.links.new(patina.outputs[0],tonal.inputs[0])
soil=pad_node("MixRGB",1102,773)
soil.blend_type='MULTIPLY'
soil.inputs[0].default_value=.831
graph.links.new(slabs.outputs[0],soil.inputs[1])
graph.links.new(tonal.outputs[0],soil.inputs[2])
# Service vehicle cleats, dust brushed out of the joints and heat damage.
# In the northern field these two nodes are re-indexed to each stand datum.
addr=pad_node("VectorMath",-918,-1548)
addr.operation='MULTIPLY_ADD'
addr.name='Service datum'
addr.inputs[1].default_value=(1/36,1/36,0)
addr.inputs[2].default_value=(.5,.5,0)
graph.links.new(qcoords,addr.inputs[0])
transfer=pad_node('TexImage',-637,-1563)
transfer.name='Offload tracks'
transfer.extension='CLIP'
transfer.image=bpy.data.images.load(str(Path(__file__).parent/'maps'/'service_D2.png'))
transfer.image.colorspace_settings.name='Non-Color'
graph.links.new(addr.outputs[0],transfer.inputs[0])
marks=pad_node("SeparateColor",-366,-1470)
graph.links.new(transfer.outputs[0],marks.inputs[0])
pressure=pad_math('MULTIPLY',marks.outputs[0],.852,-18,-1371)
impact=pad_math('MULTIPLY',marks.outputs[2],1.209,-59,-1611)
height=pad_math('ADD',pressure,impact,186,-1626)
pressure=pad_math('MULTIPLY',height,tonal.outputs[0],551,-1559)
pressure.node.use_clamp=True
resin=pad_node("MixRGB",1381,768)
graph.links.new(pressure,resin.inputs[0])
graph.links.new(soil.outputs[0],resin.inputs[1])
resin.inputs[2].default_value=(.018,.016,.015,1)
dusting=pad_node("MixRGB",1601,754)
graph.links.new(marks.outputs[1],dusting.inputs[0])
graph.links.new(resin.outputs[0],dusting.inputs[1])
dusting.inputs[2].default_value=(.232,.221,.199,1)
graph.links.new(dusting.outputs[0],surface.inputs['Base Color'])
groove=pad_node('Bump',1083,-1136)
groove.inputs['Strength'].default_value=.814
groove.inputs['Distance'].default_value=.013
groove.invert=True
graph.links.new(height,groove.inputs['Height'])
graph.links.new(dent.outputs[0],groove.inputs['Normal'])
graph.links.new(groove.outputs[0],surface.inputs['Normal'])
surface.location=(1922,841)
graph.nodes.get("Material Output").location=(2296,815)



def rough_shoulder(part, radius, outer, material):
    # The upper surface overlaps the eroded edges of the paving stones.
    # The irregular outer edge disappears below the surrounding soil.
    phase=rng.uniform(0,tau)
    n=384
    rings=((radius-1.75,.055),(radius-.655,.084),(radius+.316,.096),
           (radius+.47*(outer-radius),.053),(outer,-.052))
    vertices=[]
    faces=[]
    for k,(r,h) in enumerate(rings):
        for i in range(n):
            t=i*tau/n
            wave=sin(t*7+phase)*.348+sin(t*13+1.26)*.187+sin(t*27)*.095
            wiggle=rng.uniform(-.137,.137)
            rad=r+wave+wiggle
            height=h+wave*.034+wiggle*.12+rng.uniform(-.014,.014)
            vertices.append((rad*cos(t),rad*sin(t),height))
            if k:
                j,m=(k-1)*n+i,(k-1)*n+(i+1)%n
                faces.append((j,j+n,m+n,m))
    part.add(vertices,faces,material,True)
    # Sharp rock flakes and crumbled edges. Vary local concentration
    # around a few damaged sectors rather than distributing a uniform ring.
    for _ in range(35):
        t=rng.uniform(0,tau)
        for _ in range(rng.randint(5,21)):
            theta=t+rng.gauss(0,.061)
            radial=V((cos(theta),sin(theta),0))
            tangent=Z.cross(radial)
            q=radial*rng.uniform(radius-.43,radius+.51*(outer-radius))
            size=rng.uniform(.038,.198)
            corners=[q+size*(cos(j*1.26)*radial+sin(j*1.26)*.6*tangent)+Z*rng.uniform(.041,.078) for j in range(5)]
            corners.append(q+Z*(.098+size*.3))
            part.add(corners,[(j,(j+1)%5,5) for j in range(5)],regolith if rng.random()<.83 else material)


a=Part()
a.tube((0,0,-.049),(0,0,.059),16.16,shoulder,160)
# Staggered slabs have bevelled edges, partial spalling and swept dust.
for row in range(-21,22):
    y=.744*row
    edge=sqrt(16**2-y**2)
    x=-edge
    stop=x+(1.438,.713,.934,1.462,.55)[row%5]
    while x<edge:
        if edge-stop<.39:
            stop=edge
        dx=stop-x
        a.box(((x+stop)/2,y,.0515),(dx-.017,.728,.067),paver,.008)
        if rng.random()<.14:
            q=V((stop-.041,y+rng.uniform(-.324,.321),.085))
            for j in range(rng.randint(2,7)):
                v=q+V((rng.uniform(-.06,.044),rng.uniform(-.085,.083),0))
                direction=V((rng.uniform(.028,.165),rng.uniform(-.093,.093),0))
                a.bar(v,v-direction,.012,.002,shoulder)
        x=stop
        stop=x+(1.463 if (int(x*3)+row)%9 else 1.021)
rough_shoulder(a,16.14,18.74,shoulder)
# Thermal fatigue cracks branch and wander across, and sometimes along, joints.
for i in range(36):
    t=rng.uniform(0,tau)
    axis=V((cos(t),sin(t),0))
    cross=Z.cross(axis)
    q=axis*rng.uniform(6.55,14.08)+Z*.0851
    for j in range(rng.randint(4,14)):
        p=q+axis*rng.uniform(.073,.245)+cross*rng.uniform(-.158,.157)
        a.bar(q,p,rng.uniform(.003,.013),.0013,black)
        if rng.random()<.136:
            a.bar(p,p+.127*cross,.006,.0013,graphite)
        q=p
a.build("01   |   Sintered apron · staggered joints")

a = Part()
for i in range(4):
    normal = V((cos(i*pi/2),sin(i*pi/2),0))
    for j in range(-6,7):
        t = i*pi/2+j*.042
        d = V((cos(t),sin(t),0))
        p = 13.867*d+Z*.086
        a.box(p,(.578,.166,.002),inlay,0,Matrix.Rotation(t+pi/2,3,'Z'))
    a.bar(normal*13.093+Z*.086,normal*14.481+Z*.086,.112,.002,inlay)
    p = normal*16.753
    a.tube(p-.037*Z,p+.104*Z,.425,titanium,12,.316)
    a.tube(p+.104*Z,p+.204*Z,.162,graphite,12,.081)
    a.tube(p+.144*Z,p+1.186*Z,.045,titanium)
    for j in range(3):
        a.tube(p+(.411+j*.21)*Z,p+(.523+j*.21)*Z,.048,orange)
        d = V((cos(j*tau/3),sin(j*tau/3),0))
        a.tube(p+.319*d+.093*Z,p+.435*Z,.022,alu)
    a.tube(p+1.132*Z,p+1.31*Z,.106,graphite,16)
    a.tube(p+1.222*Z,p+1.386*Z,.101,red,16)
    a.tube(p+1.386*Z,p+1.438*Z,.113,white,16,.076)
for i in (-1,1):
    for j in range(5):
        d = V((-1,-1,0)).normalized()
        start = d*(11.84+j*.753) + V((1,-1,0))*1.092*i + Z*.086
        a.bar(start,start+.531*d,.092,.002,inlay)
mark("D  2",(8.21,-9.617,.088),Z,1.57,inlay,Y)
a.build("02   |   Worn alignment marks · passive beacons")


# Octagonal deck and four-leg load path. Paired secondary braces triangulate
# each foot against the belly ring. The lower piston is exposed at touchdown.
a = Part()
a.tube((0,0,1.563),(0,0,1.746),3.043,graphite,8,phase=pi/8)
a.tube((0,0,4.392),(0,0,4.676),3.353,titanium,8,phase=pi/8)
a.tube((0,0,4.675),(0,0,4.709),3.343,graphite,8,phase=pi/8)
for j in range(8):
    t = j*pi/4
    d = V((cos(t),sin(t),0))
    tangent = Z.cross(d)
    low,high = d*2.779+Z*1.661,d*3.093+Z*4.553
    for p,span in ((low,1.205),(high,1.342)):
        a.bar(p-tangent*span,p+tangent*span,.196,.177,alu,.017)
        a.bar(p+d*.096-tangent*span*.915,p+d*.096+tangent*span*.915,
              .018,.09,graphite,.004)
        for i in range(-5,6):
            head = p+tangent*(i*span/6)+d*.104
            a.tube(head,head+d*.015,.019,alu,6)
    lower = low+tangent*1.147
    upper = high+tangent*1.282
    a.bar(lower,upper,.146,.178,alu,.014,d)
    a.bar(lower+d*.052,upper+d*.052,.095,.058,titanium,.009,tangent)
    a.tube(lower-.087*Z,lower+.166*Z,.154,graphite,8)
    a.tube(upper-.193*Z,upper+.079*Z,.178,titanium,8)
    if j%2:
        for side in (-1,1):
            a.bar(low-d*.092+tangent*side*1.089,high-d*.18+tangent*side*.73,
                  .069,.068,titanium,.009,d)
        continue
    foot = d*5.942+Z*.085
    # Dish-shaped load spreaders with rolled lips, gussets and buried fasteners.
    profile = [(0,.019),(0,.391),(.077,.649),(.169,.845),(.212,.855),
               (.219,.813),(.128,.586),(.057,.374),(.052,.017)]
    a.lathe(foot,Z,profile,titanium,64)
    a.loop(foot+Z*.2,Z,.835,.024,alu,64)
    for i in range(12):
        radial = V((cos(i*tau/12),sin(i*tau/12),0))
        a.bar(foot+.17*radial+Z*.103,foot+.812*radial+Z*.187,.032,.051,alu,.006)
    a.tube(foot+Z*.047,foot+Z*.232,.346,graphite,24,.193)
    a.bolts(foot+.131*Z,Z,.277,12,.027)
    a.tube(foot+Z*.142,foot+Z*.365,.179,brass,24,.097)
    p = foot+Z*.27
    q = high-.303*Z
    u = (q-p).normalized()
    a.tube(p-.174*tangent,p+.174*tangent,.106,titanium,16)
    a.tube(p-.203*tangent,p+.203*tangent,.069,graphite,12)
    a.tube(p,q,.095,mirror,20)
    a.tube(p.lerp(q,.281),q,.149,titanium,20)
    for f,mat in ((.116,graphite),(.292,alu),(.311,graphite),(.428,alu),
                  (.551,brass),(.793,graphite),(.952,titanium)):
        h = p.lerp(q,f)
        a.tube(h-.037*u,h+.037*u,.195,mat,20)
    a.lathe(p,u,[(1.49+i*.138,.184) for i in range(18)],
            silver if j in (0,4) else foil,28,.014)
    for h in (1.526,2.147,3.039,3.787):
        a.tube(p+h*u,p+(h+.049)*u,.194,brass,24)
    a.tube(q-.291*tangent,q+.291*tangent,.159,graphite,20)
    a.tube(q-.333*tangent,q+.333*tangent,.112,alu,16)
    for s in (-1,1):
        w = tangent*s
        a.bar(q+.235*w,high+.244*w,.119,.166,alu,.01,w)
        a.bolts(q+.337*w,w,.075,6,.014,graphite)
        start,end = p.lerp(q,.145)+w*.098, low+w*1.072
        axis = (end-start).normalized()
        a.tube(start-.102*w,start+.102*w,.088,titanium)
        a.tube(start,end,.061,mirror)
        a.tube(start.lerp(end,.217),end.lerp(start,.081),.092,ivory,16)
        for b in (.215,.269,.791,.917):
            centre = start.lerp(end,b)
            a.tube(centre-.036*axis,centre+.036*axis,.11,
                   graphite if b in (.215,.917) else brass,16)
        a.tube(end-.113*Z,end+.113*Z,.097,titanium)
    a.cable([q+d*.072+Z*.244,q+d*.338+Z*.178,p.lerp(q,.819)+d*.239,
             p.lerp(q,.374)+d*.236,p.lerp(q,.271)+d*.219,
             p.lerp(q,.176)+d*.162,p+d*.125,p+d*.352-.115*Z],.023,gasket)
    for i in range(6):
        a.tube(p+.165*d+(i*.036+.006)*Z,p+.165*d+(i*.036+.019)*Z,.046,titanium)
    a.tube(p+.165*d-.12*Z,p+.165*d+.212*Z,.032,graphite)
    # Telescoping crash box, split straps and a braided impulse lead on the
    # outward face of the aluminium honeycomb leg.
    side=tangent.cross(u).normalized()
    for k in range(11):
        along=.474+.061*k
        t=p+along*u
        a.tube(t,t+.029*u,.117+.005*sin(k*2),heated if k%3==1 else graphite,22)
        a.tube(t+.029*u,t+.044*u,.111,mirror,22)
    for k,z in enumerate([1.27,1.42,2.79,3.81,4.13]):
        b=p+z*u
        width=.085 if k in (2,3) else .131
        a.tube(b-u*width*.5,b+u*width*.5,.203,[heated,alu,web,graphite,alu][k],20)
        a.tube(b-u*width*.064,b+u*width*.24,.211,steel_blue,22)
        v=b+side*.223-tangent*.037
        a.bar(b+side*.167,v+side*.062,.103,width,graphite,.007,u)
        for sign in [-1,1]:
            c=v+tangent*sign*.036+.067*side
            a.tube(c,c+side*.012,.013,alu,6)
    for index in range(3):
        verts=[]
        for k in range(24):
            along=.71+.144*k
            ripple=.014*sin(along*5.62+index+.01*j)
            pt=p+along*u+tangent*(.108+index*.031+ripple)+side*(.194+.023*index+ripple)
            verts.append(pt)
            if k%4==1:
                a.tube(pt-.026*u,pt+.027*u,.027,titanium if k%8==1 else web,8)
                a.bar(pt-side*.036,pt-side*.139,.038,.041,graphite,0,u)
        verts.insert(0,p+.26*u+tangent*.137)
        verts.extend([q-u*.193+tangent*.207+side*.172,q+tangent*.251,q+Z*.24+tangent*.228])
        a.cable(verts,.014 if index else .019,[steel_blue,heated,graphite][index],7)
    for side_sign in [-1,1]:
        v=tangent*side_sign
        point=q+v*.329
        brace=[point-.207*u-.086*side,point-.133*u+.162*side,
               point+.153*u+.186*side,point+.213*u-.119*side]
        a.add(brace,[(0,1,2,3)],titanium)
        a.tube(point,point+v*.042,.092,graphite,24)
        a.tube(point+v*.04,point+v*.063,.067,mirror,16)
        a.tube(point+v*.061,point+v*.073,.042,brass,6)
        for k in range(4):
            a.tube(brace[k]-v*.116,brace[k]+v*.012,.019,alu,6)
    # Local breakage of the glassy surface and material scuffed from each foot.
    chip_rng=random.Random(883+j)
    for i in range(71):
        angle=chip_rng.gauss(.65,1.81)
        offset=d*cos(angle)+tangent*sin(angle)
        v=foot+offset*chip_rng.uniform(.49,1.089)
        sz=chip_rng.uniform(.014,.119)
        corners=[v+V((cos(k*1.27),sin(k*1.27),0))*sz*chip_rng.uniform(.47,1.15)-Z*.004 for k in range(5)]
        corners.append(v+offset*sz*.261+Z*sz*chip_rng.uniform(.11,.39))
        a.add(corners,[(k,(k+1)%5,5) for k in range(5)],regolith if i%4 else shoulder)


a.build("03   |   Landing gear · crush struts · spreaders")

a = Part()
a.tube((0,0,1.497),(0,0,1.61),1.409,titanium,24,1.525)
a.tube((0,0,1.365),(0,0,1.493),.986,graphite,36,1.253)
a.lathe((0,0,0),Z,[(.558,.887),(.575,.886),(.791,.781),(.98,.654),
                   (1.18,.461),(1.284,.344),(1.341,.365),(1.494,.529)],graphite,64)
for z,r in ((.562,.886),(.691,.829),(.991,.648),(1.294,.354),(1.383,.424)):
    a.loop((0,0,z),Z,r,.024,titanium,64)
for i in range(12):
    t = i*tau/12
    d = V((cos(t),sin(t),0))
    a.tube(d*1.067+1.497*Z,d*2.609+1.577*Z,.057,graphite,12)
    a.tube(d*1.023+1.473*Z,d*1.047+1.525*Z,.069,brass,12)
    a.bar(d*1.094+1.513*Z,d*2.574+1.613*Z,.106,.079,titanium,.009)
a.tube((0,0,1.639),(0,0,4.528),.692,graphite,16)

for j in range(4):
    d = V((cos(j*pi/2+pi/4),sin(j*pi/2+pi/4),0))
    p = d*1.877+3.082*Z
    support = 1.308
    # Wrinkled MLI blankets sit over the four lobes and are taped at the seams.
    profile = [(support*sin(t),1.114*cos(t))
               for t in (-1.507+i*3.014/54 for i in range(55))]
    a.lathe(p,Z,profile,foil if j!=3 else silver,85,.034)
    for h in (-.751,0,.751):
        r = 1.114*sqrt(1-(h/support)**2)
        a.lathe(p,Z,[(h-.064,r+.012+.051*h),(h+.064,r+.012-.051*h)],brass,48)
        a.loop(p+h*Z,Z,r+.024,.014,titanium,48)
    for i in range(12):
        t = tau*i/12
        u = V((cos(t),sin(t),0))
        a.cable([p+Z*h+(r+.013)*u for h,r in profile],.018,brass,6)
    for side in (-1,1):
        a.tube(p+1.196*Z*side,p+1.398*Z*side,.484,titanium,24,.357)
        a.tube(p+1.253*Z*side,p+1.32*Z*side,.512,graphite,24)
    # Conformed multi-layer blankets. Shoulder, gore and shielding share
    # boundaries, so retaining wires always terminate at a bound edge.
    tang = Z.cross(d)
    wrap_rng = random.Random(4727+j)
    split = (-1.061, -.394, .314, 1.061)
    pins = (4,28,54,83,104)
    ny,nx = 108,42
    seam_edges = []
    for gore in range(3):
        blanket = foil if j!=3 else silver
        folds = []
        for sign in (-1,1):
            for center in pins:
                for ray in (-1,1):
                    slope = ray*wrap_rng.uniform(.126,.414)
                    folds.append((sign,center/ny,slope,wrap_rng.uniform(.026,.059)))
        points, faces = [], []
        for iz in range(ny+1):
            t = iz/ny
            for ix in range(nx+1):
                u = (ix+(wrap_rng.uniform(-.24,.24) if 0<ix<nx else 0))/nx
                x = split[gore]*(1-u)+split[gore+1]*u
                x = x*(.957+.06*t)+.013*sin(7.46*t)
                bottom = 1.971+.161*x*x+.044*sin(4.8*x+j)
                top = 3.828+.151*x*x+.037*sin(2.54*x-j)
                z = bottom*(1-t)+top*t
                body = 1.877+sqrt(max(0,1.114**2*(1-((z-3.082)/support)**2)-x*x))
                bridge = 2.89+.158*t-.14*sin(pi*t)
                free = max(body+.101, bridge)
                # Pull the sheet back at every washer. The same hem point
                # is used by both pieces. Each fan starts on the pin axis.
                hem = min(u,1-u)
                spread = min(1,hem*13)
                nearest = min(abs(t-m/ny) for m in pins)
                pinch = exp(-((hem/.132)**2+(nearest/.041)**2))
                relief = 0
                for side,anchor,slope,amplitude in folds:
                    across = u if side<0 else 1-u
                    if across>.64:
                        continue
                    offset = t-anchor-slope*across*(1-.23*across)
                    width = .007+.023*across
                    if abs(offset)<3*width:
                        q = offset/width
                        relief += amplitude*(1-across/.64)**1.4*(exp(-q*q)-.48*exp(-((q-1.18)/.88)**2))
                diagonal = x*6.32+z*4.13+j+gore*3.13+.73*sin(x*3.19+z*4.72)
                crush = .017*(1-abs(sin(diagonal)))
                crush += .009*abs(sin(13*x-8.5*z+.43*sin(x*7+z*5)))
                crush += .007*(1-abs(sin(x*33+z*14+sin(z*7+j))))
                crush += wrap_rng.uniform(-.0017,.0017)
                tension = min(1,t*13,(1-t)*19)
                r = free + spread*(.004+tension*(relief+crush*(1-pinch)))
                r += (.008*cos(24*t+x*.86)-.025*pinch)*sin(pi*t)
                points.append(d*r+tang*x+Z*z)
                if ix and iz:
                    k = len(points)-1
                    faces.append((k-nx-2,k-nx-1,k,k-1))
        # The tension creases break the reflection near eyelets. A few
        # spring folds keep their edge on the outside surface.
        a.add(points,faces,blanket,True)
        for start,stop,fall,sign in [(54,74,1,-1),(82,102,-1,1),(26,47,1,1)]:
            strip=[]
            for i in range(stop-start):
                t=i/(stop-start-1)
                pin_row=min(pins,key=lambda pin:abs(pin-start))
                row=pin_row+round(t*fall*(7+3*sign)+1.29*sin(5*t+j)*t)
                column=i+2
                if sign==1:
                    column=nx-column
                v=points[row*(nx+1)+column]
                width=.012*sin(pi*t)+.003
                strip.extend([v-Z*width+d*.002,
                              v+d*(.003+.011*sin(pi*t))+Z*(.003*fall),
                              v+Z*width+d*.003])
            f=[(k,k+1,k+4,k+3) for k in range(len(strip)-3) if k%3<2]
            a.add(strip,f if sign==1 else [face[::-1] for face in f],silver if j==3 else foil,False)
        lip=[]
        for ix in range(nx+1):
            v=points[ix]
            lip.extend([v+d*.007,v+d*(.015+.009*cos(ix*1.712))-Z*(.012+.007*sin(ix*.524)),
                        v+d*(.002+.006*sin(ix*.822))-Z*.031])
        a.add(lip,[(k,k+3,k+4,k+1) for k in range(len(lip)-3) if k%3<2],silver,False)
        seam_edges.append(points[::nx+1])
        if gore==2:
            seam_edges.append(points[nx::nx+1])
        for upper in (False,True):
            edge = points[-nx-1:] if upper else points[:nx+1]
            trim = []
            for row in range(14):
                f = row/13
                for h,point in enumerate(edge):
                    stop = tang*point.dot(tang)+(3.113*d+4.472*Z if upper else 2.825*d+Z*1.732)
                    tucked = .012*sin(point.dot(tang)*39+f*5)+wrap_rng.uniform(-.005,.005)
                    trim.append(point.lerp(stop,f)+d*(tucked+.018)*sin(pi*f))
            strips = [(k,k+1,k+nx+2,k+nx+1) for k in range(13*(nx+1)) if k%(nx+1)!=nx]
            if not upper:
                strips=[face[::-1] for face in strips]
            a.add(trim,strips,fabric if upper else (charfoil if gore==1 else silver),upper)
            a.cable([v+.006*d for v in edge],.016,web if upper else heated,8)
            for mx in (3,14,29,40):
                q = edge[mx]+.012*d
                a.tube(q-.017*d,q+.015*d,.026,alu if upper else steel_blue,10)
                a.tube(q+.014*d,q+.02*d,.012,gasket,8)
                if mx in (3,40):
                    a.cable([point+.006*d for point in trim[mx::nx+1]],.007,web,6)
        if j in (2,3):
            # Local repair patches follow individual folds. A metallised
            # border seals the torn film and an overlapping tape locks it.
            patches = [((0,9,22,31,charfoil),(27,40,91,100,brass)),
                       ((7,29,57,66,brass),(0,10,10,14,silver)),
                       ((25,42,7,19,charfoil),(3,13,81,87,silver))]
            for x0,x1,z0,z1,mat in patches[gore]:
                width=x1-x0+1
                patch=[]
                for row in range(z0,z1+1):
                    drift = int((row-z0)*.19) if x0>0 and x1<nx-1 else 0
                    for col in range(x0+drift,x1+drift+1):
                        # Tucked tape corners, edge lift and one creased pull tab.
                        sheet=points[row*(nx+1)+col]
                        u=(col-x0-drift)/(x1-x0)
                        v=(row-z0)/(z1-z0)
                        edge=min(u,v,1-u,1-v)
                        curl=exp(-((u-.94)**2+(v-.09)**2)/.029)
                        shift=.0037*sin(col*1.47+row*.52)*max(0,1-9*edge)
                        patch.append(sheet+d*(.0036+.013*curl)+Z*(shift+.009*curl)-tang*.003*curl)
                a.add(patch,[(k,k+1,k+width+1,k+width) for k in range(len(patch)-width) if k%width!=width-1],mat,True)
                for strip in (patch[:width],patch[-width:]):
                    a.cable(strip,.0016,brass if mat!=brass else web,5)
                if gore==1 and z0==57:
                    for i in range(11):
                        path = patch[4+i:width*7:width]
                        a.cable([q+.002*d for q in path[2:]],.0027 if i%4 else .006,gasket,5)

    for boundary,edge in enumerate(seam_edges):
        material = web if boundary in (0,3) else brass
        # Raised land for each stitched tape and two corded edges.
        ribbon = [q+.015*d+tang*side*.021 for q in edge for side in (-1,1)]
        a.add(ribbon,[(k,k+1,k+3,k+2) for k in range(0,len(ribbon)-2,2)],material,True)
        for side in (-1,1):
            a.cable([p+d*.017+side*tang*.022 for p in edge],.0034,web,5)
        # Stitch loops straddle the narrow cord of the edge binding.
        for m in range(1,ny-1,2):
            if min(abs(m-pin) for pin in pins)<3:
                continue
            q=edge[m]+.018*d
            a.cable([q-.021*tang,q-.012*tang+.002*d+.002*Z,
                     q+.012*tang+.002*d+.003*Z,q+.021*tang+.003*Z],.00147,fabric,4)
        for m in range(6,ny,5):
            q = edge[m]+d*.019
            a.tube(q-.021*d,q+.003*d,.008,alu,8)
            a.tube(q+.003*d,q+.005*d,.004,gasket,6)
        for m in pins:
            q = edge[m]+d*.018
            a.tube(q-.173*d,q,.012,steel_blue,8)
            # A six-lobed doubler spreads the fastener load across the film.
            petals=[]
            for h in range(24):
                angle = tau*h/24
                radius = .043+.009*cos(angle*6+.75)
                petals.append(q+(tang*cos(angle)+Z*sin(angle))*radius+d*.003)
            a.add(petals,[tuple(range(24))],charfoil if m in (4,83) else silver)
            a.tube(q,q+.008*d,.025,steel_blue,14)
            a.tube(q+.008*d,q+.012*d,.017,alu,12)
            a.tube(q+.012*d,q+.018*d,.01,gasket,6)
            if boundary in (1,2) and m in (28,54,83):
                # Tied lock wire and two loose cut tails.
                for sign in (-1,1):
                    a.cable([q+.028*tang*sign+.009*d,q+.016*tang*sign+.015*d+.014*Z,
                             q+.006*tang*sign+.025*d+.03*Z,q+.014*d+.058*Z,
                             q+.03*tang*sign+.03*d+Z*(.094+.021*sign)],.0031,steel_blue,6)
            if m in (4,104):
                sign = -1 if m==4 else 1
                a.cable([q+.01*Z*sign+.015*d,q+.047*Z*sign+.028*d,
                         edge[m+3*sign]+d*.018],.006,web,6)
    # External service lines are clamped on the uprights, clear of the
    # blanket and corner frame throughout the width of each bend.
    for side in (-1,1):
        w = tang*side
        mounts = [(1.742,2.956,1.063),(2.002,3.008,1.096),
                  (2.724,3.071,1.111),(3.473,3.137,1.106),
                  (3.962,3.216,1.055),(4.435,3.23,1.107)]
        route = [z*Z+dist*d+x*w for z,dist,x in mounts]
        a.cable([route[0]-.183*d]+route+[route[-1]-.196*d],.032,alu if side<0 else gasket,10)
        for k,q in enumerate(route):
            q0=d*(2.83+.108*(q.z-1.73))+w*(1.143+.04*(q.z-1.73))+Z*q.z
            a.bar(q0,q,.05,.033,steel_blue,.005)
            a.tube(q-.041*Z,q+.041*Z,.047,brass if k%2 else titanium,14)
            a.tube(q-.006*Z,q+.006*Z,.048,gasket,12)
        if j in (2,3):
            for k,mat in enumerate((gasket,sleeve)):
                offset = .034*d+w*(.048+.024*k)
                a.cable([route[0]-.164*d]+[q+offset+d*(.014*sin(i*1.5)) for i,q in enumerate(route)]+
                        [route[-1]+offset+.044*Z,route[-1]-.193*d+.049*Z],.011,mat,7)
            for q in route[1:-1]:
                a.cable([q-.041*w,q-.037*w+.037*d,q+.061*d+w*.042,
                         q+.054*d+w*.086,q-.003*d+w*.09,q-.034*d+.031*w],.006,alu,6)
    axes = Matrix((tang,Z,d)).transposed()
    plate = d*3.171+tang*.084+Z*4.196
    a.box(plate-.051*d,(1.39,.383,.034),steel_blue,.007,axes)
    a.box(plate,(1.364,.354,.085),ivory,.011,axes)
    mark("D  2",plate+d*.045-tang*.221,d,.263,black)
    a.box(plate+d*.045+tang*.127,(.022,.269,.007),orange,0,axes)
    mark("CARGO",plate+d*.045+tang*.367+Z*.059,d,.095,black)
    mark(f"P-0{j+1}",plate+d*.045+tang*.367-Z*.063,d,.095,black)
    for k in (-1,1):
        lug=plate+tang*k*.609
        a.tube(lug-.147*d,lug+.052*d,.028,titanium,12)
        a.tube(lug+.052*d,lug+.064*d,.019,graphite,6)
        a.bar(lug-.061*d,lug-.054*d+.269*Z,.045,.059,steel_blue,.004,d)
a.build("04   |   Insulation blankets · shadow shield")


a = Part()
for j in range(4):
    t = j*pi/2
    d = V((cos(t),sin(t),0))
    tangent = Z.cross(d)
    axes = Matrix((tangent,Z,d)).transposed()
    p = d*2.662+Z*3.041
    a.box(p,(1.841,2.578,.376),graphite,.047,axes)
    a.box(p+d*.21+Z*.598,(1.77,1.178,.128),ivory,.022,axes)
    a.box(p+d*.21-Z*.628,(1.77,1.131,.128),
          titanium if j in (0,2) else ivory,.022,axes)
    for s in (-1,1):
        w = s*tangent
        a.box(p+w*.911+d*.2,(.056,2.621,.181),alu,.011,axes)
        a.box(p+w*.943+d*.185,(.031,2.483,.097),brass,0,axes)
        for i in range(10):
            q = p+w*.912+d*.287+Z*(-1.128+i*.251)
            a.tube(q,q+.024*d,.018,graphite,6)
    a.box(p+d*.287+Z*.478,(1.657,.81,.041),graphite,.009,axes)
    for i in range(11):
        q = p+d*.321+Z*(.127+i*.0686)
        a.box(q,(1.547,.039,.047),alu,.007,axes)
    for s in (-1,1):
        w = s*tangent
        a.box(p+w*.771+d*.345+Z*.471,(.036,.826,.032),ivory,0,axes)
        a.box(p+w*.445+d*.289-Z*.471,(.724,.574,.07),graphite,.017,axes)
        for i in range(3):
            q = p+w*(.236+i*.208)+d*.311-Z*.371
            a.tube(q,q+.032*d,.084,titanium,16)
            a.tube(q+.031*d,q+.048*d,.079,alu,6,phase=.226*j+.471*i)
            a.tube(q+.047*d,q+.099*d,.054,alu if i!=2 else steel_blue,16)
            a.bolts(q+.051*d,d,.064,6,.007,graphite)
            for band in range(3):
                ferrule=q+(.057+.014*band)*d
                a.tube(ferrule,ferrule+.008*d,.059,brass if i==0 else gasket,16)
            if (j+2*s+i)%5==0:
                # A capped checkout line and a slack retention tether.
                a.tube(q+.095*d,q+.155*d,.061,orange if j==0 else web,18,.051)
                a.tube(q+.153*d,q+.16*d,.043,gasket,16)
                a.tube(q+.158*d,q+.184*d,.019,titanium,6)
                a.cable([q+.171*d+.011*w,q+.193*d+.038*w-Z*.062,
                         q+.127*d+.085*w-Z*.193,q+.094*d+.071*w-Z*.203,
                         q+.055*d+.066*w-Z*.123,q+.062*w+.041*d],.005,web,6)
                continue
            radius=[.024,.018,.031][(j+i)%3]
            drift=.031*sin(.93+j*1.167+1.96*i+s*2.43)
            loop=.173+.032*i+.026*cos(i*4.1+j)
            connection=q+.097*d
            a.tube(connection,connection+.067*d,radius*1.822,steel_blue,12,radius*1.17)
            cable_route=[connection+.063*d, q+(loop+.011)*d-Z*.031+w*drift*.33,
                         q+(loop+.043)*d-Z*.171+w*drift,
                         q+(loop+.027)*d-Z*(.322+i*.058)+w*(drift*.77-.017),
                         q+.169*d-Z*(.472+i*.041)-w*.032,
                         q+.048*d-Z*(.542+i*.049)-w*.026,
                         q-.074*d-Z*(.542+i*.049)-w*.026]
            a.cable(cable_route,radius,[gasket,sleeve,alu][(i+2*j)%3],11)
            for k in range(2):
                start,end=cable_route[1+k:3+k]
                heading=(end-start).normalized()
                for band in range(4 if i==1 else 2):
                    location=start.lerp(end,.117+band*.209)
                    material=brass if band==2 and k==1 else steel_blue
                    a.tube(location,location+heading*.008,radius+.0047,material,10)
            tail=cable_route[-2]
            a.tube(tail-.061*d,tail+.022*d,radius+.022,titanium,8)
            if i==2:
                start,end=cable_route[2:4]
                center=start.lerp(end,.63)
                a.cable([center-.041*w,center-.03*w+d*.028,center+.03*w+d*.034,
                         center+.041*w,center+.023*w-d*.03,center-.031*w-d*.029,center-.041*w],.006,web,6)
                q0=center+Z*.014+d*.032
                a.add([q0-.01*tangent,q0+.011*tangent,q0+.06*tangent-.102*Z+.014*d,
                       q0-.033*tangent-.081*Z+.033*d],[(0,1,2,3)],fabric)
        a.box(p+w*.517+d*.28-Z*.984,(.467,.158,.032),ivory,.006,axes)
        mark("UMB   /   11" if s==1 else "TEST   06",p+w*.517+d*.298-Z*.984,d,.065,black)
    for i in (-1,1):
        q = p+tangent*i*1.206+d*.198+Z*.739
        a.box(q,(.365,.612,.339),ivory,.036,axes)
        a.box(q+d*.178,(.329,.497,.021),titanium,.007,axes)
        for k in (-1,1):
            a.tube(q+d*.191+Z*k*.116,q+d*.315+Z*k*.116,.089,graphite,16,.112)
            a.tube(q+d*.315+Z*k*.116,q+d*.318+Z*k*.116,.093,gasket,20)
        a.cable([q-d*.083+Z*.19,q-d*.146+Z*.343,
                 q-d*.165+Z*.481,q-d*.191+Z*.624],.039,alu)
    camera = d*2.663+Z*1.512+tangent*.607
    a.box(camera,(.351,.279,.298),ivory,.018,axes)
    down = (d*.76-Z*.65).normalized()
    a.tube(camera+.148*down,camera+.292*down,.123,graphite,24)
    a.tube(camera+.292*down,camera+.296*down,.091,glass,24)
    a.loop(camera+.292*down,down,.109,.009,titanium)
    a.cable([camera, camera-.181*tangent-.075*Z,camera-.329*tangent-.069*Z,
             camera-.449*tangent+.096*Z],.025,gasket)
    a.box(p+d*.28+Z*1.031,(1.729,.212,.019),ivory,.004,axes)
    for s in (-1,1):
        mark(f"F{j+1}   /   {'P' if s<0 else 'S'}", p+d*.292+tangent*s*.599+Z*1.032,d,.088,black)
a.build("05   |   Deck electronics · radiator channels · descent imagers")

# Rails define pallet stations on the upper deck. Some have been emptied.
a = Part()
for i in range(-4,5):
    span = 3.016 if abs(i)<=1 else 4.265-abs(i)*.602
    x = i*.603
    a.box((x,0,4.765),(.114,span*2,.111),titanium,.009)
    a.box((x,0,4.822),(.04,span*2-.06,.005),graphite)
    for k in range(-4,5):
        y = k*.59
        if abs(y)>span-.075:
            continue
        a.box((x,y,4.803),(.184,.126,.058),alu,.006)
        for s in (-1,1):
            a.tube((x+s*.061,y,4.832),(x+s*.061,y,4.847),.017,graphite,6)
for j in range(8):
    t = j*pi/4
    d = V((cos(t),sin(t),0))
    tangent = Z.cross(d)
    p = d*3.036+Z*4.73
    a.bar(p-tangent*1.244,p+tangent*1.244,.092,.092,ivory,.008)
    for k in (-1,1):
        a.bar(p+tangent*.912*k+Z*.05,p+tangent*1.192*k+Z*.05,
              .086,.009,orange)
        if j in (4,5,6):
            continue
        q = p+tangent*1.017*k
        a.tube(q,q+.663*Z,.033,titanium)
        a.tube(q,q+.126*Z,.065,graphite)
        a.tube(q+.662*Z,p+.662*Z,.039,titanium)
        a.tube(q+.372*Z,p+.372*Z,.024,alu)
        a.tube(q+.648*Z,q+.674*Z,.048,orange)
a.build("06   |   Cargo rails · hardpoints · perimeter restraints")

a = Part()
hardcase(a,(.233,1.228,5.551),(2.183,1.479,1.436),ivory,True)
hardcase(a,(.233,1.228,6.671),(2.137,1.452,.785),fabric,True)
hardcase(a,(1.844,-.324,5.397),(1.277,1.761,1.126),titanium,True)
hardcase(a,(1.844,-.324,6.319),(1.222,1.723,.705),ivory,True)
# Service container, blanket wrapping and shipping marks.
for s in (-1,1):
    for z in (5.422,6.616):
        p = V((.232,1.228+s*(.739 if z>6 else .752),z))
        a.box(p,(.77,.029,.332),white,.006)
        mark("STORES   02" if z>6 else "D 2",p+s*Y*.018,Y*s,.102 if z>6 else .286,black)
    q = V((1.844,-.324+s*.888,5.329))
    a.box(q,(.445,.017,.252),white,.004)
    mark("BAT    4",q+Y*s*.011,Y*s,.095,black)
for i in range(3):
    x = -1.978+i*.491
    p = V((x,1.033,4.831))
    a.tube(p,p+1.081*Z,.226,graphite,24)
    a.lathe(p,Z,[(.066+j*.051,.226) for j in range(19)],silver,32,.012)
    for h in (.086,.429,.903):
        a.tube(p+h*Z,p+(h+.043)*Z,.239,titanium,24)
    a.tube(p+1.038*Z,p+1.116*Z,.219,alu,24,.158)
    a.tube(p+1.109*Z,p+1.154*Z,.092,graphite,12)
for z in (5.078,5.647):
    for s in (-1,1):
        a.box((-1.488,1.033+s*.235,z),(1.535,.051,.044),brass,.006)
        a.box((-1.488+s*.749,1.033,z),(.048,.502,.043),titanium,.006)
a.build("07   |   Remaining stores · handling marks")


a = Part()
# One two-leaf photovoltaic wing is parked at the incident solar angle.
sunward = V((-.602,-.799,.36)).normalized()
u = Z.cross(sunward).normalized()
v = sunward.cross(u)
axes = Matrix((u,v,sunward)).transposed()
p = V((-4.011,.776,6.066))
a.tube((-2.83,.776,4.688),(-2.83,.776,6.071),.116,titanium,20)
a.tube((-2.83,.776,6.047),p,.09,alu,20)
a.tube((-2.83,.776,5.214),p,.058,titanium)
a.tube((-2.83,.776,4.707),(-2.83,.776,4.912),.185,graphite,16)
a.tube(p-.172*sunward,p+.054*sunward,.147,titanium,20)
for s in (-1,1):
    centre = p+u*s*1.082
    a.box(centre,(2.121,2.493,.087),titanium,.019,axes)
    a.box(centre+.045*sunward,(2.053,2.419,.012),graphite,0,axes)
    for i in range(12):
        for j in range(17):
            q = centre+u*((i-5.5)*.168)+v*((j-8)*.14)+.055*sunward
            corners = [(-.073,-.068),(.073,-.068),(.082,-.059),(.082,.059),
                       (.073,.068),(-.073,.068),(-.082,.059),(-.082,-.059)]
            points = [q+u*x+v*y for x,y in corners]
            faces = [tuple(range(8))]
            for k in range(8):
                right = (k+1)%8
                faces.append((k,k+8,right+8,right))
            a.add(points+[vtx-sunward*.005 for vtx in points],faces,pv)
            a.box(q+.001*sunward,(.155,.003,.0024),titanium,0,axes)
    for x in (-.691,0,.691):
        a.box(centre+u*x-.084*sunward,(.044,2.437,.089),alu,.006,axes)
    a.box(centre-.084*sunward,(2.045,.077,.103),graphite,.011,axes)
    for y in (-.658,.658):
        a.box(centre+v*y-.069*sunward,(2.075,.038,.039),alu,.006,axes)
        a.tube(p+v*y-u*.057,p+v*y+u*.057,.061,graphite)
    a.box(centre-.152*sunward,(.378,.265,.124),ivory,.014,axes)
    a.cable([centre-.166*sunward,centre-.296*sunward-s*u*.356,
             p-.186*sunward+s*u*.109,p-.116*sunward],.025,gasket)
a.cable([p-.086*sunward,(-3.472,.719,5.893),(-2.742,.722,5.964),
         (-2.671,.701,5.577),(-2.706,.703,4.711)],.033,gasket)
a.build("08   |   Hinged solar wing · 408 cells")

a = Part()
mast = V((.347,2.594,4.706))
a.tube(mast,mast+3.116*Z,.089,alu,24)
a.tube(mast,mast+.192*Z,.252,graphite,20)
a.tube(mast+.19*Z,mast+1.417*Z,.123,ivory,24)
for i in (-1,1):
    a.tube(mast+X*i*.662,mast+Z*1.165,.049,titanium)
    a.tube(mast+X*i*.662,mast+.127*Z+X*i*.662,.106,graphite)
a.tube(mast+Z*2.781,mast+Z*3.149,.152,graphite,20)
a.tube(mast+Z*3.041-X*.265,mast+Z*3.041+X*.265,.121,titanium,20)
a.cable([mast+V((.127*sin(i*.21),.127*cos(i*.21),1.433+i*.0227))
         for i in range(61)],.023,gasket)
antenna(a,mast+Z*3.137,(.593,-.367,.715),.898)
p = V((2.155,1.472,4.706))
a.tube(p,p+.116*Z,.175,graphite,16)
a.tube(p,p+2.556*Z,.068,titanium,16)
a.tube(p+2.411*Z,p+2.596*Z,.115,graphite,24)
a.box(p+2.693*Z,(.267,.773,.256),ivory,.031)
for s in (-1,1):
    q = p+V((.127,.249*s,2.694))
    a.tube(q,q+.098*X,.087,graphite,20)
    a.tube(q+.098*X,q+.11*X,.068,glass,20)
    a.tube(q+Z*.105,q+Z*.71,.012,titanium)
    a.tube(q+Z*.134,q+Z*.221,.041,gasket)
a.build("09   |   Relay antenna · optical range head")

# Articulated offloading arm. The elbow has a pair of tension stays, the
# horizontal-axis wrist holds an empty rigid grappling head over the pallet.
a = Part()
out = V((-.519,-.855,0)).normalized()
side = Z.cross(out)
p = V((-1.804,-1.804,4.694))
root = p+1.062*Z
elbow = p+out*2.986+3.616*Z
wrist = V((-4.795,-7.902,6.162))
a.tube(p,p+.138*Z,.524,titanium,36)
a.bolts(p+.14*Z,Z,.435,16,.035,graphite)
a.tube(p+.148*Z,p+.314*Z,.396,graphite,36)
a.tube(p+.314*Z,p+.818*Z,.37,ivory,24,.277)
a.tube(p+.372*Z,p+.422*Z,.376,orange,32)
for s in (-1,1):
    a.bar(p+.682*Z+.226*side*s,root+.226*side*s,.151,.313,titanium,.019,side)
for i,(point,r,w) in enumerate(((root,.339,.418),(elbow,.266,.364),(wrist,.222,.288))):
    a.tube(point-side*w,point+side*w,r,graphite,32)
    for k in (-1,1):
        right = side*k
        q = point+right*w
        a.tube(q,q+right*.051,r*.843,ivory,32)
        a.bolts(q+right*.051,right,r*.677,10,.024,titanium)
        a.tube(q+right*.041,q+right*.096,r*.381,titanium,12)
        a.tube(q+right*.096,q+right*.103,r*.238,orange,12)
for j,(start,end) in enumerate(((root,elbow),(elbow,wrist))):
    axis = (end-start).normalized()
    up = axis.cross(side)
    for s in (-1,1):
        offset = side*s*(.211-j*.027)
        a.bar(start+offset,end+offset,.086,.278-j*.063,ivory,.011,up)
        a.bar(start+offset+up*.063,end+offset+up*.063,.088,.042,titanium,0,up)
        a.bar(start+offset-up*.063,end+offset-up*.063,.088,.042,titanium,0,up)
        for k in range(7):
            r = start.lerp(end,.115+k*.128)+offset
            q = r+axis*.367
            a.bar(r,q,.0885,.078,graphite,.01,up)
    for i in range(9):
        w = side*(.183-j*.027)*(-1)**i
        u1,u2 = .065+i*.096,.161+i*.096
        a.tube(start.lerp(end,u1)+w,start.lerp(end,u2)-w,.029,titanium)
    a.cable([start-.081*out,start+.18*axis+.199*up,
             start+.566*axis+.226*up,end-.674*axis+.215*up,
             end-.162*axis+.171*up,end],.038,gasket)
    for h in (.172,.529,.866):
        q = start.lerp(end,h)
        a.bar(q-.023*axis,q+.023*axis,.51-j*.053,.31-.06*j,alu,.007,up)
    mid = start.lerp(end,.641)
    a.bar(mid-.102*axis,mid+.102*axis,.513-j*.051,.312-.06*j,orange,.007,up)
for k in (-1,1):
    w = side*k*.168
    high = elbow+w+.919*Z
    a.tube(elbow+w,high,.043,alu)
    a.tube(elbow+w+.475*Z,elbow+w+.811*Z,.049,orange)
    a.tube(high,wrist+w,.019,graphite)
    a.tube(high,root+w,.02,graphite)
    a.tube(high-.056*side,high+.056*side,.101,titanium,16)
    a.tube(elbow+w+.49*Z,elbow-w+.011*Z,.021,titanium)
a.tube(elbow+.919*Z-side*.217,elbow+.919*Z+side*.217,.044,alu)
a.tube(wrist,wrist-.538*Z,.133,titanium,24)
a.tube(wrist-.418*Z,wrist-.664*Z,.216,graphite,24)
a.tube(wrist-.642*Z,wrist-.732*Z,.291,ivory,20)
for i in range(3):
    u = V((cos(i*tau/3),sin(i*tau/3),0))
    a.bar(wrist+u*.229-.711*Z,wrist+u*.347-.908*Z,.081,.091,titanium,.009)
    a.bar(wrist+u*.347-.908*Z,wrist+u*.321-Z*1.007,.082,.094,orange,.011)
a.build("10   |   Articulated cargo arm · empty grapple")


a = Part()
# Three displaced freight pallets and one empty return skid. Fork passages are
# open through the ends. The southwest pallet is under the reach of the wrist.
for i,(x,y) in enumerate(((-4.795,-7.902),(-10.68,-2.44),(-9.382,4.327),(4.832,7.554))):
    a.box((x,y,.294),(2.642,1.828,.091),titanium,.013)
    for s in (-1,0,1):
        a.box((x+s*1.098,y,.169),(.201,1.817,.168),graphite,.014)
        a.box((x+s*1.098,y,.106),(.253,1.829,.041),alu,.007)
        for k in (-1,1):
            a.box((x+s*1.098,y+.913*k,.224),(.213,.028,.037),orange,.004)
    for j in (-1,1):
        for k in (-1,1):
            a.box((x+j*1.273,y+k*.872,.342),(.092,.093,.216),titanium,.011)
            a.tube((x+j*1.273,y+k*.872,.411),(x+j*1.273,y+k*.872,.487),.045,orange)
    if i==0:
        hardcase(a,(x-.488,y,.931),(1.273,1.461,1.187),fabric,True)
        hardcase(a,(x+.718,y,.716),(.879,1.442,.759),graphite,True)
        hardcase(a,(x+.718,y+.007,1.331),(.877,1.409,.446),ivory,True)
        a.box((x-.488,y-.738,.772),(.439,.018,.285),white,.004)
        mark("KIT  12",(x-.488,y-.749,.772),-Y,.094,black)
    elif i==1:
        hardcase(a,(x,y,.751),(2.299,1.579,.828),ivory,True)
        hardcase(a,(x,y,1.589),(2.269,1.577,.832),titanium,True)
    elif i==2:
        for k in (-1,0,1):
            centre = V((x+k*.744,y,1.228))
            a.tube(centre-.89*Z,centre+.81*Z,.332,graphite,24)
            a.lathe(centre,Z,[(-.8+j*.08,.328) for j in range(20)],silver,36,.019)
            for h in (-.737,.112,.653):
                a.tube(centre+h*Z,centre+(h+.06)*Z,.349,titanium,20)
            a.tube(centre+.783*Z,centre+.97*Z,.328,ivory,24,.112)
            a.tube(centre+.96*Z,centre+1.017*Z,.11,graphite)
        for q in (-1,1):
            a.box((x,y+q*.36,1.274),(2.262,.045,.066),brass,.007)
            a.box((x+q*1.124,y,1.274),(.047,.739,.068),brass,.007)
    else:
        for j in range(7):
            a.box((x-1.067+.3557*j,y,.349),(.136,1.777,.023),alu,.005)
# Recovered umbilical on a wound spool beside the storage rack.
c = V((-9.985,-.768,.637))
for k in (-1,1):
    a.tube(c+X*k*.38,c+X*k*.41,.445,titanium,36)
    a.tube(c+X*k*.418,c+X*k*.515,.149,graphite,16)
    a.box(c+X*k*.459-Z*.496,(.089,.896,.112),titanium,.011)
    for s in (-1,1):
        a.bar(c+X*k*.459+Y*.374*s-Z*.498,c+X*k*.459,.069,.086,ivory,.008)
a.tube(c-X*.395,c+X*.395,.367,gasket,36)
a.cable([c+V((-.373+.744*i/382,.374*cos(i*pi/12),.374*sin(i*pi/12)))
         for i in range(383)],.026,graphite)
a.cable([c+V((.358,.357,-.026)),(-9.218,-.427,.297),(-8.911,-.583,.116),
         (-8.594,-.868,.117),(-8.007,-1.067,.117),(-7.618,-1.224,.117),
         (-6.902,-1.279,.117),(-6.018,-1.277,.117),(-4.15,-1.171,.117),
         (-3.675,-.982,.135),(-3.219,-.825,.662),(-3.044,-.533,1.776),
         (-2.966,-.444,2.304),(-2.908,-.443,2.671)],.032,gasket)
a.build("11   |   Offloaded pallets · cable recovery")


