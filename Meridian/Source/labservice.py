"""Assay cabinet and relay desk. This pass uses the M03 fabrication tools and local rail datums."""
section=bpy.data.collections.new("M03  /  Laboratory commissioning")
scene.collection.children.link(section)

# Sanitary steel faceplates and a matte, replaceable liner behind the dark
# samples. The polishing on the ring locks remains local to the actual locks.
cab=next(ob for ob in scene.objects if ob.name.startswith("M03 | Research   /   SEALED"))
sanitary=material('Blasted 316L satin',(.402,.424,.438),.84,.465,.105)
cab.data.materials[cab.data.materials.find('M03 | 316L stainless')]=sanitary
card=material('Sample contrast liner',(.455,.482,.497),.016,.72,.078)
g=Part("Assay cell   /   witness scale and guard")
row=12.885
box(card,(1.568,row,2.677),(.013,1.151,.454),.006)
for top in (2.474,2.875):
    rod(oxide,(1.548,row-.569,top),(1.548,row+.569,top),.0075,10)
for side in [-1,1]:
    for z in (2.501,2.838):
        disc(steel,(1.557,row+side*.545,z),X,.009,.019,8)
for i in range(4):
    lane=row+(i-1.5)*.252
    # Metric witness strip, centimetres. Set behind, never through, the scans.
    q=Vector((1.556,lane,2.755))
    box(ivory,q,(.01,.162,.035),.003)
    for k in range(10):
        tick=q-X*.006+Y*(k-4.5)*.01
        box(black,tick,(.002,.0098,.025 if k%2 else .009))
    sticker("id"+str(10+i),q-.004*X+.064*Z,-X,.147)
    base=Vector((1.174,lane,2.429))
    box(oxide,base,(.041,.221,.061),.004)
    sticker("id"+str(11+i),base-X*.021,-X,.163,.04)
# Stainless clamp edge and flat strip gasket, plus captive fasteners.
# Mount the lower fasteners on the steel sill below the silica opening.
for z in (2.396,2.899):
    box(black,(1.053,row,z),(.015,2.111,.018),.004)
    box(alu,(1.043,row,z+.012),(.012,2.102,.013),.002)
    for i in range(14):
        p=Vector((1.032,row+(i-6.5)*.155,z+.011))
        disc(chrome,p,X,.009,.014,14)
        disc(oxide,p-.007*X,X,.004,.002,6)
# Drip guard hides the actual back of the strip from the front glazing.
box(graphite,(1.145,row,2.901),(.033,2.101,.063),.005)
for y in [row-.816,row+.829]:
    box(alu,(1.102,y,2.89),(.086,.046,.05),.005)
g.verts=[sample_rail@Vector(v) for v in g.verts]
g.finish()
for light in scene.objects:
    if light.type=='LIGHT' and light.name.startswith('M03 | Task lighting') and .99<light.location.x<1.29 and 12.62<light.location.y<12.91:
        # Two existing physical illuminants. One broad fill, one raking strip.
        lower=light.location.z<2.9
        light.data.energy=4.8 if lower else 8.8
        light.data.size_y=1.05 if lower else 1.66
        light.data.size=.064 if lower else .16
        light.data.specular_factor=.24
        loc=Vector((1.142 if lower else 1.381,row-.06 if lower else row,2.86 if lower else 2.951))
        focus=Vector((1.382,row+.22 if lower else row,2.534))
        light.location=sample_rail@loc
        light.rotation_euler=(sample_rail.to_3x3()@(focus-loc)).to_track_quat('-Z','Y').to_euler()

# Shuttle rear video and power connectors into strain relief and a grounded tray.
g=Part("Relay   /   patch leads, power takeoff and strain relief")
y=16.95
box(oxide,(1.755,y,2.031),(.151,1.847,.171),.016)
box(alu,(1.671,y,2.015),(.024,1.853,.031),.003)
for i in [-1,1]:
    v=Vector((1.95,y+.552*i+.197,1.942))
    box(graphite,v+Z*.041-X*.077,(.201,.179,.175),.015)
    disc(alu,v-.16*X,X,.028,.052,12)
    box(black,v-.138*X-Z*.04,(.077,.071,.019),.006)
    p=Vector((1.638,y+.552*i,2.14))
    for j,mat in enumerate([black,blue,black]):
        q=p+(j-1)*.052*Y
        d=q-.047*X
        disc(steel,q,X,.021,.102,10)
        disc(mat,d-.009*X,X,.014,.063,12)
        elbow=d-.071*X-(.054+.029*j)*Z
        end=Vector((1.626,y+i*.296+j*.032,2.321))
        cable(mat,[d-.04*X,elbow,elbow-.084*i*Y,end-.037*X-.205*Z,end-.069*X,end],.0073,10)
        disc(alu,end,X,.015,.036,8)
    for j in range(4):
        dot=Vector((1.674,y+i*.824+.036*j,2.061))
        box(hold if j==2 and i<0 else ok,dot,(.019,.012,.008),.002)
    # Strap between the rail and the two actual struts.
    rod(alu,p-.281*i*Y-.073*Z,p-.211*i*Y+.272*Z,.019)
g.verts=[ops_rail@Vector(v) for v in g.verts]
g.finish()
