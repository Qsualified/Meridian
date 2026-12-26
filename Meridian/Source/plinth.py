"""West face of the B06 transfer building, viewed through the clear egress plug."""
import random
layer=collection('94   /   West cooler and vacuum receiver foundations')
origin=group('B06   /   Low-temperature trim, dust covers and support rails',(0,0,0))
c=V((42,24,0))
pad=Part()
a=tau*7.296/12
d=X*cos(a)+Y*sin(a)
u=Z.cross(d)
rot=Matrix((d,u,Z)).transposed()
# Bolt the two insulated receivers to a common skid. The original radial
# brace is narrower than the pair. Carry the cantilever load down to rock.
p=c+d*(8.18+.287+1.26)
pad.box(p+Z*1.177,(1.323,2.446,.176),steel_blue,.023,rot)
pad.box(p+Z*1.266,(1.283,2.383,.058),wirecoat,.012,rot)
for sign in (-1,1):
    toe=p+u*(sign*1.016)+d*.362
    pad.box(toe+Z*.348,(.529,.419,1.349),berm,.043,rot)
    pad.box(toe+Z*1.053,(.588,.469,.119),titanium,.019,rot)
    pad.box(toe+Z*.867,(.576,.444,.149),graphite,.013,rot)
    pad.bar(toe+Z*.429,toe-.763*d+Z*1.125,.137,.177,steel_blue,.017,u)
    for shift in (-.194,.194):
        q=toe+u*shift+Z*1.294
        pad.tube(q,q+Z*.073,.062,heated,6)
    b=p+.597*sign*u+1.31*Z
    pad.tube(b-.04*Z,b+.133*Z,.47,graphite,40)
    pad.loop(b+.142*Z,Z,.424,.031,steel_blue,48)
    # Split wrap jackets, sliding expansion rings and retaining straps.
    for k,z in enumerate((.311,.963 if sign<0 else .674,1.817,2.465,2.873)):
        q=b+z*Z
        pad.tube(q-.034*Z,q+.038*Z,.429,titanium if k!=2 else heated,40)
        pad.loop(q+.034*Z,Z,.422,.012,gasket,48)
        pad.box(q+.433*d,(.083,.174,.092),steel_blue,.013,rot)
        pad.tube(q+.46*d,q+.503*d,.029,brushed,6)
    panel=b+1.479*Z
    pad.box(panel+.398*d,(.097,.511,.414),graphite,.029,rot)
    pad.box(panel+.456*d,(.031,.459,.367),aged,.018,rot)
    mark('R 2' if sign>0 else 'R 1',panel+.474*d+.031*Z,d,.213,navy)
    pad.box(panel+.474*d-.092*Z,(.011,.334,.037),sulphur if sign>0 else redoxide,.004,rot)
    for shift in (1,-1):
        q=b+(.249*d+shift*.342*u)
        pad.tube(q+.133*Z,q+2.967*Z,.022,heated,12)
    q=b+Z*3.006
    pad.tube(q-.092*Z,q+.013*Z,.432,heated,44,end=.349)
    pad.tube(q+.073*Z,q+.159*Z,.344,steel_blue,36)
    pad.tube(q+.157*Z,q+.211*Z,.213,graphite,36)
    pad.tube(q+.227*Z,q+.38*Z,.147,heated,8)
    # Insulated return with strain relief at the gauge tee.
    v=b+u*sign*.41+1.095*Z
    pad.tube(v-u*sign*.115,v+u*sign*.213,.081,graphite,14)
    q=v+.204*u*sign
    pad.tube(q,q+2.071*Z,.048,titanium,16)
    for k in (0,1):
        pad.tube(q+Z*(.088+k*1.744),q+Z*(.263+k*1.744),.071,navy,8)
    pad.tube(q+.521*Z,q+.521*Z+.193*d,.082,graphite,16)
    pad.loop(q+.521*Z+.206*d,d,.122,.027,redoxide,28)
    pad.tube(q+.521*Z+.206*d-.111*u,q+.521*Z+.206*d+.111*u,.018,redoxide,10)
    pad.cable([q+Z*2.04,q+Z*2.143,q+Z*2.209-.087*sign*u,
               b+Z*3.322+.111*sign*u,b+Z*3.322],.042,steel_blue,14)
