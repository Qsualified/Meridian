"""N7. Clip rails over the exposed insulation and kinematic supports for the concentrator."""
import math
layer=collection('96   /   N7 exposed equipment')
origin=group('N7   /   Sight adjustment and jacket seams',(0,0,0))
# Vary the cleanliness of individual silver leaves slightly. Increase
# directionality of the specular lobe while keeping the physical sun size.
for i in range(4):
    m=bpy.data.materials['OPS  /  N7   /   optical leaf '+str(i)]
    nodes=m.node_tree.nodes
    bs=nodes['Principled BSDF']
    for prop,value in [('Roughness',.233+.026*i),('Metallic',.811)]:
        socket=bs.inputs[prop]
        if socket.is_linked:
            mix=socket.links[0].from_node
            assert mix.type=='MIX_RGB'
            mix.inputs[1].default_value=(value,value,value,1)
        else:
            socket.default_value=value
    for node in nodes:
        if node.type=='BUMP':
            node.inputs['Strength'].default_value*=.41
        if node.type=='TEX_NOISE' and node.inputs['Scale'].default_value>400:
            node.inputs['Scale'].default_value=141
o=V((22.103,54.402,16.131))
axis=V((-.602,-.799,.36)).normalized()
u=Z.cross(axis).normalized()
v=axis.cross(u)
r=4.662
depth=1.483
focus=o+axis*(r*r/(4*depth))
cage=Part()
# A light, closed triangulation at the lip. Keep all real facet gaps open.
for i in range(24):
    a,b=(i-.5)*tau/24,(i+.5)*tau/24
    w=u*cos(a)+v*sin(a)
    d=u*cos(b)+v*sin(b)
    t=axis.cross(w)
    p=o+w*r+axis*depth
    e=o+d*r+axis*depth
    bottom=p+.231*w-.728*axis
    top=p+.177*w+.172*axis
    cage.tube(bottom,top,.039,brushed,12)
    cage.tube(bottom,e+.177*d+.172*axis,.028,steel_blue,8)
    cage.tube(top,e+.177*d+.172*axis,.036,titanium,10)
    cage.tube(top-.265*w,top+.099*w,.069,graphite,12)
    cage.tube(top-.243*w,top-.107*w,.078,aged,12)
    q=top-.208*w
    cage.tube(q-.174*axis,q+.034*axis,.052,brushed,10)
    cage.tube(q+.034*axis,q+.107*axis,.047,gasket,6)
    if i%6 in (0,1,2,5):
        foot=p-.278*axis+.167*w
        cage.tube(foot,foot+.212*w,.141,steel_blue,16)
        cage.tube(foot+.127*w,foot+.277*w,.081,gasket,12)
        cage.tube(foot+.257*w,foot+.298*w,.129,titanium,16)
    if i in (3,9,15,21):
        lead=p-.241*w+.021*axis
        leg=o+(w*cos(pi/24)+t*sin(pi/24))*r*.789+axis*depth*.62
        cage.cable([lead+.402*w,lead+.475*w+.101*axis,lead+.234*w+.156*axis,
                    lead-.421*w+.089*axis,leg+.241*axis],.033,gasket,10)
        cage.tube(lead+.41*w,lead+.41*w-.41*axis,.038,gasket,12)
        cage.tube(leg+axis*.291,leg+axis*.311,.146,heated,12)
for h,m in [(.81,graphite),(.964,brushed)]:
    cage.loop(focus+axis*h,axis,.329,.027,m,48)
for j in range(8):
    w=u*cos(j*tau/8)+v*sin(j*tau/8)
    p=focus+.329*w
    cage.tube(p+.615*axis,p+.989*axis,.022,brushed,8)
cage.build('N7   /   optical petal actuators and annular shield')

