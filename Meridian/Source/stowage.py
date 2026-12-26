"""A-lock service tails and the loaded transfer racks in the observation hall."""
section=bpy.data.collections['M03  /  Working deck hardware']
railfinish=bpy.data.materials['M03 | Non-slip blasted tubing']
# Only the exposed ultrafine loom ferrules and keeper clips need a dull finish.
for ob in scene.objects:
    if ob.name.startswith(('M03 | Flight control  |  consoles','M03 | Science  |  soft transfer')):
        for slot in ob.material_slots:
            if slot.material in (alu,steel):
                slot.material=railfinish

# Stretch each band over the occupied cross section of its own stack.
# Below the belt the original shelf takes the force at the two hold-downs.
from mathutils.geometry import convex_hull_2d
bpy.context.view_layer.update()
g=Part('Transit   /   seam pads, loaded lashings and top net')
lower=next(o for o in scene.objects if o.name.startswith('M03 | Science  |  soft transfer'))
upper=next(o for o in scene.objects if o.name.startswith('M03 | Flight control  |  consoles'))
supports=[(23.41,.792,.616),(24.07,.472,.590),(26.67,.557,.611),
          (27.31,.674,.452),(28.13,.825,.587),(29.03,.789,.594)]
# The slip sheets are just wide enough to support the inboard fold of each bag.
for j,(y,w,h) in enumerate(supports):
    for k in range(1,2+(j%3==1)):
        p=Vector((8.187,y,1.329+k*h))
        box(liner if (j+k)%2 else sage,p,(.539,w*.882,.102),.045,(.027*sin(j),.018,.025*cos(j)))
        if (j+k)%3==0:
            v=p-X*.291+Y*.208*w
            webbing(tape,[v,v-X*.094+.012*Z,v-X*.116-.078*Z,v-X*.14-.099*Z],[Y*.036]*4)
    if j in (1,2,4):
        q=Vector((7.558,y-.202*w,1.317+(1.467 if j!=4 else .598)*h))
        ok,hit,normal,tri=lower.ray_cast(lower.matrix_world.inverted()@q,X)
        assert ok
        p=lower.matrix_world@hit-.014*X
        box(oxide,p,(.019,.169,.109),.006,(.054,0,0))
        sticker('id'+str(11+j),p-X*.011,-X,.146,tilt=.054)
        for k in (-1,1):
            rod(sage,p+Y*.067*k,p+X*.064+Y*.067*k,.012,10)