pad.build('B06   /   heel plates, thermal breaks and isolation valves')
# A detachable screen shades the return manifold. The two ends remain
# open for service. Use broad vane shadows behind the visible metalwork.
shield=Part()
for j in (15,16,17,18,19):
    d=V((cos(tau*j/32),sin(tau*j/32),0))
    u=Z.cross(d)
    rot=Matrix((d,u,Z)).transposed()
    p=c+d*8.517
    q=p+Z*8.85
    shield.box(q+d*1.069,(2.471,1.891,.135),steel_blue,.031,rot)
    shield.box(q+d*2.261,(.121,1.987,.274),graphite,.016,rot)
    if j in (15,17,19):
        v=p+.854*u
        shield.box(v+7.181*Z+.756*d,(1.671,.088,3.211),wirecoat,.026,rot)
        shield.bar(v+5.523*Z-.132*d,v+6.617*Z+1.713*d,.116,.153,steel_blue,.029,u)
    if j not in (17,19):
        continue
    foot=p+Z*5.189
    # An inspection hatch under its own canopy. Deep backs separate the
    # bent lines from the white MLI at the far end of the pressure tube.
    h=2.893 if j==17 else 1.729
    cover=foot+d*1.294+Z*h*.5
    shield.box(cover,(.236,1.592,h),navy,.057,rot)
    shield.box(cover+.113*d,(.102,1.497,h-.122),wirecoat,.036,rot)
    for sign in (1,-1):
        v=cover+.715*sign*u
        shield.tube(v-.47*h*Z,v+.47*h*Z,.055,titanium,12)
        for k in (-1,1):
            q=v+k*Z*(h*.5-.169)
            shield.bar(q,q-1.261*d,.111,.148,steel_blue,.011,Z)
            shield.tube(q+.129*d,q+.224*d,.056,heated,6)
    y=cover+.183*d+.196*h*Z
    shield.box(y,(.052,1.266,.616),navy,.019,rot)
    if j==17:
        mark('B06',y+.03*d,d,.57,aged)
        shield.box(cover+.176*d-.059*Z,(.036,1.297,.11),sulphur,.013,rot)
        for k in (-1,1):
            q=cover+.187*d-.694*Z+.431*k*u
            shield.tube(q-.036*d,q+.101*d,.142,graphite,28)
            shield.loop(q+.091*d,d,.119,.024,heated,26)
            shield.tube(q+.102*d-.119*u,q+.102*d+.119*u,.022,aged,12)
    else:
        for k in range(4):
            q=y+(k-1.5)*.128*Z+.063*d
            shield.bar(q-.526*u,q+.526*u,.155,.046,steel_blue,.006,Z+.35*d)
shield.build('B06   /   west anti-glare hoods and service screens')

# Seat broken fragments on the new fill itself, including the toe.
fill=bpy.data.objects['B06 / ground plant | Disturbed fill']
soil=bpy.data.objects['Lunar highlands | regolith • EVA routes']
rng=random.Random(773125)
toe=Part()
for i in range(1268):
    a=rng.uniform(2.813,4.473)
    r=rng.uniform(8.684,13.708)
    q=c+V((cos(a),sin(a),0))*r+Z*9
    ok,p,normal,triangle=soil.ray_cast(q,-Z)
    assert ok
    ok,v,normal,triangle=fill.ray_cast(q,-Z)
    if ok and v.z>p.z:
        p=v
    size=.013+.158*rng.random()**3.577
    if i%53==0:
        size*=1.89
    chip(toe,p,size,rng.choice((clast,berm,charcoal,regolith)))
toe.build('B06   /   local spoil against west return shoes')
