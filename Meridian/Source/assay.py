"""M03 sample isolator, flight fittings and curved service liner. All dimensions in metres."""
section=bpy.data.collections.new("M03  /  Contamination control")
scene.collection.children.link(section)
face=bpy.data.materials["M03 | Blasted 316L satin"]
graph=face.node_tree
bs=graph.nodes["Principled BSDF"]
bs.inputs["Metallic"].default_value=.72
bs.inputs["Anisotropic"].default_value=.24
coords=next(n for n in graph.nodes if n.type=='TEX_COORD')
mill=graph.nodes.new("ShaderNodeVectorMath")
mill.operation='MULTIPLY'
mill.location=(-935,-630)
mill.inputs[1].default_value=(7,9,244)
graph.links.new(coords.outputs["Object"],mill.inputs[0])
grain=graph.nodes.new("ShaderNodeTexNoise")
grain.location=(-696,-624)
grain.inputs["Scale"].default_value=1
grain.inputs["Detail"].default_value=2
graph.links.new(mill.outputs[0],grain.inputs[0])
finish=graph.nodes.new('ShaderNodeMapRange')
finish.location=(-435,-575)
finish.inputs['To Min'].default_value=.343
finish.inputs['To Max'].default_value=.553
graph.links.new(grain.outputs[0],finish.inputs[0])
graph.links.new(finish.outputs[0],bs.inputs['Roughness'])
smear=graph.nodes.new("ShaderNodeTexImage")
smear.location=(-701,-1190)
smear.image=next(i for i in bpy.data.images if i.name.startswith("handling.png"))
smear.projection='BOX'
graph.links.new(coords.outputs["Object"],smear.inputs[0])
channels=graph.nodes.new('ShaderNodeSeparateColor')
channels.location=(-436,-998)
graph.links.new(smear.outputs[0],channels.inputs[0])
for i,tint in enumerate([(.144,.141,.127,1),(.689,.677,.626,1)]):
    patina=graph.nodes.new("ShaderNodeMixRGB")
    patina.location=(-305+227*i,480)
    graph.links.new(channels.outputs[i],patina.inputs[0])
    graph.links.new(bs.inputs["Base Color"].links[0].from_socket,patina.inputs[1])
    patina.inputs[2].default_value=tint
    graph.links.new(patina.outputs[0],bs.inputs["Base Color"])
for node in graph.nodes:
    if node.type=='BUMP':
        node.inputs['Distance'].default_value=.00017
    if node.type=='TEX_NOISE' and node.inputs['Scale'].default_value>300:
        node.inputs['Scale'].default_value=113

