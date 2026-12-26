"""M03 south entry. Filter change in progress on the vestibule wall."""
section=zones['EVA airlocks']
# The white air handler is a powder-coated substrate below three removable
# panels, lint seals, edge keepers and four differently worn fasteners.
g=Part("HEPA bay  /  witness plates and pressure taps")
for j,(y,w,z,h,m) in enumerate([
    (1.198,1.15,2.687,.698,trim),(1.352,.856,2.237,.16,oxide),
    (1.977,.355,2.616,.634,porcelain),(3.288,.241,2.672,.931,trim)]):
    box(black,(1.428,y,z),(.012,w+.021,h+.021),.005)
    box(m,(1.416,y,z),(.018,w,h),.008)
    for side in [-1,1]:
        for top in [-1,1]:
            a=Vector((1.4045,y+side*(w*.5-.032),z+top*(h*.5-.032)))
            disc(steel,a,X,.011,.009,12)
            box(black,a-.005*X,(.002,.014,.0023),0,(sin(y*7+top+side*2),0,0))
    if j in (1,3):
        sticker('id'+str(j+12),(1.405,y-.031,z),-X,.154,tilt=-.032)
def pressure_loop(i,y):
    return [(1.319,y,2.442),(1.233,y+.016,2.415),
          (1.227,y+.073,2.19-i*.052),(1.26,y+.048,1.927-i*.028),(1.316,y,2.052)]

for i,y in enumerate((1.908,2.045)):
    anchor=Vector((1.377,y,2.702))
    disc(oxide,anchor,X,.062,.078,24)
    disc(alu,anchor-.041*X,X,.057,.011,32)
    disc(linen,anchor-.049*X,X,.049,.007,32)
    for t in range(11):
        a=.78+.472*t
        d=Y*cos(a)+Z*sin(a)
        rod(black,anchor-.053*X+d*(.031 if t%5==0 else .038),anchor-.053*X+d*.045,.0015,6)
    a=1.24+i*.88
    rod(red,anchor-.055*X,anchor-.055*X+.036*(Y*cos(a)+Z*sin(a)),.0027)
    for level in (2.443,2.047):
        p=Vector((1.392,y,level))
        disc(steel,p,X,.031,.091,6)
        disc(brass,p-.051*X,X,.021,.039,12)
    cable(black if i==0 else blue,pressure_loop(i,y),.011,12)
sticker('HEPA',(1.404,1.986,2.84),-X,.176)
for i in range(7):
    q=Vector((1.403,.726,2.445+i*.077))
    box(oxide,q,(.013,.057,.033),.004)
    box((ok,ok,hold,trim,ok,trim,trim)[i],q-.008*X,(.007,.031,.009),.003)
# Labels, grip wear and the exposed horizontal filter gasket.
for k,(y,length) in enumerate([(1.08,.39),(1.711,.13),(2.273,.536),(3.088,.32)]):
    box(oxide,(1.382,y,1.943),(.113,length,.046),.009)
    for p in (-1,1):
        a=Vector((1.308,y+p*length*.34,1.928))
        box(alu,a,(.071,.039,.068),.005)
        disc(steel,a-.036*X,X,.009,.012,8)
for k in range(3):
    y=1.668+.155*k
    box(tape,(1.429,y,3.156),(.006,.122,.035),.002,(.088*(-1)**k,0,0))
    for h in range(5):
        box(graphite,(1.425,y-.023+.011*h,3.156),(.003,.003,.017+.007*sin(h)),0,(.221*h,0,0))
g.finish()

# Dust bag on a soft collar. The fabric is tensioned only along its two
# straps, with the remaining cloth sagging below the mouth of the bag.
g=Part("Return sleeve  /  folded collection bag")
for k in (-1,1):
    rod(alu,(-1.446,3.095+.224*k,3.25),(-1.286,3.095+.224*k,3.25),.019)
    cable(sage,[(-1.317,3.095+.224*k,3.25),(-1.28,3.095+.22*k,3.168),
                (-1.204,3.093+.199*k,3.067),(-1.173,3.097+.171*k,3.014)],.016)
    box(oxide,(-1.277,3.095+.222*k,3.171),(.039,.062,.063),.009)
verts=[]
faces=[]
# Hanging dust collector. The webbing retains the mouth. The loaded hem
# flattens over a gathered bottom rather than ending in a polygonal cap.
rows,cols=56,112
for i in range(rows+1):
    v=i/rows
    for j in range(cols):
        a=tau*j/cols
        # Opposing pinches directly below the two buckles, slant pleats
        # in the slack sidewall and a double roll of cloth near the mouth.
        pinch=exp(-((abs(sin(a))-.812+.108*v)/.141)**2)
        crease=.0094*sin(7*a+v*1.36)+.0061*cos(a*3-v*12)
        crease+=.0036*sin(19*a+v*7.3)*(.61+.39*cos(9*v-a))
        crease+=.006*sin(32*v+3.6*a)*exp(-((v-.231)/.193)**2)
        crease-=.029*pinch*exp(-((v-.131)/.278)**2)
        crease+=.005*sin(15*a-4.72*v)*v**3
        fill=(.788+.231*sin(pi*v))*sqrt(1-.965*v**8)
        hem=v**8
        verts.append((-1.241+(.139*fill+crease)*cos(a)+v*.052,
                      3.096+(.23*fill+crease)*sin(a)+v*.054,
                      3.064-.692*v+.033*sin(2*a+.77)*v*(1-hem)+.006*cos(a*5)*(1-hem)))
        if i:
            a0=cols*(i-1)+j
            b0=cols*(i-1)+(j+1)%cols
            faces.append((a0,a0+cols,b0+cols,b0))