box(liner,(7.738,28.11,6.492),(.623,1.143,.112),.049)
box(sage,(8.033,28.091,6.515),(.054,1.239,1.206),.027)
for obj in (lower,upper):
    high=obj==upper
    deck=5.987 if high else 1.299
    front=7.397 if high else 7.935
    rear=8.091 if high else 8.606
    lanes=[28.11-.298,28.11+.298] if high else [
        y+(.196 if j in (1,2,4) else .078*(-1)**j)*w for j,(y,w,h) in enumerate(supports)]
    # Compress the face and lid under each restraint. The backing board
    # remains flat. Tabs, document sleeves and zipper piping yield with the shell.
    inverse=obj.matrix_world.inverted()
    for vtx in obj.data.vertices:
        p=obj.matrix_world@vtx.co
        if not (front-.348<p.x<rear and p.z>deck+.009):
            continue
        for j,y in enumerate(lanes):
            distance=abs(p.y-y)
            if distance>.177:
                continue
            roof=deck+(1.017 if high else supports[j][2]*(2+(j%3==1))-.013)
            if p.z>roof+.092:
                continue
            compression=math.exp(-(distance/.061)**2)
            shoulder=math.exp(-((distance-.085)/.037)**2)
            load=max(0,min(1,(front+.176-p.x)/.19))
            p.x+=load*(compression*(.63*(front-p.x)+.019)-shoulder*.009)
            lid=max(0,min(1,(p.z-roof+.242)/.172))
            p.z-=lid*(.047*compression-.009*shoulder)
            vtx.co=inverse@p
            break
    obj.data.update()
    vertices=[obj.matrix_world@v.co for v in obj.data.vertices]
    for j,y in enumerate(lanes):
        height=1.168 if high else supports[j][2]*(2+(j%3==1))+.104
        region=[Vector((p.x,p.z)) for p in vertices if abs(p.y-y)<.035 and
                front-.377<p.x<rear and deck+.021<p.z<deck+height]
        # On a perfectly tensioned lashing a line between extrema bridges a
        # small zip recess while staying in contact with the load-bearing folds.
        toe=Vector((front-.128,deck))
        back=Vector((rear,deck))
        coords=[toe,back]+region
        rim=list(convex_hull_2d(coords))
        k=rim.index(0)
        rim=rim[k:]+rim[:k]
        if rim[1]==1:
            rim=[rim[0]]+rim[1:][::-1]
        assert rim[-1]==1
        path=[]
        for idx in rim:
            x,z=coords[idx]
            side=-1 if x<front+.183 else 1
            path.append(Vector((x+side*.006,y,z+.005)))
        mat=[nylon,sage,sage,linen,nylon,sage][j]
        edge=.031 if high else .027
        webbing(mat,path,[Y*edge]*len(path))
        for side in (-1,1):
            seam=[q+Y*side*(edge-.004) for q in path]
            webbing(liner,seam,[Y*.0016]*len(path))
        for p in (path[0],path[-1]):
            box(oxide,p,(.078,.109,.056),.009)
            for sign in (-1,1):
                disc(railfinish,p+sign*.042*Y+.027*Z,Z,.009,.012,6)
            rod(railfinish,p-.05*Y+.022*Z,p+.05*Y+.022*Z,.011)
        level=deck+.413+.073*(j%4)
        a,b=next((a,b) for a,b in zip(path,path[1:]) if a.z<=level<=b.z)
        clip=a.lerp(b,(level-a.z)/(b.z-a.z))
        tangent=(b-a).normalized()
        out=tangent.cross(Y)
        for sign in (-1,1):
            u=clip+Y*sign*(edge+.009)
            rod(railfinish,u-tangent*.055,u+tangent*.055,.007,12)
            v=clip+tangent*sign*.052
            rod(railfinish,v-Y*(edge+.01),v+Y*(edge+.01),.007,12)
        rod(oxide,clip-Y*(edge+.009),clip+Y*(edge+.009),.014,16)
        tab=[clip+out*.014,clip+out*.016-.038*tangent,
             clip+out*.023-.072*tangent,clip+out*.021-.119*tangent]
        webbing(sage if mat!=sage else nylon,tab,[Y*(edge-.002)]*4)
        print('Loaded case',round(y,3),'wrap contacts',len(path)-2,
              'buckle',tuple(round(v,3) for v in clip),flush=True)
g.finish()
g=Part('Lock A   /   filter panel, swaged hose ends and shielding')
for j,m in enumerate((blue,black,red)):
    yy=2.522+.146*(j-1)
    start=Vector((1.426,yy,2.871))
    end=Vector((1.426,yy+.238,2.187-j*.049))
    for sign,p in ((1,start),(-1,end)):
        disc(oxide,p-.014*X,X,.074,.039,20)
        ring(railfinish,p-.04*X,X,.047,.066,.024,24)
        disc(steel,p-.091*X,X,.046,.058,6)
        disc(m,p-.127*X,X,.037,.024,15)
        for f in (-1,1):
            disc(alu,p+f*.057*Z-.061*X,X,.007,.014,6)
        path=sleeve_path(filter_hose(1,1.426,yy,2.871,j),5)
        if sign<0:
            path=path[::-1]
        # Match the actual swept blue, red and black hoses, including
        # the different bends at the two ends. Crimp axes follow the hose.
        for i in range(1,6):
            u,v=path[i],path[i+1]
            body=railfinish if i in (1,2) else m if i==3 else black
            rod(body,u,v,.0295-.00139*i,16)
            disc(oxide if i==1 else body,v,v-u,.030-.00116*i,.005,16)
    path=sleeve_path(filter_hose(1,1.426,yy,2.871,j),5)
    for i in (10,12):
        disc(linen,path[i],path[i+1]-path[i-1],.023,.015,16)
# Sun visor with strain relief and a filter test card beside the returns.
box(oxide,(1.373,2.683,3.036),(.169,.834,.053),.009)
box(railfinish,(1.284,2.683,3.021),(.027,.831,.089),.005)
for j in (-1,1):
    p=Vector((1.415,2.693+.394*j,2.853))
    box(railfinish,p,(.036,.029,.386),.006)
    rod(steel,p-.118*Z,p-.128*X+.149*Z,.012,10)
    disc(oxide,p-.019*X,X,.017,.021,6)
box(sage,(1.402,2.945,2.451),(.047,.182,.259),.013)
sticker('list2',(1.376,2.945,2.455),-X,.156,.212)
box(oxide,(1.421,2.797,2.039),(.038,.539,.11),.012)
sticker('HEPA',(1.397,2.797,2.043),-X,.286)
g.finish()
