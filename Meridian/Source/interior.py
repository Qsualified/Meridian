"""KEPLER RIDGE, M03. World units in metres. All pressure boundaries remain open for EVA."""
from functools import lru_cache
from math import acos, atan2, comb, cos, exp, pi, sin, sqrt, tau
from pathlib import Path
from random import Random
import json
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

rng = Random(311)
assets = Path(__file__).resolve().parent / 'cabin'
graphics = json.loads((assets / 'uv.json').read_text())
X, Y, Z = Vector((1,0,0)), Vector((0,1,0)), Vector((0,0,1))
hab = bpy.data.collections.new('M03  |  Inside the transit laboratory')
bpy.context.scene.collection.children.link(hab)
zones = {}
for title in ('Linings and deck', 'EVA airlocks', '01  Workshop', '02  Samples', '03  Operations', '04  Utilities'):
    zones[title] = bpy.data.collections.new('M03  /  ' + title)
    hab.children.link(zones[title])

def material(name, color, metal=0, rough=.5, texture=0, glow=0):
    mat = bpy.data.materials.new('M03 | ' + name)
    mat.use_nodes = True
    mat.diffuse_color = (*color,1)
    tree = mat.node_tree
    bs = tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*color,1)
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Roughness'].default_value = rough
    if glow:
        bs.inputs['Emission Color'].default_value = (*color,1)
        bs.inputs['Emission Strength'].default_value = glow
    if texture:
        tex = tree.nodes.new('ShaderNodeTexCoord')
        tex.location = (-1080,150)
        coarse = tree.nodes.new('ShaderNodeTexNoise')
        coarse.location = (-850,300)
        coarse.inputs['Scale'].default_value = 6.8
        coarse.inputs['Detail'].default_value = 6
        coarse.inputs['Roughness'].default_value = .75
        tree.links.new(tex.outputs['Object'],coarse.inputs['Vector'])
        mix = tree.nodes.new('ShaderNodeMixRGB')
        mix.location = (-520,300)
        mix.inputs[1].default_value = (*(v*(1-texture) for v in color),1)
        mix.inputs[2].default_value = (*color,1)
        tree.links.new(coarse.outputs['Fac'],mix.inputs[0])
        tree.links.new(mix.outputs['Color'],bs.inputs['Base Color'])
        fine = tree.nodes.new('ShaderNodeTexNoise')
        fine.location = (-850,-100)
        fine.inputs['Scale'].default_value = 375
        fine.inputs['Detail'].default_value = 2
        tree.links.new(tex.outputs['Object'],fine.inputs['Vector'])
        bump = tree.nodes.new('ShaderNodeBump')
        bump.location = (-480,-60)
        bump.inputs['Distance'].default_value = .00065
        bump.inputs['Strength'].default_value = texture*.6
        tree.links.new(fine.outputs['Fac'],bump.inputs['Height'])
        tree.links.new(bump.outputs[0],bs.inputs['Normal'])
    return mat

porcelain = material('Epoxy white',(.68,.67,.60),.14,.36,.26)
ivory = material('Cool white instrument case',(.60,.64,.62),.1,.35,.22)
trim = material('Enamel - light grey',(.38,.41,.40),.25,.4,.27)
deck = material('Aluminium non-skid',(.205,.214,.207),.42,.56,.43)
used = material('Airlock - tracked fines',(.19,.187,.17),.24,.64,.92)
liner = material('Silica blankets',(.66,.62,.54),.04,.68,.37)
fabric = material('Natural aramid',(.64,.55,.40),.01,.77,.54)
linen = material('Twill white',(.72,.69,.63),.02,.69,.44)
nylon = material('Stowage blue',(.042,.093,.18),.02,.72,.42)
alu = material('Satin aluminium',(.62,.64,.65),.89,.29,.19)
steel = material('316L stainless',(.48,.50,.51),.98,.23,.21)
chrome = material('Ni-plated tool',(.65,.67,.69),.96,.16)
oxide = material('Hard anodized',(.10,.125,.145),.82,.29,.27)
black = material('Elastomer seals',(.019,.022,.022),0,.48,.35)
graphite = material('Electronics grey',(.052,.061,.07),.31,.36)
red = material('Release red',(.44,.043,.016),.18,.36,.28)
orange = material('Handrail orange',(.82,.216,.028),.18,.36,.28)
yellow = material('Keep-out tape',(.83,.55,.046),.19,.46,.36)
blue = material('Supply blue',(.028,.133,.31),.35,.32)
brass = material('Brass',(.57,.35,.12),.82,.29,.26)
sage = material('Mounting straps',(.167,.181,.132),0,.74,.46)
teal = material('ESD mat',(.028,.132,.123),.01,.66,.35)
tape = material('Masking tape',(.72,.63,.39),0,.59,.38)
lamp_white = material('Daylight diffuser',(.90,.94,1.0),0,.29,glow=13.8)
lamp_warm = material('Task diffuser',(1.0,.79,.50),0,.28,glow=12.1)
ok = material('Contact green',(.13,.72,.30),0,.27,glow=5)
hold = material('Status amber',(.97,.34,.025),0,.26,glow=5)
decals, lcd = [material(n,(.5,.5,.5),0,r) for n,r in [('Printed panels',.48),('LCD optical stack',.23)]]
for mat, filename in ((decals,'placards.png'), (lcd,'telemetry.png')):
    tree = mat.node_tree
    bs = tree.nodes.get('Principled BSDF')
    tex = tree.nodes.new('ShaderNodeTexImage')
    tex.location = (-400,350)
    tex.image = bpy.data.images.load(str(assets / filename),check_existing=True)
    tex.image.pack()
    tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
    if mat == lcd:
        tree.links.new(tex.outputs[0],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value = 3.5

# Woven bags scatter grazing light. Scuffs interrupt the polished work surfaces.
for m in (fabric,linen,nylon,liner,sage,tape):
    tree=m.node_tree
    bs=tree.nodes['Principled BSDF']
    bs.inputs['Sheen Weight'].default_value=.224
    warp=tree.nodes.new('ShaderNodeTexNoise')
    warp.location=(-818,-513)
    warp.inputs["Scale"].default_value=41
    warp.inputs["Detail"].default_value=4
    warp.inputs["Roughness"].default_value=.694
    tree.links.new(next(n for n in tree.nodes if n.type=='TEX_COORD').outputs['Object'],warp.inputs[0])
    bump=tree.nodes.new('ShaderNodeBump')
    bump.location=(-237,-268)
    bump.inputs["Distance"].default_value=.00158
    bump.inputs["Strength"].default_value=.64
    tree.links.new(warp.outputs[0],bump.inputs['Height'])
    tree.links.new(bs.inputs["Normal"].links[0].from_socket,bump.inputs["Normal"])
    tree.links.new(bump.outputs[0],bs.inputs["Normal"])

for m in (alu,steel,teal,ivory,trim,porcelain,orange,oxide,brass):
    tree=m.node_tree
    bs=tree.nodes["Principled BSDF"]
    tex=next(n for n in tree.nodes if n.type=='TEX_COORD')
    stretch=tree.nodes.new('ShaderNodeVectorMath')
    stretch.location=(-931,-556)
    stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(37,1,44)
    tree.links.new(tex.outputs["Object"],stretch.inputs[0])
    lines=tree.nodes.new("ShaderNodeTexNoise")
    lines.location=(-723,-538)
    lines.inputs['Scale'].default_value=17
    lines.inputs['Detail'].default_value=2
    tree.links.new(stretch.outputs[0],lines.inputs['Vector'])
    gloss=tree.nodes.new("ShaderNodeMapRange")
    gloss.location=(-372,-462)
    base=bs.inputs["Roughness"].default_value
    gloss.inputs["From Min"].default_value=.228
    gloss.inputs["From Max"].default_value=.721
    gloss.inputs["To Min"].default_value=base*.43
    gloss.inputs["To Max"].default_value=base*1.43
    tree.links.new(lines.outputs[0],gloss.inputs['Value'])
    tree.links.new(gloss.outputs[0],bs.inputs['Roughness'])

# Carry the physical sole pattern over every stair nosing and floor joint.
tread_plate=material('Serrated aluminium tread',(.37,.382,.391),.79,.43,.36)
soil=bpy.data.images.load(str(assets/'sole_transfer.png'))
soil.colorspace_settings.name='Non-Color'
soil.pack()
for floor in (deck,used,tread_plate):
    tree=floor.node_tree
    bs=tree.nodes.get('Principled BSDF')
    surface=bs.inputs['Base Color'].links[0].from_socket
    geom=tree.nodes.new('ShaderNodeNewGeometry')
    geom.location=(-1120,-550)
    address=tree.nodes.new('ShaderNodeVectorMath')
    address.operation='MULTIPLY_ADD'
    address.location=(-892,-550)
    address.inputs[1].default_value=(1/1.92,1/42,0)
    address.inputs[2].default_value=(.5,0,0)
    tree.links.new(geom.outputs['Position'],address.inputs[0])
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=soil
    tex.extension='CLIP'
    tex.location=(-642,-570)
    tree.links.new(address.outputs[0],tex.inputs[0])
    mix=tree.nodes.new('ShaderNodeMixRGB')
    mix.location=(-236,290)
    mix.inputs[2].default_value=(.031,.03,.027,1)
    tree.links.new(tex.outputs[0],mix.inputs[0])
    tree.links.new(surface,mix.inputs[1])
    tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
    rough=tree.nodes.new('ShaderNodeMapRange')
    rough.location=(-221,-252)
    rough.inputs['To Min'].default_value=bs.inputs['Roughness'].default_value
    rough.inputs['To Max'].default_value=.92
    tree.links.new(tex.outputs[0],rough.inputs['Value'])
    tree.links.new(rough.outputs[0],bs.inputs['Roughness'])

# A tiled physical wear field. The same scratch breaks the gloss, exposes material
# underneath and cuts a groove. The clean fraction keeps its brushed finish.
handling=bpy.data.images.load(str(assets/'handling.png'))
handling.colorspace_settings.name='Non-Color'
handling.pack()

# The matte anti-glare layer is a reflector on top of the coloured display.
# A contact changes the sheen of the glass without painting over the readout.
tree=lcd.node_tree
surface=tree.nodes['Principled BSDF']
surface.inputs["Specular IOR Level"].default_value=.286
texpos=tree.nodes.new("ShaderNodeTexCoord")
texpos.location=(-1080,-407)
fingerprints=tree.nodes.new('ShaderNodeTexImage')
fingerprints.location=(-822,-411)
fingerprints.image=handling
fingerprints.projection='BOX'
fingerprints.projection_blend=.23
tree.links.new(texpos.outputs['Object'],fingerprints.inputs[0])
film=tree.nodes.new("ShaderNodeSeparateColor")
film.location=(-477,-392)
tree.links.new(fingerprints.outputs['Color'],film.inputs[0])
sheen=tree.nodes.new('ShaderNodeMath')
sheen.operation="MULTIPLY_ADD"
sheen.location=(-236,-342)
sheen.inputs[1].default_value=.316
sheen.inputs[2].default_value=.208
tree.links.new(film.outputs[0],sheen.inputs[0])
tree.links.new(sheen.outputs[0],surface.inputs['Roughness'])

def handling_marks(mat, scale, dirt, abrade, tint):
    tree=mat.node_tree
    bs=tree.nodes['Principled BSDF']
    surface=bs.inputs['Base Color'].links[0].from_socket
    tex=next(n for n in tree.nodes if n.type=='TEX_COORD')
    address=tree.nodes.new('ShaderNodeVectorMath')
    address.operation='SCALE'
    address.inputs['Scale'].default_value=1/scale
    address.location=(-1130,-1020)
    tree.links.new(tex.outputs['Object'],address.inputs[0])
    stain=tree.nodes.new('ShaderNodeTexImage')
    stain.location=(-931,-1045)
    stain.image=handling
    stain.projection='BOX'
    stain.projection_blend=.18
    # Separate station housings come from different batches. Offset the
    # material sample in object coordinates so it stays put on moving gear.
    batch=tree.nodes.new('ShaderNodeObjectInfo')
    batch.location=(-1580,-1550)
    offset=tree.nodes.new('ShaderNodeVectorMath')
    offset.operation='ADD'
    offset.location=(-1100,-1370)
    tree.links.new(address.outputs[0],offset.inputs[0])
    tree.links.new(batch.outputs['Random'],offset.inputs[1])
    tree.links.new(offset.outputs[0],stain.inputs[0])
    split=tree.nodes.new('ShaderNodeSeparateColor')
    split.location=(-643,-1010)
    tree.links.new(stain.outputs[0],split.inputs[0])
    # Dirty fingertips reach a band on each deck. Only exposed high touch
    # surfaces receive the full transfer, leaving the fascia above cleaner.
    residue=split.outputs[0]
    if mat in (trim,ivory,porcelain,alu,steel,oxide,orange):
        pos=tree.nodes.new('ShaderNodeNewGeometry')
        pos.location=(-1660,-1900)
        height=tree.nodes.new('ShaderNodeSeparateXYZ')
        height.location=(-1440,-1850)
        tree.links.new(pos.outputs['Position'],height.inputs[0])
        hands=tree.nodes.new('ShaderNodeMath')
        hands.operation='PINGPONG'
        hands.inputs[1].default_value=2.46
        hands.location=(-1240,-1850)
        tree.links.new(height.outputs['Z'],hands.inputs[0])
        wear=tree.nodes.new('ShaderNodeMapRange')
        wear.location=(-1030,-1850)
        wear.interpolation_type='SMOOTHERSTEP'
        wear.inputs[1].default_value=1.43
        wear.inputs[2].default_value=2.27
        wear.inputs[3].default_value=.31
        wear.inputs[4].default_value=1.
        tree.links.new(hands.outputs[0],wear.inputs[0])
        transfer=tree.nodes.new('ShaderNodeMath')
        transfer.operation='MULTIPLY'
        transfer.location=(-621,-1720)
        tree.links.new(wear.outputs[0],transfer.inputs[0])
        tree.links.new(residue,transfer.inputs[1])
        residue=transfer.outputs[0]
    for i,weight,col in ((0,dirt,(.024,.021,.017)),(1,abrade,tint)):
        alpha=tree.nodes.new('ShaderNodeMath')
        alpha.location=(-458,-836-i*173)
        alpha.operation='MULTIPLY'
        alpha.inputs[1].default_value=weight
        alpha.use_clamp=True
        tree.links.new(split.outputs[1] if i else residue,alpha.inputs[0])
        mix=tree.nodes.new('ShaderNodeMixRGB')
        mix.location=(-258+i*212,534)
        tree.links.new(alpha.outputs[0],mix.inputs[0])
        tree.links.new(surface,mix.inputs[1])
        mix.inputs[2].default_value=(*col,1)
        surface=mix.outputs[0]
    tree.links.new(surface,bs.inputs['Base Color'])
    rough=tree.nodes.new('ShaderNodeMath')
    rough.location=(31,-425)
    rough.operation='MULTIPLY'
    rough.use_clamp=True
    tree.links.new(split.outputs[2],rough.inputs[0])
    if bs.inputs['Roughness'].is_linked:
        gain=tree.nodes.new('ShaderNodeMath')
        gain.location=(-159,-578)
        gain.operation='MULTIPLY'
        gain.inputs[1].default_value=1.82
        tree.links.new(bs.inputs['Roughness'].links[0].from_socket,gain.inputs[0])
        tree.links.new(gain.outputs[0],rough.inputs[1])
    else:
        rough.inputs[1].default_value=bs.inputs['Roughness'].default_value*1.93
    tree.links.new(rough.outputs[0],bs.inputs['Roughness'])
    bump=tree.nodes.new('ShaderNodeBump')
    bump.location=(48,-166)
    bump.invert=True
    bump.inputs['Distance'].default_value=.00018*scale
    bump.inputs['Strength'].default_value=min(.61,abrade)
    tree.links.new(split.outputs[1],bump.inputs['Height'])
    tree.links.new(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    tree.links.new(bump.outputs[0],bs.inputs['Normal'])
    bs.location=(299,166)

for m in (deck,used,tread_plate):
    handling_marks(m,1.89,1.12,.74,(.582,.588,.579))
for m in (trim,ivory,porcelain,orange,red):
    handling_marks(m,1.12,.54,.41,(.29,.28,.251))
for m,scale,smear,wear in [(alu,1.24,.28,.35),(steel,.676,.33,.31),(oxide,.425,.27,.47),(brass,.829,.34,.53)]:
    handling_marks(m,scale,smear,wear,(.62,.618,.601))
for m in (linen,fabric,nylon,sage):
    handling_marks(m,.764,.47,.21,(.52,.49,.45))
handling_marks(teal,.778,.97,.53,(.23,.365,.319))
handling_marks(black,.348,.48,.13,(.103,.115,.101))

# Keep independently movable assemblies. Batch small hardware inside each assembly.
class Part:
    def __init__(self, name):
        self.name = name
        self.verts, self.faces, self.ids, self.smooth, self.maps = [], [], [], [], []
        self.slots = {}

    def add(self, mat, points, faces, smooth=()):
        start = len(self.verts)
        self.verts.extend(points)
        slot = self.slots.setdefault(mat,len(self.slots))
        self.smooth.extend(len(self.faces)+i for i in smooth)
        self.faces.extend(tuple(start+i for i in face) for face in faces)
        self.ids.extend([slot]*len(faces))

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        for mat in self.slots:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index', self.ids)
        for i in self.smooth:
            mesh.polygons[i].use_smooth = True
        if self.maps:
            layer = mesh.uv_layers.new(name='Print').uv
            for idx, coords in self.maps:
                for i, uv in zip(mesh.polygons[idx].loop_indices,coords):
                    layer[i].vector = uv
        obj = bpy.data.objects.new('M03 | ' + self.name,mesh)
        section.objects.link(obj)
        coords = [*zip(*self.verts)]
        origin = Vector([(max(c)+min(c))*.5 for c in coords])
        mesh.transform(Matrix.Translation(-origin))
        obj.location = origin

@lru_cache(None)
def bevel_profile(size, radius):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm,size=1)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts[:])
    if radius:
        bmesh.ops.bevel(bm,geom=bm.edges[:],offset=radius,segments=3 if radius>=.022 else 2,affect='EDGES')
    bm.verts.index_update()
    result = tuple(tuple(v.co) for v in bm.verts), tuple(tuple(v.index for v in f.verts) for f in bm.faces)
    bm.free()
    return result

