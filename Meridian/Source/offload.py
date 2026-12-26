"""H9. Load-path hardware, travelling harness carrier, dust boots and lockable hook."""
layer=collection("86   /   H9   ·   surface handling")
origin=next(o for o in bpy.data.objects if o.name.startswith("H9   /   Surface configuration"))
joints=Part()
for i,(p,q) in enumerate(zip(nodes,nodes[1:])):
    along=(q-p).normalized()
    edge=V((.8,.6,0)).cross(along).normalized()
    axis=along.cross(edge)
    k=1-.131*i
    length=(q-p).length
    for sign in (-1,1):
        out=axis*sign
        # Ring gear, brake pack, crowned bearing cap and the perimeter fasteners.
        joints.lathe(p,out,[(.241*k,.342*k),(.293*k,.404*k),(.466*k,.417*k),
                            (.533*k,.368*k),(.558*k,.266*k)],aged,32)
        joints.tube(p+out*.531*k,p+out*.572*k,.357*k,graphite,32)
        joints.tube(p+out*.568*k,p+out*.648*k,.267*k,brushed,24,.215*k)
        joints.tube(p+out*.644*k,p+out*.674*k,.123*k,steel_blue,12)
        joints.bolts(p+out*.579*k,out,.302*k,12,.027*k,alu)
        for a in range(12):
            r=(along*cos(tau*a/12)+edge*sin(tau*a/12))
            joints.bar(p+r*.407*k+out*.311*k,p+r*.407*k+out*.481*k,
                       .038*k,.045*k,titanium,.004,r)
        joints.bar(p+out*.291*k+edge*.264*k,p+along*.927*k+out*.29*k,
                   .16*k,.159*k,graphite,.02,edge)
        for a in (.239,.689):
            b=p.lerp(q,a)+out*.32*k
            joints.tube(b-out*.033*k,b+out*.045*k,.071*k,graphite,16)
            joints.tube(b+out*.046*k,b+out*.061*k,.041*k,alu,6)
    if i==3:
        continue
    # A sealed rotary actuator coupled to the back of the reducer.
    a=p+axis*.472*k+edge*.063*k
    b=a+along*.925*k
    joints.tube(a,b,.173*k,steel_blue,20)
    joints.tube(b-along*.197*k,b+along*.029*k,.186*k,aged,20,.144*k)
    for j in range(6):
        v=a+along*k*(.227+j*.067)
        joints.tube(v,v+.033*k*along,.196*k,titanium,20)
    for t in (.15,.755):
        v=p.lerp(q,t)
        joints.tube(v-.062*k*along,v+.062*k*along,.319*k,navy,24)
        joints.tube(v+.051*k*along,v+.087*k*along,.324*k,sulphur,24)
    for j in range(8):
        v=q-along*(.354+j*.049)*k
        joints.lathe(v,along,[(-.028*k,.176*k),(-.007*k,.226*k),(.013*k,.223*k),(.026*k,.182*k)],
                     strap,24)
    # Four separate hoses leave a strain-relief comb, fold around each pin,
    # then feed the next cylinder. Copper braid and elastomer remain distinct.
    for j,skin in enumerate([gasket,wirecoat,gasket,brass]):
        d=axis*(j-1.5)*.071*k
        path=[p+d+.173*along-.289*edge*k,p+d-.281*along*k-.433*edge*k,
              p+d-.386*along*k-.548*edge*k,p+d-.223*along*k-(.619+.059*j)*edge*k,
              p+d+.106*along*k-(.652+.052*j)*edge*k,
              p.lerp(q,.204)+d-edge*(.456+.022*j)*k,
              p.lerp(q,.554)+d-edge*(.447+.017*j)*k,
              p.lerp(q,.794)+d-edge*(.432+.024*j)*k,
              q+d-.223*along-(.511+.045*j)*edge*k,
              q+d+along*.057-(.446+.036*j)*edge*k,q+d+.105*along-.198*edge*k]
        joints.cable(path,.027*k if j!=3 else .021*k,skin,10)
        for v in (path[0],path[-1]):
            joints.tube(v-.072*edge*k,v+.058*edge*k,.039*k,brushed,8)
    # The links are articulated, with the pins on the outboard faces.
    count=round(length*.52/.141)
    for j in range(count):
        v=p.lerp(q,.235+.52*j/count)-edge*k*.482
        for side in (-1,1):
            c=v+side*axis*k*.159
            joints.bar(c-.071*along,c+.071*along,.052,.158*k,graphite,.012,edge)
            joints.tube(c,c+.044*side*axis,.033*k,alu if j%3 else sulphur,8)
        if j%2==0:
            joints.bar(v-.174*axis*k-.067*edge*k,v+.174*axis*k-.067*edge*k,.047,.056,steel_blue,.008,edge)
    for t in (.216,.483,.771):
        v=p.lerp(q,t)-edge*k*.431
        joints.bar(v+.204*axis*k,v-.204*axis*k,.057,.153,titanium,.009,edge)
        joints.bar(v+.19*axis*k,v+.19*axis*k+.246*edge*k,.069,.066,alu,.008)
    for j in range(7):
        v=p.lerp(q,.292+.042*j)+edge*.271*k-axis*.106*k
        joints.bar(v-.071*along,v+.071*along,.149*k,.059*k,
                   sulphur if j%2==0 else graphite,.006,edge)
    v=p.lerp(q,.384)-axis*k*.356
    joints.bar(v-.442*k*along,v+.442*k*along,.039,.323*k,navy,.014,edge)
    mark("H9   /   SWL  6 t",v-axis*.026,-axis,.093*k,white,edge)
q=nodes[-1]
joints.tube(q+.201*Z,q-.228*Z,.273,brushed,20)
joints.loop(q-.184*Z,Z,.267,.043,graphite,24)
for j in (-1,1):
    pin=q+X*.79*j-Z*.406
    joints.tube(pin+.458*Y,pin+.544*Y,.15,graphite,16)
    joints.tube(pin-.458*Y,pin-.544*Y,.15,graphite,16)
    for k in (-1,1):
        joints.bolts(pin+Y*.55*k,Y*k,.109,6,.021,alu)
        joints.cable([q-.101*Z+.182*k*Y,q-.061*Z+.43*k*Y,pin+.553*k*Y+.211*Z,
                      pin+.403*k*Y-.063*Z,pin+.327*k*Y-.414*Z],.031,gasket)
    joints.box(pin-.482*Y,(.272,.068,.214),redoxide,.019)
hook=q-.474*Z
joints.tube(hook,hook-.286*Z,.091,titanium,16)
joints.tube(hook-.13*Z,hook-.218*Z,.149,graphite,16)
joints.cable([hook-.222*Z,hook-.358*Z-.101*X,hook-.505*Z-.116*X,hook-.608*Z-.073*X,
              hook-.661*Z+.031*X,hook-.614*Z+.151*X,hook-.483*Z+.19*X],.061,sulphur,12)
joints.bar(hook-.254*Z,hook-.476*Z+.196*X,.067,.028,brushed,.006)
joints.tube(hook-.283*Z-.078*Y,hook-.283*Z+.078*Y,.031,graphite,8)
joints.build('H9   /   brake packs, chain links, flexible lines and locking hook')
