"""East plant. Robotic excavation, feed preparation, oxygen trains and cryogenic storage."""
section("24   /   Cryogenic park")
def manifold_bend(q,d,end,r,m):
    # 90-degree expansion elbow into a vertical run
    line([q,q+d*.46,q+d*.97-Z*.27,q+d*1.037-Z*.83,q+d*1.037-Z*end],r,m)
    axial(q+d*.21,q+d*.32,r*1.3,steel)
    axial(q+d*1.037-Z*1.16,q+d*1.037-Z*1.23,r*1.28,alu)
    
def loxtank(x,y,r,hh,index):
    p=V((x,y,0))
    radial=V((cos(index+2.6),sin(index+2.6),0))
    u=Z.cross(radial)
    round_bin(p,-.44,.61,r+.66,ceramic,48)
    round_bin(p,.6,1.14,r+.31,steel,48)
    round_bin(p,1.1,2.43,r*.8,dark)
    round_bin(p,2.22,hh,r,coating if index%3 else nickel,64)
    for i in range(13):
        a=i*pi/26
        b=a+pi/26
        for s in [-1,1]:
            z0=(hh if s>0 else 2.22)+s*.39*r*sin(a)
            z1=(hh if s>0 else 2.22)+s*.39*r*sin(b)
            if s<0:
                taper(p+Z*z1,r*cos(b),r*cos(a),z0-z1,alu,64)
            else:
                taper(p+Z*z0,r*cos(a),r*cos(b),z1-z0,wrap,64)
    for h in [2.27,hh,hh-.41,3.06,hh*.514,hh*.771]:
        round_bin(p,h-.039,h+.044,r+.062,steel,64)
    for i in range(16):
        q=rotate(tau*i/16)@X
        round_bin(p+q*r,.61,2.636,.135,oxide,8)
        if i%4==0:
            chord(p+q*r+Z*1.1,p+q*(r+.48)+Z*3.13,.183,.178,alu)
    for i in range(12):
        q=rotate(tau*i/12)@X
        round_bin(p+q*r,2.25,hh,.033,alu,6)
    for j in range(3):
        v=p+Z*(hh-1.19-j*.52)+radial*(r-.07)+u*.39*(j-1)
        manifold_bend(v,radial,hh-j*.52-2.29,.168,[alu,steel,tube][j])
        q=v+radial*1.027
        for k in range(5):
            round_bin(q,-.63-k*(hh-3)/5,-.533-k*(hh-3)/5,.211,ochre if j==1 else steel,10)
    top=hh+r*.39
    round_bin(p,top-.12,top+.33,.891,steel)
    round_bin(p,top+.32,top+.58,.745,alu)
    box(p+Z*(top+.72),(3.34,2.97,.242),oxide)
    for side in [-1,1]:
        deckrail(p+Z*(top+.81)+X*side*1.63-Y*1.46,p+Z*(top+.81)+X*side*1.63+Y*1.46,.932,alu)
        round_bin(p+X*side*.73,top+.74,top+1.75,.226,alu,16)
    ladder(p+Y*(r+.48)+Z*1.16,p+Y*(r+.48)+Z*(top+.98),X)
    box(p+Y*(r*.5+.76)+Z*(top+.72),(1.103,r-1.29,.23),steel)
    for k in range(5):
        q=p+Y*(r+.492)+Z*(hh*(.25+.158*k))
        axial(q-Z*.055,q+Z*.055,.479,oxide,22,.441)
        axial(q,q-Y*.65,.066,steel)
    q=p-Y*r+Z*(hh*.656)
    box(q,(3.1,.082,1.164),wrap,.02)
    mark(q-Y*.046,'O2   /   '+str(31+index),.557,dark)
    for j in [-1,1]:
        v=p+X*j*(r+.33)+Z*1.35
        axial(v,v-X*j*1.66,.32,alu,24)
        for k in [-1,1]:
            axial(v-X*j*(.31+k*.106),v-X*j*(.32+k*.106),.441,steel)
    # Segmented jacket bands follow the insulated skin. Irregular domains of
    # metallised film surround the disconnects without crossing the catwalk.
    drain=rotate(.71+2.214*index)@X
    side=Z.cross(drain)
    for i in range(16):
        t=tau*(i+.238)/16
        d=rotate(t)@X
        tangent=Z.cross(d)
        orient=axis_frame(d)
        for j,h in enumerate((2.398,hh*.514,hh*.771,hh-.392)):
            p0=p+d*(r+.077)+Z*h
            if (j+i+index)%5==0:
                box(p0,(.074,.211,.113),steel,0,orient)
                for off in (-.063,.063):
                    v=p0+tangent*off
                    axial(v+d*.029,v+d*.061,.023,alu,6)
            if j==3:
                continue
            h1=(hh*.514,hh*.771,hh-.414)[j]
            if (i+3*index+j)%7 in (1,6):
                # A lap of thin facing foil with a wavering edge.
                rows,columns=14,10
                points,faces=[],[]
                for b0 in range(rows+1):
                    f=b0/rows
                    z=(h+.154)*(1-f)+f*(h1-.135)
                    for a0 in range(columns+1):
                        u=a0/columns
                        az=t+(u-.53)*.223+.0017*sin(z*3.93+a0)
                        depth=.047+.012*sin(a0*2.616+.77*b0)+.006*cos(u*8.66-12.8*f)
                        points.append(p+(r+depth)*(cos(az)*X+sin(az)*Y)+Z*z)
                        if b0 and a0:
                            n=len(points)-1
                            faces.append((n-columns-2,n-columns-1,n,n-1))
                solid(points,faces,coating if index%3 else tube)
                for a0 in (0,columns):
                    for start,end in zip(points[a0::columns+1],points[columns+1+a0::columns+1]):
                        axial(start,end,.015,alu,6)
                for k in (0,1,2):
                    q=p+d*(r+.077)+Z*(h+.24+.186*k)
                    box(q,(.032,.49,.069),steel if k else ochre,0,orient)
            else:
                for z in [h+.192,h1-.192]:
                    r0=p+d*(r+.022)+Z*z
                    axial(r0,r0+d*.039,.032,steel,8)
    # A protected vertical harness connects top sensors to the patch box.
    line0=p+drain*(r+.386)
    rootheight=hh*.387
    box(line0+Z*rootheight,(.631,1.127,1.174),oxide,.051,axis_frame(drain))
    cover=line0+drain*.337+Z*rootheight
    box(cover,(.1,1.042,1.067),coating,.036,axis_frame(drain))
    decal("id"+str((index+16)%26),cover+.052*drain+.263*Z,drain,.738)
    for i in range(3):
        p0=cover+drain*.097+side*(i-1)*.292-Z*.159
        axial(p0-.13*drain,p0,.124,alu,14)
        axial(p0,p0+.054*drain,.078,steel,12)
        axial(p0+.051*drain,p0+.1*drain,.042,orange if i==2 else dark,12)
        pos=line0+Z*(rootheight+.522)+side*(i-1)*.237
        top=pos+Z*(hh-rootheight-.128)
        line([pos,pos+.508*Z+.184*drain,top-1.784*Z+.166*drain,
              top-.214*Z+.089*drain,top-.449*drain+Z*.043,top-drain*.8],.067 if i!=2 else .044,dark if i==2 else alu)
        for k in range(6):
            p1=pos.lerp(top,.142+k*.139)+.157*drain
            axial(p1-.06*Z,p1+.06*Z,.093,steel,14)
            if i==1:
                box(p1-.079*drain,(.115,.988,.119),oxide,0,axis_frame(drain))
                axial(p1-.75*drain,p1,.072,steel,10)
    for j in (-1,1):
        q=p-Y*(r+.046)+X*j*1.427+Z*(hh*.656)
        axial(q-.281*Y,q+.412*Y,.062,alu,12)
        axial(q-.049*Y,q+.033*Y,.1,oxide,12)
        box(q+.277*Y,(.117,.169,1.408),steel)
    # Reinforced six-point lifting sockets on the upper shoulder.
    for i in range(6):
        angle=tau*i/6+.316*index
        d=rotate(angle)@X
        t=Z.cross(d)
        q=p+d*(r*.727)+Z*(hh+r*.279)
        box(q,(.528,.369,.162),alu,.03,axis_frame(d))
        axial(q+Z*.186-t*.064,q+Z*.186+t*.064,.191,ochre,16,.083)
        for k in (-1,1):
            v=q+d*k*.201
            axial(v+.037*Z,v+.112*Z,.032,steel,6)

    finish('Cold storage '+str(index))
