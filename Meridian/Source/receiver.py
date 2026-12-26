"""Hardware visible through the solar flats and the east through-lock."""
scene=bpy.context.scene
layer=collection('90   /   Solar calorimeter and B06 west return')
origin=group('N7   /   Panel alignment and secondary receiver',(0,0,0))
rng=random.Random(54166)
o=V((22.103,54.402,16.131))
axis=V((-.602,-.799,.36)).normalized()
u=Z.cross(axis).normalized()
v=axis.cross(u)
r=4.662
depth=1.483
focus=o+axis*(r*r/(4*depth))

# Only the old seventy-two-chord face; retain the jack stand and mirror
# support points. A panel is trimmed from the design paraboloid, not a plane.
for name,count in [('silvered FEP',696),('Aluminised radiation jacket',264)]:
    old=bpy.data.objects['N7 / solar receiver | '+name]
    face_mesh=old.data
    assert len(face_mesh.vertices)==count
    bpy.data.objects.remove(old,do_unlink=True)
    bpy.data.meshes.remove(face_mesh)
silvering=[finish('N7   /   optical leaf '+str(i),rgb,.723,.279+i*.032,.104)
           for i,rgb in enumerate(((.507,.517,.541),(.434,.452,.472),(.548,.539,.511),(.369,.381,.396)))]
tiles=Part()
tiles.lathe(o,axis,[(depth*f*f-.052,r*f) for f in [.153+.847*k/30 for k in range(31)]],graphite,120)
for sector in range(24):
    angle=sector*tau/24
    outward=u*cos(angle)+v*sin(angle)
    cross=axis.cross(outward)
    for j in range(5):
        verts,faces=[],[]
        shift=rng.uniform(.0001,.0063)
        for i in range(8):
            f=.153+.847*(j+.009+.982*i/7)/5
            for k in range(15):
                a=angle+tau*(k/14-.5)*.986/24
                d=u*cos(a)+v*sin(a)
                verts.append(o+d*r*f+axis*(depth*f*f+.027+shift))
                if k and i:
                    b=len(verts)-17
                    faces.append((b,b+15,b+16,b+1))
        tiles.add(verts,faces,rng.choice([silvering[x] for x in (0,0,0,1,1,2,3)]),True)
        if j in (1,3,4):
            for i in (0,14):
                q=verts[60+i]
                tiles.tube(q-axis*.054,q+axis*.024,.028,titanium,6)
    rim=o+outward*r+axis*depth
    tiles.bar(rim-.397*axis,rim+.082*axis,.086,.242,steel_blue,.009,outward)
    if sector%6==3:
        p=o+outward*r*.789+axis*depth*.62
        b=focus+.276*outward
        tiles.tube(p,p+.337*axis,.218,brushed,24,.142)
        tiles.bolts(p+.202*axis,axis,.154,8,.025,graphite)
        for side in (-1,1):
            a0=p+side*.201*cross+.132*axis
            a1=b+side*.072*cross
            tiles.tube(a0,a1,.073,titanium,12,.041)
            for f in (.16,.456,.807):
                q=a0.lerp(a1,f)
                n=(a1-a0).normalized()
                tiles.tube(q-.055*n,q+.051*n,.092,graphite,12)
        tiles.cable([p+.196*axis,p+.451*axis-.058*outward,p.lerp(b,.5)+.107*axis,
                     b+.186*axis,b+.321*axis-.111*outward],.039,heated,9)
tiles.lathe(o,axis,[(.643,4.611),(.636,4.789),(1.412,4.789),(1.607,4.738),
                    (1.621,4.596),(1.522,4.551)],steel_blue,192)
for z,m in ((.761,alu),(1.258,gasket),(1.457,brushed),(1.612,titanium)):
    tiles.loop(o+axis*z,axis,4.75 if z<1.55 else 4.656,.057,m,160)
tiles.lathe(focus,axis,[(-.426,.408),(-.377,.474),(.259,.47),(.359,.528),
                         (.554,.525),(.671,.378),(.759,.362),(.766,.244),(.597,.212)],heated,64)
tiles.bolts(focus+.746*axis,axis,.303,12,.033,brushed)
for k in range(7):
    tiles.loop(focus+(.265-.1*k)*axis,axis,.471,.043,titanium if k%3==0 else graphite,48)
