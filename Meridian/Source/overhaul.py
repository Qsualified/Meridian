"""R22 field depot where the southern haul road joins the mine."""
section("53   /   Mover overhaul depot")
# The mast heights are paired across the diagonal. The tensioned blanket
# has a catenary edge, central saddle and a straight seam down each gore.
yard=V((-10,-295,0))
def sail(u,v):
    edge=1-u*u
    cross=1-v*v
    q=yard+X*(26*u-2.32*u*cross)+Y*(21*v-1.94*v*edge)
    q.z=18.17+8.48*u*v-3.891*edge*cross+1.37*u
    q.z+=.081*cos(9*pi*u)*edge+.024*sin(61*u+.768*sin(v*6))*(.681+.31*cos(v*5))
    return q

for x0 in (-1,1):
    for y0 in (-1,1):
        corner=sail(x0,y0)
        foot=survey_foot(corner.x,corner.y)
        top=corner+2.229*Z
        round_bin(foot,-1.96,.685,2.127,ceramic,10)
        round_bin(foot,.664,1.39,1.265,steel,14)
        axial(foot,top,.483,coating,16)
        round_bin(corner,-.91,.936,.648,oxide,14)
        round_bin(top,-.211,.221,.581,ochre,14)
        for d in (x0*X,y0*Y):
            p=foot+7.35*d
            a=survey_foot(p.x,p.y)
            round_bin(a,-1.42,.547,1.221,basalt,10)
            axial(a,top,.111,steel,10)
            axial(a.lerp(top,.017),a.lerp(top,.134),.193,alu,12)
        if x0==y0:
            axial(top,top+2.97*Z,.083,oxide,10)
            axial(top+2.96*Z,top+3.169*Z,.137,red,10)
for j in range(18):
    pts=[]
    faces=[]
    for row in range(25):
        v=row/12-1
        for col in range(5):
            u=(j+col/4)/9-1
            a=sail(u,v)
            pts.append(a)
            if row and col:
                k=len(pts)-1
                faces.append((k-6,k-5,k,k-1))
            if row and (col==0 or (j==17 and col==4)):
                axial(pts[-6],a,.102 if abs(u)>.99 else .037,oxide if abs(u)>.99 else alu,6)
            if col and row in (0,24):
                axial(pts[-2],a,.121,steel,8)
    solid(pts,faces,(heatshield if j==15 else woven if j in [3,4,11] else cloth))
    if j in (3,9,15):
        a=pts[61]
        rod0=V((a.x,a.y,11.044))
        axial(a,rod0,.047,steel,8)
        box(rod0,(.612,3.64,.367),oxide)
        box(rod0-.204*Z,(.528,3.468,.063),warm)
finish("R22  /  high low anchorage and fabric gores")
# A removable servicing boom carried by a transporter with outriggers.
hauler(-11,-301,-.23,False)
hauler(-.58,-284,.672,True)
base=survey_foot(-11,-301)+1.71*Z
round_bin(base,0,.626,1.836,steel,24)
round_bin(base,.615,.942,1.619,ochre_oxide,24)
for side in (-1,1):
    for off in (-3.51,3.56):
        a=base+Y*off+X*side*1.117
        b=a+X*side*3.544
        chord(a-.31*Z,b-.31*Z,.44,.51,oxide)
        q=survey_foot(b.x,b.y)
        round_bin(q,-.112,.147,.582,steel,12)
        axial(q,b,.171,alu,10)
        round_bin(b,-.617,.29,.224,ochre,12)
pivots=[base+.842*Z,base+V((-4.84,.91,8.88)),base+V((-9.14,2.22,6.63)),base+V((-10.33,2.41,3.08))]
for i,(a,b) in enumerate(zip(pivots,pivots[1:])):
    d=(b-a).normalized()
    n=Y.cross(d).normalized()
    for side in (-1,1):
        offset=Y*side*(.514-i*.087)
        chord(a+offset,b+offset,.338,.532,ochre_oxide if i==0 else coating)
        axial(a+offset-.236*Y,a+offset+.236*Y,.446-i*.051,steel,18)
        axial(a+offset-.278*Y,a+offset+.278*Y,.223,alu,16)
    c=a.lerp(b,.742)
    axial(a+n*1.221,c,.124,alu,10)
    axial(a+n*1.221,a.lerp(c,.61)+n*.479,.202,oxide,10)
    chord(a,a+n*1.221,.217,.19,steel)
    line([a+Y*.736,a.lerp(b,.38)+Y*.832+n*.488,b+Y*.82,b-n*.419+Y*.733],.066,dark)
tip=pivots[-1]
box(tip,(1.068,1.012,.714),steel)
for k in (-1,1):
    p=tip+X*k*.458
    chord(p,p+X*k*.51-.912*Z,.186,.29,oxide)
    chord(p+X*k*.51-.912*Z,p+X*k*.23-1.396*Z,.229,.287,alu)
finish("R22  /  jointed manipulator and end effector")
# Service pit plates and lifted reduction casing. The separate lid rests on
# dunnage beside an equipment rack and a manifold of vented dust hoses.
center=V((-21.36,-298.61,.179))
for j in range(5):
    box(center+Y*(j-2)*3.532,(8.891,3.511,.468),weathered)
for side in [-1,1]:
    p=center+Y*side*1.752
    box(p+.589*Z,(4.691,.761,.391),oxide)
    for i in (-1,1):
        q=p+X*i*1.695
        round_bin(q,.726,1.729,.312,steel,12)
        box(q+1.732*Z,(.846,1.099,.217),ochre)
round_bin(center,1.731,2.292,2.624,coating,48)
round_bin(center,2.282,2.496,2.309,alu,48)
round_bin(center,2.494,2.542,2.139,oxide,48)
for j in range(16):
    a=j*tau/16
    loc=center+2.414*V((cos(a),sin(a),0))
    round_bin(loc,2.268,2.462,.092,steel,6)
for f in range(3):
    q=center+Y*5.592+X*(f-1)*2.331
    box(q+Z*.557,(1.883,1.645,.325),oxide)
    for i in range(5+2*f):
        round_bin(q,.737+i*.138,.826+i*.138,.773-.031*f,coating if i%3 else nickel,24)
for index,(x,y,h) in enumerate([(10,-303,4.821),(11,-299,4.628),(11,-295,3.11),(11,-291,4.48)]):
    q=survey_foot(x,y)
    plant_box(q,-X,3.702,h)
    if index>0:
        line([prevq+Z*2.38,-X*1.486+prevq+Z*1.631,q-Y*1.128-X*1.626+Z*.494,q+Z*2.387],.183,dark)
    prevq=q
finish("R22  /  lifted final drive and service racks")
