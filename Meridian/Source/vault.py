"""Western habitat shelter. Precast regolith voussoirs over a bolted space frame."""
section("30   /   Shield gallery H2")
span_center=-115.3
radius=31.82
spring=12.94
front_y=-48
rear_y=41.5
ribs=24
bays=15
pitch=(rear_y-front_y)/bays
arch_center=V((span_center,front_y,spring))
liner=material("Basalt ceramic / inner face",(.203,.191,.168),.194,.617,47)
fill_bag=material("Woven basalt mat",(.154,.151,.146),.04,.834,51)
binding=material("Shield / tungsten loaded tabs",(.263,.238,.184),.81,.282,174)
# Setbacks at the five pressurised crossings keep the foundation piers clear.
for side in [-1,1]:
    x=span_center+side*radius
    edge=X*side
    lattice(V((x,front_y,spring)),V((x,rear_y,spring)),1.94,2.033,3.6,.156,alu)
    positions=([-48,-39,-22,-16,-2,2,21,28,38] if side<0 else [-48,-39,-20,-12,0,8,26,35,41])
    for i,y in enumerate(positions):
        p=V((x,y,0))
        spoil(p,1.926,.682,1.448,0 if side<0 else pi)
        box(p+Z*.634,(3.292,3.84,1.913),ceramic,.106)
        box(p+Z*1.609,(2.871,3.109,.439),oxide)
        box(p+Z*6.862,(2.216,2.29,10.121),liner)
        for a in [-1,1]:
            for b in [-1,1]:
                v=p+X*a*1.081+Y*b*1.167
                chord(v+Z*1.771,v+Z*12.46,.183,.21,alu)
                round_bin(v,1.616,2.117,.204,weathered,8)
            q=p+edge*1.257+Y*a*.541
            axial(q+Z*1.77,q+Z*12.48,.119,tube if i%2 else steel,8)
            for z in [2.428,4.337,6.94,10.88]:
                box(q+Z*z,(.571,.355,.136),binding)
            for sign in [-1,1]:
                v=p+X*sign*1.12
                if front_y<y+a*2<rear_y:
                    chord(v+Z*8.735+Y*1.091*a,v+Z*12.176+Y*3.448*a,.421,.41,liner)
        if i in [0,3,7]:
            ladder(p+X*side*1.536+Z*1.292,p+X*side*1.536+Z*13.81,Y)
    finish("H2 / abutments")
for j in range(bays+1):
    origin=arch_center+Y*j*pitch
    for k in range(ribs):
        ray=Matrix.Rotation(pi/2-pi*k/ribs,3,"Y")@Z
        nxt=Matrix.Rotation(pi/2-pi*(k+1)/ribs,3,"Y")@Z
        a=origin+ray*radius
        b=origin+nxt*radius
        chord(a,b,.421,.524,heatshield if j%5 else alu)
        chord(a-ray*1.29,b-nxt*1.29,.224,.24,steel)
        chord(a,a-ray*1.29,.153,.134,weathered)
        chord(a,b-nxt*1.29,.164,.159,alu)
        if j==bays:
            continue
        end=Y*pitch
        chord(a-ray*.12,a-ray*.12+end,.211,.258,steel)
        chord(a-ray*.878,a-ray*.878+end,.131,.167,alu)
        if (k+j)%4==2:
            chord(a+end-ray*.27,b-nxt*.27,.167,.151,alu)
        # A deliberately incomplete northern bay exposes the double-layer truss.
        if j in [0,14] and (k<=4 or k>=18):
            continue
        if j>=12 and 5<=k<=8 and k+j>=20:
            continue
        normal=(ray+nxt).normalized()
        orient=Matrix.Rotation(pi/2-pi*(k+.5)/ribs,3,'Y')
        tangent=orient@X
        w=(b-a).length
        q=(a+b+end)*.5
        panel=liner if k<4 or k>19 else (ceramic if (j+2*k)%5 else heatshield)
        box(q+normal*.258,(w-.043,pitch-.084,.667),panel,0,orient)
        box(q+normal*.653,(w-.198,pitch-.296,.385),fill_bag if k>2 and k<21 else ceramic,0,orient)
        for sign in [-1,1]:
            v=q+tangent*sign*(w*.5-.163)
            box(v+normal*.821,(.141,pitch-.196,.214),binding,0,orient)
            for side in [-1,1]:
                a0=v+Y*(pitch*.5-.398)*side+normal*.891
                axial(a0,a0+.141*normal,.113,alu,6)
        if j%4==0:
            box(q-Y*(pitch*.5-.176)+normal*.913,(w,.382,.271),steel,0,orient)
        if k in [5,6,16] and j in [2,5,8,11]:
            box(q+normal*.991,(w*.731,pitch*.671,.286),coating,0,orient)
            for l in range(8):
                box(q+normal*1.173+Y*(l-3.5)*.445,(w*.642,.164,.119),alu,0,orient)
    if j%3==0:
        finish("H2 / barrel vault")