def box(m, p, size, r=0, rot=None):
    verts,faces = bevel_profile(size,r)
    if rot:
        R=Euler(rot).to_matrix()
        verts=(R@Vector(v) for v in verts)
    x,y,z=p
    g.add(m, ((x+a,y+b,z+c) for a,b,c in verts), faces)

def disc(m, p, axis, radius, depth, n=24, tip=None):
    a=Vector(axis).normalized()
    u = a.orthogonal().normalized()
    v = a.cross(u)
    dirs=[u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    points=[Vector(p)+a*t+d*r for t,r in ((-depth/2,radius),(depth/2,tip if tip!=None else radius)) for d in dirs]
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    faces += [tuple(reversed(range(n))),tuple(range(n,2*n))]
    g.add(m,points,faces,range(n) if n>8 else ())

def rod(m, a, b, r, n=12):
    p,q=Vector(a),Vector(b)
    disc(m,(p+q)/2,q-p,r,(q-p).length,n)

def ring(m, p, axis, inner, outer, depth, n=64, start=0, span=tau):
    a = Vector(axis).normalized()
    u = Y if abs(a.x)>.999 else X
    v = a.cross(u).normalized()
    u = v.cross(a)
    points,faces,sm=[],[],[]
    count=n if span==tau else n+1
    for i in range(count):
        theta = start+span*i/n
        d = u*cos(theta)+v*sin(theta)
        for radius,t in ((inner,-1),(outer,-1),(outer,1),(inner,1)):
            points.append(Vector(p)+radius*d+t*depth/2*a)
    for i in range(n):
        j = (i+1)%count
        sm.extend([len(faces)+1,len(faces)+3])
        for k in range(4):
            h=(k+1)%4
            faces.append((4*i+k,4*j+k,4*j+h,4*i+h))
    if span!=tau:
        faces.extend([(0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)])
    g.add(m,points,faces,sm)

def sleeve_path(guides,steps):
    # Catmull-Rom centreline shared by the sleeve and its couplings.
    v = [Vector(p) for p in guides]
    v = [v[0],*v,v[-1]]
    path = []
    for a,b,c,d in zip(v,v[1:],v[2:],v[3:]):
        for i in range(steps):
            t = i/steps
            path.append(b + .5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*b-a-3*c+d))))
    path.append(v[-1])
    return path

