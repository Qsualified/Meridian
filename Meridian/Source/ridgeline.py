"""Antenna drives, seams, central metrology targets and cable trays.
Retain the surveyed feet, boresight and focus of each primary."""
import math
import numpy as np
scene=bpy.context.scene
ground=next(o for o in scene.objects if o.name.startswith('Lunar highlands'))
layer=collection('99   /   Range metrology and crest repeaters')
origin=group('Radio astronomy   /   commissioned equipment',(0,0,0))
rng=random.Random(577433)
screen=finish('Flexible conductive mesh under panel joints',(.118,.113,.104),.54,.573,.28)
gore=finish('Antenna rolled edge',(.44,.428,.399),.42,.463,.32)
skins=[finish("RF   /   etched light alloy "+str(i),tone,.286,.51+.017*i,.433)
       for i,tone in enumerate([(.383,.377,.352),(.361,.359,.335),(.407,.4,.373)])]
cement=finish('Dusted azimuth pier',(.232,.209,.192),.077,.74,.89)
for tag,x,y,radius,offset in [('R19',482,-427,19.77,0),('R20',458,-467,9.815,12),('S01',-124,-1020,8.887,-4)]:
    land=[]
    for sx in (-1,1):
        for sy in (-1,1):
            ok,foot,n,ix=ground.ray_cast((x+sx*radius*.42,y+sy*radius*.42,850),-Z)
            assert ok
            land.append(foot)
    p=V((x,y,max(q.z for q in land)+3.674))
    o=p+Z*(radius+6.2)
    az,el=math.radians(8+offset),math.radians(10)
    axis=V((sin(az)*cos(el),cos(az)*cos(el),sin(el)))
    u=axis.cross(Z).normalized()
    v=axis.cross(u)
    depth=radius*.287
    focal=radius*radius/(4*depth)
    target=o+axis*focal
    rings=Part()
    # Old panel gaps look through the front skin onto the sunlit back
    # truss. Bond the backs of adjacent panels with a recessed RF screen.
    for i in range(32):
        a=i*tau/32
        local=[u*cos(a+k*tau/128)+v*sin(a+k*tau/128) for k in range(5)]
        d=local[0]
        w=axis.cross(d)
        for j in range(7):
            t=.137+.863*j/7
            e=.137+.863*(j+1)/7
            shell=[o+dir*radius*r+axis*(depth*r*r-.048) for r in (t,e) for dir in local]
            rings.add(shell,[(k,k+5,k+6,k+1) for k in range(4)],screen)
            # Cusps of the three-point adjusters project through small
            # access plates at the high side of each radial field joint.
            mid=o+d*(e*radius-.083)+axis*(depth*e*e-.031)
            plate_axis=(axis-2*.287*e*d).normalized()
            if j>=2:
                rings.tube(mid-plate_axis*.053,mid+plate_axis*.043,.084,alu,10)
                rings.tube(mid+plate_axis*.043,mid+plate_axis*.064,.038,graphite,6)
            # A replacement is a full recessed dish segment on three
            # adjusters. The centre follows the paraboloid and the lips
            # turn back to the RF screen. No superimposed rectangular decal.
            vertices=[]
            faces=[]
            gap=.023/radius
            trim=gap/((t+e)*.5)
            service=rng.random()
            metal=skins[2 if service>.922 else 1 if service<.266 else 0]
            for row in range(7):
                r=t+gap+(e-t-2*gap)*row/6
                for col in range(11):
                    theta=a+trim+(tau/32-2*trim)*col/10
                    radial=u*cos(theta)+v*sin(theta)
                    return_lip=.009 if row in (0,6) or col in (0,10) else 0
                    vertices.append(o+radial*radius*r+axis*(depth*r*r-return_lip))
                    if row and col:
                        k=len(vertices)-13
                        faces.append((k,k+11,k+12,k+1))
            rings.add(vertices,faces,metal,True)
            border=[*range(11),*range(21,77,11),*range(75,65,-1),*range(55,0,-11)]
            for m,n in zip(border,border[1:]+border[:1]):
                p0,p1=vertices[m],vertices[n]
                rings.add([p0,p1,p1-.061*axis,p0-.061*axis],[(0,1,2,3)],screen)
            for m in (12,20,60):
                p0=vertices[m]
                rings.tube(p0-.018*plate_axis,p0+.008*plate_axis,.044,heated,10)
                rings.tube(p0+.008*plate_axis,p0+.013*plate_axis,.027,brushed,6)
            if i%8==1:
                a1=shell[0]-w*.104-axis*.063
                b1=shell[5]-w*.104-axis*.063
                rings.tube(a1,b1,.068,wire,9)
                rings.tube(a1,a1+(b1-a1).normalized()*.123,.092,brushed,10)
        rim=o+d*radius+axis*depth
        rings.bar(rim-axis*.591,rim-axis*.048,.17,.153,titanium,.016)
        for j in range(4):
            left=o+local[j]*radius+axis*depth
            right=o+local[j+1]*radius+axis*depth
            rings.tube(left-.039*axis,right-.039*axis,.068,gore,10)
            rings.bar(left-.376*axis,right-.376*axis,.07,.204,steel_blue,.008,axis)
        if i%8==1:
            a1=o+d*(.821*radius)+axis*(.674*depth)
            rings.tube(a1-axis*.106,a1+axis*.094,.329,steel_blue,20)
            rings.bolts(a1+axis*.094,axis,.25,8,.033,alu)
            rings.tube(a1,a1+(target-a1)*.066,.151,titanium,12,.117)
            rings.cable([a1+w*.121,a1+axis*.277+w*.106,
                         a1+(target-a1)*.14+w*.113,target+w*.108],.046,wire)
            rings.bar(target+.689*d,target+1.082*d+.314*axis,.128,.194,alu)
    # Hub annulus, thermal blanket retainers and calibration port.
    r=radius*.139
    for f,th,mat in [(1.027,.094,alu),(.918,.04,titanium),(.877,.066,graphite),(.584,.094,brushed)]:
        rings.loop(o+axis*.267,axis,f*r,th,mat,64)
    rings.bolts(o+axis*.247,axis,r*.766,24,.059,alu)
    rings.tube(o+.228*axis,o+.355*axis,r*.546,steel_blue,48)
    rings.tube(o+.348*axis,o+.573*axis,r*.411,gore,48,r*.277)
    rings.tube(o+.574*axis,o+.621*axis,r*.247,gasket,40)
    rings.loop(o+.617*axis,axis,r*.21,.037,alu)
    for i in range(4):
        d=u*cos(i*pi/2)+v*sin(i*pi/2)
        w=axis.cross(d)
        rings.bar(o+.321*axis+d*.575*r,o+.321*axis+d*.907*r,.14,.15,steel_blue,.013,axis)
        rings.bar(o+.407*axis+d*.673*r-w*.131,o+.407*axis+d*.673*r+w*.131,.073,.112,orange,.009)
    # Corrugated feed and thermal break, with a real recessed black aperture.
    for z,r,mat in [(-.759,1.001,alu),(-.534,.79,steel_blue),(.154,.761,alu),(.584,.78,orange),(.793,.736,steel_blue)]:
        rings.loop(target+axis*z,axis,r,.054,mat,32)
    rings.lathe(target,axis,[(-1.36,.567),(-.971,.457),(-.828,.455),(-.826,.75),
                         (-.898,.75),(-1.417,.646),(-1.417,.562)],brushed,48)
    rings.tube(target-1.036*axis,target-.839*axis,.484,gasket,32)
    rings.bolts(target+.827*axis,axis,.571,12,.06,alu)
    rings.tube(target+.816*axis,target+1.026*axis,.477,ivory,32,.333)
    rings.build(tag+'   /   RF bonding, rim cassette and horn')

    rig=Part()
    for q in land:
        rig.tube(q-.49*Z,q+.16*Z,1.417,cement,16,1.287)
        rig.tube(q+.154*Z,q+.274*Z,1.172,graphite,24)
        rig.bolts(q+.273*Z,Z,1.026,12,.073,alu)
    for z,od,mat in [(1.32,.201,steel_blue),(3.74,.204,graphite),(4.412,.254,alu),(5.289,.256,brushed)]:
        rig.loop(p+z*Z,Z,radius*od,.086,mat,64)
    for sign in (-1,1):
        n=u*sign
        b=o+n*radius*.138-axis*1.661
        floor=p+n*radius*.165+Z*5.089
        rig.lathe(b,n,[(.933,1.238),(1.172,1.245),(1.263,1.108),
                         (1.376,1.062),(1.483,.864),(1.519,.864)],steel_blue,32)
        rig.tube(b+1.47*n,b+1.629*n,.862,ivory,32,.731)
        rig.bolts(b+1.615*n,n,.689,16,.046,titanium)
        rig.tube(b+1.626*n,b+1.738*n,.469,graphite,24)
        rig.tube(b+1.734*n,b+1.842*n,.381,brushed,16,.26)
        for h in (-1,0,1):
            patch=n*.744+axis*(h*.182-.138)
            path=[floor+patch-axis*.317,floor+(b-floor)*.27+patch-axis*.321,
                  b+patch-Z*1.877-axis*.35,b+n*1.14-Z*1.426+axis*h*.182,
                  b+n*1.22-Z*.944+axis*h*.182]
            rig.cable(path,.078,wire if h else sleeve,9)
        for t in np.arange(.121,.889,.147):
            q=floor+(b-floor)*float(t)+n*.714-axis*.36
            rig.bar(q-axis*.433,q+axis*.348,.161,.224,titanium,.019)
        a=p+sign*X*(radius*.514)-Y*(radius*.508)+Z*.943
        d=Y*(radius*1.018)
        for k in range(9):
            h=a+d*(k/8)
            rig.tube(h-Z*.136,h+Z*1.117,.057,alu)
        for z in (.496,1.09):
            rig.tube(a+Z*z,a+d+Z*z,.053,orange if z>1 else alu,10)
        pod=p-X*(radius*.221)+Y*sign*radius*.14+Z*1.94
        rig.box(pod,(1.06,1.63,2.08),steel_blue,.079)
        rig.box(pod-X*.522,(.092,1.53,1.859),ivory,.045)
        for h in range(5):
            rig.box(pod-X*.602+Z*(.29+.097*h),(.092,1.075,.048),graphite)
        for h in (-.41,.41):
            q=pod-Y*h+Z*.996
            rig.cable([q,q+.34*Z,q+.651*Z+.321*X,q+.818*Z+.63*X],.079,sleeve)
    # Two-section access ladder follows the height of the actual pier.
    q=p-X*(.423*radius)-Y*(.556*radius)
    ok,sill,n,ix=ground.ray_cast(q+Z*8,-Z)
    assert ok
    for side in (-1,1):
        a=sill+X*.381*side
        b=q+X*.381*side
        rig.tube(a-Z*.217,b+Z*1.932,.06,titanium,10)
        rig.tube(b+Z*.621,b+Z*.621+Y*.471,.06,alu,10)
        rig.tube(b+Z*1.91,b+Z*1.91+Y*.47,.061,orange)
        rig.tube(b+Z*1.91+Y*.47,b+Z*.714+Y*.47,.061,alu)
    for i in np.arange(sill.z+.216,p.z+.87,.321):
        a=V((sill.x,sill.y,i))
        rig.bar(a-X*.39,a+X*.39,.081,.057,alu,.012)
    q=p-Y*radius*.54+Z*.434
    rig.box(q,(2.997,.121,.722),graphite,.048)
    mark(tag+'    /    RX',q-.065*Y,-Y,.383,ivory)
    rig.build(tag+'   /   receiver support, elevation drives and service access')

