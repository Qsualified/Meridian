"""M03. Bead-blasted safety rails, segmented baffles, real cable grips and stowage webbing."""
section=bpy.data.collections.new("M03  /  Working deck hardware")
scene.collection.children.link(section)
railfinish=material("Non-slip blasted tubing",(.328,.364,.372),.673,.523,.205)
coat=material("Abraded lock carriage",(.433,.449,.452),.735,.447,.128)
for mat in (railfinish,coat):
    graph=mat.node_tree
    for node in graph.nodes:
        if node.type=='BUMP':
            node.inputs['Distance'].default_value=.00012
        if node.type=='TEX_NOISE' and node.inputs['Scale'].default_value>300:
            node.inputs['Scale'].default_value=103
    bs=graph.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value=.376
    texture=graph.nodes.new('ShaderNodeTexImage')
    texture.image=next(i for i in bpy.data.images if i.name.startswith("handling.png"))
    texture.projection='BOX'
    texture.location=(-825,-505)
    coords=next(n for n in graph.nodes if n.type=='TEX_COORD')
    graph.links.new(coords.outputs['Object'],texture.inputs[0])
    wear=graph.nodes.new('ShaderNodeMixRGB')
    wear.location=(-289,470)
    graph.links.new(texture.outputs[0],wear.inputs[0])
    graph.links.new(bs.inputs['Base Color'].links[0].from_socket,wear.inputs[1])
    wear.inputs[2].default_value=(.158,.141,.119,1)
    if mat==railfinish:
        # Thin transfer film on exposed aluminium. Retain local highlights.
        weight=graph.nodes.new('ShaderNodeMath')
        weight.operation='MULTIPLY'
        weight.inputs[1].default_value=.28
        weight.location=(-492,375)
        graph.links.new(texture.outputs[0],weight.inputs[0])
        graph.links.new(weight.outputs[0],wear.inputs[0])
        bs.inputs['Roughness'].default_value=.451
    graph.links.new(wear.outputs[0],bs.inputs['Base Color'])

for ob in scene.objects:
    if ob.name.startswith("M03 | Mezzanine  |  landing"):
        for slot in ob.material_slots:
            if slot.material in (steel,alu):
                slot.material=railfinish
    elif ob.name.startswith(("M03 | M03-E  |  inner knife","M03 | M03-E  |  egress cylinder","M03 | Egress  |  upper landing")):
        for slot in ob.material_slots:
            if slot.material in (steel,alu):
                slot.material=coat

g=Part("M03-E   /   index strip, hooks, dust returns and diffuser louvres")
port=Vector((9.032,24.4,7.56))
for i in (1,3):
    p=port+(.346+.533*i)*X+1.383*Z
    for k in (-1,1):
        box(oxide,p+k*.112*X,(.023,.672,.047),.006)
        box(alu,p+k*.318*Y,(.254,.029,.05),.004)
    for k in (-1,0,1):
        box(graphite,p+k*.154*Y,(.216,.01,.025),.003)
    for k in (-1,1):
        box(black,p+.038*Z+k*.251*Y,(.188,.062,.046),.007)
        disc(steel,p+k*.301*Y-.014*Z,Z,.013,.012,8)
# Polished lip is interrupted by seal retainers and witness tabs.
for k in range(12):
    a=tau*k/12+.119
    d=Y*cos(a)+Z*sin(a)
    t=X.cross(d)
    start=port+.024*X+1.351*d
    ring(oxide,port+.021*X,X,1.317,1.36,.059,13,a,.361)
    ring(coat,port-.013*X,X,1.322,1.351,.015,13,a+.031,.303)
    if k not in (2,3,8,9):
        q=start-.043*X
        box(railfinish,q,(.071,.118,.063),.009,(a,0,0))
        for j in (-1,1):
            disc(black,q-.038*X+j*.021*t,X,.012,.013,6)
        if k in (1,5,7,11):
            box(yellow,q-.041*X+.033*d,(.009,.049,.041),.002,(a,0,0))
# Neoprene wrap and saddles at the end of the visible crossover.
for x,y in [(5.05,26.26),(5.05,28.14),(-5.05,28.14)]:
    p=Vector((x,y,6.271))
    disc(oxide,p,Z,.058,.132,16)
    for side in (-1,1):
        ring(railfinish,p+Z*(.058*side),Z,.046,.061,.019,20)
    for j in range(3):
        ring(black,p+(.022*j-.022)*Z,Z,.055,.062,.009,20)
    disc(steel,p-.057*X,X,.016,.027,6)
for i in range(3):
    y=26.556+i*.507
    for z in (6.271,6.826):
        p=Vector((5.05,y,z))
        r=.034 if z<6.5 else .049
        disc(oxide,p,Y,r,.082,16)
        disc(steel,p+.038*Y,Y,r+.004,.009,16)
# Short anti-glare dividers span the actual face, millimetres above the grid.
for y in (19.78,24.214,30.222):
    for x in (-7.938,7.938):
        p=Vector((x,y,9.982))
        for j in range(5):
            box(oxide,p+X*(j-2)*.203,(.012,.666,.059),.004)
        for j in (-1,1):
            box(railfinish,p+Y*j*.326,(1.178,.029,.056),.005)
for j in (1,3):
    p=Vector((6.767,20.22+j*2.667,5.024))
    for k in (-1,1):
        box(oxide,p+X*.222*k,(.018,.32,.049),.005)
g.finish()
