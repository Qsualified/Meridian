"""Pressure servicing, field harnesses and charging instrument faces in the south lock."""
section=bpy.data.collections['M03  /  Working deck hardware']
railfinish=bpy.data.materials['M03 | Non-slip blasted tubing']
# Preserve the shared LCD optical stack and the other flight displays. These
# readbacks belong only to the HEPA cart and the two-channel battery charger.
panel=lcd.copy()
panel.name='M03 | Differential pressure and EVA charge monitor'
graph=panel.node_tree
image=graph.nodes['Image Texture']
image.image=bpy.data.images.load(str(assets/'eva_readbacks.png'),check_existing=True)
image.image.pack()
for k,title in enumerate(('Dust filter cart  /  2','EVA   /   CHARGE')):
    data=bpy.data.objects['M03 | '+title].data
    idx=data.materials.find(lcd.name)
    lcd_face,=[p for p in data.polygons if p.material_index==idx]
    data.materials[idx]=panel
    # Retain the actual winding and the tangent frame of each installed panel.
    for i,(u,v) in zip(lcd_face.loop_indices,[(0,0),(1,0),(1,1),(0,1)]):
        data.uv_layers['Print'].uv[i].vector=((5+1014*u)/1024,(605-600*k+590*v)/1200)
g=Part('A2   /   differential pressure hoses, seals and bleed fittings')
for i,y in enumerate((1.908,2.045)):
    p=Vector((1.377,y,2.702))
    ring(oxide,p-.053*X,X,.046,.058,.009,32)
    ring(steel,p-.058*X,X,.049,.055,.004,40)
    disc(oxide,p-.056*X,X,.0056,.005,14)
    ring(red,p-.055*X,X,.039,.045,.002,9,4.65,.675)
    path=sleeve_path(pressure_loop(i,y),5)
    for end in (0,1):
        q=Vector((1.392,y,(2.443,2.047)[end]))
        ring(oxide,q+.006*X,X,.026,.043,.016,24)
        ring(steel,q-.022*X,X,.019,.032,.012,24)
        disc(black,q-.057*X,X,.0217,.009,20)
        disc(brass,q-.065*X,X,.0206,.018,6)
        line=path[::-1] if end else path
        for j in range(4):
            a,b=line[j:j+2]
            metal=(railfinish,steel,oxide,black) if i==0 else (oxide,railfinish,brass,black)
            rod(metal[j],a,b,.0168-.0008*j,16)
            disc(steel if j==1 else oxide,b,b-a,.0182-.001*j,.005,16)
    for index in ((7,11) if i==0 else (9,14)):
        p=path[index]
        axis=path[index+1]-path[index-1]
        disc(black if i else oxide,p,axis,.0131,.028,16)
        disc(tape if i==0 else yellow,p,axis,.0135,.016,18)
        disc(steel,p+.016*axis.normalized(),axis,.0137,.0038,14)
# Local service door. Its lower edge is on the cart behind the hose loop.
q=Vector((1.426,2.288,2.305))
box(black,q,(.018,.257,.684),.013)
box(trim,q-.011*X,(.016,.245,.668),.008)
for sgn in (-1,1):
    for h in (-1,1):
        p=q-.023*X+.292*h*Z+.096*sgn*Y
        disc(railfinish,p,X,.012,.011,14)
        disc(oxide,p-.006*X,X,.006,.002,6)
sticker('id8',q-.020*X-.041*Z,-X,.142)
vent(1,1.407,2.288,2.46,.168,.137,6)
# Pair of quarter-turn retainers on a removable harness channel.
for h in (2.254,2.934):
    q=Vector((1.422,2.188,h))
    box(oxide,q,(.064,.053,.132),.009)
    disc(alu,q-.046*X,X,.019,.041,16)
    rod(black,q-.067*X-.012*Y,q-.067*X+.012*Y,.0035,8)
g.finish()