faces.append(tuple(reversed(range(rows*cols,(rows+1)*cols))))
g.add(fabric,verts,faces,range(rows*cols))
for row in (0,7,51):
    loop=verts[cols*row:cols*(row+1)]
    cable(sage,loop+loop[:1],.009,10,1)
for j in (11,45,84):
    cable(linen,verts[j::cols],.0032,8,1)
for k in (-1,1):
    p=Vector((-1.173,3.097+.171*k,3.014))
    box(sage,p,(.016,.058,.117),.007,(k*.162,0,0))
    box(alu,p+.014*X+.024*Z,(.011,.068,.033),.004)
    box(sage,p+.021*X+.024*Z,(.009,.048,.016),.003)
# The inspection tab is sewn to the fabric. Its corners follow the
# relaxed surface so the print folds around the front of the dust bag.
x0,y0,tw,th=graphics['HEPA']
tag=[]
for i in range(7):
    for j in range(20):
        index=(i+17)*cols+j+91
        a=tau*(91+j)/cols
        tag.append(Vector(verts[index])+.004*(X*cos(a)+Y*sin(a)))
        if i and j:
            uv=[((j-1)/19,(i-1)/6),((j-1)/19,i/6),(j/19,i/6),(j/19,(i-1)/6)]
            g.maps.append((len(g.faces),[(x0+u*tw,1-y0-v*th) for u,v in uv]))
            g.add(decals,[tag[-22],tag[-2],tag[-1],tag[-21]],[(0,1,2,3)],(0,))
for edge in (tag[:20],tag[-20:],tag[::20],tag[19::20]):
    cable(fabric,edge,.00167,8,1)
g.finish()

section=zones['01  Workshop']
g=Part("EVA  /  temporary inspection lamp")
rod(oxide,(-1.402,5.174,3.082),(-1.252,5.14,3.487),.016)
rod(alu,(-1.252,5.14,3.487),(-.989,5.458,3.433),.014)
for q in [(-1.252,5.14,3.487),(-.989,5.458,3.433)]:
    disc(oxide,q,Y,.038,.057,14)
    disc(orange,q,Y,.02,.066,12)
box(trim,(-.982,5.461,3.397),(.155,.416,.054),.012)
box(lamp_warm,(-.982,5.461,3.367),(.127,.373,.013),.004)
cable(black,[(-1.25,5.124,3.488),(-1.029,5.544,3.456),(-1.19,5.824,3.122),
             (-1.43,5.898,2.842),(-1.641,5.713,2.536)],.009)
g.finish()
panel_light((-.982,5.461,3.347),(.111,.365),12.4,(1,.84,.64),(.32,.24,-1))

# Recessed footlights on the forward collar. Only the first return is filled.
g=Part('Entry sill  /  caged service lighting')
for sign,power in [(-1,5.9),(1,3.6)]:
    p=Vector((sign*.878,3.735,1.652))
    box(oxide,p,(.273,.161,.153),.018)
    box(steel,p-.074*Y,(.238,.044,.117),.012)
    box(lamp_warm,p-.099*Y,(.181,.014,.064),.004)
    for k in (-1,0,1):
        q=p-.124*Y+X*.066*k
        rod(black,q-.049*Z,q+.049*Z,.004)
    for h in (-1,1):
        q=p-.121*Y+.051*h*Z
        rod(alu,q-.108*X,q+.108*X,.006)
    panel_light(p-.129*Y,(.17,.048),power,(1,.792,.56),(-.265*sign,-.871,-.456))
    q=p+.531*Y
    box(oxide,q,(.238,.123,.157),.013)
    box(lamp_white,q+.062*Y,(.174,.016,.086),.007)
    box(steel,q+.031*Y+.067*Z,(.214,.196,.026),.006)
    panel_light(q+.091*Y,(.176,.079),power*1.335,(.853,.913,1),(-.395*sign,.933,-.187))
    cable(black,[p+.06*Y,p+.096*Y+.072*Z,p+.24*Y+.091*Z,q-.077*Y+.076*Z,q],.008)
p=Vector((-.172,3.627,3.732))
box(graphite,p,(.71,.183,.142),.027,(-.316,0,0))
box(alu,p-.059*Z,(.672,.159,.049),.012,(-.316,0,0))
box(lamp_white,p-.081*Z,(.597,.123,.018),.005,(-.316,0,0))
for sign in (-1,1):
    q=p+sign*.271*X
    rod(alu,q,q+.268*Z,.022,12)
panel_light(p-.126*Z,(.593,.114),29,(.81,.891,1.),(.133,.916,-.671))
g.finish()