for sign in [-1,1]:
    f=V((0,sign,0))
    p=V((span_center,front_y if sign<0 else rear_y,spring+2))
    # Segmented end shutters and a service deck support moving lifting shoes.
    lattice(p-X*radius,p+X*radius,2.414,2.97,3.58,.148,weathered)
    box(p+Z*1.65,(radius*2+1.44,3.32,.231),steel)
    for side in [-1,1]:
        end=p+Y*side*1.506+Z*1.768
        deckrail(end-X*radius,end+X*radius)
    for k in range(-8,9):
        dx=k*3.428
        top=sqrt((radius-1.67)**2-dx**2)+spring
        height=(top-p.z-1.91)*(.339 if k>2 or k<-5 else .511)
        q=p+X*dx+Z*(top-p.z-height*.5)
        box(q,(3.276,.932,height),wrap if k%4 else nickel)
        for side in [-1,1]:
            v=q+X*1.572*side+f*.581
            box(v,(.139,.356,height+.521),alu)
            for z in [-.37,.372]:
                box(v+Z*z*height,(.355,.39,.469),weathered)
        box(q-Z*(height*.5-.141),(3.331,1.152,.297),binding)
        box(q-Z*(height*.5-1.092)+f*.526,(3.043,.115,.283),ochre_oxide)
        for j in range(2):
            box(q+Z*(height*.5-.977-.863*j)+f*.493,(2.987,.083,.521),heatshield)
    for k in [-1,1]:
        v=p+X*22*k+f*1.425
        box(v,(7.513,1.026,3.689),liner,.09)
        box(v+f*.569,(6.984,.127,3.246),coating)
        mark(v+f*.652,'H 2',1.928,oxide,sign>0)
        for j in range(6):
            q=p+X*(3.7*j+1.74)*k+f*1.446-Z*1.198
            box(q,(1.639,.582,.342),dark)
            box(q-Z*.197,(1.427,.48,.051),led)
    finish("H2 / lifting tracks")
for side in [-1,1]:
    q=arch_center+X*side*1.322+Z*(radius+1.31)
    axial(q,q+Y*(rear_y-front_y),.229,steel,12)
    for k in range(15):
        v=q+Y*(pitch*(k+.517))
        box(v-Z*.226,(.962,.492,.446),weathered)
        axial(v,v+.184*Y,.293,alu,12)
for y in [-37,3,26]:
    v=V((span_center,y,spring+radius+1.326))
    box(v,(4.344,5.182,.949),liner,.091)
    for k in [-1,1]:
        box(v+X*.962*k+Z*1.057,(1.683,4.236,1.27),wrap,.15)
        for i in range(7):
            box(v+X*.962*k+Y*(i-3)*.536+Z*1.737,(1.527,.203,.113),steel)
    if y==3:
        lightning(v+Z*1.84,8.24)
finish("H2 / utilities")