def cable(m, guides, r, n=8, steps=5):
    path=sleeve_path(guides,steps)
    pts,faces=[],[]
    u = (path[1]-path[0]).orthogonal().normalized()
    for i,p in enumerate(path):
        axis = (path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        w = axis.cross(u).normalized()
        u = w.cross(axis)
        for k in range(n):
            pts.append(p+r*(u*cos(k*tau/n)+w*sin(k*tau/n)))
            if i:
                a = (i-1)*n+k
                b = (i-1)*n+(k+1)%n
                faces.append((a,b,b+n,a+n))
    g.add(m,pts,faces,range(len(faces)))

def sticker(name,p,normal,width,height=None,tilt=0):
    x,y,w,h = graphics[name]
    m = lcd if name.startswith('lcd') else decals
    if height is None:
        height=width*(.39 if name.startswith('id') else 1.35 if name.startswith('list') else .26)
    a=Vector(normal).normalized()
    u = X if abs(a.z)>.999 else Z.cross(a).normalized()
    u = Matrix.Rotation(tilt,3,a)@u
    v = a.cross(u)
    corners = ((0,0),(1,0),(1,1),(0,1))
    g.maps.append((len(g.faces),[(x+i*w,1-y-(1-j)*h) for i,j in corners]))
    g.add(m,[Vector(p)+width*(i-.5)*u+height*(j-.5)*v for i,j in corners],[(0,1,2,3)])

def panel_light(p,size,power,color=(.91,.95,1.0),direction=(0,0,-1)):
    data = bpy.data.lights.new('M03 | Luminaire','AREA')
    data.shape = 'RECTANGLE'
    data.size, data.size_y = size
    data.energy = power
    data.color = color
    obj = bpy.data.objects.new('M03 | Task lighting',data)
    section.objects.link(obj)
    obj.location = p
    obj.rotation_euler = Vector(direction).to_track_quat('-Z','Y').to_euler()


section=zones['Linings and deck']
for y0,y1,n in ((.12,3.88,2),(4.16,12.95,5),(13.05,22.95,5),(23.05,30.95,4),(31.05,37.84,4),(38.12,41.88,2)):
    pitch=(y1-y0)/n
    lock = y0<4 or y0>38
    for j in range(n):
        y=y0+pitch*(j+.5)
        g=Part('Pressure lining   %05.2f'%y)
        ring(alu if lock else liner, (0,y,2.65),-Y,2.323,2.354,pitch,96)
        ring(alu,(0,y-pitch/2,2.65),-Y,2.24,2.35,.069,96)
        ring(oxide,(0,y-pitch/2,2.65),-Y,2.235,2.245,.032,96)
        box(oxide,(0,y,.908),(2.94,pitch,.058))
        for s in (-1,1):
            box(deck,(s*1.179,y,.967),(.789,pitch-.014,.066),.006)
            box(alu,(s*.757,y,.963),(.047,pitch,.073),.005)
            box(black,(s*.757,y,1),(.009,pitch,.002))
            for t in (-1,1):
                for h in (-.26,.26):
                    disc(steel,(s*1.172+h,y+t*(pitch/2-.062),1),Z,.017,.005,8)
        if lock:
            for k in range(36):
                box(used,(0,y+pitch*((k+.5)/36-.5),.97),(1.46,.033,.06),.003)
            for k in range(-6,7):
                box(oxide,(k*.109,y,.955),(.012,pitch,.045))
        else:
            for side in (-1,1):
                yy=y+side*pitch*.25
                box(deck,(0,yy,.97),(1.449,pitch/2-.014,.06),.007)
                for s in (-1,1):
                    box(oxide,(s*.625,yy,1),(.071,.155,.004),.001)
                    box(alu,(s*.625,yy,1.002),(.03,.14,.006),.001)
                if j%2==0:
                    sticker('id'+str((j+int(y))%27),(.50,yy-.31,1.001),Z,.117)
        # Removable plenum lids. Two rows of recessed lamps, staggered service panels.
        box(trim if y<31 else oxide,(0,y,4.18),(2.98,pitch-.012,.07),.009)
        box(alu,(0,y-pitch/2,4.086),(3.19,.064,.104),.008)
        for s in (-1,1):
            x=.891*s
            on = s<0 if 23<y<31 else s>0 if 13<y<22 else not ((y>9 and (j+int(s))%3==0 and s<0) or (s>0 and 32<y<35))
            warm = lock or 23<y<31 or (s<0 and 5.7<y<10)
            if 4.16<=y<19:
                on = (s<0 and (y<6.8 or 10<y<12.9 or y>16)) or (s>0 and 6.8<y<10)
                warm = s<0 and y<12.9
            box(oxide,(x,y,4.092),(.403,pitch-.196,.112),.015)
            box(alu,(x,y,4.033),(.375,pitch-.248,.033),.007)
            if not on and 4.16<=y<19:
                box(trim,(x,y,4.016),(.317,pitch-.32,.036),.012)
                if (j+s)%2:
                    for k in range(17):
                        box(oxide,(x,y+(k-8)*.058,3.983),(.268,.021,.026),.005)
                else:
                    for k in range(3):
                        p=Vector((x+(k-1)*.082,y-.547,3.965))
                        disc(oxide,p,Z,.032,.091,16)
                        cable([black,ivory,black][k],[p,p+.068*Y-.132*Z,p+.509*Y-Z*(.218+.06*k),
                              p+.816*Y-.247*Z,p+1.142*Y-.164*Z,p+1.23*Y],.017)
                    sticker('id'+str(int(y)),(x,y-.261,3.996),-Z,.179)
            else:
                box((lamp_warm if warm else lamp_white) if on else ivory,(x,y,4.01),(.317,pitch-.32,.036),.012)
            for t in (-1,1):
                box(alu,(x,y+t*(pitch/2-.165),4.015),(.367,.049,.066),.005)
                disc(black,(x+.13*s,y+t*(pitch/2-.165),3.978),Z,.01,.012,8)
            if on:
                panel_light((x,y,3.974),(.30,pitch-.33),(34 if warm else 32)*(1+.096*sin(y*1.673+s)),
                            (1.0,.746,.455) if warm else (.764,.862,1))
            # Shoulder-width guide rails with insulating end stops
            x=1.292*s
            p1,p2=y-pitch*.416,y+pitch*.416
            rod(orange if j%3==0 else alu,(x,p1,3.786),(x,p2,3.786),.028)
            for h in (p1,p2):
                rod(alu,(x,h,3.786),(x,h,4.15),.023)
                disc(oxide,(x,h,3.786),Y,.042,.058,12)
                box(trim,(x,h,4.1),(.12,.125,.09),.008)
        g.finish()
    g=Part('Power and coolant trunk   %05.2f'%y0)
    for k,(m,r) in enumerate(((ivory,.076),(alu,.036),(black,.018),(ivory,.019),(blue,.019),
                              (black,.031),(steel,.024),(alu,.082),(ivory,.05))):
        x=(-.424,-.29,-.205,-.153,-.099,-.02,.075,.218,.405)[k]
        z=4.045-r
        rod(m,(x,y0,z),(x,y1,z),r,20)
        for j in range(n):
            yy=y0+pitch*(j+.16)
            disc(oxide if k%2==0 else trim,(x,yy,z),Y,r+.007,.056,16)
            if k in (0,7):
                disc([blue,red][k%2],(x,yy+.073,z),Y,r+.004,.044,16)
                disc(alu,(x,yy+.125,z),Y,r+.009,.027,16)
    for j in range(n):
        y=y0+pitch*(j+.16)
        box(alu,(0,y,3.859),(1.107,.07,.042),.005)
        for s in (-1,1):
            box(alu,(s*.52,y,3.98),(.039,.069,.25),.005)
        for k,m in enumerate((black,ivory,black)):
            s = (-1)**j
            h=y+.13*k
            cable(m,[(s*.02,h,4.02),(s*.39,h+.09,3.91),(s*.62,h+.23,3.99),
                     (s*.627,h+.5,4.055),(s*.62,h+.804,4.1),(s*.641,h+.88,4.16)],.013)
    g.finish()


for y,title in ((13,'SAMPLE LAB'),(23,'OPERATIONS'),(31,'UTILITIES')):
    g=Part('Truss   /   '+title)
    ring(alu,(0,y,2.65),-Y,2.14,2.355,.11,96)
    box(trim,(0,y,3.766),(3.47,.108,.24),.012)
    box(alu,(0,y,3.642),(3.28,.115,.036),.006)
    for s in (-1,1):
        box(alu,(s*1.436,y,2.314),(.114,.127,2.68),.011)
        box(oxide,(s*1.432,y,2.288),(.118,.136,1.52),.01)
        rod(orange,(s*1.25,y,1.827),(s*1.25,y,2.715),.026,16)
        for z in (1.827,2.715):
            rod(alu,(s*1.25,y,z),(s*1.43,y,z),.024)
            disc(steel,(s*1.25,y,z),Z,.033,.046,16)
        sticker(title,(0,y+.055*s,3.765),s*Y,.856,.189)
        box(alu,(s*1.08,y,3.782),(.263,.139,.142),.015)
        for i in (-1,1):
            disc(black,(s*1.08,y+.078*i,3.775),Y,.05,.025,24)
            disc(blue,(s*1.08,y+.092*i,3.775),Y,.038,.009,24)
            disc(ok,(s*1.155,y+.073*i,3.788),Y,.007,.017,12)
    # Raised seals and equipment bump rails divide the pressure train into work cells.
    if y in (13,31):
        offset=.117 if y==13 else -.091
        ctr=Vector((offset,y,2.53))
        for r0,r1,m,d in [(1.356,1.677,trim,.113),(1.32,1.377,steel,.168),(1.379,1.411,black,.182),(1.427,1.514,alu,.148)]:
            ring(m,ctr,Y,r0,r1,d,64)
        for k in range(28):
            a=k*tau/28
            p=ctr+1.468*(X*cos(a)+Z*sin(a))
            disc(oxide,p,Y,.023,.164,6)
        for k in [-1,1]:
            box(oxide,(0,y,1.061),(1.68,.462,.118),.024)
            box(yellow,(0,y+.211*k,1.126),(1.61,.035,.009))
            box(orange,(offset+1.325*k,y,2.54),(.054,.209,.616),.024)
    if y==23:
        for h in [-1,1]:
            rod(alu,(h*1.42,y,2.93),(h*.57,y,3.675),.111,8)
            rod(oxide,(h*1.319,y,2.93),(h*.469,y,3.675),.044,8)
            box(lamp_warm,(h*.825,y,3.526),(.348,.136,.062),.018)

    box(deck,(0,y,.967),(3.135,.115,.066),.002)
    g.finish()

section=zones['EVA airlocks']
for y,s,name in [(0,1,'AIRLOCK  A'),(4,-1,'AIRLOCK  A'),(38,1,'AIRLOCK  B'),(42,-1,'AIRLOCK  B')]:
    inner = y in (4,38)
    g=Part(('Internal seal   ' if inner else 'Outer seal   ')+name)
    if inner:
        ring(trim,(0,y,2.65),-Y,1.203,2.375,.217,128)
    for t in ((s,-s) if inner else (s,)):
        d=y+t*(.109 if inner else 0)
        for m,r0,r1,depth in ((alu,1.2,1.51,.046),(steel,1.21,1.42,.059),(black,1.232,1.261,.070),
                               (black,1.313,1.336,.067),(alu,1.349,1.398,.066)):
            ring(m,(0,d+t*.5*depth,2.65),-Y,r0,r1,depth,112)
        for i in range(36):
            a=i*tau/36
            v=Vector((0,d,2.65))+1.454*(cos(a)*X+sin(a)*Z)
            disc(oxide,v+.051*t*Y,Y,.026,.023,6)
            disc(steel,v+.068*t*Y,Y,.016,.011,12)
        title=name if inner and t!=s else ('WORKSHOP' if inner and y==4 else 'UTILITIES' if inner else name)
        sticker(title,(0,d+.016*t,4.383),Y*t,.891,.212)
        box(ivory,(0,d+.007*t,4.383),(.938,.016,.245),.006)
        for x in (-1.715,1.715):
            if inner and t==-s and x*s>0:
                continue
            box(oxide,(x,d+.062*t,2.66),(.344,.128,.67),.025)
            sticker('VENTED',(x,d+.13*t,2.884),t*Y,.287)
            page='lcd7' if x>0 else ('lcd0' if y<20 else 'lcd1')
            sticker(page,(x,d+.13*t,2.728),t*Y,.298,.176)
            for j,m in enumerate((red,black,hold)):
                disc(alu,(x+.091*(j-1),d+.137*t,2.51),Y,.037,.021,20)
                disc(m,(x+.091*(j-1),d+.16*t,2.51),Y,.028,.031,20)
            sticker('MANUAL',(x,d+.131*t,2.39),t*Y,.198)
            cable(black,[(x,d+.07*t,2.34),(x,d+.115*t,2.24),(x+.124,d+.121*t,2.081),
                         (x+.204,d+.111*t,2.187),(x+.203,d,2.231)],.019)
        # Land the tread above the circular sill. At the tangent the usable width vanishes.
        for k,z in enumerate((1.59,1.393,1.196)):
            yy=d+t*(.176+.322*k)
            w=1.05+.126*k
            box(tread_plate,(0,yy,z-.029),(w,.325,.058),.006)
            for j in range(-3,4):
                box(used,(0,yy+.036*j,z+.001),(w-.068,.025,.003))
            box(yellow,(0,yy+.143*t,z+.002),(w-.008,.032,.004))
            for h in (-1,1):
                box(oxide,(h*(w*.5-.06),yy,z-.124),(.061,.321,.19),.007)
                disc(steel,(h*(w*.5-.06),yy+.128*t,z+.005),Z,.011,.009,8)
        for h in (-1,1):
            x=h*.976
            rod(orange,(x,d+t*.22,2.421),(x,d+t*.983,2.04),.029)
            rod(alu,(x,d+t*.22,2.421),(h*1.234,d+.078*t,2.421),.031)
            disc(oxide,(h*1.234,d+.051*t,2.421),Y,.062,.096,20)
            disc(alu,(x,d+t*.22,2.421),Y,.034,.059,16)
            rod(alu,(x,d+t*.983,2.04),(x,d+t*.983,1),.026)
            disc(alu,(x,d+t*.983,1.031),Z,.072,.067,16)
            disc(black,(x,d+t*.983,2.038),Z,.036,.059,16)
    if inner:
        box(tread_plate,(0,y,1.563),(1.05,.248,.054),.005)
    g.finish()
    if inner:
        g=Part('Hinged pressure plug   '+name)
        c=Vector((1.34*s,y-1.432*s,2.65))
        a=-X*s
        disc(ivory,c,X,1.248,.132,112)
        ring(alu,c,X,1.170,1.283,.164,112)
        ring(black,c+.088*a,X,1.20,1.225,.022,112)
        for i in range(12):
            theta=i*tau/12
            v=c+1.109*(cos(theta)*Y+sin(theta)*Z)
            box(steel,v+.103*a,(.089,.198,.089),.009,(theta,0,0))
            disc(oxide,v+.151*a,X,.031,.021,6)
            rod(alu,c+.111*a,v+.111*a,.019)
        disc(trim,c+.122*a,X,.275,.089,56)
        disc(alu,c+.177*a,X,.177,.054,48)
        ring(red,c+.239*a,X,.229,.269,.04,52)
        for k in range(3):
            t=k*tau/3
            rod(steel,c+.229*a,c+.229*a+.24*(cos(t)*Y+sin(t)*Z),.019)
        disc(oxide,c+.222*a,X,.077,.062,8)
        sticker('HATCH HOLD',c+.079*a+.671*Z,a,.424)
        for h in (-1,1):
            p=Vector((s*1.371,y-.193*s,2.65+h*.486))
            disc(oxide,p,Z,.116,.287,20)
            disc(alu,p,Z,.069,.342,20)
            box(alu,p+Y*s*.09,(.257,.142,.193),.025)
        g.finish()


def screen(s,x,y,z,w,page,yaw=.28):
    c=Vector((s*x,y,z))
    normal=-s*cos(yaw)*X-sin(yaw)*Y
    side=Z.cross(normal)
    rot=(0,0,s*yaw)
    h=w*.585
    rod(oxide,c-.045*normal,((1.619 if w==.994 else 1.93)*s,y,z),.036)
    box(oxide,c-.076*normal,(.089,.171,.164),.016,rot)
    disc(alu,c-.119*normal,Z,.042,.187,16)
    if w==.994:
        box(oxide,(1.624,y,z),(.134,.694,.114),.019)
    box(graphite,c,(.073,w+.076,h+.096),.016,rot)
    box(black,c+.036*normal,(.011,w+.028,h+.029),.004,rot)
    sticker('lcd'+str(page),c+.042*normal,normal,w,h)
    for k in range(4):
        p=c+.039*normal+(.41*w-.029*k)*side-(h*.5+.029)*Z
        box(ok if k==0 else trim,p,(.008,.018,.007),.002,rot)
    cable(black,[c-.04*normal,c-.155*normal-.061*Z,c-.14*normal-.31*Z,
                 c-.26*normal-.421*Z,(s*1.95,y+.197,z-.475)],.012)

def handle(s,x,y,z,w,m=oxide):
    for h in (-1,1):
        rod(steel,(s*x,y+h*w/2,z),(s*(x-.056),y+h*w/2,z),.012)
    rod(m,(s*(x-.056),y-w/2-.01,z),(s*(x-.056),y+w/2+.01,z),.016)

def drawer(s,x,y,z,w,h,serial,m=ivory):
    box(m,(s*(x+.046),y,z),(.092,w,h),.012)
    for u in (-1,1):
        box(oxide,(s*(x-.003),y+u*(w/2-.055),z),(.009,.054,.096),.003)
        disc(alu,(s*(x-.014),y+u*(w/2-.055),z),X,.019,.017,12)
        box(black,(s*(x-.024),y+u*(w/2-.055),z),(.003,.019,.005))
    handle(s,x,y+.12,z,.151,alu)
    sticker('id'+str(serial%27),(s*(x-.001),y-w*.247,z),-s*X,min(.216,w*.267))

def locker(s,x,y,z,w,h,title,serial):
    box(porcelain if serial%2 else ivory,(s*(x+.04),y,z),(.08,w,h),.015)
    box(oxide,(s*(x-.004),y+.257*w,z),(.015,.063,h*.59),.006)
    rod(alu,(s*(x-.041),y+.257*w,z-h*.21),(s*(x-.041),y+.257*w,z+h*.21),.018)
    for k in (-1,1):
        v=(s*(x-.016),y+.257*w,z+k*h*.20)
        box(oxide,v,(.067,.075,.047),.007)
        box(alu,(s*(x-.016),y-w*.47,z+h*.316*k),(.045,.054,.086),.006)
    sticker(title,(s*(x-.001),y-.076*w,z+.176*h),-s*X,min(.288,.42*w))
    sticker('id'+str(serial%27),(s*(x-.001),y-.166*w,z-.22*h),-s*X,.145)

def vent(s,x,y,z,w,h,rows):
    box(oxide,(s*x,y,z),(.019,w,h),.007)
    for i in range(rows):
        box(trim,(s*(x-.013),y,z+(.5-(i+.5)/rows)*h),(.024,w-.034,h*.47/rows),0,(0,.34*s,0))

def rack(s,x,y,z,w,h,serial):
    box(graphite,(s*(x+.164),y,z),(.33,w,h),.014)
    for k in (-1,1):
        box(alu,(s*(x-.02),y+k*(w/2-.019),z),(.042,.031,h),.004)
        for j in range(6):
            disc(oxide,(s*(x-.046),y+k*(w/2-.019),z+((j+.5)/6-.5)*h),X,.009,.014,8)
    n=max(2,int(h/.195))
    for i in range(n):
        zz=z+((i+.5)/n-.5)*h
        mm=[oxide,trim,graphite,alu][(serial+i)%4]
        box(mm,(s*(x-.021),y,zz),(.04,w-.095,h/n-.012),.005)
        handle(s,x-.043,y+.25*w,zz,.17)
        sticker('id'+str((serial+i)%27),(s*(x-.043),y-.28*w,zz),-s*X,.157)
        if i%2:
            vent(s,x-.048,y,zz,.224,.12,6)
        else:
            for k in range(4):
                yy=y+(k-1.5)*.052
                disc(black,(s*(x-.052),yy,zz),X,.019,.022,12)
                disc((hold if k==1 else ok) if (serial+i+k)%3 else graphite,
                     (s*(x-.065),yy,zz),X,.009,.01,12)
    if serial%3==0:
        for k,m in enumerate((ivory,black,blue)):
            yy=y+w*.43-.039*k
            v=Vector((s*(x-.113),yy,z+h*.364))
            disc(alu,v+.05*s*X,X,.018,.114,8)
            cable(m,[v,v-.086*s*X,v-(.115+.022*k)*s*X-.192*Z,
                     v-.071*s*X-.236*Y-.572*h*Z,v-.1*Y-.67*h*Z,v+.084*s*X-.1*Y-.69*h*Z],.011)

def webbing(m,path,cross):
    # Folded webbing has two woven edges and a slight crown between them.
    vertices,faces=[],[]
    for i,(p,e) in enumerate(zip(path,cross)):
        tangent=path[min(i+1,len(path)-1)]-path[max(0,i-1)]
        n=tangent.cross(e).normalized()
        vertices.extend((p-e,p+n*.003,p+e))
        if i:
            a=3*i-3
            faces.extend([(a,a+3,a+4,a+1),(a+1,a+4,a+5,a+2)])
    g.add(m,vertices,faces,range(len(faces)))

def bag(s,x,y,z,w,h,serial,depth=.373,above=0,cover=None):
    # A soft sewn transfer bag. Let the shell, zipper, cinches and pocket share the
    # same tension field so that the contents distort all four at the same points.
    r=Random(round(702*y+133*z+900*x)+serial*187)
    main=cover or r.choice((linen,linen,liner,fabric,linen,linen,nylon))
    binding=r.choice((liner,linen,trim,sage,nylon)) if main!=nylon else linen
    web=r.choice((linen,sage,nylon,linen,sage,liner))
    c=Vector((x*s,y,z))
    n=-s*X
    phase=r.uniform(0,tau)
    skew=r.uniform(-.047,.047)
    slope=r.uniform(-.069,.069)
    load=r.uniform(.057,.119)
    cinch=r.uniform(.46,.69)
    diagonal=r.uniform(-.148,.148) if serial%3 else .198
    sag=r.uniform(.016,.094)
    # Zip loads run from the rolled rim into the webbing. The contents push
    # on the spaces between the bands, with a flat heel where the bag sits.
    firmness=1/(1+.32*above)
    fullness=.92+.15*cos(phase)
    def panel(u,v):
        du=abs(u-v*diagonal)-cinch
        belt=exp(-(du/.112)**2)
        shoulder=exp(-((abs(du)-.157)/.075)**2)
        foot=max(0,-v)**3
        crown=max(0,v)**2
        rim=(1+u**8*v**8)**(-.114)
        core=max(0,(1-u*u)*(1-v*v))
        slack=sin(8.1*u+phase+2*v)+.63*sin(9.2*v-3*u+phase)
        bulge=fullness*load*(.22+.78*core**.53)+.006*slack
        # A few darts pinch the cloth only near a loaded corner or strap.
        run=v+.39*sin(3.9*u+phase)+.26*du
        dart=sin(18*run+phase)+.49*sin(36*run+phase)
        wrinkle=.006*dart*exp(-((abs(du)-.19)/.179)**2)
        wrinkle+=.0054*sin(24*u-13*v+phase)*(u**6+v**8)
        wrinkle+=.0062*sin(4*v+3.4*u+phase)*v**4
        bulge+=firmness*wrinkle+.009*shoulder
        bulge=bulge*(1-.76*belt)-.015*(u**8+v**8)
        py=.482*w*(u*rim+.013*sin(6*v+phase)*u**2+skew*v)
        pz=.495*h*(v*rim*(1-.037*belt)-sag*firmness*(1-u*u)*crown)
        pz+=h*(1-foot)*(.37*slope*u+.009*cos(7*u+phase))
        return c+Y*py+Z*pz+n*bulge
    vertices,faces=[],[]
    nx,nz=(60,42) if w>.78 or depth>.42 else (40,28)
    for j in range(nz+1):
        for i in range(nx+1):
            vertices.append(panel(2*i/nx-1,2*j/nz-1))
            if i*j:
                k=j*(nx+1)+i
                q=(k-nx-2,k-nx-1,k,k-1)
                faces.append(q if s<0 else q[::-1])
    g.add(main,vertices,faces,range(len(faces)))
    edge=[*range(nx),*(nx+j*(nx+1) for j in range(nz)),
          *(nz*(nx+1)+i for i in range(nx,0,-1)),*(j*(nx+1) for j in range(nz,0,-1))]
    path=[vertices[k] for k in edge]
    sides=[(p-c)-n*(p-c).dot(n) for p in path]
    count=len(path)
    quads=[(i,(i+1)%count,(i+1)%count+count,count+i) for i in range(count)]
    if s<0:
        quads=[q[::-1] for q in quads]
    for where,width,mat in ((.024,1.002,main),(.059,1.019,main),(.078,1.025,binding),
                            (.094,1.024,black),(.113,1.023,binding),(.167,1.013,main)):
        seam=[c+d*width-n*(where*depth) for d in sides]
        g.add(mat,path+seam,quads,range(count))
        if where==.078:
            # A sewn welt goes continuously round the lip of the zip.
            cable(binding,seam+seam[:1],.0047,6,1)
            if serial%3:
                p=seam[nx+nz+nx//3]
                box(oxide,p+.003*Z,(.021,.039,.009),.003)
                webbing(web,[p,p+.063*Y+.011*Z,p+.111*Y+.007*Z],[X*.007]*3)
        path=seam
    # A folded gusset, including the visible sides and top instead of a
    # straight extrusion. The deepest pinch is along the actual strap run.
    cloth=path[:]
    faces=[]
    for j in range(1,17):
        t=j/16
        seam=[]
        for i,d in enumerate(sides):
            u=d.y/(.48*w)
            v=d.z/(.48*h)
            a=atan2(v,u)
            crease=.008*sin(34*t+2.7*a+phase)+.0042*sin(14*t+7*a-phase)
            seam_load=exp(-((abs(u-diagonal)-cinch)/.136)**2)
            dy=(.017+.015*above+crease)*u
            dz=(.019-.041*seam_load+firmness*crease)*max(0,v)**3
            softness=sin(pi*t)**.72
            p=c+d*(1.013-.134*t**9)-n*(depth*(.167+t*.833))
            p+=softness*(Y*dy+Z*dz)
            seam.append(p)
        offset=(j-1)*count
        faces.extend(tuple(offset+v for v in f) for f in quads)
        cloth.extend(seam)
    g.add(main,cloth,faces,range(len(faces)))
    g.add(main,seam,[tuple(range(count)) if s>0 else tuple(reversed(range(count)))])
    # Two web cinches, with the lower ends left loose after compression.
    for a in (-1,1):
        strap=[]
        hv=r.uniform(-.43,.27)
        band=r.uniform(.014,.026)
        for i in range(39):
            v=i/19.0-1
            strap.append(panel(a*cinch+diagonal*v,v)+n*.0058)
        # Roll the web over the top gusset with finite curvature. The
        # short return slips under the rim binding behind the package.
        crest=strap[-1]
        for i in range(1,7):
            angle=i*pi/12
            strap.append(crest+.022*Z*sin(angle)-.022*n*(1-cos(angle)))
        strap.extend([crest-n*depth*.36+Z*.017,crest-n*depth*.79+Z*.009,
                      crest-n*depth*.91-Z*.002,crest-n*depth*.95-Z*.034])
        webbing(web,strap,[Y*band]*len(strap))
        q=panel(a*cinch+diagonal*hv,hv)+n*.014
        box(alu if serial%3 else oxide,q,(.014,band*2+.021,.043),.002)
        box(web,q+n*.009,(.009,2*band,.027))
        rod(steel,q+n*.012-Y*band,q+n*.012+Y*band,.0035,6)
        if a>0 or serial%3:
            slip=[q+Z*.008,q+n*.018-Z*.016,q+n*.039-Y*.013-Z*.066,q+n*.026-Y*.031-Z*r.uniform(.078,.125)]
            webbing(web,slip,[Y*band,Y*band,Y*band+Z*.006,Y*(band-.005)+n*.011])
    if serial%4!=1:
        # Box-stitched carry loop with a flattened grip and off-axis twist.
        path,cross=[],[]
        for i in range(13):
            u=i/6-1
            loose=(1-u*u)**.55
            path.append(panel(.394*u,-.3)+n*(.018+.079*loose)-Z*.042*loose)
            cross.append(Z*.017+n*.012*u)
        webbing(binding,path,cross)
    # Slouching sewn sleeve with a stiff document window. A few hold actual markers.
    offset=r.uniform(-.114,.113)
    half=min(.109,w*.176)
    rise=r.uniform(.086,.145)
    q=panel(offset,.326)
    q.x=(x-fullness*load-.013)*s
    corners=[]
    for j in range(3):
        for i in range(7):
            u=i/3-1
            p=q+u*Y*half+Z*((j-1)*rise*.5+.008*sin(4*u+phase))
            p+=n*(.016*j*(1-u*u)-.045*(u**4+(j==0)))
            corners.append(p)
    faces=[(k,k+1,k+8,k+7) for j in range(2) for k in range(j*7,j*7+6)]
    g.add(liner if serial%3 else sage,corners,faces,range(len(faces)))
    box(trim if main==nylon else linen,q+.022*n,(.012,half*1.77,.071))
    sticker('id'+str(serial%27),q+.029*n,n,half*1.55,tilt=r.uniform(-.087,.085))
    if serial%5==1:
        for i,mat in enumerate((black,blue,red)):
            a0=q+(i-1)*.023*Y
            axis=Z+.166*(i-1)*Y
            disc(ivory,a0+axis*.052,axis,.009,.113,8)
            disc(mat,a0+axis*.114,axis,.01,.035,8)
    if serial%5==0:
        pos=q+.059*Z
        box(tape,pos,(.009,.144,.058),0,(.113,0,0))
        sticker('SPARES',pos+n*.006,n,.12,tilt=.113*s)


def bay(s,y,w,title):
    # Wall struts follow the floor and connect to the upper equipment track.
    box(oxide,(1.89*s,y,2.633),(.178,w,2.315),.015)
    for t in (-1,1):
        yy=y+(w/2-.034)*t
        box(alu,(1.516*s,yy,2.426),(.079,.057,2.834),.006)
        box(trim,(1.711*s,yy,2.579),(.379,.053,2.379),.008)
        box(oxide,(1.469*s,yy,2.5),(.022,.022,2.63),.003)
        for z in (1.172,1.81,2.73,3.691):
            disc(steel,(s*1.463,yy,z),X,.017,.022,8)
    box(alu,(1.655*s,y,3.722),(.417,w,.084),.011)
    box(trim,(1.518*s,y,1.083),(.213,w,.155),.006)
    if title:
        box(trim,(s*1.619,y,3.46),(.32,w-.097,.413),.011)
        sticker(title,(s*1.457,y-.18*w,3.503),-s*X,.418)
        vent(s,1.449,y+.23*w,3.453,min(.426,.37*w),.201,8)

def bench(s,y,w,serial):
    box(trim,(1.506*s,y,1.412),(.356,w-.078,.681),.021)
    box(alu,(s*1.399,y,1.813),(.902,w-.038,.073),.012)
    box(oxide,(s*.966,y,1.816),(.054,w-.059,.089),.009)
    box(teal,(s*1.326,y-.013,1.854),(.616,w-.191,.011),.005)
    n=round(w/.81)
    for i in range(n):
        for j in range(3):
            yy=y+(w-.11)*((i+.5)/n-.5)
            x=1.216
            if serial==9 and s==1 and i==2 and j==2:
                x=.746
                box(oxide,(1.079,yy,1.576),(.504,.764,.049),.009)
                for h in (-1,1):
                    box(alu,(1.059,yy+h*.373,1.633),(.496,.029,.136),.008)
                    box(steel,(1.072,yy+h*.396,1.632),(.497,.021,.042),.004)
                for k in range(3):
                    for l in range(2):
                        p=Vector((.926+.137*l,yy+.207*(k-1),1.642))
                        box(black,p,(.126,.168,.063),.009)
                        disc(alu,p+.051*Z,Z,.046,.038,16)
                        disc(oxide,p+.078*Z,Z,.03,.024,8)
                sticker('CAUTION',(x-.001,yy-.038,1.699),-X,.138)
            drawer(s,x,yy,1.222+.209*j,(w-.11)/n-.008,.199,serial+i*3+j)
    for h in (-1,1):
        yy=y+h*(w/2-.089)
        rod(alu,(1.065*s,yy,1.788),(1.34*s,yy,1.474),.026)
    box(alu,(s*1.606,y,3.184),(.383,w-.122,.061),.009)
    box(lamp_warm,(s*1.478,y,3.144),(.086,w-.197,.024),.007)
    panel_light((s*1.478,y,3.121),(.09,w-.22),17.6,(1,.864,.682))
    if serial==9 and s==1:
        # Pivoting inspection lamp on the inboard flange faces the visor mount.
        base=Vector((1.452,8.904,3.16))
        head=Vector((1.107,8.717,2.927))
        for p,q in [(base,base-X*.254),(base-X*.254,head)]:
            rod(oxide,p,q,.014)
            disc(alu,p,Y,.031,.046,16)
            disc(black,p-.025*Y,Y,.01,.009,8)
        a=(Vector((1.296,8.322,2.08))-head).normalized()
        disc(oxide,head,a,.074,.101,32,.098)
        ring(alu,head+.051*a,a,.088,.102,.014,32)
        disc(lamp_white,head+.053*a,a,.088,.008,32)
        panel_light(head+.064*a,(.135,.129),6.4,(.9,.95,1),a)

def cylinder_set(s,x,y,base,h,r,m,idx):
    # Two alloy gas-bottle bands and a capped pressure regulator.
    c=Vector((s*x,y,base))
    disc(m,c+h*.5*Z,Z,r,h-1.1*r,32)
    for t in (-1,1):
        for j in range(5):
            a=j*pi/12
            b=(j+1)*pi/12
            z=h*.5+t*(h*.5-.55*r)+t*.315*r*(sin(a)+sin(b))
            disc(m,c+z*Z,Z*t,r*cos(a),.63*r*(sin(b)-sin(a)),32,r*cos(b))
        z=h*(.5+t*.27)
        disc(alu,c+z*Z,Z,r+.014,.063,32)
        box(oxide,c+z*Z+r*.66*s*X,(.208,r*2+.032,.066),.008)
        box(steel,c+z*Z-r*s*X,(.047,.116,.085),.008)
    disc(blue if idx%2 else red,c+.667*h*Z,Z,r+.003,.064,32)
    c+=h*Z
    disc(steel,c+.014*Z,Z,r*.32,.145,12)
    box(brass,c+.093*Z,(.112,.148,.081),.014)
    disc(steel,c+.147*Z,Z,.031,.076,16)
    ring(red,c+.186*Z,Z,.071,.088,.019,32)
    box(red,c+.186*Z,(.166,.021,.021),.005)
    disc(oxide,c+.114*Z-.085*s*X,X,.071,.068,24)
    disc(ivory,c+.114*Z-.121*s*X,X,.061,.006,24)
    rod(black,c+.114*Z-.127*s*X,c+.15*Z-.127*s*X+.022*Y,.004,6)
    cable(black,[c+.084*Z+.064*Y,c+.129*Z+.155*Y,c+.138*Z+.165*Y+.164*s*X,
                 c+.221*Z+.123*Y+.272*s*X,c+.22*Z+.534*s*X],.014)


def restraint_net(s,x,y,z,w,h,mesh):
    # A tensioned diamond cargo net with scalloped edges and crimp ferrules.
    c=Vector((x*s,y,z))
    for k in [-1,1]:
        for j in [-1,1]:
            p=c+Y*k*w/2+Z*j*h/2
            rod(alu,p,p+.193*s*X,.018,8)
            disc(black,p,X,.026,.036,10)
        a=c+Z*k*h/2
        cable(sage,[a+Y*w*i/8-X*s*.035*(1-(i/4)**2) for i in range(-4,5)],.009,6,2)
        rod(sage,c+Y*k*w/2-Z*h/2,c+Y*k*w/2+Z*h/2,.009,6)
    for k in [-1,1]:
        for j in range(-mesh+1,mesh):
            start=max(-1,2*j/mesh-1)
            end=min(1,2*j/mesh+1)
            path=[]
            for i in range(9):
                u=start+(end-start)*i/8
                v=k*(u-2*j/mesh)
                extra=(1-u*u)*(.035+.047*(1-v*v))
                path.append(c+Y*w*u/2+Z*h*v/2-X*s*(extra+k*.003))
            cable(sage if k>0 else liner,path,.0047,5,1)

def inventory(s,y,w,serial):
    r=Random(serial+int(27*y))
    for j in range(4):
        z=1.157+j*.516
        box(alu,(s*1.472,y,z),(.466,w-.054,.054),.004)
        n=round(w/.657)-(1 if j in (1,3) and w>2.14 else 0)
        pieces=[r.uniform(.72,1.23) for k in range(n)]
        pitch=(w-.157)/sum(pieces)
        left=y-(w-.157)/2
        for k,piece in enumerate(pieces):
            width=pitch*piece
            yy=left+width/2
            left+=width
            if j==2 and k==1:
                # An unpacked half-height shipment with sample pouches in the gap.
                bag(s,1.266,yy,z+.157,width-.014,.267,serial+17)
                for i in range(3):
                    q=Vector((s*1.377,yy+width*(i-1)*.285,z+.372))
                    radius=min(.086,width*.136)
                    disc([linen,liner,fabric][i],q,X,radius,.321,18)
                    for m,t in [(nylon,.083),(trim,-.108)]:
                        disc(m,q+X*t,X,radius+.002,.021,18)
                    for h in [1,2]:
                        ring(sage,q-X*s*.161,X,radius*h*.31,radius*h*.31+.005,.006,16)
            else:
                height=r.uniform(.411,.492) if j!=3 else r.uniform(.364,.582)
                bag(s,r.uniform(1.244,1.316),yy,z+.024+height/2,width-.008,height,serial+k+5*j)
    for i in range(3):
        z=1.668+i*.515
        for j in range(3):
            box(oxide,(s*1.201,y+(j-1)*w*.319,z),(.086,.077,.056),.005)
            disc(alu,(s*1.152,y+(j-1)*w*.319,z),X,.016,.017,8)
    for h in (-1,1):
        rod(orange,(1.113*s,y+h*w*.42,1.891),(1.113*s,y+h*w*.42,2.786),.019)
        for z in (1.891,2.786):
            rod(alu,(1.113*s,y+h*w*.42,z),(1.357*s,y+h*w*.42,z),.022)
    direction=-1 if s<0 else 1
    restraint_net(s,1.089,y+direction*w*.172,2.179,w*.48,1.02,6)
    for k in [-1,1]:
        # Locker straps around the upper row, irregularly tensioned between pins.
        a=Vector((s*1.107,y-w*.425,2.738+k*.17))
        b=Vector((s*1.125,y+w*.426,2.757-k*.14))
        band=[a.lerp(b,t/8)-s*X*.075*sin(pi*t/8)-Z*.038*sin(pi*t/8) for t in range(9)]
        webbing(liner if k>0 else sage,band,[Z*.022]*9)


def filter_hose(s,x,yy,z,j):
    return [(s*(x-.127),yy,z),(s*(x-.214),yy,z-.048),
                 (s*(x-.252+j*.014),yy+.048,z-.358-j*.071),
                 (s*(x-.216+j*.014),yy+.16,z-.538-j*.092),
                 (s*(x-.127),yy+.227,z-.637-j*.042),(s*(x-.091),yy+.238,z-.684-j*.049)]

def ports(s,y,z,x):
    for j,m in enumerate((blue,black,red)):
        yy=y+.146*(j-1)
        disc(steel,(s*x,yy,z),X,.062,.049,20)
        disc(m,(s*(x-.062),yy,z),X,.046,.095,12)
        disc(alu,(s*(x-.121),yy,z),X,.038,.036,16)
        cable(m,filter_hose(s,x,yy,z,j),.019,20,15)
        base=Vector((s*x,yy+.238,z-.684-j*.049))
        disc(alu,base-.035*s*X,X,.049,.099,12)
        disc(black,base-.089*s*X,X,.031,.046,16)

for station,t in ((2,1),(40,-1)):
    s=t
    g=Part('Dust filter cart  /  '+str(station))
    bay(s,station,3.239,None)
    box(trim,(s*1.552,station,1.513),(.436,2.963,.741),.041)
    for j in (-1,0,1):
        vent(s,1.319,station+j*.933,1.535,.783,.46,13)
    box(trim if station==2 else ivory,(s*1.637,station,2.577),(.412,2.958,1.319),.028)
    sticker('DUST CONTROL',(s*1.428,station,3.046),-s*X,.564)
    screen(s,1.347,station-t*.764,2.664,.636,(0 if station==2 else 1))
    ports(s,station+t*.522,2.871,1.426)
    for h in (-1,1):
        handle(s,1.432,station+h*1.159,2.148,.248,orange)
        sticker('HEPA',(s*1.428,station+h*.951,2.014),-s*X,.203)
    for k in range(3):
        bag(s,1.352,station+(k-1)*.946,3.448,.884,.387,k+3)
    g.finish()
    s=-t
    g=Part('Dust exclusion  /  '+str(station))
    bay(s,station,3.239,None)
    y=station-.823*t
    box(alu,(1.497*s,y,1.17),(.51,1.227,.108),.019)
    for j in (-1,1):
        cylinder_set(s,1.53,y+.278*j,1.201,1.703,.205,ivory if j==1 else trim,j+1)
    box(oxide,(s*1.64,y,3.381),(.34,1.233,.38),.026)
    vent(s,1.463,y,3.446,.864,.131,5)
    sticker('ISOLATE',(1.466*s,y,3.276),-s*X,.226)
    y=station+.762*t
    box(trim,(s*1.631,y,2.396),(.372,1.423,2.278),.026)
    for j,m in enumerate((black,ivory,black)):
        c=Vector((1.401*s,y,2.33))
        # Dust hose secured over a reel with a loose nozzle fitting
        r=.474-.053*j
        cable(m,[c+r*(sin(a)*Y+cos(a)*Z) for a in (k*tau/22 for k in range(23))],.027,10,2)
    box(alu,(1.424*s,y,2.798),(.122,.179,.133),.013)
    disc(oxide,(s*1.376,y,2.318),X,.247,.171,40)
    vent(s,1.287,y,2.312,.318,.213,7)
    cable(black,[(1.401*s,y+.452,2.411),(1.318*s,y+.537,2.163),
                 (1.284*s,y+.43,1.701),(1.196*s,y+.05,1.492),(1.263*s,y-.346,1.684)],.037)
    rod(steel,(s*1.265,y-.346,1.684),(s*1.317,y-.576,2.041),.045,16)
    sticker('SPARES',(s*1.441,y,3.114),-s*X,.324)
    sticker('id12',(s*1.443,y+.38,3.216),-s*X,.158)
    g.finish()

section=zones['01  Workshop']
for s,y,w,mode in [
    (1,5.514,2.394,'CHARGE'),(1,8.424,3.369,'SERVICE'),(1,11.524,2.788,'SPARES'),
    (-1,7.984,2.31,'TOOLS'),(-1,10.328,2.358,'GEOLOGY'),(-1,12.226,1.386,'MEDICAL')
]:
    g=Part('EVA   /   '+mode)
    bay(s,y,w,mode)
    if mode=='SPARES':
        inventory(s,y,w,5)
    elif mode=='CHARGE':
        # One service cabinet, one partly depleted charger. The side rails,
        # strain reliefs and catches remain on the empty cartridge slot.
        a=Vector((1.379,y-.545,2.521))
        box(oxide,a+.139*X,(.362,1.034,1.179),.027)
        box(alu,a-.043*X,(.076,1.013,1.166),.012)
        p=a-.082*X-.294*Z
        drawer(1,p.x-.093,p.y,p.z,.967,.498,14,trim)
        for i in (-1,1):
            q=p-.117*X+.318*i*Y
            for j in range(3):
                k=q+(j-1)*Z*.096
                box(steel,k,(.043,.066,.084),.009)
                disc(black,k-.026*X,X,.025,.025,16)
                disc(hold if j==1 and i<0 else graphite,k-.044*X,X,.012,.011,16)
        p=a-.108*X+.256*Z
        box(graphite,p,(.086,.912,.492),.021)
        sticker('lcd7',p-.044*X-.127*Y,-X,.52,.309)
        for i in (-1,1):
            q=p-.063*X+.298*Y+.106*i*Z
            disc(oxide,q,X,.084,.057,24)
            disc(steel,q-.024*X,X,.058,.049,30)
            disc(black,q-.048*X,X,.051,.029,24)
            rod(ivory,q-.063*X,q-.063*X+.031*Y+i*.026*Z,.004)
            for j in range(9):
                h=j*pi/6-.59
                v=Z*cos(h)+Y*sin(h)
                rod(trim,q-.034*X+.071*v,q-.034*X+.081*v,.002)
        for k in (-1,1):
            q=a-.129*X+.464*k*Y+.253*Z
            rod(alu,q-.177*Z,q+.181*Z,.016)
            for t in (-1,1):
                rod(alu,q+t*.175*Z,q+.076*X+t*.175*Z,.014)
        p=Vector((1.325,y+.526,2.525))
        box(black,p+.273*X,(.344,1.024,1.203),.016)
        for t in (-1,1):
            q=p+t*.536*Y
            box(alu,q,(.152,.047,1.23),.006)
            box(steel,p+t*.581*Z,(.362,1.089,.074),.012)
            for h in range(7):
                disc(oxide,q-.083*X+(h-3)*.173*Z,X,.011,.021,6)
        for j in range(5):
            q=p+(j-2)*.205*Y
            for s1 in (-1,1):
                t=q+s1*.098*Y+.133*Z
                box(steel,t,(.325,.021,.774),.007)
            if j==1:
                box(oxide,q+.09*X+.127*Z,(.033,.167,.72),.009)
                for t in range(6):
                    v=q+.057*X+.141*Z+.054*(t%2-.5)*Y+Z*(t//2-1)*.111
                    disc(black,v,X,.024,.041,8)
                    disc(brass,v-.026*X,X,.014,.042,12)
            else:
                m=[trim,trim,nylon,oxide,porcelain][j]
                t=q-.057*X+.132*Z
                box(m,t,(.279,.169,.764),.028)
                for s1 in (-1,1):
                    u=t-.142*X+s1*.322*Z
                    box(steel,u,(.042,.156,.041),.006)
                    for sign in (-1,1):
                        disc(black,u-.022*X+sign*.051*Y,X,.009,.011,8)
                h=t-.152*X+.158*Z
                disc(black,h,X,.052,.036,24)
                disc(steel,h-.022*X,X,.04,.041,12)
                box(red if j==4 else graphite,h-.048*X,(.033,.062,.023),.004,
                    (j*.657,0,0))
                sticker('id'+str(6+j),t-.141*X-.097*Z,-X,.143,tilt=.029*j)
                l=t-.153*X-.243*Z
                box(black,l,(.032,.069,.052),.007)
                box([hold,oxide,ok,graphite,ok][j],l-.019*X,(.011,.044,.011),.003)
            q=p+(j-2)*.204*Y-.392*Z
            box(blue if j==1 else trim,q,(.241,.188,.243),.016)
            disc(steel,q-.143*X,X,.067,.044,12)
            disc(black,q-.178*X,X,.048,.056,24)
            if j not in (1,3):
                t=q-.204*X
                dest=Vector((1.224,y-.041,1.695+.077*j))
                # Curve tangents meet the three strain reliefs axially.
                lead=yellow if j==2 else black
                sag,reach,mid,shift,bend=[(.085,.381,.256,-.106,.089),(.129,.404,.242,.069,.07),(.216,.296,.524,.063,.1)][j//2]
                anchors=[t,t-.125*X,t-reach*X-.069*Z,
                         (t+dest)*.5-reach*X+shift*Y-mid*Z,
                         dest-(reach+.042)*X-sag*Z,dest-bend*X,dest]
                path=[]
                for k in range(61):
                    u=k/60
                    path.append(sum((point*comb(6,i)*u**i*(1-u)**(6-i)
                                     for i,point in enumerate(anchors)),Vector()))
                cable(lead,path,.014,16,1)
                for end,axis in ((t,-X),(dest,-X)):
                    disc(oxide,end+.014*axis,X,.025,.03,20)
                    disc(steel,end+.022*axis,X,.025,.008,20)
                    disc(black,end+.035*axis,X,.021,.02,24)
                for i in (12,14):
                    disc(linen,path[i],path[i+1]-path[i-1],.0157,.012,16)
                disc(alu,dest+.045*X,X,.033,.104,10)
                box(oxide,dest+.082*X,(.13,.106,.079),.01)
        locker(1,1.336,y-.564,1.519,1.026,.676,'POWER',3)
        bag(1,1.219,y+.481,1.519,.963,.627,21,.427)
        # Torn inspection tape and a hanging dust cap on a short lanyard.
        p=Vector((1.169,y+.505,3.098))
        box(tape,p,(.016,.339,.057),.005,(-.083,0,0))
        for k in range(9):
            box(graphite,p-.01*X+.012*(k-4)*Y,(.006,.003,.026-.011*sin(k)),0,(-.26,0,0))
        t=Vector((1.164,y+.323,2.137))
        cable(sage,[t,t-.087*X-.112*Z,t-.043*X+.053*Y-.182*Z,t+.094*Y-.143*Z],.005)
        disc(black,t+.096*Y-.147*Z,X+.293*Y-.431*Z,.059,.045,24)
    elif mode=='TOOLS':
        box(alu,(s*1.518,y,1.163),(.415,w-.188,.082),.013)
        # Circular vessels and straps are installed after forming the wall recess in eva.py.
    elif mode=='MEDICAL':
        locker(s,1.324,y,2.539,w-.192,1.155,'MEDICAL',3)
        bag(s,1.263,y,1.529,.928,.665,8)
    else:
        bench(s,y,w,9)
        yy=y+(.904 if s>0 else .578)
        screen(s,1.321,yy,2.648,.703,19 if s>0 else 9)
        sticker('list0',(s*1.797,y-.12,2.645),-s*X,.239,tilt=-.086)
        for j in range(5):
            yy=y-.514-.123*j
            box(alu,(s*1.728,yy,2.634),(.17,.047,.161),.012)
            z1=(2.119,2.231,2.348,2.138,2.286)[j]
            z2=(2.972,2.891,2.804,2.997,2.937)[j]
            rod(steel,(s*1.616,yy,z1),(s*1.616,yy,z2),.0115+.0015*(j%2),16)
            disc([orange,black,black,red,black][j],(s*1.616,yy,2.552),Z,.022+.002*(j%3),.197+.009*j,16)
            box(oxide,(s*1.616,yy,2.623),(.078,.085,.027),.006)
            disc(alu,(s*1.616,yy,z2),Z,.024,.029,8)
            if j in (0,3):
                disc(steel,(s*1.616,yy,z1),Z,.032,.086,16)
                disc(black,(s*1.616,yy,z1-.043),Z,.022,.012,16)
                disc(orange,(s*1.616,yy,z1+.049),Z,.029,.015,16)
                rod(alu,(s*1.718,yy,z2),(s*1.516,yy,z2),.021)
            elif j==1:
                disc(alu,(s*1.616,yy,z1),X,.052,.037,24)
                disc(oxide,(s*1.616,yy,z1),X,.037,.044,6)
            else:
                box(steel,(s*1.617,yy,z1),(.031,.092,.086),.012)
                for h in (-1,1):
                    rod(steel,(s*1.616,yy+.033*h,z1),(s*1.613,yy+.047*h,z1-.106),.013)
        ports(s,y+.246,2.822,1.789)
    g.finish()


# Helmet in its collar jig. The gold-coated shield tilts independently of the fabric shell.
gold = material('Visor   /   sputtered gold',(.423,.235,.081),.965,.067,.089)
goldbs=gold.node_tree.nodes["Principled BSDF"]
goldbs.inputs["Coat Weight"].default_value=.224
goldbs.inputs["Coat Roughness"].default_value=.037
handling_marks(gold,.284,.17,.193,(.469,.421,.28))
g=Part('EMU   /   LEVA in clamp')
front=(-.764*X-.645*Y).normalized()
right=Z.cross(front)
c=Vector((1.297,8.322,2.132))
angle=atan2(front.y,front.x)
# Draw the guard down at both temples and pinch the upper rolled seam.
for m,r,a0,a1 in [(gold,.221,0,1),(black,.224,1,1.028),(steel,.226,1.028,1.056),
                  (oxide,.228,1.056,1.096),(linen,.228,1.096,pi)]:
    vertices,faces=[],[]
    rows=28 if m==gold else 32 if m==linen else 3
    for i in range(rows+1):
        f=i/rows
        for j in range(72):
            b=tau*j/72
            limit=(1.028+.139*cos(2*b)-.036*sin(b)+.019*cos(4*b))
            a=(a0+(a1-a0)*f)*limit if m!=linen else a0*limit+(pi-.001-a0*limit)*f
            relief=.0023*sin(22*b+6*a)*sin(a)+.0017*cos(36*b-2*a)+.0008*sin(76*a+22*b)
            radius=r+(relief if m==linen else 0)
            v=front*(1.031*cos(a))+sin(a)*(right*cos(b)+.965*Z*sin(b))
            vertices.append(c+radius*v)
            if i:
                k=(i-1)*72+j
                t=(i-1)*72+(j+1)%72
                faces.append((k,k+72,t+72,t))
    g.add(m,vertices,faces,range(len(faces)))
for j in range(3):
    arc=[]
    for k in range(41):
        b=pi*k/40
        a=1.356+.148*j+.032*cos(2*b)
        arc.append(c+.233*(front*cos(a)+sin(a)*(right*cos(b)+Z*sin(b))))
    cable(alu if j==0 else liner,arc,.005,8,2)
# Hinged eyeshade, two side flood heads, service screws and retainer straps.
for s in (-1,1):
    p=c+.224*s*right+.027*front
    axis=s*right
    # One turned pivot cap with a rounded shoulder. Two separate washers
    # remain visible around the axle and tuck below the independent lamp.
    disc(oxide,p,axis,.073,.059,64)
    ring(black,p+.031*axis,axis,.062,.071,.008,64)
    profile=[(.027,.068),(.032,.068),(.035,.0674),(.038,.066),
             (.041,.0635),(.044,.060),(.046,.055),(.047,.05),
             (.048,.041),(.05,.038),(.055,.036),(.06,.035),
             (.063,.033),(.064,.031),(.064,.019)]
    vertices,faces=[],[]
    for i,(off,radius) in enumerate(profile):
        for j in range(64):
            a=tau*j/64
            v=Z*cos(a)+s*front*sin(a)
            vertices.append(p+off*axis+radius*v)
            if i:
                u=(i-1)*64+j
                t=(i-1)*64+(j+1)%64
                faces.append((u,t,t+64,u+64))
    g.add(alu,vertices,faces,range(len(faces)))
    ring(oxide,p+.066*axis,axis,.016,.029,.01,48)
    disc(steel,p+.072*axis,axis,.015,.01,36)
    disc(black,p+.078*axis,axis,.008,.004,6)
    for i in range(5):
        a=.147+i*tau/5
        v=p+.048*axis+.047*(Z*cos(a)+front*sin(a))
        disc(oxide,v,axis,.006,.005,16)
        disc(steel,v+.003*axis,axis,.004,.005,6)
    ring(black,p+.052*axis,axis,.035,.038,.004,56)
    for j in range(11):
        b=.18+j*.226
        d=cos(b)*Z+sin(b)*front
        rod(oxide,p+.043*axis+.056*d,p+.04*axis+.064*d,.0017,6)
    rod(orange,p+.048*axis+.038*Z,p+.044*axis+.059*Z,.0029,10)
    q=p+.115*Z-.021*s*right
    # A removable, gasketed casting closes over two separate reflector cups.
    profile=[(-.098,.004),(-.087,.024),(-.043,.037),(.057,.04),
             (.063,.042),(.069,.037),(.078,.038),(.093,.033)]
    vertices,faces=[],[]
    for u,(l,radius) in enumerate(profile):
        for j in range(32):
            w=tau*j/32
            p1=q+l*front+radius*(right*cos(w)+Z*1.56*sin(w))
            vertices.append(p1)
            if u>0:
                j0=(u-1)*32+j
                j1=(u-1)*32+(j+1)%32
                faces.append((j0,j1,j1+32,j0+32))
    g.add(ivory,vertices,faces,range(len(faces)))
    g.add(oxide,vertices[-32:],[tuple(range(32))])
    for i,mat in [(3,alu),(5,black)]:
        hoop=vertices[i*32:i*32+32]
        cable(mat,hoop+hoop[:1],.003,6,1)
    cable(oxide,[q-.042*Z,q-.066*Z,q-.102*Z+.035*s*right],.013)
    for k in (-1,1):
        v=q+k*.024*Z
        disc(graphite,v+.092*front,front,.023,.044,24)
        ring(black,v+.113*front,front,.017,.023,.019,24)
        disc(chrome,v+.113*front,front,.0163,.002,20)
        ring(alu,v+.121*front,front,.017,.02,.005,32)
        disc(liner if s==1 else steel,v+.115*front,front,.007,.002,14)
    cable(black,[q-.078*front,q-.111*front-.024*s*right,c+.149*s*right-.164*front+.066*Z,c-.195*front-.089*Z,c-.181*front-.17*Z],.008,8,3)
    for j in (-1,1):
        box(trim,p+.043*Z-.074*front+j*.008*s*right,(.131,.011,.022),.004,(0,0,angle))
    # Shield operating tab and locking latches
    q=c+.114*front+.176*s*right-.081*Z
    box(oxide,q,(.071,.043,.061),.011,(0,0,angle))
    box(red,q+.032*front,(.029,.031,.052),.005,(0,0,angle))
    disc(steel,q+.032*s*right,right,.012,.021,6)
    q=c+.18*s*right-.183*Z
    box(steel,q,(.063,.052,.082),.011,(0,0,angle))
    disc(black,q+.031*s*right,right,.019,.019,16)
    disc(alu,q+.043*s*right,right,.011,.01,6)
box(linen,c+.211*Z,(.189,.167,.064),.026,(0,0,angle))
box(oxide,c+.246*Z,(.109,.091,.046),.012,(0,0,angle))
disc(black,c+.252*Z+.062*front,front,.027,.041,24)
disc(chrome,c+.252*Z+.084*front,front,.02,.008,24)
for i,(m,r) in enumerate(((oxide,.194),(alu,.203),(black,.184),(steel,.177),(oxide,.181),(liner,.179))):
    disc(m,(c.x,c.y,1.872+i*.018),Z,r,.021,84)
# The dust skirt rolls over the neck bearing and terminates on a clamped lip.
disc(black,c-.155*Z,Z,.18,.039,96,.155)
ring(oxide,c-.164*Z,Z,.156,.182,.012,96)
ring(linen,c-.147*Z,Z,.153,.17,.016,96)
ring(steel,c-.139*Z,Z,.15,.163,.005,96)
for a in (-.352,.447):
    d=front*cos(a)+right*sin(a)
    p=c-.161*Z+.18*d
    box(trim,p,(.021,.036,.038),.004,(0,0,angle+a))
    disc(steel,p+.013*d,d,.007,.007,8)
for i in range(20):
    ray=front*cos(i*pi/10)+right*sin(i*pi/10)
    disc(black,Vector((c.x,c.y,1.906))+.193*ray,Z,.0065,.011,6)
# Diagnostic hose, crimped ferrules, dust plugs.
q=c-.11*Z-.164*front-.053*right
cable(oxide,[q,q-.114*front-.049*Z,Vector((1.679,8.562,1.886)),Vector((1.551,8.728,1.889)),Vector((1.326,8.726,1.892)),Vector((1.442,8.83,1.888))],.016,12)
for j,m in enumerate([alu,blue,steel]):
    disc(m,(1.455+.015*j,8.835,1.888),X,.024,.018,12)
# Separate brow vanes follow the pressure bubble. The left shade is partly down,
# the centre one is latched high. Cloth turn-backs are sewn into the rear hood.
for sector, (lo,hi) in enumerate(((.006,.86),(.873,2.23),(2.246,pi-.008))):
    rows,cols=10,48
    points,faces=[],[]
    hems=[[],[],[]]
    for i in range(rows+1):
        f=i/rows
        for j in range(cols+1):
            b=lo+(hi-lo)*j/cols
            cut=1.028+.139*cos(2*b)-.036*sin(b)+.019*cos(4*b)
            edge=cut*(.967-(.224,.173,.088)[sector]*sin(pi*j/cols)**.66)
            a=edge*(1-f)+f*(1.37+.084*cos(2*b))
            ray=1.03*cos(a)*front+sin(a)*(right*cos(b)+Z*sin(b))
            v=c+(.238+.0028*cos(b*3)+.0032*f)*ray
            points.append(v)
            if i in (0,1,rows):
                hems[0 if i==0 else 1 if i==1 else 2].append(v)
            if i and j:
                k=i*(cols+1)+j
                faces.append((k-cols-2,k-1,k,k-cols-1))
    g.add(trim if sector==0 else ivory,points,faces,range(len(faces)))
    for h,(m,r) in zip(hems,((oxide,.0053),(alu,.0023),(liner,.004))):
        cable(m,h,r,8,1)
    for j in (0,cols):
        cable(alu,points[j::cols+1],.0038,8,2)
    v=hems[0][cols//2]
    tab=front*.011+v
    box(black,tab,(.031,.046,.017),.003,(0,0,angle))
    box(trim,tab+front*.013,(.016,.03,.014),.003,(0,0,angle))
    for k in (-1,1):
        disc(chrome,tab+front*.02+k*right*.011,front,.0027,.0032,8)
# Quilted hood tongues between the helmet's sunshields and neck seal.
for side in (-1,1):
    for l in range(3):
        sew=[]
        for k in range(33):
            d=k/32
            a=1.283+.192*l+.91*d
            b=side*(.468+.368*l-.083*sin(4.43*d))
            n=front*cos(a)+sin(a)*(right*sin(b)+Z*cos(b))
            sew.append(c+n*(.23+.0021*sin(a*31)+.0014*cos(d*26)))
        cable(linen,sew,.0042,8,1)
        for j in range(0,len(sew)-1,2):
            rod(fabric,sew[j]+Z*.0039,sew[j+1]+Z*.0039,.0011,6)
    arcs=[[],[],[]]
    for j in range(33):
        a=.006+1.41*j/32
        u=front*cos(a)+side*right*sin(a)
        for path,h in zip(arcs,(-.157,-.132,-.118)):
            path.append(c+(.192-.027*abs(h+.117)/.04+.0017*sin(30*a))*u+h*Z)
    for path in arcs:
        cable(liner,path,.006,8,2)
    p=c+side*right*.161+front*.103-Z*.156
    box(oxide,p,(.057,.029,.065),.004,(0,0,angle-side*.608))
    for k in (-1,1):
        disc(steel,p+k*Z*.02+side*right*.017,side*right,.004,.009,8)
# The visor closes against an inset bead with a second metal return.
for off,radius,tube,mat in ((.973,.226,.0061,black),(1.046,.228,.0045,steel),
                            (1.093,.229,.0034,graphite)):
    lip=[]
    for j in range(81):
        b=-pi-.14+(pi+.28)*j/80
        a=off*(1.028+.139*cos(2*b)-.036*sin(b)+.019*cos(4*b))
        d=1.031*cos(a)*front+sin(a)*(right*cos(b)+.965*Z*sin(b))
        lip.append(c+radius*d)
    cable(mat,lip,tube,8,1)
# Control dogs and spring catches break the continuous stripes on the collar.
for i in range(3):
    a=-.91+i*1.86
    u=front*cos(a)+right*sin(a)
    v=Z.cross(u)
    p=c-.218*Z+.19*u
    box(oxide,p,(.053,.074,.083),.009,(0,0,angle+a))
    box(alu,p+.028*u,(.023,.064,.05),.005,(0,0,angle+a))
    disc(black,p+.044*u,u,.022,.009,18)
    disc(steel,p+.05*u,u,.012,.009,6)
    q=p+v*.083+u*.033
    box(red if i==1 else trim,q,(.023,.114,.026),.007,(0,0,angle+a))
    for k in range(6):
        rod(oxide,q+u*.012+(k-3)*v*.014-Z*.009,q+u*.012+(k-3)*v*.014+Z*.009,.0016,5)
# Put the smaller LEVA in a removable and grounded test fixture.
heel=Vector((c.x,c.y,1.861))
g.verts=[heel+.805*(Vector(v)-heel) for v in g.verts]
box(steel,heel+Z*.005,(.367,.337,.014),.005,(0,0,-.168))
for i in (-1,1):
    p=heel+i*(.161*X-.027*Y)+.027*Z
    box(oxide,p,(.035,.128,.049),.006,(0,0,-.168))
    for j in (-1,1):
        q=p+.042*j*Y+.008*j*X
        disc(steel,q+.023*Z,Z,.013,.01,18)
        disc(black,q+.029*Z,Z,.006,.005,6)
    rod(steel,p,p-.049*X*i+.031*Z,.008)
# Two small jaw leads hang over the front of the test bench.
for j,(m,dx) in enumerate(((red,0),(black,.024))):
    p=heel+X*(-.184)+Y*(.023+j*.035)+Z*.031
    disc(black,p,X,.014,.043,12)
    disc(m,p-X*.029,X,.011,.027,12)
    cable(m,[p-X*.034,p-X*.051-Y*.049,(1.033,8.169+dx,1.862),
             (.994,8.142+dx,1.796),(.975,8.213+dx,1.641-.027*j),
             (.994,8.388+dx,1.532-.04*j),(1.017,8.563+dx,1.611),
             (1.043,8.615+dx,1.819),(1.062,8.589+dx,1.869),
             (1.133,8.526+dx,1.869)],.0037,8,5)
    disc(m,(1.157,8.515+dx,1.87),(.911,-.406,.0),.008,.081,12)
    disc(chrome,(1.203,8.494+dx,1.87),(.911,-.406,.0),.0023,.039,8)


g.finish()

# Inspection kit left open under the EVA task light. Captive fasteners stay in the tray.
for s,y in ((1,7.464),(-1,10.802)):
    g=Part('Tool roll   /   '+str(y))
    box(oxide,(s*1.307,y,1.891),(.399,.612,.062),.018)
    box(black,(s*1.301,y,1.926),(.362,.569,.016),.006)
    box(sage,(s*1.514,y,2.097),(.041,.61,.397),.017,(0,.27*s,0))
    box(graphite,(s*1.489,y,2.099),(.019,.561,.354),.008,(0,.27*s,0))
    for h in (-1,1):
        box(steel,(s*1.098,y+h*.174,1.889),(.03,.05,.04),.004)
        disc(alu,(s*1.473,y+h*.204,1.928),Y,.021,.079,16)
    for i in ([0,1,3,6] if s>0 else [1,2,3,4,5,6]):
        r=.018+i*.0019
        v=Vector((s*1.386,y-.212+.068*i,1.956))
        disc(steel,v,Z,r,.054,14)
        ring(chrome,v+.03*Z,Z,.59*r,r,.008,14)
        disc(oxide,v+.029*Z,Z,.56*r,.008,6)
    for i in ([1,2,3] if s>0 else [0,1,3]):
        yy=y-.175+.116*i
        v=Vector((s*1.425,yy,2.064))
        a=(s*.267*X+.964*Z).normalized()
        t=Y.cross(a)
        # Retaining loop, moulded grip with knurled collars, ferrule and bit.
        radius=.0149+.0019*(i%3)
        disc(oxide,v,a,radius,.138,20)
        grip=black if i!=1 else red
        for j in range(9):
            p=v+a*(j-4)*.013
            disc(grip if j not in (0,7) else graphite,p,a,radius+.002+.003*sin(pi*j/9),.0121,12)
        disc(alu,v+.058*a,a,radius+.003,.009,16)
        disc(steel,v+.072*a,a,radius*.91,.019,20,radius*.62)
        tip=v+(.144+.006*i)*a
        rod(chrome,v+.076*a,tip,.006,12)
        rod(steel,tip,tip+.015*a,.004,6)
        for sign in (-1,1):
            rod(sage,v+.026*s*t+sign*.026*Y,
                v-.023*s*t+sign*.026*Y,.005)
            rod(sage,v+.024*s*t+sign*.026*Y,
                v+.062*s*t+sign*.026*Y,.009)
        box(sage,v-.021*s*t,(.008,.059,.028),.003,(0,.27*s,0))
        box(alu,v-.026*s*t-.018*Y,(.009,.012,.025),.002,(0,.27*s,0))
    # Recessed slots and two unoccupied loops in the instrument roll.
    for h in (-1,1):
        p=Vector((s*1.446,y+h*.261,2.103))
        q=p+.163*s*.267*X+.163*.964*Z
        rod(sage,p-s*.033*X-.143*Z,q,.006,8)
        rod(alu,(s*1.112,y+.278*h,1.939),(s*1.461,y+.278*h,1.939),.009)
    q=Vector((s*1.417,y-.178,2.052))
    for j in (-1,1):
        u=q+.057*j*Z
        webbing(sage,[u-.033*Y+s*.019*X,u-.015*Y-s*.022*X,u+.034*Y-s*.021*X,u+.051*Y+.023*s*X],[.01*Z]*4)
    sticker('id18',(s*1.106,y-.043,1.889),-s*X,.166,.038,tilt=.026)
    a=Vector((s*1.188,y-.217,1.953))
    b=Vector((s*1.224,y+.213,1.953))
    d=(b-a).normalized()
    rod(chrome,a,b,.011)
    disc(steel,b,Z,.037,.032,24)
    ring(alu,b+.018*Z,Z,.013,.025,.011,32)
    disc(oxide,b+.018*Z,Z,.013,.009,6)
    box(steel,b-.038*d+.017*Z,(.013,.034,.009),.004,(0,.134,.371))
    for i in range(14):
        p=a+d*(i+.5)*.0147
        disc(orange if i in (1,2,11,12) else black,p,d,.019+.004*sin(i*pi/13),.0138,16)
    disc(alu,a+.211*d,d,.02,.016,16)
    disc(steel,a+.225*d,d,.019,.012,20,.012)
    cable(black,[(s*1.164,y-.384,1.875),(s*1.15,y-.494,1.871),(s*1.23,y-.532,1.879),
                 (s*1.391,y-.479,1.87),(s*1.429,y-.563,1.903),(s*1.491,y-.608,2.068),
                 (s*1.543,y-.614,2.24),(s*1.671,y-.627,2.317),(s*1.819,y-.624,2.31)],.009)
    box(black,(s*1.172,y-.413,1.877),(.04,.066,.035),.006)
    box(chrome,(s*1.172,y-.378,1.877),(.027,.028,.012),.003)
    g.finish()

g=Part('Workshop   /   parts ticket and sample tongs')
sticker('list0',(1.289,9.315,1.861),Z,.243,tilt=-1.085)
box(tape,(1.452,9.352,1.866),(.041,.128,.007),.002,(0,0,.164))
rod(blue,(1.165,9.434,1.876),(1.298,9.52,1.876),.009)
# Long-handled sample clamp. The slotted hinge and opposing grip inserts
# have different wear and jaw widths. The index finger sits behind a short flange.
for h in (-1,1):
    p=Vector((1.195+h*.053,8.606,1.878))
    k=Vector((1.203+.008*h,8.848,1.881+h*.005))
    v=Vector((1.207-.035*h,9.045,1.878))
    u=(k-p).normalized()
    rod(steel,p,k,.0089)
    rod(chrome,k,v,.0088)
    rod(orange if h>0 else black,p-.008*u,p+.135*u,.0144)
    for i in range(11):
        q=p+.0093*i*u
        disc(oxide if i%5==0 else black,q,u,.0153,.0018,14)
    disc(oxide,p+.136*u,u,.018,.009,14)
    disc(alu,p-.01*u,u,.014,.006,16)
    w=(v-k).normalized()
    rod(steel,v,v+.045*w,.013)
    box(steel,v+Y*.05+X*h*.008,(.04,.031,.026),.005,(0,0,-h*.109))
    box(oxide,v+Y*.044+X*h*.027,(.005,.037,.023),.002,(0,0,-h*.109))
    for i in range(5):
        r=v+Y*(.028+i*.007)+X*h*.031
        rod(chrome,r-Z*.009,r+Z*.009,.0014,5)
disc(chrome,(1.203,8.85,1.883),Z,.022,.032,24)
disc(black,(1.203,8.85,1.899),Z,.016,.003,16)
disc(steel,(1.203,8.85,1.903),Z,.011,.008,6)
disc(oxide,(1.203,8.85,1.908),Z,.005,.002,6)
# The calibration driver was taken out of the roll. Two dropped sockets,
# a cloth loop, a grease pencil and the short free lead remain beside it.
for i in range(4):
    q=Vector((1.473,8.717+.048*i,1.88))
    rod(alu,q-X*.048,q+X*.048,.017)
    ring(steel,q-X*.058,X,.011,.018,.029,18)
    disc(oxide,q-X*.052,X,.011,.003,6)
sticker('id11',(1.507,8.599,1.861),Z,.074,.031,tilt=.234)


g.finish()

def capsule(s,x,y,z,r,h,i):
    c=Vector((s*x,y,z))
    disc(steel,c+h*.5*Z,Z,r,h,28)
    for t in (.07,.75,.91):
        disc(alu,c+t*h*Z,Z,r+.009,.024,28)
    disc(oxide,c+h*Z,Z,r+.003,.026,28)
    box(steel,c+(h+.028)*Z,(.043,1.71*r,.028),.006)
    disc(red if i%4==0 else blue,c+h*.69*Z,Z,r+.003,.023,28)
    for t in (-1,1):
        box(alu,c+.5*h*Z+.92*r*t*Y,(.043,.028,.811*h),.006)
    box(ivory,c+.435*h*Z-r*s*X,(.024,r*1.42,h*.29),.008)
    sticker('id'+str((i+4)%27),c+.435*h*Z-(r+.013)*s*X,-s*X,r*1.31)

section=zones['02  Samples']
window=material('Glovebox silica',(.98,.99,1),0,.010)
bs=window.node_tree.nodes.get('Principled BSDF')
bs.inputs['Transmission Weight'].default_value=1
bs.inputs['IOR'].default_value=1.46
bs.inputs['Specular IOR Level'].default_value=.39
for s,y,w,mode in [
    (-1,14.303,2.294,'NITROGEN'),(-1,17.124,3.302,'SEALED'),(-1,19.925,2.258,'COLD STORAGE'),
    (-1,21.972,1.786,'TRANSFER'),(1,14.475,2.64,'GEOLOGY'),(1,17.142,2.671,'TOOLS'),
    (1,19.95,2.898,'CHARGE'),(1,22.031,1.217,'SPARES')
]:
    g=Part('Research   /   '+mode)
    if mode!='SEALED':
        bay(s,y,w,mode)
    if mode=='NITROGEN':
        box(steel,(s*1.495,y,1.168),(.441,w-.101,.083),.019)
        for i in (-1,0,1):
            cylinder_set(s,1.5,y+.667*i,1.199,1.628,.249,oxide if i==1 else alu,i)
        for i in range(3):
            yy=y-.71+i*.681
            rod(steel,(1.181*s,yy,1.165),(1.181*s,yy,3.187),.021)
            for z in (1.165,3.187):
                rod(alu,(1.181*s,yy,z),(1.612*s,yy,z),.023)
    elif mode=='SEALED':
        a=y-.389
        # Shallow rack on a pair of adjustable feet. The lab module is
        # installed diagonally on a 48 degree equipment rail.
        for t in (-1,1):
            v=Vector((-1.213,a+t*.719,1.429))
            box(steel,v,(.39,.138,.833),.015)
            box(alu,v-.383*Z,(.523,.288,.127),.009)
            rod(steel,v-.33*Z,v+.346*Z-t*.538*Y,.041)
        box(alu,(-1.287,a,1.809),(.669,2.067,.143),.021)
        box(oxide,(-1.297,a,1.348),(.314,1.205,.561),.039)
        for k in range(3):
            drawer(-1,1.127,a+(k-1)*.375,1.374,.367,.386,k)
        box(steel,(s*1.634,a,2.461),(.079,2.214,1.195),.019)
        for h in (-1,1):
            box(steel,(s*1.341,a+h*1.102,2.456),(.602,.074,1.187),.021)
            box(alu,(s*1.341,a,2.456+.558*h),(.609,2.27,.077),.016)
            box(black,(s*1.042,a+h*1.002,2.544),(.035,.026,.682),.007)
        # Four real ports through the stainless front plate. The radial
        # field runs into the rectangular seams of adjacent flange castings.
        for i in range(4):
            center=a-.782+.519*i
            left=center-.2595 if i else a-1.1355
            right=center+.2595 if i<3 else a+1.1355
            frame=[Vector((-1.077,v,h)) for v,h in
                   [(left,1.868),(right,1.868),(right,2.418),(left,2.418)]]
            mid=Vector((-1.077,center,2.172))
            verts,faces=[],[]
            for k in range(40):
                t=k//10
                outer=frame[t].lerp(frame[(t+1)%4],(k%10)/10)
                inner=mid+(outer-mid).normalized()*.119
                verts.extend((inner+.044*X,outer+.044*X,outer-.044*X,inner-.044*X))
                b=4*k
                c=4*((k+1)%40)
                faces.extend([(b,b+1,c+1,c),(b+3,c+3,c+2,b+2),
                              (b,c,c+3,b+3),(b+1,b+2,c+2,c+1)])
            g.add(steel,verts,faces)
            if i:
                box(oxide,(-1.032,left,2.143),(.005,.008,.546),.001)
            for h in (-1,1):
                q=Vector((-1.028,center+.212*h,2.365))
                disc(steel,q,X,.014,.014,14)
                disc(black,q+.008*X,X,.007,.003,6)
        box(alu,(s*1.077,a,2.974),(.088,2.271,.168),.012)
        box(window,(s*1.069,a,2.647),(.017,2.175,.506),.005)
        box(lamp_white,(s*1.298,a,2.994),(.236,2.048,.041),.009)
        panel_light((s*1.292,a,2.965),(.216,1.892),6.0)
        for i in range(4):
            yy=a-.782+.519*i
            p=Vector((s*1.023,yy,2.172))
            for m,r,d in ((steel,.185,.049),(black,.157,.065),(alu,.141,.078),(oxide,.113,.087)):
                ring(m,p,X,.094,r,d,40)
            ring(black,p-s*.048*X,X,.088,.112,.034,32)
            for k in range(8):
                b=tau*k/8
                disc(oxide,p-s*.032*X+.17*cos(b)*Y+.17*sin(b)*Z,X,.011,.022,6)
            if i in (0,3):
                capsule(s,1.481,yy+(-.061 if i==0 else .061),1.942,.098,.462+i*.049,i)
            sticker('id'+str(i+5),(s*1.03,yy,2.986),-s*X,.172)
        # Adjustable specimen rail inside the sealed work volume.
        box(steel,(-1.376,a,2.432),(.376,1.102,.041),.01)
        for side in (-1,1):
            rod(alu,(-1.376,a+side*.469,1.938),(-1.376,a+side*.469,2.43),.024,14)
        for j in range(4):
            seat=Vector((-1.376,a+(j-1.5)*.252,2.4745))
            disc(oxide,seat,Z,.104,.045,32)
            ring(alu,seat+.024*Z,Z,.094,.104,.012,32)
            sticker('id'+str(11+j),seat+.192*X-.042*Z,X,.104)
        g.finish()
        g=Part('SEALED  /  return lock')
        box(trim,(s*1.394,y+1.164,2.398),(.631,.716,1.035),.035)
        disc(steel,(s*1.064,y+1.164,2.28),X,.298,.115,48)
        disc(oxide,(s*.987,y+1.164,2.28),X,.224,.098,40)
        ring(alu,(s*.927,y+1.164,2.28),X,.151,.188,.049,32)
        sticker('SEALED',(s*.931,y+1.164,2.28),-s*X,.204)
        screen(s,1.072,y+1.164,2.798,.43,17,.071)
    elif mode=='COLD STORAGE':
        for h in (-1,1):
            yy=y+.534*h
            locker(s,1.267,yy,1.863,.996,1.376,'COLD STORAGE',11+h)
            if h==-1:
                screen(s,1.284,yy,2.866,.697,17)
            else:
                rack(s,1.286,yy,2.871,1.016,.548,3)
    elif mode=='TRANSFER':
        for i in range(3):
            z=1.155+i*.68
            box(alu,(s*1.482,y,z-.039),(.463,w-.101,.078),.012)
            for j in range(3):
                capsule(s,1.475,y+(j-1)*.487,z,.156,.502,i*3+j)
    elif mode in ('GEOLOGY','CHARGE'):
        bench(s,y,w,7)
        screen(s,1.292,y+.543,2.631,.949,15 if mode=='GEOLOGY' else 13)
        rack(s,1.412,y-.654,2.551,1.007,.839,13)
        for i in range(3):
            capsule(s,1.277,y-.912+.329*i,1.861,.084,.21+i*.032,i)
        sticker('list1',(s*1.196,y+.222,1.861),Z,.216,tilt=-1.306)
        rod(blue,(s*1.09,y+.51,1.871),(s*1.284,y+.596,1.871),.012)
    else:
        inventory(s,y,w,2)
    g.finish()


section=zones['03  Operations']
for s,y,w,mode in [
    (-1,24.453,2.604,'POWER'),(-1,27.137,2.724,'RELAY'),(-1,29.675,2.289,'SPARES'),
    (1,24.189,2.065,'MEDICAL'),(1,26.72,2.962,'RELAY'),(1,29.548,2.665,'TOOLS')
]:
    g=Part('Operations   /   '+mode)
    if mode!='RELAY' or s<0:
        bay(s,y,w,mode)
    if mode=='RELAY':
        if s<0:
            bench(s,y,w,8)
        else:
            # Console rail plants into the main deck. Slot cooling replaces
            # the full-height wall cabinets behind the canted display.
            box(alu,(1.32,y,1.803),(.818,2.242,.107),.029)
            box(teal,(1.295,y,1.858),(.703,2.181,.01),.004)
            box(oxide,(.933,y,1.821),(.077,2.22,.084),.012)
            for up in (-1,1):
                foot=Vector((1.354,y+up*.732,1.396))
                box(graphite,foot,(.317,.308,.756),.021)
                box(alu,foot-.347*Z,(.612,.439,.151),.015)
                rod(steel,foot-.225*Z,foot+.386*Z-.301*X,.028)
                box(trim,foot+.964*Z+.271*X,(.158,.173,1.132),.028)
                cable(black,[foot-.142*X,foot-.194*X-.13*Z,foot-.246*X-.3*Z,foot-.314*X-.391*Z],.018)
            box(oxide,(1.528,y,2.945),(.24,2.113,.11),.017)
            box(lamp_warm,(1.449,y,2.884),(.091,1.962,.035),.005)
            panel_light((1.449,y,2.85),(.177,1.953),7.94,(1,.885,.751))
            box(oxide,(1.311,y,1.378),(.42,1.259,.606),.017)
            for k in range(3):
                drawer(1,1.082,y+(k-1)*.393,1.4,.38,.452,k+7,trim)
        for h in (-1,1):
            page=(16 if h>0 else 12) if s>0 else (6 if h<0 else 13)
            if s>0:
                screen(s,1.357,y+.552*h,2.417,.994,page,.076*h)
                continue
            screen(s,1.357,y+.459*h,2.417,.773,page,.269 if h==1 else -.115)
            box(trim,(s*1.689,y+h*.999,2.517),(.246,.33,1.088),.025)
            sticker('list'+str((h+s+2)//2),(s*1.564,y+h*.999,2.627),-s*X,.248,tilt=.045*h)
            box(tape,(s*1.559,y+h*.994,2.786),(.016,.112,.033),.005,(.084,0,0))
            sticker('id'+str(12+h),(s*1.563,y+h*.992,2.16),-s*X,.171)
            for k in range(4):
                v=Vector((s*1.557,y+h*.997+(k-1.5)*.061,2.305))
                disc(steel,v,X,.026,.034,12)
                rod(black,v,v-.051*s*X+.029*(-1)**k*Z,.011)
            handle(s,1.543,y+h*.999,2.919,.182)
        box(graphite,(s*1.179,y,1.883),(.22,.591,.046),.012)
        for i in range(5):
            for j in range(14):
                if i==0 and 3<=j<=8:
                    continue
                p=(s*(1.109+i*.035),y+.039*(j-6.5),1.912)
                box(black if j<12 else trim,p,(.031,.033,.018),.004)
                box(trim,p[:2]+(1.922,),(.008,.009,.001))
        box(graphite,(s*1.109,y-.039,1.912),(.031,.226,.018),.004)
        box(graphite,(s*1.178,y+.414,1.889),(.139,.111,.06),.024)
        disc(oxide,(s*1.178,y+.414,1.925),Z,.039,.017,24)
        disc(red,(s*1.178,y+.414,1.938),Z,.028,.018,24,.018)
        cable(black,[(s*1.262,y+.19,1.893),(s*1.334,y+.282,1.884),(s*1.442,y+.266,1.879),
                     (s*1.512,y+.109,1.873),(s*1.69,y+.171,1.873),(s*1.794,y+.12,2.016)],.008)
        sticker('list2' if s>0 else 'list3',(1.245*s,y-.676,1.862),Z,.238,tilt=1.432*s)
        box(tape,(1.418*s,y-.624,1.864),(.028,.12,.004),.001,(0,0,.136))
        rod(blue,(s*1.183,y-.523,1.878),(s*1.352,y-.502,1.878),.008)
        # Tethered communications headset, set down without winding the lead
        for h in (-1,1):
            disc(black,(1.323*s,y+.649+.118*h,1.916),Y,.073,.068,28)
            disc(graphite,(1.323*s,y+.649+.158*h,1.916),Y,.055,.036,28)
        cable(graphite,[(s*1.323,y+.49,1.919),(s*1.452,y+.496,1.9),(s*1.536,y+.564,1.882),
                        (s*1.526,y+.761,1.879),(s*1.441,y+.798,1.914),(s*1.323,y+.806,1.919)],.018)
        cable(black,[(s*1.304,y+.797,1.919),(s*1.165,y+.736,1.894),(s*1.126,y+.619,1.88)],.005)
        box(graphite,(s*1.127,y+.608,1.884),(.027,.069,.028),.011)
        cable(black,[(s*1.324,y+.494,1.927),(s*1.31,y+.39,1.868),(s*1.502,y+.339,1.874),
                     (s*1.604,y+.544,1.877),(s*1.766,y+.739,2.064),(s*1.806,y+.765,2.122)],.006)
    elif mode=='TOOLS':
        inventory(s,y,w,7)
    elif mode=='POWER':
        for h in (-1,1):
            rack(s,1.281,y+.594*h,2.132,1.128,1.966,3 if h>0 else 2)
    else:
        for h in (-1,1):
            yy=y+.245*w*h
            locker(s,1.338,yy,2.471,w*.461,1.439,mode,7+h)
            drawer(s,1.286,yy,1.412,w*.461,.516,7+h)
            if (h+s)==0:
                sticker('list2' if h>0 else 'list3',(s*1.334,yy-.011,2.417),-s*X,.218,tilt=.126)
                box(tape,(s*1.331,yy,2.564),(.007,.091,.031),.002,(.095,0,0))
    g.finish()

section=zones['04  Utilities']
for s,y,w,mode in [
    (-1,32.634,2.964,'LOOP A'),(-1,35.972,3.671,'LOOP B'),
    (1,32.547,2.789,'PUMP 01'),(1,34.424,.929,'RELAY')
]:
    g=Part('Thermal   /   '+mode)
    bay(s,y,w,mode)
    if mode.startswith('LOOP'):
        m=red if mode=='LOOP B' else blue
        for i in range(4):
            z=1.423+.457*i
            r=[.098,.161,.087,.073][i]
            rod(alu if i%2 else ivory,(s*1.494,y-w*.5,z),(s*1.494,y+w*.5,z),r,32)
            for j in (-1,0,1):
                yy=y+j*w*.34
                disc(steel,(1.494*s,yy,z),Y,r+.041,.098,24)
                disc(black,(1.494*s,yy,z),Y,r+.044,.017,24)
                disc(m,(1.494*s,yy-.094,z),Y,r+.006,.042,24)
                for k in range(6):
                    a=tau*k/6
                    disc(oxide,(1.494*s+cos(a)*(r+.021),yy,z+sin(a)*(r+.021)),Y,.014,.143,6)
        for j in (-1,1):
            yy=y+j*w*.251
            c=Vector((1.403*s,yy,1.883))
            disc(steel,c,X,.121,.347,20)
            disc(brass,c-.131*s*X,X,.087,.265,8)
            rod(steel,c-.236*s*X,c-.348*s*X,.021)
            ring(m,c-.328*s*X,X,.177,.205,.031,48)
            for k in range(3):
                a=tau*k/3
                rod(alu,c-.328*s*X,c-.328*s*X+.187*(cos(a)*Y+sin(a)*Z),.012)
            box(oxide,(1.421*s,yy,2.634),(.232,.276,.639),.019)
            box(oxide,(1.337*s,yy+.115,2.627),(.126,.692,1.066),.028)
            box(trim,(1.259*s,yy+.115,2.595),(.079,.645,.97),.015)
            sticker('COOLANT',(1.217*s,yy+.118,3.004),-s*X,.271)
            ports(s,yy,2.911,1.205)
        screen(s,1.209,y,2.496,.566,6,.079)
    elif mode=='PUMP 01':
        box(alu,(s*1.468,y,1.16),(.467,w-.094,.081),.011)
        for j in (-1,0,1):
            cylinder_set(s,1.485,y+.812*j,1.182,1.641,.284,ivory,j)
        for h in (-1,1):
            rod(oxide,(1.152*s,y-w*.455,2.11+.689*h),(1.152*s,y+w*.455,2.11+.689*h),.037)
    else:
        rack(s,1.352,y,2.168,.825,1.984,21)
    g.finish()

# Service loops at the removable rack boundaries, lashed to real anchor points.
for section_name, runs in [
    ('01  Workshop', [(1,6.74),(-1,8.94),(1,11.58)]),
    ('02  Samples', [(-1,14.71),(1,16.28),(-1,19.29),(1,21.12)]),
    ('03  Operations', [(-1,24.9),(1,25.14),(-1,27.62),(1,29.06)]),
    ('04  Utilities',[(-1,32.34),(1,33.86)])
]:
    section=zones[section_name]
    for s,y in runs:
        g=Part('Interconnect   %05.2f'%y)
        lower=2.941+.164*cos(2.89*y)
        run=.48+.11*sin(y)
        c=Vector((1.386*s,y+run,lower))
        rod(oxide,c+.018*s*X,c+.462*s*X,.046)
        box(oxide,c+.061*s*X,(.149,.136,.342),.016)
        sticker('id'+str(int(y)%27),c-.016*s*X+.108*Z,-s*X,.106)
        for k,m in enumerate((black,ivory,black,blue,linen)):
            offset=(k-2)*.027
            p=Vector((1.411*s,y+offset,3.725))
            q=c+offset*Z-.033*Z
            disc(alu,p,Z,.015,.091,12)
            disc(steel,q,X,.017,.092,12)
            cable(m,[p,p-.183*Z-.124*X*s,p-.357*Z-.149*X*s+.024*Y,
                     p-.674*Z-.177*X*s+.057*Y,
                     c-.16*X*s+(.82*offset-.17)*Z-.231*Y,c-.157*X*s+offset*Z-.066*Y,
                     c-.091*X*s+offset*Z-.028*Z,q],.011 if k!=2 else .014,10)
        for i in range(2):
            box(oxide,((1.267-.028*i)*s,y+.027*i,3.436-.282*i),(.056,.173,.032),.007)
        box(alu,(1.493*s,y,3.754),(.216,.264,.096),.016)
        g.finish()

for s,y in ((-1,7.85),(1,29.702)):
    section=zones['Linings and deck']
    g=Part('Temporary strap   %05.2f'%y)
    for h in (-1,1):
        t=s*h
        box(nylon,(s*(1.111+h*.011),y,2.094),(.019,.036,1.702),.005,(t*.501,0,0))
        for k in (-1,1):
            z=2.094+k*.745
            yy=y-k*t*.412
            box(steel,(s*1.121,yy,z),(.052,.063,.083),.007,(t*.501,0,0))
            rod(alu,(s*1.109,yy,z),(s*1.432,yy,z),.013)
    box(oxide,(s*1.091,y,2.094),(.031,.084,.102),.008)
    sticker('id5',(s*1.073,y,2.094),-s*X,.074)
    g.finish()


section=zones['Linings and deck']
# Split bundles at patch bays and spliced temporary hose runs.
for y,length,s,j in [(5.65,2.84,-1,7),(9.49,2.006,1,6),(13.82,3.2,1,9),(16.372,2.62,-1,8),
                       (20.107,1.51,1,4),(24.73,2.378,-1,7),(26.312,2.69,1,8),(28.209,1.76,-1,6),(32.748,3.334,1,11)]:
    g=Part(f'Cable tray and breakout   {y:05.2f}')
    for k in range(j):
        z=3.73-.036*(k%5)
        near=Vector((s*1.18,y,z))
        far=Vector((s*1.235,y+length,z-.039))
        m=[oxide,linen,trim,black,blue,black,linen,red,oxide,alu,liner][k]
        cable(m,[near+s*.148*X,near,near+.298*Y-.078*Z,
                 near+length*.476*Y-Z*(.196+.104*sin(k*1.89+y))-X*s*(.171+.026*k),
                 far-.378*Y-Z*(.116+.045*sin(k*1.26))-.075*s*X,far,far+s*.112*X],.009+(k%3)*.002,8,4)
    for yy in [y,y+length]:
        box(trim,(1.344*s,yy,3.618),(.159,.137,.289),.016)
        for k in [-1,1]:
            rod(steel,(1.311*s,yy+.057*k,3.719),(1.311*s,yy+.057*k,3.841),.018,8)
    g.finish()

# Equipment stripped for service. A hanging cover exposes the underside of the air return.
for s,y in [(-1,11.96),(1,17.14),(-1,26.79),(1,34.424)]:
    g=Part('Air return   /   service access')
    box(graphite,(s*1.404,y,3.423),(.132,.703,.386),.011)
    for k in [-1,1]:
        v=Vector((s*1.327,y+.163*k,3.419))
        ring(alu,v,X,.121,.142,.047,28)
        disc(black,v,X,.12,.041,28)
        for j in range(7):
            a=j*tau/7
            q=v-s*.027*X+.068*(Y*cos(a)+Z*sin(a))
            box(steel,q,(.021,.094,.033),.008,(a+.361,0,0))
        disc(oxide,v-.039*s*X,X,.038,.031,16)
    cover=Vector((s*1.115,y,3.221))
    box(trim,cover,(.368,.697,.029),.012,(0,-s*.146,0))
    for k in [-1,1]:
        rod(steel,cover-s*.146*X+.326*k*Y,cover+.207*s*X+.326*k*Y+.343*Z,.006)
        box(steel,cover+.184*s*X+.32*k*Y,(.076,.055,.037),.004)
    for k in range(13):
        box(oxide,cover+(k-6)*.045*Y-.017*Z,(.271,.017,.003),0,(0,-s*.146,0))
    g.finish()

# Scratched ESD mat, curled work permit, tethered driver and scattered retainers
section=zones['01  Workshop']
g=Part('Workshop   /   loose hardware')
for i in range(94):
    q=Vector((rng.uniform(1.053,1.57),rng.uniform(6.929,9.948),1.85996))
    box(trim if i%3 else black,q,(rng.uniform(.013,.122),.00081,.0003),0,(0,0,rng.uniform(-.8,.8)))
for i in range(8):
    q=Vector((rng.uniform(1.123,1.268),rng.uniform(7.793,7.99),1.874))
    disc(steel,q,Z,.012,.028,6)
    ring(alu,q+.015*Z,Z,.005,.011,.004,12)
u=Vector((-.95,.316,0))
p=Vector((1.412,7.928,1.89))
for d,r,l,m in ((.0,.023,.038,oxide),(.031,.024,.032,blue),(.102,.028,.123,black),
                (.167,.029,.029,blue),(.193,.023,.027,alu),(.214,.013,.033,oxide),
                (.256,.005,.072,chrome),(.298,.006,.018,steel)):
    disc(m,p+u*d,u,r,l,20)
for i in range(11):
    q=p+u*(.059+i*.008)
    disc(blue if i in (1,6) else graphite,q,u,.0295,.0026,16)
for j in (-1,1):
    q=p+.128*u+.027*j*Vector((.316,.95,0))
    rod(blue,q-.057*u,q+.027*u,.005)
box(orange,p+.046*u+.023*Z,(.02,.011,.009),.002,(0,0,-.31))
disc(alu,p-.024*u,u,.015,.025,12)
for j in range(3):
    q=p-(.023+.006*j)*u
    disc(black,q,u,.016,.003,12)


cable(black,[(1.439,7.92,1.89),(1.534,7.852,1.872),(1.688,7.933,1.867),(1.681,8.099,1.901),(1.791,8.133,2.158)],.005,6)
for i in range(4):
    p=Vector((1.453,8.982+.093*i,1.875))
    ring(oxide if i%2 else alu,p,Z,.029,.033,.031,24)
g.finish()

bevel_profile.cache_clear()




# A removed ECU in the transfer bay. Its captive fasteners and connector caps stay on tethers.
section=zones['02  Samples']
g=Part('Contamination barrier   /   staged consumables')
for j in range(6):
    p=Vector((1.184+.137*(j//3),14.382+.141*(j%3),1.865))
    disc(steel,p+.021*Z,Z,.048,.046,18)
    ring(oxide,p+.047*Z,Z,.037,.044,.014,18)
    disc(black,p+.044*Z,Z,.036,.003,16)
    if j%2:
        disc(alu,p+.059*Z,Z,.051,.02,16)
        box(tape,p+.069*Z,(.074,.031,.003),0,(0,0,.21*j))
for i in range(2):
    v=Vector((-1.017,16.323+.743*i,2.89))
    box(tape,v,(.018,.226,.042),.004,(.08*(-1)**i,0,0))
    rod(black,v+X*.014-Y*.071,v+X*.014+Y*.024,.004,6)
for h in [-1,1]:
    p=Vector((-1.046,16.753+h*1.028,2.645))
    for j in range(6):
        q=p+X*.032+(.106*j-.265)*Z
        disc(steel,q,X,.025,.027,16)
        disc(oxide,q+X*.019,X,.013,.014,6)
g.finish()

# Padded restraints hung from upper lockers where loose material might drift.
for region,s,y,z,tilt in [
    ('01  Workshop',-1,11.831,2.812,.074),
    ('01  Workshop',1,11.086,2.39,-.081),
    ('02  Samples',1,18.11,2.706,.173),
    ('03  Operations',-1,30.41,2.636,-.124),
    ('03  Operations',1,24.629,2.599,.052),
    ('04  Utilities',-1,34.173,2.204,-.14)]:
    section=zones[region]
    g=Part(f'Containment sling {y:05.2f}')
    p=Vector((1.131*s,y,z))
    m=fabric if s<0 else liner
    n=-s*X
    horizontal=Y*cos(tilt)+Z*sin(tilt)
    vertical=Z*cos(tilt)-Y*sin(tilt)
    # A folding tool apron. Reinforced backcloth and two overstuffed rows of pockets.
    p+=.047*n
    for row,count in ((0,1),(1,3),(2,2)):
        for j in range(count):
            q=p+horizontal*.487*((j+.5)/count-.5)+vertical*([0,.004,-.164][row])
            width=.488/count
            height=(.511,.193,.136)[row]
            points,faces=[],[]
            for k in range(17):
                u=k/8-1
                for l in range(11):
                    v=l/5-1
                    bulge=(1-u*u)**.43*(v+1)**.46
                    depth=.007*sin(u*12+v*5+y)+.004*sin(v*12+j)
                    if row:
                        depth+=.008+.063*bulge
                    point=q+horizontal*(u*width/2)+vertical*(v*height/2-.023*bulge)+n*depth
                    points.append(point)
                    if k*l:
                        idx=k*11+l
                        faces.append((idx-12,idx-1,idx,idx-11))
            g.add(m if row!=2 else sage,points,faces,range(len(faces)))
            edge=[points[i*11+10] for i in range(17)]
            cable(linen if row else nylon,edge,.006,5,1)
            if row==1:
                for k in range(1+(j==1)):
                    a=q+n*.043+vertical*.088+horizontal*(.024*k-.009)
                    axis=vertical+horizontal*sin(y*21+j)*.16
                    if j==0:
                        box(tape,a,(.024,.106,.139),.004,(tilt-.082,0,0))
                        sticker('id'+str(int(y)%26),a+n*.013+vertical*.043,n,.095,tilt=-s*(tilt-.082))
                    else:
                        disc([blue,black,red][j-k],a,axis,.013,.147,10)
                        disc(alu,a+axis*.07,axis,.013,.012,10)
                        disc(graphite,a+axis*.082,axis,.014,.016,10)
            if row==2:
                a=q+n*.079
                box(liner,a,(.009,.117,.035),0,(tilt,0,0))
                sticker('id'+str((int(y)+j)%26),a+n*.006,n,.103,.031,tilt=-tilt*s)
    for k in [-1,1]:
        v=p+horizontal*(k*.179)+vertical*.173
        path=[v,v+.082*vertical+.031*n,v+.189*vertical-.086*n,v-.242*n+.213*vertical,v-.346*n+.139*vertical]
        webbing(nylon,path,[horizontal*.018]*len(path))
        disc(alu,v+n*.012,n,.013,.013,10)
        cable(liner,[p+horizontal*.237*k+vertical*t for t in [-.235,-.111,.094,.243]],.006,5,2)
    sticker('id'+str(int(y)%26),p+n*.011+vertical*.191,n,.173,tilt=-s*tilt)
    g.finish()


section=zones['Linings and deck']
for y,s,width in [(6.741,1,2.127),(11.761,-1,1.621),(14.548,-1,2.219),(21.133,1,1.507),
                  (26.287,-1,1.641),(29.558,1,1.542),(35.217,1,2.415)]:
    g=Part(f'Power and uplink   {y:05.2f}')
    for k in range(6):
        v=Vector((.517*s,y-.236+.047*k,3.883))
        w=Vector((1.41*s,y-.167+.051*k,3.606))
        cable([blue,oxide,oxide,steel,black,liner][k],[v,v-.174*Z-.106*X*s,
              v-.216*Z+.168*X*s,v+.517*X*s-Z*(.196+.047*sin(k*1.822)),w-.287*X*s-.186*Z,w-.104*X*s,w],.012,6,4)
        disc(alu,w,X,.022,.104,8)
    p=Vector((1.356*s,y-.137,3.626))
    box(oxide,p,(.091,.42,.257),.013)
    sticker('id'+str(int(y)%26),p-.047*s*X,-s*X,.186)
    if width>1.9:
        for h in [-1,1]:
            v=Vector((s*.663,y+.354*h,3.851))
            rod(steel,v,v-.149*Z,.014,6)
            disc(alu,v-.058*Z,Z,.026,.091,8)
    g.finish()