tank_sites=[(73,73,4.51,13.26),(83,86,5.13,18.9),(71,93,4.97,14.12),(87,104,4.77,21.3),
    (68,110,5.45,16.6),(115,100,6.25,15.44),(131,100,6.25,15.44),(146,99,5.2,18.6),(151,79,5.2,19.78)]
for index,(x,y,r,h) in enumerate(tank_sites):
    loxtank(x,y,r,h,index)
rackway([(63.4,64),(63.4,101.4),(77.45,101.4),(77.45,115.6),(108.4,115.6),(108.4,110.4),(154.8,110.4),(154.8,90),(108,90)],5.6,3)
# Local take-offs from the oxygen manifold. A short riser and a demountable
# valve train at each tank join the internal side gallery to the common rack.
taps=[(63.4,73),(63.4,86),(63.4,93),(77.45,104),(77.45,110),
      (115,90),(131,90),(146,90),(151,90)]
for i,((x,y,r,height),(gx,gy)) in enumerate(zip(tank_sites,taps)):
    center=V((x,y,0))
    start=V((gx,gy,0))
    d=(start-center).normalized()
    u=Z.cross(d)
    rot=axis_frame(d)
    shelf=center+d*(r+1.294)
    box(start+5.993*Z,(1.89,1.83,.931),steel,.074,rot)
    box(start+6.496*Z,(1.861,1.61,.113),wrap,0,rot)
    for sign in (-1,1):
        v=start+u*.634*sign+Z*6.466
        axial(v,v+.328*Z,.185,oxide,12)
        axial(v+Z*.327,v+Z*.352,.164,ochre,12)
    box(shelf+.135*Z,(1.349,2.27,.611),ceramic,.066,rot)
    for sign in (-1,1):
        p=shelf+.897*u*sign
        round_bin(p,.406,6.231,.096,steel,8)
        round_bin(p,.393,.628,.237,alu,8)
        chord(p+Z*4.65,p+d*.716+Z*5.546,.081,.101,alu)
    for j,(radius,mat) in enumerate([(.115,tube),(.171,wrap),(.093,nickel)]):
        offset=u*(j-1)*.472
        p=shelf+offset
        h=2.16+.427*j
        v=p+Z*5.978
        line([start+offset+Z*5.978,v+.48*d,v+.124*d-.063*Z,
              v-.473*Z,p+Z*(h+.381),p+Z*(h+.112)-.097*d,
              p+Z*h-.374*d,p+Z*h-1.621*d],radius,mat)
        for f in [h+.563,h+1.073,5.431]:
            axial(p+Z*f,p+Z*(f+.077),radius*1.39,steel,12)
        v=p+Z*(h+.825)
        axial(v-.209*Z,v+.219*Z,radius*1.23,alu,10)
        axial(v,v+.342*d,.067,steel,10)
        box(v+.42*d,(.294,.268,.266),ochre if j==1 else oxide,.021,rot)
        axial(v+.567*d,v+.587*d,.073,alu,12)
    for f in (1.14,3.128,5.477):
        box(shelf+Z*f+.184*d,(.168,1.912,.121),steel,0,rot)
    if (start-shelf).length>6:
        footpoint=(start+shelf)*.5
        for k in (-1,1):
            v=footpoint+k*.75*u
            box(v+.21*Z,(.61,.71,.614),ceramic,0,rot)
            round_bin(v,.42,5.82,.118,alu)
        box(footpoint+Z*5.721,(.153,1.833,.163),steel,0,rot)
    finish("Branch valve / O2 "+str(31+i))