# North ridge. The secondary mirror and the clear aperture are preserved.
sites=np.array(scene['Ridge pads / XYZ']).reshape(-1,3)
for k,site in enumerate(sites):
    p=V(site)
    rig=Part()
    r=[8.6,4.2,8.3,4.8][k]
    c=p+X*(r+3.28)
    for sign in (-1,1):
        for offset in (-3.42,-.17,2.94):
            foot=c+X*(sign*2.434)+Y*offset
            hit,soilpoint,n,tri=ground.ray_cast(foot+10*Z,-Z)
            assert hit
            rig.tube(soilpoint-Z*.271,foot+Z,.461,cement,12,.284)
        for i in range(5):
            q=c+X*sign*2.71+Y*(i-2)*1.57
            rig.box(q+Z*2.02,(.147,1.391,2.247),gore if i==3 else ivory,.061)
            for j in range(5):
                rig.box(q+X*sign*.073+Z*(2.89-.156*j),(.114,1.02,.091),steel_blue,.014)
            for h in (-.485,.485):
                rig.box(q+X*sign*.082+Y*h+Z*1.35,(.124,.081,.382),titanium,.018)
        q=c+X*sign*2.469+Z*4.133
        rig.tube(q-4.223*Y,q+4.223*Y,.098,alu)
    q=c-Y*4.31+Z*1.979
    rig.box(q,(1.321,.192,2.111),ivory,.06)
    rig.box(q-Y*.131+Z*.355,(.78,.156,.38),graphite,.046)
    mark('R7-'+ 'RSTU'[k],q-Y*.214+Z*.355,-Y,.213,white)
    for i in range(3):
        v=q-Z*(.928+.18*i)-Y*(.321+.321*i)
        rig.box(v,(1.741,.341,.139),titanium,.015)
    for side in (-1,1):
        q=c+X*.831*side-Y*4.511
        rig.bar(q+1.122*Z,q-Y*.74+Z*.621,.081,.082,steel_blue,.017)
        rig.tube(q-Y*.707+Z*.601,q-Y*.707+Z*1.689,.039,alu)
        rig.tube(q+Z*2.129,q-Y*.707+Z*1.689,.044,orange)
    for j in range(3):
        h=Z*(.699+j*.169)
        rig.cable([p+X*r+h,p+X*(r+.31)+h,p+X*(r+.74)+h+Z*.474],.067,brushed)
    if k in (0,2):
        n=V((.49,-.63,.56) if k==0 else (-.41,-.26,.87)).normalized()
        u=Z.cross(n).normalized()
        v=n.cross(u)
        vertex=p+Z*(17.2 if k==0 else 13.8)+2.67*n
        aperture=12.04 if k==0 else 8.22
        for sign in (-1,1):
            q=vertex-2.67*n+u*sign*6.28
            rig.tube(q-u*.22*sign,q+u*.19*sign,1.009,steel_blue,32,.87)
            rig.tube(q+u*.19*sign,q+u*.379*sign,.612,titanium,24,.547)
            rig.bolts(q+u*.19*sign,u*sign,.73,12,.065,alu)
        for i in range(16):
            angle=i*tau/16
            d=u*cos(angle)+v*sin(angle)
            d2=u*cos(angle+tau/16)+v*sin(angle+tau/16)
            for fraction in (.396,.724,.973):
                q=vertex+aperture*fraction*d+n*(.31*fraction*fraction*aperture-.124)
                b=q+aperture*fraction*(d2-d)
                rig.tube(q,b,.069,titanium,8)
                rig.tube(q,q-n*(1.87*(1-fraction)+.24),.132,steel_blue,8)
            if k==0:
                # Surface seams only on the RF primary, never across
                # the optical mirror of the companion telescope.
                for j in range(2,12):
                    a=vertex+aperture*d*j/12+n*(.31*(j/12)**2*aperture+.012)
                    b=vertex+aperture*d*(j+1)/12+n*(.31*((j+1)/12)**2*aperture+.012)
                    rig.tube(a,b,.019,screen,6)
        for z in (3.27,4.311):
            rig.loop(p+Z*z,Z,5.759,.087,steel_blue)
        rig.bolts(p+Z*2.3,Z,6.15,32,.094,alu)
    else:
        h=44 if k==1 else 30
        for j in (3,7,11):
            q=p+Z*(.55+j*h/12)
            for side in (-1,1):
                a=q+Y*side*2.18-X*2.18
                for dx in np.arange(0,4.51,1.09):
                    rig.tube(a+X*dx,a+X*dx+Z*1.221,.043,titanium)
                for dz in (.582,1.18):
                    rig.tube(a+Z*dz,a+Z*dz+X*4.36,.043,orange if dz>1 else alu)
        for sign in (-1,1):
            q=p+X*sign*.39
            rig.tube(q+Z*.62,q+Z*(h+.551),.052,graphite)
            for j in (3,7,11):
                rig.cable([q+Z*(.82+j*h/12),q+X*sign*1.09+Z*(.82+j*h/12),
                           q+X*sign*1.672+Z*(1.149+j*h/12)],.057,wire)
        for z in np.arange(.846,h+.361,.33):
            rig.tube(p+Z*z-X*.399,p+Z*z+X*.399,.034,alu,7)
    rig.build('R7-'+ 'RSTU'[k]+'   /   servo frames, access and electronics')