tiles.tube(focus+.69*axis,focus+.837*axis,.214,graphite,36)
tiles.tube(focus+.831*axis,focus+.856*axis,.15,glass,32)
tiles.build('N7   /   adjustable solar facets, quartz window and transfer coils')

# In the westward-facing half of B06 use the actual 32-sector panel registers.
# Split the blank service panels around the removable pump and shutters.
c=V((42,24,0))
plant=Part()
for j in (8,9,15,16,17,18,19,20,21,27):
    a=tau*j/32
    d=V((cos(a),sin(a),0))
    side=Z.cross(d)
    rot=Matrix((d,side,Z)).transposed()
    p=c+8.511*d
    for sign in (-1,1):
        q=p+sign*.743*side+.096*d
        plant.box(q+6.284*Z,(.265,.116,3.437),steel_blue,.016,rot)
        for k in range(5):
            u=q+(4.784+k*.768)*Z
            plant.tube(u+.102*d,u+.177*d,.059,alu,6)
            plant.box(u-.165*d,(.312,.196,.113),titanium,.019,rot)
        plant.bar(q+Z*7.378,q+d*.67+Z*8.679,.095,.164,titanium,.014,side)
        plant.box(q+d*.284+Z*8.709,(1.089,.124,.307),steel_blue,.021,rot)
    if j==16:
        # Leave an uninterrupted dark gap between the two inlets in the
        # eastern porthole sightline. Stagger bends on individual supports.
        for k,z in enumerate((5.768,7.084)):
            q=p+.581*d+Z*z
            plant.tube(q-.574*d,q+.179*d,.211,graphite,28)
            plant.bolts(q+.19*d,d,.178,8,.027,titanium)
            plant.tube(q+.135*d,q+.404*d,.116,steel_blue,24)
            shift=.86 if k==0 else -.793
            t=q+side*shift
            plant.cable([q+.399*d,q+.515*d,q+.602*d+.187*side*shift,
                         t+.583*d-.153*side*shift,t+.491*d,t-.565*d],
                        .091,wirecoat if k==0 else gasket,18)
            plant.tube(t+.163*d,t+.299*d,.132,titanium,16)
            plant.box(t+.146*d,(.098,.379,.322),navy,.028,rot)
    elif j%5==1:
        for index in range(3):
            q=p+d*.727+Z*(5.659+.58*index)
            plant.tube(q-.112*d,q+.038*d,.245,graphite,28)
            plant.bolts(q+.036*d,d,.193,8,.037,brushed)
            plant.tube(q+.019*d,q+.352*d,.142,sleeve,20)
            plant.loop(q+.261*d,d,.145,.026,sulphur if index==1 else titanium)
            v=q+side*(.851+.224*index)
            plant.cable([q+.317*d,q+.482*d+.044*side,q+.594*d+.173*side,
                         v+.591*d-.123*side,v+.523*d+.032*side,v-.324*d+.141*side,
                         v-1.193*d+.193*side],.105,brushed if index==1 else steel_blue,12)
            for sign in (-1,1):
                plant.box(q-.421*d+sign*.494*side,(.215,.214,.294),navy,.038,rot)
    elif j in (15,18,19):
        q=p+6.637*Z+.258*d
        plant.box(q,(.392,1.142,1.552),graphite,.055,rot)
        for k in range(6 if j==15 else 8):
            pitch=.216 if j==15 else .172
            u=q+.207*d+pitch*(k-(2.5 if j==15 else 3.5))*Z
            plant.bar(u-.522*side,u+.491*side,.308,.061,steel_blue if j in (15,18) else aged,.012,Z+.261*d)
        plant.box(q-.981*Z,(.258,1.115,.319),aged,.024,rot)
    for k in (0,1):
        q=p+Z*8.088+.206*d+.227*k*Z
        plant.tube(q-.844*side,q+.844*side,.078,sleeve if k==0 else titanium,12)
        for sign in (-1,1):
            v=q+.631*side*sign
            plant.tube(v-.044*side,v+.051*side,.122,steel_blue,12)
    for z in (10.46,11.944):
        q=p+Z*z-.134*d
        plant.box(q,(.384,1.49,.173),graphite,.017,rot)
        plant.box(q+.201*d,(.108,1.452,.104),aged,.012,rot)
        for k in (-1,0,1):
            plant.tube(q+.199*d+.523*k*side,q+.282*d+.523*k*side,.034,steel_blue,6)
plant.build('B06   /   removable heat rejection units and stiffeners')