section("25   /   Oxygen recovery")
# Skid packages, stacked gratings, service levels and insulated retorts
def factory(x,y,height,name):
    p=V((x,y,0))
    box(p,(15.7,13.67,.72),ceramic,.11)
    for i in [-1,1]:
        for j in [-1,1]:
            q=p+X*i*6.62+Y*j*5.66
            box(q+Z*height*.5,(.53,.51,height),steel)
            box(q+Z*.652,(1.12,1.12,.71),alu)
            for k in range(4):
                a=q+Z*k*height*.25
                b=a+Z*height*.25-Y*j*11.32
                if i<0 or k<2:
                    chord(a,b,.217,.173,alu)
    for k in range(4):
        h=height*(k+1)*.25
        for side in [-1,1]:
            q=p+Y*side*5.56+Z*h
            box(q,(14.59,2.28,.364),steel)
            deckrail(q-X*7.17+Y*side*1.12+Z*.22,q+X*7.17+Y*side*1.12+Z*.22)
            v=p+X*side*6.23+Z*h
            box(v,(2.12,9,.36),steel)
            deckrail(v-Y*4.46+X*side*1.03+Z*.205,v+Y*4.46+X*side*1.03+Z*.205)
            if k%2:
                box(v,(1.62,3.27,2.94),wrap,.06)
                for j in range(10):
                    box(v+X*side*.822+Z*(j-4.5)*.215,(.063,2.83,.099),dark)
    for i in [-1,1]:
        q=p+X*2.992*i
        round_bin(q,1,height*.88,2.46,nickel,40)
        round_bin(q,height*.88,height+2.58,2.18,wrap,40)
        taper(q+Z*(height+2.56),2.18,.918,.88,steel)
        for j in range(10):
            round_bin(q,j*height*.097+1,j*height*.097+1.116,2.58,alu)
        round_bin(q,height+3.38,height+4.11,.92,alu)
        for j,m in enumerate([alu,ochre,tube,dark]):
            v=q+X*(j-1.5)*.53+Y*2.79
            round_bin(v,.42,height+4,.207,m,12)
            line([v+Z*(height+3.8),v+Z*(height+4.75)-Y*.29,q+Z*(height+4.67)+X*(j-1.5)*.42,q+Z*(height+4)],.176,m)
        for j in range(3):
            a=q+X*(j-1)*.529-Y*2.86
            round_bin(a,.26,height*.93,.177,alu if j else steel,12)
            for k in range(5):
                round_bin(a,1.043+height*.179*k,1.19+height*.179*k,.248,ochre if j==2 else oxide)
    ladder(p-X*6.4-Y*7.03+Z*.37,p-X*6.4-Y*7.03+Z*(height+1.12),X)
    box(p-Y*6.75+Z*(height-1.126),(7.6,.138,1.66),wrap,.041)
    mark(p-Y*6.827+Z*(height-1.126),name,.834,oxide)
    for j in range(3):
        switchboard(p+X*(j-1)*3.34-Y*7.74+Z*.121,2.71,3.34)
    finish(name)