plate=material("Isolator   /   anodised legends",(.5,.51,.48),.12,.47)
tree=plate.node_tree
printing=tree.nodes.new("ShaderNodeTexImage")
printing.location=(-480,330)
printing.image=bpy.data.images.load(str(assets/'assay.png'),check_existing=True)
printing.image.pack()
tree.links.new(printing.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
def legend(index,p,w,h):
    # Plates have a return lip. The ink lies just above the front enamel.
    box(oxide,Vector(p)+.003*X,(.006,w+.005,h+.005),.002)
    left=(index%4)*512
    top=(index//4)*224
    height=128 if index>=16 else 224
    corners=((0,0),(1,0),(1,1),(0,1))
    g.maps.append((len(g.faces),[((left+3+506*u)/2048,1-(top+3+(height-6)*(1-v))/1024) for u,v in corners]))
    g.add(plate,[Vector(p)-X*.0009-Y*(w*(u-.5))+Z*(h*(v-.5)) for u,v in corners],[(0,1,2,3)])

def socket_head(p,r=.009):
    disc(oxide,p,X,r*1.26,.004,14)
    disc(alu,p-.004*X,X,r,.006,12)
    disc(black,p-.0075*X,X,r*.54,.0016,6)

# Keep the original glass, through-bores, 316L weldment and actual rock scans.
row=12.885
g=Part("ISO 02   /   compression flanges and bayonet retainers")
for j in range(4):
    p=Vector((1.026,row+.782-.519*j,2.172))
    ring(oxide,p,X,.176,.209,.018,80)
    ring(alu,p-.011*X,X,.179,.204,.014,80)
    ring(steel,p-.021*X,X,.178,.187,.012,80)
    ring(black,p-.047*X,X,.137,.151,.022,80)
    ring(face,p-.065*X,X,.114,.148,.017,80)
    ring(oxide,p-.077*X,X,.108,.117,.013,80)
    for k in range(12):
        a=(k+.5)*tau/12
        direction=Y*cos(a)+Z*sin(a)
        socket_head(p-.02*X+.194*direction,.0083)
    for k in range(3):
        a=k*tau/3+.238*j
        d=Y*cos(a)+Z*sin(a)
        tangent=X.cross(d)
        q=p-.083*X+.147*d
        ring(alu,p-.078*X,X,.124,.145,.019,17,a+.084,1.681)
        ring(oxide,p-.089*X,X,.133,.138,.003,15,a+.25,1.421)
        ring(blue if k else yellow,p-.093*X,X,.126,.144,.004,6,a+.19,.133)
        # Short tool slips on the bayonet shoulder terminate at the detent.
        for scuff in range((k+j*2)%4+1):
            bearing=a+.362+.211*scuff+.038*j
            radius=.128+.0024*((2*j+scuff)%3)
            ring(face,p-.088*X,X,radius,radius+.0014,.0019,6,bearing,.076+.031*k)
        rod(steel,q+.03*X,q-.017*X,.017,12)
        rod(oxide,q-.018*X,q-.018*X+.055*tangent,.012)
        rod(red if not k else alu,q-.021*X+.049*tangent,q-.021*X+.093*tangent-.022*d,.012)
        socket_head(q-.031*X,.0075)
    for side in (-1,1):
        for k in (-1,0,1):
            socket_head(p+side*.227*Y+k*.193*Z-.002*X,.009)
    legend(12+j,p-.009*X-.236*Z,.139,.047)
    box(oxide,p-.001*X-.272*Z,(.009,.506,.013),.003)
    for k in range(3):
        ring(steel,p-.085*X,X,.098+k*.003,.101+k*.003,.014,80)
for side in (-1,1):
    q=Vector((1.018,row+side*1.053,2.655))
    box(black,q,(.046,.058,.494),.012)
    box(alu,q-.026*X,(.026,.041,.491),.005)
    for k in range(6):
        socket_head(q-.041*X+(k-2.5)*.087*Z)
    for i in range(4):
        q=Vector((.989,row+side*(1.071-i*.153),1.847))
        box(oxide,q,(.088,.14,.064),.009)
        for k in range(5):
            box(steel,q-.048*X+(k-2)*.022*Y,(.012,.006,.047),.002,(.21,0,0))
# Visor with a recessed task strip and thin black return flaps.
q=Vector((1.012,row,3.014))
box(oxide,q,(.148,2.315,.153),.017)
box(trim,q-.071*X,(.035,2.283,.125),.009)
box(graphite,q-.023*X-.084*Z,(.11,2.245,.019),.004)
box(lamp_white,q-.018*X-.095*Z,(.061,2.114,.008),.003)
box(black,q-.086*X-.082*Z,(.02,2.285,.043),.005)
for i in range(24):
    box(oxide,q-.029*X-.101*Z+(i-11.5)*.088*Y,(.081,.004,.023),.002)
for i in range(13):
    socket_head(q-.091*X+.049*Z+(i-6)*.179*Y,.0064)
legend(0,q-.097*X+.744*Y,.652,.08)
legend(1,q-.097*X+.043*Y,.572,.08)
legend(10,q-.097*X-.505*Y,.312,.082)
legend(11,q-.097*X-.883*Y,.287,.082)
for k in range(3):
    disc([ok,hold,black][k],q-.099*X-(.275+.026*k)*Y,X,.009,.009,16)
g.verts=[sample_rail@Vector(v) for v in g.verts]
g.finish()

# Two removable inner liners have been turned out over the lower rim. Sections
# become flattened where rubber sags. The four internal half-suits remain sealed.
rubber=material('Chlorobutyl   /   amber liners',(.393,.338,.231),.003,.429,.187)
bs=rubber.node_tree.nodes['Principled BSDF']
bs.inputs['Sheen Weight'].default_value=.024
bs.inputs['Coat Weight'].default_value=.119
bs.inputs['Coat Roughness'].default_value=.368
for node in rubber.node_tree.nodes:
    if node.type=='BUMP':
        node.inputs['Distance'].default_value=.00013
    if node.type=='TEX_NOISE' and node.inputs['Scale'].default_value>300:
        node.inputs['Scale'].default_value=107
# The pale fluoropolymer top dip is distinct from the warm, undipped cuff.
grip=material('Chlorobutyl   /   reinforced palm',(.315,.422,.403),0,.493,.214)
for node in grip.node_tree.nodes:
    if node.type=='BUMP':
        node.inputs['Distance'].default_value=.00009
    elif node.type=='TEX_NOISE' and node.inputs['Scale'].default_value>300:
        node.inputs['Scale'].default_value=132
grip_bs=grip.node_tree.nodes['Principled BSDF']
grip_bs.inputs['Coat Weight'].default_value=.061
grip_bs.inputs['Sheen Weight'].default_value=.038
grip_bs.inputs['Coat Roughness'].default_value=.352
# The dip recedes unevenly over the folded wrist. Keep the settled seam and
# pressure seal intact, with colour interpolated on the original vertices.
grip_tree=grip.node_tree
dip=grip_tree.nodes.new('ShaderNodeAttribute')
dip.attribute_name='dip_depth'
dip.location=(-610,620)
finish_mix=grip_tree.nodes.new('ShaderNodeMixRGB')
finish_mix.location=(-276,388)
finish_mix.inputs[1].default_value=(.351,.301,.206,1)
grip_tree.links.new(dip.outputs['Fac'],finish_mix.inputs[0])
grip_tree.links.new(grip_bs.inputs['Base Color'].links[0].from_socket,finish_mix.inputs[2])
grip_tree.links.new(finish_mix.outputs['Color'],grip_bs.inputs['Base Color'])
dipped_sections=[]

def relaxed_digits(shell,side):
    # Each digit has 18 closed courses. The opposing moulds run in opposite
    # order. Keep the web vertices and the fold shared with the palm fixed.
    shell=shell.copy()
    assert shell.shape==(4482,3)
    cuts=(3042,3276,3528,3780,4014,4482)
    taper=(.906,.974,.899,.787,.953)
    drop=(.0019,-.0034,-.0006,.0059,.001)
    spread=(.0046,.0015,-.0011,-.0047,.0026)
    u=np.linspace(0,1,18)
    blend=np.minimum(1,u/.252)
    blend=blend*blend*(3-2*blend)
    for k,(start,end) in enumerate(zip(cuts,cuts[1:])):
        finger=k if side==1 or k==4 else 3-k
        rings=shell[start:end].reshape(18,-1,3)
        centres=rings.mean(axis=1,keepdims=True)
        radial=rings-centres
        # Small compression folds on the two knuckles, a wider contact
        # cushion behind the tip and a flatter, tapered terminal section.
        first=.356+.024*finger
        second=.681-.014*finger
        width=1+(taper[finger]-1)*blend
        width+=.079*np.exp(-((u-first+.069)/.067)**2)
        width-=.113*np.exp(-((u-first)/.043)**2)
        width-=.128*np.exp(-((u-second)/.046)**2)
        width+=.057*np.exp(-((u-.797)/.072)**2)
        width-=.064*u**3
        if finger==4:
            width=1+(width-1)*.69
        rings[:]=centres+radial*width[:,None,None]
        rings[:,:,1]+=((1 if side==1 else -1)*spread[finger]*u**1.53)[:,None]
        rings[:,:,2]+=(drop[finger]*u**1.66)[:,None]
        rings[:,:,0]+=((1 if side==1 else -1)*(.001+.0014*finger)*np.sin(u*1.9)*u)[:,None]
    # Vary the edge of the wrist coating by angle and by the folds in the sleeve.
    index=np.arange(len(shell))
    course=index//48
    phase=(index%48)*(2*np.pi/48)
    depth=np.clip((course+1.94*np.sin(phase+side)+.74*np.sin(3*phase)-37.6)/11.3,0,1)
    depth=depth*depth*(3-2*depth)
    # Raised metacarpal ridges and diagonal impressions fade towards both webs.
    x,y,z=shell.T
    along=np.clip((-z-.224)/.101,0,1)
    centre=np.interp(-z,[.22,.288,.345],[-.133,-.136,-.141] if side==1 else [-.165,-.176,-.188])
    near=np.clip((centre-x)/.011,0,1)
    bend=-z+.17*y*(1 if side==1 else -1)
    crease=.0026*np.exp(-((bend-.279)/.005)**2)+.0015*np.exp(-((bend-.288)/.004)**2)
    arches=.0019*np.cos(2*np.pi*(y+.071*z)/.031)*np.exp(-((z+.306)/.023)**2)
    x+=(np.maximum(0,np.sin(np.pi*along))**.82*near*(crease+arches))
    return shell,depth.astype('f')

g=Part("ISO 02   /   turned-out gauntlet liners")
# Each stationary seal retains a flexible inner diaphragm, even when the
# liner has been inverted. Stowed ports carry the bayonet-locked dust lid.
for j in range(4):
    p=Vector((.969,row+.782-.519*j,2.172))
    ring(black,p+.004*X,X,.087,.11,.017,64)
    if j in (0,3):
        disc(oxide,p+.021*X,X,.101,.028,64)
        disc(face,p+.009*X,X,.08,.01,64)
        ring(steel,p+.003*X,X,.064,.072,.005,48)
        box(graphite,p+.002*X,(.009,.118,.049),.004)
        legend(12+j,p-.004*X,.107,.042)
        for side in (-1,1):
            socket_head(p-.002*X+side*.053*Z,.0067)
        ring(yellow,p-.004*X,X,.079,.088,.006,7,1.44,.24)
        continue
    # Settled elastic mesh, in metres relative to the clamp. The folds are
    # static, so the camera sees no deformation or simulation between frames.
    import numpy as np
    with np.load(assets/f'liner{j}.npz') as sleeve:
        molded,dip_weight=relaxed_digits(sleeve['verts'],j)
        skin=[p+Vector(v) for v in molded]
        dipped_sections.append((len(g.verts),dip_weight))
        triangles=sleeve['faces'].tolist()
        # The mould has 48 vertices per course. The second dip stops short
        # of the forearm. Both coatings use a single watertight surface.
        g.add(rubber,skin,triangles,range(len(triangles)))
        coating=g.slots.setdefault(grip,len(g.slots))
        edge=48*33
        for index,tri in enumerate(triangles,len(g.ids)-len(triangles)):
            if min(tri)>=edge:
                g.ids[index]=coating

    ring(steel,p-.006*X,X,.088,.103,.014,64)
    ring(black,p-.011*X,X,.089,.096,.008,64)
    if j==2:
        saddle=p-.133*X-.207*Z
        rod(steel,saddle-.146*Y,saddle+.146*Y,.0181,48)
        for sign in (-1,1):
            peg=saddle+sign*.139*Y
            disc(oxide,peg,Y,.022,.024,20)
            disc(black,peg+sign*.016*Y,Y,.016,.006,16)
            rod(face,peg,peg+.19*X,.011,16)
            disc(steel,peg+.173*X,X,.026,.021,20)
            socket_head(peg+.162*X,.009)
# The tool apron sits behind, never intersecting the loose fingers.
# A matte front hides the high-sheen lip and the two end fasteners.
q=Vector((.944,row,1.754))
apron_finish=material('Isolator   /   phenolic sill',(.035,.041,.042),.047,.683,.211)
box(graphite,q,(.027,2.016,.23),.011)
box(apron_finish,q-.014*X,(.014,1.309,.212),.006)
box(oxide,q-.012*X+.112*Z,(.018,1.986,.014),.005)
for side in (-1,1):
    for high in (-1,1):
        socket_head(q-.023*X+side*.624*Y+high*.074*Z,.008)
    box(steel,q-.022*X+side*.527*Y,(.011,.061,.019),.003)
box(oxide,q-.029*X,(.049,.184,.049),.006)
box(alu,q-.057*X,(.021,.139,.063),.009)
box(black,q-.068*X,(.003,.066,.014),.001)
for side in (-1,1):
    p=q-.017*X+side*.831*Y
    box(black,p,(.012,.326,.083),.006)
    for k in (-1,1):
        socket_head(p-.006*X+k*.134*Y,.008)
    for k in range(8):
        box(oxide,p-.009*X+(k-3.5)*.028*Y,(.009,.016,.074),.002)
g.verts=[sample_rail@Vector(v) for v in g.verts]
g.finish()
liner_mesh=bpy.data.objects['M03 | '+g.name].data
dip_values=np.zeros(len(liner_mesh.vertices),dtype='f')
for first,weights in dipped_sections:
    dip_values[first:first+len(weights)]=weights
liner_mesh.attributes.new('dip_depth','FLOAT','POINT').data.foreach_set('value',dip_values)

# The pressure take-off is outside the pane. Both ferrules have a return to the manifold.
g=Part('ISO 02   /   boost gauge, vacuum manifold and isolated feed')
q=Vector((1.011,row-1.241,2.553))
box(oxide,q+.094*X-.011*Y-.073*Z,(.107,.272,.858),.019)
box(trim,q+.037*X-.011*Y-.071*Z,(.024,.256,.828),.009)
for i in (-1,1):
    box(steel,q+.118*X+.126*Y+i*.303*Z,(.129,.151,.044),.006)
    socket_head(q+.022*X+.099*Y+i*.365*Z)
    socket_head(q+.022*X-.112*Y+i*.365*Z)
gauge=q+.134*Z
disc(black,gauge,X,.111,.087,48)
ring(alu,gauge-.022*X,X,.093,.109,.067,64)
disc(ivory,gauge-.049*X,X,.094,.006,64)
ring(oxide,gauge-.055*X,X,.089,.094,.003,64)
ring(red,gauge-.053*X,X,.073,.082,.0017,16,3.13,.694)
for k in range(41):
    a=-.641+4.426*k/40
    v=Y*cos(a)+Z*sin(a)
    rod(black,gauge-.055*X+.086*v,gauge-.055*X+(.065 if k%5==0 else .077)*v,.0021,6)
needle=Y*cos(1.19)+Z*sin(1.19)
rod(red,gauge-.062*X-.021*needle,gauge-.062*X+.076*needle,.0042,10)
disc(oxide,gauge-.063*X,X,.012,.011,16)
legend(10,gauge-.063*X-.039*Z,.074,.024)
legend(2,q+.014*X+.277*Z,.194,.053)
legend(3,q+.013*X-.358*Z,.148,.053)
for j in range(2):
    v=q-.057*X-(.085+.174*j)*Z
    disc(steel,v+.032*X,X,.048,.12,12)
    disc(brass,v-.012*X,X,.041,.022,6)
    disc(black,v-.034*X,X,.022,.036,16)
    ring(red if not j else blue,v-.064*X,X,.046,.059,.017,32)
    for k in range(3):
        d=cos(tau*k/3+.65*j)*Y+sin(tau*k/3+.65*j)*Z
        rod(oxide,v-.048*X,v-.063*X+.054*d,.007)
    disc(alu,v-.06*X,X,.014,.026,8)
    socket_head(v-.076*X)
    outlet=v+.045*X
    yy=-.118-.035*j
    a=outlet+yy*Y
    b=Vector((.965+j*.044,a.y,2.83+j*.047))
    end=Vector((1.12,row-1.077,2.852+j*.053))
    cable(steel,[outlet,a+.032*Y,a+.03*Z,b-.044*Z,b+.031*Y,end-.095*Y,end],.011,12)
    for p in (a+.024*Y,outlet-.063*Y,end-.073*Y):
        disc(alu,p,Y,.019,.034,6)
        disc(oxide,p+.015*Y,Y,.017,.005,10)
    for t in (.29,.65):
        disc(oxide,a.lerp(b,t),Z,.016,.023,12)
    end=Vector((1.047,row-1.092,1.785+j*.047))
    cable(steel,[outlet,outlet-.062*Z,end-.144*Y,end-.071*Y,end],.009,12)
    disc(alu,end,Y,.019,.071,6)
for j in range(4):
    lane=row+(j-1.5)*.252
    seat=Vector((1.376,lane,2.489))
    legend(6+j,seat-.228*X-.047*Z,.211,.057)
    ring(alu,seat+.022*Z,Z,.09,.101,.012,40)
    for a in [pi-.92,pi+.92,.03]:
        v=cos(a)*X+sin(a)*Y
        tangent=Z.cross(v)
        base=seat+.093*v+.008*Z
        disc(oxide,base,Z,.013,.032,10)
        grip=base+.041*Z-.042*v
        rod(steel,base,grip,.0058)
        rod(black,grip-.019*tangent,grip+.019*tangent,.0082)
    for k in range(3):
        rod(oxide,seat+Y*.11+(k-1)*.042*Z-.151*X,seat+Y*.11+(k-1)*.042*Z+.108*X,.0046)
# Balance, tweezers and a tethered inspection wand inside the isolation boundary.
p=Vector((1.31,row-.788,2.471))
box(oxide,p,(.304,.365,.057),.009)
disc(alu,p+.043*Z,Z,.131,.028,40)
disc(face,p+.065*Z,Z,.103,.018,48)
disc(black,p+.089*Z,Z,.051,.031,24)
ring(alu,p+.107*Z,Z,.043,.053,.012,32)
legend(8,p-.164*X,.232,.043)
q=p+.092*X-.132*Y
rod(steel,q,q+.345*Z,.013,16)
disc(alu,q+.246*Z,Z,.027,.086,14)
elbow=q+.234*Z-.113*X+.081*Y
rod(oxide,q+.247*Z,elbow,.012)
disc(alu,elbow,X,.023,.04,16)
for side in (-1,1):
    jaw=elbow+.044*Y+side*.031*X-.07*Z
    rod(steel,elbow,jaw,.0062)
    rod(steel,jaw,jaw-.046*Z-.019*side*X,.0046)
cable(black,[q+.337*Z,q+.384*Z+.063*Y,q+.365*Z+.213*Y,q+.395*Z+.472*Y],.005)
g.verts=[sample_rail@Vector(v) for v in g.verts]
g.finish()

# Right-hand liner follows the pressure cylinder. The padded rectangles attach
# at the edges, not on the faces of the electrical boxes already in this bay.
g=Part("M03   /   radial stringers, stitched insulation and service anchors")
rng_iso=Random(713)
for y0,y1 in [(10.781,11.906),(11.93,12.77),(14.24,14.612),(15.429,16.22),(16.24,17.04),(17.13,18.789)]:
    intervals=[-.66,-.393,-.148,.137,.382,.597]
    for index,(a0,a1) in enumerate(zip(intervals,intervals[1:])):
        pts,faces=[],[]
        pad=rng_iso.uniform(.024,.046)
        for k in range(17):
            v=k/16
            a=a0+.004+(a1-a0-.008)*v
            radial=cos(a)*X+sin(a)*Z
            for i in range(19):
                u=i/18
                loft=(sin(u*pi)*sin(v*pi))**.56
                crease=.005*sin(46*u+9*v+5*index)*cos(13*v-3*u)+.004*cos(26*v-17*u+index)
                radius=2.309-(pad+crease)*loft-.004*sin(5*u+12*v)
                pts.append(Z*2.65+Y*(y0+u*(y1-y0))+radial*radius)
                if i and k:
                    n=k*19+i
                    faces.append((n,n-19,n-20,n-1))
        g.add(liner if index%3 else linen,pts,faces,range(len(faces)))
        q=Vector((0,y0,2.65))+2.289*(cos(a0)*X+sin(a0)*Z)
        rod(sage,q,q+Y*(y1-y0),.0092,8)
        rod(linen,q-.006*X,q+Y*(y1-y0)-.006*X,.0061,8)
    c=Vector((0,y0,2.65))
    ring(oxide,c,-Y,2.239,2.332,.063,38,-.661,1.314)
    ring(alu,c,-Y,2.211,2.247,.081,38,-.661,1.314)
    for k in range(7):
        a=-.551+.173*k
        d=X*cos(a)+Z*sin(a)
        t=-X*sin(a)+Z*cos(a)
        q=c+2.209*d
        disc(steel,q,d,.016,.026,8)
        disc(black,q-.014*d,d,.008,.004,6)
        if k in (1,3,5):
            box(oxide,q-.021*d,(.043,.112,.073),.009,(0,-a,0))
            cable(alu,[q-.039*d-Y*.035,q-.086*d-Y*.031,q-.09*d+Y*.031,q-.039*d+Y*.035],.008)
            box(sage,q-.071*d-.051*t,(.014,.043,.143),.005,(0,-a,.03))
for lo,hi in [(10.706,11.753),(15.415,16.474)]:
    y=(lo+hi)*.5
    for z in (1.741,3.374):
        x=2.061 if z<2 else 2.104
        q=Vector((x,y,z))
        box(oxide,q,(.128,hi-lo,.165),.012)
        box(trim,q-.066*X,(.022,hi-lo-.031,.108),.006)
        for j in range(5):
            socket_head(q-.078*X+Y*(j-2)*.207)
        legend(16 if z>2 else 17,q-.085*X,.324,.046)
    for j,mat in enumerate((black,blue,steel,black)):
        x=2.125-.021*j
        y=lo+.164+.052*j
        cable(mat,[(x-.042,y,3.313),(x,y,3.14),(x+.023,y+.051,2.88),
                   (x+.021,y+.053,2.232),(x-.073,y+.058,1.938),(x-.092,y+.19,1.774)],.017 if j!=2 else .011)
        for z in (3.131,2.756,2.143):
            disc(alu,(x+.016,y+.05,z),Z,.023,.023,10)
    q=Vector((2.161,lo+.746,2.515))
    box(trim,q,(.163,.348,.607),.026)
    box(oxide,q-X*.089,(.04,.316,.573),.014)
    box(ivory,q-X*.115,(.023,.292,.544),.01)
    for k in (-1,1):
        for j in (-1,1):
            socket_head(q-.129*X+.121*k*Y+.241*j*Z)
    legend(17,q-.135*X+.171*Z,.231,.056)
    for k in range(4):
        box(oxide,q-.127*X+(.092-.038*k)*Z,(.019,.205,.016),.004)
    for k in range(2):
        a=q-.139*X-.147*Z+(.061-.122*k)*Y
        disc(alu,a,X,.048,.067,12)
        disc(black,a-.035*X,X,.039,.054,16)
        cable(black if k==0 else sage,[a-.054*X,a-.095*X-.039*Z,
             a-.072*X-.298*Z,a-.006*X-.413*Z,a-.031*X-.566*Z],.015)
    for k in range(24):
        q=Vector((1.983,lo+.28+rng_iso.random()*.56,1.72+rng_iso.random()*.077))
        rod(oxide,q,q+Y*rng_iso.uniform(.008,.078)+Z*rng_iso.uniform(-.008,.008),.0014,6)
    for k in range(4):
        x=2.17 if k in (1,2) else 2.159
        a=Vector((x,lo+.281,2.147+.302*k))
        box(oxide,a,(.118,.272,.04),.009)
        box(alu,a-.132*X,(.023,.247,.032),.007)
        for j in (-1,1):
            rod(steel,a+j*.11*Y,a-.144*X+j*.11*Y,.007)
            socket_head(a-.145*X+j*.11*Y)
    for k in range(2):
        y=lo+.689+.122*k
        box(alu,(1.941,y,2.148),(.059,.068,.02),.004)
        rod(oxide,(1.936,y,2.148),(2.248,y,2.148),.011)
        socket_head(Vector((1.909,y,2.148)))
g.finish()
# Breakouts from both removable utility plates fasten to the lower cable trough.
g=Part('M03   /   removable supply connections and equipment plinths')
for y in (10.52,15.045):
    base=Vector((1.537,y,1.328))
    box(oxide,base,(.306,.527,.351),.022)
    box(trim,base-.151*X,(.039,.493,.326),.013)
    box(black,base-.176*X,(.018,.445,.128),.006)
    legend(16 if y<12 else 17,base-.176*X+.111*Z,.301,.055)
    for i in range(3):
        p=Vector((1.402,y+(i-1)*.129,1.273))
        end=p-.097*X+.051*Z
        disc(alu,end+.061*X,X,.056,.11,8)
        disc(blue if i==0 else graphite,end+.027*X,X,.045,.079,16)
        ring(steel,end,X,.033,.047,.026,16)
        link=Vector((1.429,y+(i-1)*.129,1.576-.085*i))
        cable((black,liner,black)[i],[end+.02*X,end-.072*X+.027*Z,end-.081*X+.118*Z,
                                      link-.108*X+.046*Z,link],.021,10)
    for side in (-1,1):
        q=base+side*.215*Y-.129*Z
        socket_head(q-.174*X)
        box(alu,q-.092*Z,(.343,.059,.198),.007)
        box(graphite,q-.19*Z,(.397,.138,.024),.005)
        disc(steel,q-.155*X-.172*Z,Z,.023,.027,6)
for side in (-1,1):
    p=sample_rail@Vector((1.213,row+side*.719,1.012))
    r=math.radians(48)
    box(oxide,p,(.592,.402,.03),.009,(0,0,r))
    for j in (-1,1):
        for k in (-1,1):
            q=p+sample_rail.to_3x3()@Vector((j*.206,k*.164,.021))
            disc(steel,q,Z,.024,.015,16)
            disc(oxide,q+.012*Z,Z,.016,.016,6)
g.finish()

# Rectangles use the long axis along the actual header. The gimbal's Y-up
# rotation would otherwise turn the fitted light into a narrow vertical streak.
for ob in scene.objects:
    if ob.type=='LIGHT' and ob.name.startswith('M03 | Task lighting') and 12.62<ob.location.y<12.91 and .98<ob.location.x<1.37:
        ob.data.energy=13.2 if ob.location.z>2.9 else 8.7
        ob.data.specular_factor=.105
        ob.data.size,ob.data.size_y=ob.data.size_y,ob.data.size
        direction=ob.rotation_euler.to_matrix()@(-Z)
        v=sample_rail.to_3x3()@Y
        w=direction.cross(v).normalized()
        ob.rotation_euler=Matrix((w.cross(direction),-w,-direction)).transposed().to_euler()
panel_light(sample_rail@Vector((.661,row+.245,3.282)),(1.693,.224),13.2,(.965,.937,.889),
            sample_rail.to_3x3()@Vector((.393,-.072,-1.078)))
panel_light((.882,11.161,3.854),(.263,.973),8.9,(.79,.878,1.),(.78,.143,-1.283))