g=Part('A2   /   cam release, pressure indicator and insulated grips')
# The open hatch is already recessed into the liner. Its handwheel sits
# 239 mm forward of the door centre and has a 40 mm deep rim.
hub=Vector((-1.465,5.432,2.65))
disc(railfinish,hub+.021*X,X,.069,.031,32)
ring(black,hub+.036*X,X,.049,.063,.009,28)
disc(alu,hub+.043*X,X,.046,.016,24)
disc(oxide,hub+.053*X,X,.029,.015,6)
disc(steel,hub+.063*X,X,.016,.008,8)
ring(oxide,hub-.025*X,X,.151,.171,.035,52)
for i in range(3):
    a=tau*i/3
    d=cos(a)*Y+sin(a)*Z
    p=hub-.01*X
    rod(railfinish,p+.068*d,p+.122*d,.026,18)
    disc(black,p+.122*d,d,.024,.007,18)
    disc(oxide,p+.218*d,d,.027,.035,16)
    disc(alu,p+.229*d,d,.031,.018,16)
    disc(steel,hub+.249*d+.024*X,X,.012,.011,8)
    disc(oxide,hub+.249*d+.03*X,X,.006,.002,6)
    # Ribbed protection is fitted only where the operator can close a fist.
    start=a+.626
    ring(graphite,hub,X,.221,.277,.054,30,start,.842)
    for b in (start,start+.842):
        ring(railfinish,hub,X,.217,.281,.059,4,b-.037,.074)
    for k in range(7):
        ring(black if (i+k)%4 else oxide,hub,X,.219,.279,.057,4,start+.122+k*.099,.033)
    # Small losses in the exposed enamel, distinct from the three wraps.
    for n in range(i+2):
        angle=a+.028+.153*n+.041*i
        radius=.237+.0053*((n+2*i)%5)
        ring(carriage if n%2 else grip,hub+.0204*X,X,radius,radius+.004,
             .0015,5,angle,.048+.023*((i+n)%3))
    for k in range(2):
        b=a+.15+k*.28
        ring(railfinish,hub+.019*X,X,.232,.235,.004,4,b,.056+.027*i)
    b=a+.373
    q=hub+.139*(cos(b)*Y+sin(b)*Z)-.03*X
    disc(oxide,q,X,.016,.018,20)
    disc(steel,q+.007*X,X,.013,.017,6)
# Fixed position pointer on the backing plate, well inside the outer wheel.
ring(trim,hub-.047*X,X,.191,.213,.016,20,1.104,.871)
ring(orange,hub-.039*X,X,.196,.21,.008,7,1.348,.197)
for j in range(5):
    a=1.148+j*.188
    d=cos(a)*Y+sin(a)*Z
    rod(oxide,hub-.036*X+d*.198,hub-.036*X+d*.211,.003)
g.finish()

# Install the bottles after the wall recess has been formed. Each circular
# pressure vessel sits on its own foot ring behind two independent restraints.
g=Part('Tools   /   shoulder cages, keyed regulators and bottle restraints')
for j,(radius,height,shell,strap) in enumerate(((.188,1.563,ivory,nylon),(.19,1.637,railfinish,sage),(.176,1.418,trim,black))):
    y=7.984+.664*(j-1)
    c=Vector((-1.742,y,1.224))
    cylinder_set(-1,1.742,y,c.z,height,radius,shell,j-1)
    ring(oxide,c+.018*Z,Z,radius*.74,radius*.93,.072,40)
    box(railfinish,c-.021*Z,(.383,.462,.029),.009)
    for sign in (-1,1):
        q=c+height*(.5+.27*sign)*Z
        ring(black,q,Z,radius-.001,radius+.007,.089,40)
        ring(strap,q,Z,radius+.012,radius+.019,.051,40)
        # The steel buckle lies on the near quadrant, clear of the rear cradle.
        d=(math.cos(-.63+.25*j)*X+math.sin(-.63+.25*j)*Y)
        u=Z.cross(d)
        b=q+d*(radius+.017)
        rod(steel,b-.045*Z,b+.046*Z,.012,14)
        for t in (-1,1):
            p=b+Z*t*.036
            rod(alu,p,p-u*.069,.009,12)
            disc(oxide,q+X*(radius+.027)+Y*t*.035,X,.011,.008,6)
        rod(steel,b-.069*u-.036*Z,b-.069*u+.036*Z,.009,12)
    q=c+Z*height
    ring(railfinish,q-Z*.071,Z,radius*.954,radius+.005,.015,40)
    if j!=1:
        for side in (-1,1):
            p=q+.143*side*Y
            rod(steel,p-.058*Z,p+.238*Z,.012,16)
            disc(oxide,p-.046*Z,Z,.021,.039,12)
        ring(oxide,q+.24*Z,Z,.128,.156,.038,32,.91,4.467)
        for k in (-1,1):
            disc(steel,q+.24*Z+k*.142*Y,Z,.019,.049,12)
    else:
        ring(oxide,q+.114*Z+.126*X,X,.052,.068,.008,28)
        disc(alu,q+.114*Z+.136*X,X,.009,.007,12)
        cable(blue,[q+.056*Z+.06*Y,q+.021*Z+.194*Y,q-.086*Z+.278*Y+.101*X,
                    q-.487*Z+.281*Y+.071*X,q-.513*Z+.23*Y-X*.128],.014,12)
    q=c+Z*(height*.517)+X*radius
    box(oxide,q,(.027,.179,.212),.009)
    sticker('list'+str(j),q+.014*X,X,.147,.176)
    if j==0:
        box(tape,q+.016*X+.097*Z,(.006,.127,.028),.002,(.118,0,0))
g.finish()