for args in [(112,42,23.24,"MRE  01"),(132,42,24.4,"MRE  02"),(119,73,29.2,"GAS  03"),(145,59,17.48,"GAS  04"),(78,15,16.12,"COOL  06")]:
    factory(*args)
for i in range(5):
    p=V((111+i*4.8,59,0))
    height=[27.6,39,27,29,32][i]
    round_bin(p,-.42,1.61,2.177,ceramic)
    round_bin(p,1.61,height,1.383,nickel if i%2 else wrap)
    for k in range(6):
        h=height*(k+1)/6
        round_bin(p,h-.23,h,1.425,steel)
        if k%2:
            round_bin(p,h-.21,h,2.09,alu)
            axial(p+Z*(h+.93),p+Z*(h+.99),2.062,ochre,36,2.014)
            for f in range(12):
                v=p+rotate(f*pi/6)@X*2.024
                round_bin(v,h,h+.96,.034,alu,6)
    ladder(p-Y*1.75+Z,p-Y*1.75+Z*height,X)
    round_bin(p,height,height+2.24,.251,steel)
    round_bin(p,height+2.24,height+2.57,.186,red)
finish('Separator train')

section("26   /   Excavation & feed")
for i,(x,y) in enumerate([(94,-22),(144,-41)]):
    p=V((x,y,0))
    for k in [-1,1]:
        a=p+X*k*3.49+Z*1.32
        box(a,(2.27,11.46,2.39),oxide,.24)
        for j in range(5):
            q=a+Y*(j-2)*2.25
            axial(q-X*1.24,q+X*1.24,1.06,steel,24)
            axial(q-X*1.325,q+X*1.325,.737,dust,20)
        for j in range(16):
            q=a+Y*(j-7.5)*.682
            for s in [-1,1]:
                box(q+Z*s*1.274,(2.39,.63,.184),dust)
    round_bin(p,2.47,3.35,4.128,steel,48)
    box(p+Z*4.077,(10.35,8.35,1.495),ochre,.135)
    for k in [-1,1]:
        box(p+X*3.32*k+Y*1.19+Z*6.074,(3.21,4.86,2.683),wrap,.164)
        for j in range(7):
            box(p+X*3.32*k+Y*1.19+Z*7.411+X*.36*(j-3),( .18,4.26,.13),alu)
    lightning(p+Z*4.57,6)
    a=p+Y*-4+Z*5.19
    b=p+Y*-15+X*(i*3-1)+Z*2.66
    lattice(a,b,3.22,2.73,1.68,.174,ochre)
    for k in [-1,1]:
        q=b+X*k*2.81
        axial(q-X*1.29,q+X*1.29,1.899,steel,32)
        for j in range(14):
            d=Matrix.Rotation(tau*j/14,3,'X')
            box(q+d@Z*2.171,(2.54,.56,.72),dust,0,d)
        axial(q-X*1.44,q+X*1.44,.97,ochre,28)
        axial(a+X*k*1.32+Z*1.46,q+Z*.53,.193,alu)
    finish('Bucket drum excavator')
for x,y in [(99,-4),(149,-21)]:
    p=V((x,y,0))
    for i in [-1,1]:
        for j in [-1,1]:
            q=p+X*i*3.2+Y*j*2.88
            box(q+Z*4.52,(.622,.623,9.47),steel)
            chord(q+Z*.85,q-X*i*6.38+Z*7.42,.251,.245,alu)
    taper(p+2.24*Z,1.11,5.46,6.55,ceramic,16)
    axial(p+8.6*Z,p+9.07*Z,5.62,ochre,16,5.1)
    round_bin(p,8.39,8.61,5.2,basalt,16)
    b=V((112 if x<100 else 132,35,16))
    a=p+Z*2.06
    lattice(a,b,2.7,1.53,2.9,.106,steel)
    chord(a,b,2.422,.427,oxide)
    for j in range(1,6):
        v=a.lerp(b,j/6)
        for k in [-1,1]:
            q=v+X*k*1.28
            if not roadway(V((q.x,q.y,0))):
                axial(q,V((q.x,q.y,-.16)),.145,alu)
    finish("Crushing hopper and conveyor")