# The handover visible through the south flats is the actual insulated roof
# of the instrument building. Capture each continuous blanket under a folded
# binding. The arrester cables terminate in through-bolted lugs.
quilt=Part()
for j in (0,3,4,7,9,13,15,16,19,20,21):
    a=tau*j/24
    d=X*cos(a)+Y*sin(a)
    side=Z.cross(d)
    for k in (1,2,3):
        theta=(k+.5)*pi/20
        c=V((0,66,0))+d*(16.635*cos(theta)*.991)+Z*(10.275+5.92*sin(theta))
        rail=(-d*16.62*sin(theta)+Z*5.92*cos(theta)).normalized()
        out=side.cross(rail)
        plane=Matrix((side,rail,out)).transposed()
        length=math.hypot(16.62*sin(theta),5.92*cos(theta))*pi/20
        w=16.621*cos(theta)*.247
        c+=out*.197
        for sign in (-1,1):
            end=c+rail*sign*.464*length
            quilt.box(end,(w*1.009,.103,.139),navy,.016,plane)
            quilt.box(end+.069*out,(w,.069,.035),titanium,.008,plane)
            for i in range(5):
                p=end+side*w*(i-2)*.231
                quilt.tube(p+.073*out,p+.138*out,.039,graphite,6)
            post=c+side*w*sign*.479
            quilt.box(post,(.143,.963*length,.148),steel_blue,.011,plane)
            for i in (0,1):
                q=post+rail*(i-.5)*length*.648
                quilt.tube(q-.27*out,q+.141*out,.055,brushed,10)
            if k==1:
                p=post-rail*(length*.456)
                quilt.tube(p,p-.48*Z-.47*d,.046,titanium,10)
        for i in (-1,1):
            p=c+side*(.249*w*i)+out*.113
            quilt.cable([p-.469*length*rail-.106*out,p-.237*length*rail+.016*side*i,
                         p+.016*out,p+.269*length*rail-.051*side*i,p+.469*length*rail-.106*out],
                        .029,graphite,8)
            quilt.box(p,(.133,.137,.084),brushed,.014,plane)
        if j%5==4 and k in (1,2):
            p=c+side*.078+out*.108
            quilt.box(p,(.691,.254,.103),navy,.017,plane)
            for i in range(3):
                q=p+(i-1)*.174*side+out*.066
                quilt.tube(q,q+out*.051,.061,aged if i else redoxide,12)
quilt.build('N7   /   capture seams and roof instrument feeds')

# Outboard thermal breaks on the sun-facing B06 equipment access. Keep
# the hinge line and heat rejection units visible between the light traps.
for tag,m in [('B06 | internal | titanium',steel_blue),
              ('B06 | machined Al',titanium),('B06 | titanium',steel_blue),
              ('B06 / ground plant | nickel foil',seal)]:
    piece=bpy.data.objects[tag]
    slot=piece.material_slots[0]
    slot.link='OBJECT'
    slot.material=m
awning=Part()
c=V((42,24,0))
for j in (14,15,16,17,18,19):
    a=tau*j/32
    d=X*cos(a)+Y*sin(a)
    side=Z.cross(d)
    rot=Matrix((d,side,Z)).transposed()
    lip=c+d*9.21+9.571*Z
    awning.box(lip,(1.817,1.721,.112),steel_blue,.028,rot)
    awning.box(lip+.041*Z,(1.682,1.638,.047),wirecoat if j in (17,19) else steel_blue,.016,rot)
    for sign in (-1,1):
        p=lip+side*.73*sign
        awning.box(p,(1.927,.074,.169),navy,.016,rot)
        awning.bar(p-.883*d-.951*Z,p+.679*d,.088,.111,brushed,.013,side)
        q=p-.728*d-.851*Z
        awning.box(q,(.374,.188,.196),titanium,.035,rot)
        awning.tube(q+.169*d,q+.224*d,.057,gasket,6)
    for k in range(6):
        q=lip+d*.933+side*(k-2.5)*.267
        awning.box(q,(.094,.247,.179),seal if k!=1 or j%2 else sulphur,.017,rot)
    if j in (14,17,18):
        p=c+d*8.717+Z*7.218
        awning.box(p,(.441,1.124,.632),steel_blue,.046,rot)
        awning.box(p+d*.217,(.121,1.073,.547),navy,.019,rot)
        for k in ((-1,1) if j==14 else (-1,0,1)):
            q=p+.289*d+.308*side*k
            awning.tube(q-.074*d,q+.093*d,.113,titanium,18)
            awning.tube(q+.071*d,q+.168*d,.086,gasket,12)
            awning.cable([q+.128*d,q+.391*d+.038*Z,q+.491*d+.191*Z,
                          q+.481*d+.437*Z,q+.377*d+.596*Z,q-.517*d+.736*Z],
                          .058,wirecoat if k==0 else heated,14)
awning.build('B06   /   pump access and secondary sun baffles')

