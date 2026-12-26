import json
soil_face=next(obj for obj in bpy.data.objects if obj.name.startswith("Lunar highlands"))
bpy.context.view_layer.update()
"""Earthmoving, raw material transfer and power for the two borrow pits."""
section("32   /   Borrow cuts   ·   counter-rotating bucket drums")
cermet=material("TiC tooth / regolith-polished",(.227,.189,.153),.71,.506,81)
gasket=material("blackened molybdenum",(.032,.029,.023),.43,.623,96)
pale_dust=material("dust / swept fines",(.126,.121,.111),.014,.947,29)

# Each drum has an axial throat, a pair of staggered cutting rows, helical
# ribs and a separate pair of arms. Both ends can work the soil together.
for x,y,z,heading,name in json.loads(scene["Drum poses"]):
    base=V((x,y,z))
    body=rotate(heading)
    along=body@X
    side=body@Y
    c=base+Z*1.08
    box(c,(2.498,1.63,.635),weathered,.097,body,"Drive cradle "+name)
    box(c+Z*.411,(2.118,1.521,.287),woven,.069,body)
    box(c+Z*.572,(2.153,1.558,.078),oxide,0,body)
    for i in range(18):
        box(c+Z*.638+along*(i-8.5)*.112,(.054,1.372,.066),nickel,0,body)
    for j in (-1,1):
        w=c+side*j*.846
        for k in range(3):
            box(w+along*(k-1)*.736,(.683,.118,.494),heatshield,.035,body)
        # Double trailing arms, hub drives and mesh tyre cross cleats.
        for k in (-1,1):
            center=base+along*k*.98+side*1.156*j+Z*.554
            axial(center-side*.221,center+side*.221,.468,gasket,28,.368)
            axial(center-side*.209,center+side*.209,.182,weathered,18)
            for i in range(26):
                rot=body@Matrix.Rotation(i*tau/26,3,'Y')
                radial=rot@Z
                box(center+radial*.517,(.088,.479,.094),cermet,0,rot)
                if i%2==0:
                    axial(center+radial*.15+side*j*.113,center+radial*.391+side*j*.191,.023,alu,6)
            for sign in (-1,1):
                p=center+side*sign*.202
                axial(p,p+side*sign*.037,.49,alu,28,.421)
            axial(center+side*j*.183,center+side*j*.253,.184,ochre_oxide,14)
            for h in (.045,.232):
                chord(w+along*k*.39+Z*h,center-side*j*.183,.104,.067,steel)
            box(center+Z*.663,(1.244,.511,.069),woven,0,body)
            for sign in (-1,1):
                axial(center+Z*.63+along*sign*.376,center+along*sign*.211-j*.225*side,.032,steel,8)
        axis=base+j*along*2.478+Z*.655
        axial(axis-1.391*side,axis+1.391*side,.114,steel,16)
        for k in (-1,1):
            hub=axis+side*k*1.24
            pivot=c+along*j*.883+side*k*.717+Z*.294
            elbow=hub-along*j*.838+Z*.319
            chord(pivot,elbow,.148,.176,weathered)
            chord(elbow,hub,.161,.167,steel)
            axial(elbow+Z*.099,c+side*k*.59,.056,alu)
            axial(hub-.092*side,hub+.092*side,.197,ochre,18)
            line([pivot+Z*.137,elbow+Z*.147,hub+Z*.11],.027,gasket)
            disk=axis+side*k*.593
            axial(disk-side*.534,disk+side*.534,.473,cermet,32,.42)
            axial(disk-side*.038,disk+side*.038,.478,steel,32)
            for i in range(9):
                rot=body@Matrix.Rotation((i+.48*k)*tau/9,3,'Y')
                sweep=rot@Z
                lip=rot@X
                axial(disk+sweep*.174,disk+sweep*.458,.037,steel,8)
                for row in (-1,1):
                    q=disk+row*.254*side+sweep*.478
                    box(q+sweep*.092,(.085,.504,.177),weathered,0,rot)
                    box(q+sweep*.167+lip*j*.06,(.142,.508,.043),cermet,0,rot)
                    for tick in (-1,1):
                        box(q+tick*.244*side+lip*j*.054+sweep*.083,(.176,.022,.152),steel,0,rot)
    post=c-side*.606-along*.738+Z*.612
    axial(post,post+Z*.857,.063,alu)
    axial(post+Z*.686,post+Z*.797,.119,ochre)
    q=post+Z*.926
    box(q,(.312,.469,.204),coating,.028,body)
    for k in (-1,1):
        p=q+side*k*.147+along*.154
        axial(p,p+along*.101,.087,oxide,16)
        axial(p+along*.097,p+along*.114,.059,glass,16)
    line([post+along*.592,post+Z*.223+along*.093,post+Z*.836+side*.07],.026,orange)
    # Loose aggregate gathers at the cutting edges. The scoop throats,
    # gussets and cleats stay visible against the darker regolith.
    for sign in (-1,1):
        nose=base+along*sign*3.421
        for n in range(96):
            u=rng.uniform(-1.51,1.51)
            p=nose+side*u+along*rng.gauss(0,.34)
            hit,soil,normal_ground,face=soil_face.ray_cast(p+Z*2.71,-Z)
            assert hit
            radius=.015+.114*rng.random()**3
            corners=[]
            for k in range(6):
                vec=rotate(tau*k/6)@X
                corners.append(soil+vec*radius*rng.uniform(.61,1.21)-Z*radius*.51)
            corners.extend([v.lerp(soil,.26)+Z*radius*rng.uniform(.57,1.28) for v in corners])
            solid(corners,[(j,(j+1)%6,(j+1)%6+6,j+6) for j in range(6)]+[(6,7,8,9,10,11)],
                  pale_dust if n%4 else basalt)
        # Wheel motors, retaining bands, dust lips and service loops.
        for direction in (-1,1):
            wheel=base+along*.98*direction+side*1.156*sign+Z*.554
            place=wheel+side*.266*sign
            axial(place,place+side*sign*.056,.131,steel,20)
            axial(place+side*sign*.049,place+side*sign*.101,.081,alu,10)
            for screw in range(9):
                offset=body@Matrix.Rotation(screw*tau/9,3,'Y')@Z
                q=place+side*sign*.056+offset*.102
                axial(q,q+side*sign*.023,.012,alu,6)
            for angle in range(-3,4):
                rot=body@Matrix.Rotation(angle*.29,3,'Y')
                box(wheel+rot@Z*.634,(.196,.563,.032),woven,0,rot)
                for i in (-1,1):
                    box(wheel+rot@Z*.646+side*i*.248,(.204,.033,.064),cermet,0,rot)
            link=c+along*direction*.572+side*.913*sign
            line([link+Z*.182,link+side*.093*sign+Z*.157,
                  link+side*.12*sign-Z*.036,place-side*sign*.496+Z*.074],.036,gasket)
            drum=base+along*direction*2.478+Z*.655+side*sign*1.369
            axial(drum,drum+side*.149*sign,.142,steel,18)
            for zoff in (.023,.084,.122):
                a=drum+side*sign*zoff
                axial(a,a+side*sign*.016,.15,alu,18)
            for i in range(17):
                v=drum+side*.031*sign+(body@Matrix.Rotation(i*tau/17,3,'Y')@Z)*.149
                axial(v,v+side*sign*.051,.011,alu,6)
        p=c+side*.913*sign+Z*.146
        box(p,(.468,.026,.196),wrap,.009,body)
        mark(p+side*.016*sign,name,.144,dark,rot=(pi/2,0,heading+(pi if sign>0 else 0)))
        for s in [-1,1]:
            q=p+s*.841*along+Z*.14
            box(q,(.285,.112,.103),gasket,.014,body)
            for i in range(4):
                v=q+along*(i-1.5)*.062+side*.06*sign
                axial(v,v+side*sign*.011,.022,warm if i==0 else alu,10)
        a=c+along*sign*1.153+Z*.26
        for j in (-1,1):
            q=a+side*.624*j
            axial(q,q+.295*Z,.024,steel,10)
        axial(a+.295*Z-side*.624,a+.295*Z+side*.624,.029,orange)
        q=a+Z*.116
        box(q,(.136,.724,.353),coating,.019,body)
        for j in (-1,1):
            v=q+side*.177*j+along*sign*.061
            axial(v,v+along*sign*.115,.139,oxide,22)
            axial(v+along*sign*.105,v+along*sign*.118,.11,alu,22)
            axial(v+along*sign*.116,v+along*sign*.122,.085,glass,24)
    # A stowed survey baseline and a shrouded radio on a separate mast.
    base_radio=c+.694*along+.579*side+Z*.635
    axial(base_radio,base_radio+Z*.342,.113,alu,14)
    axial(base_radio+.331*Z,base_radio+Z*.597,.076,steel,12)
    for k in range(4):
        axial(base_radio+Z*(.534+.038*k),base_radio+Z*(.549+.038*k),.127,wrap,16)
    axial(base_radio+Z*.64,base_radio+Z*1.237,.017,oxide,8)
    line([base_radio+side*.037+Z*.39,base_radio+side*.122+Z*.26,base_radio+side*.142,base_radio-.242*along],.015,gasket)
    finish("Cutting assembly "+name)

section("33   /   Mineral receiving and distribution")
def transfer_span(start,stop,skin):
    a,b=V(start),V(stop)
    d=(b-a).normalized()
    across=Z.cross(d).normalized()
    normal=d.cross(across)
    frame=Matrix((d,across,normal)).transposed()
    length=(b-a).length
    lattice(a,b,3.32,2.883,4.44,.126,weathered)
    # Separate lower return conveyor and dust cover. Covers can be lifted
    # without taking apart the longitudinal beams or collector lines.
    for h in [-.818,.218]:
        box((a+b)*.5+normal*h,(length,2.33,.236),gasket,0,frame)
    for side in (-1,1):
        for h in (-1.16,.862):
            offset=normal*h+across*side*1.332
            axial(a+offset,b+offset,.137,alu if h>0 else dark,8)
    bays=max(3,ceil(length/4.421))
    for i in range(bays):
        q=a.lerp(b,(i+.5)/bays)
        cover=skin if i%9 else nickel
        box(q+1.483*normal,(length/bays-.075,3.436,.124),cover,0,frame)
        box(q+1.553*normal,(.11,3.46,.111),steel,0,frame)
        for side in (-1,1):
            p=q+across*1.682*side+.568*normal
            box(p,(length/bays-.063,.112,1.808),cover,0,frame)
        axle=q+normal*.018
        axial(axle-across*1.332,axle+across*1.332,.125,cermet,10)
    supports=max(1,round(length/24))
    for n in range(1,supports):
        p=a.lerp(b,n/supports)
        ground=V((p.x,p.y,0))
        if roadway(ground) or roadway(ground+2.91*across) or roadway(ground-2.91*across):
            continue
        for side in (-1,1):
            base=ground+across*2.861*side
            ok,base,normal_ground,tri=soil_face.ray_cast(base+Z*64,-Z)
            assert ok
            round_bin(base,-.756,.491,1.08,ceramic,12)
            round_bin(base,.486,.773,.78,oxide,12)
            chord(base+Z*.761,p+side*across*1.61,.421,.44,steel)
            chord(base+Z*.791,p-side*across*1.447-Z*2.094,.227,.23,alu)
        chord(p-1.78*across-Z*1.501,p+1.78*across-Z*1.501,.434,.31,ochre_oxide)
    finish('Enclosed conveyor')

def screenhouse(center,level,number):
    p=V(center)
    box(p+Z*.233,(14.49,12.63,1.26),ceramic,.136)
    for side in (-1,1):
        for k in (-1,1):
            foot=p+5.22*X*side+Y*k*4.79
            box(foot+Z*.5*level,(.474,.47,level+.65),oxide)
            for h in range(1,int(level)-4,4):
                chord(foot+Z*h,foot-X*10.44*side+Z*(h+4),.178,.178,alu)
                chord(foot+Z*h,foot-Y*9.58*k+Z*(h+4),.172,.174,steel)
        axial(p+side*X*3.67-Y*3.186+Z*2,p+side*X*3.67+Y*3.186+Z*4,1.44,weathered,24)
        for k in (-1,1):
            m=p+X*3.67*side+Y*3.176*k+Z*(3+k)
            axial(m-.195*Y,m+.182*Y,1.613,steel,24)
        deckrail(p+X*6.58*side-Y*5.76+Z*(level-3.381),p+X*6.58*side+Y*5.76+Z*(level-3.381))
        ladder(p+side*5.212*X-5.35*Y+Z*.95,p+side*5.212*X-5.35*Y+Z*(level-3.217),X)
    taper(p+Z*4.861,1.615,4.453,level-8.529,weathered,16)
    box(p+Z*(level-3.654),(13.641,11.981,.52),steel)
    box(p+Z*level,(11.518,10.672,6.83),skin_steel,.16)
    for side in (-1,1):
        for i in range(5):
            side_panel=p+side*5.373*Y+Z*level+X*(i-2)*2.216
            box(side_panel,(2.143,.147,6.33),heatshield if i!=3 else nickel)
            box(side_panel+Y*side*.115+Z*1.84,(1.976,.171,1.492),gasket)
            for j in range(5):
                box(side_panel+Y*side*.231+Z*(1.302+.247*j),(2.066,.207,.078),alu)
            if i==1:
                box(side_panel+side*.211*Y-Z*.486,(1.96,.294,.317),ochre)
    box(p+Z*(level+3.546),(11.997,11.351,.348),steel)
    for i in range(11):
        box(p+Z*(level+3.78)+X*(i-5)*1.067,(1.028,10.947,.127),wrap)
    for sign in (-1,1):
        q=p+X*3.25*sign+Z*(level+3.753)
        round_bin(q,0,.73,1.424,oxide,24)
        round_bin(q,.53,.813,1.617,coating,24)
        round_bin(q,.811,.826,1.26,dark,24)
        for k in range(-6,7):
            span=sqrt(1.58-(k*.182)**2)
            axial(q+Z*.86+X*k*.182-Y*span,q+Z*.86+X*k*.182+Y*span,.041,alu,6)
    lightning(p+Z*(level+3.72)-4*X-4*Y,9.65)
    finish("Transfer house "+number)

skin_steel=material("temperature-controlled steel / MMOD",(.309,.338,.34),.521,.51,28)
for a,h,n in [((251,67,0),14.47,'CR-1'),((232,23,0),19.58,'CR-2'),
              ((279,161,0),18.13,'SURGE'),((-213,-236,0),14.18,'C-8')]:
    screenhouse(a,h,n)
transfer_span((251,67,14.47),(232,23,19.58),woven)
transfer_span((232,23,19.58),(132,42,19.67),heatshield)
transfer_span((251,67,14.47),(279,161,18.13),heatshield)
transfer_span((-213,-236,14.18),(-57,-222,13.42),woven)

# Insulated surge silos with dust return chimneys and alternating feeds.
for index,(x,y,r,h) in enumerate([(280,140,6.85,23.8),(295,159,6.18,27.4),
                                   (306,164,4.54,24.1),(-224,-217,5.2,18.6)]):
    p=V((x,y,0))
    round_bin(p,-.626,.79,r+1.4,ceramic,32)
    for i in range(8):
        d=rotate(i*pi/4)@X
        q=p+d*(r-.18)
        axial(q+Z*.71,q+Z*5.92,.313,oxide)
        axial(q+Z*.98,q.lerp(p,.49)+Z*4.2,.168,alu)
    taper(p+Z*1.956,1.099,r,3.804,cermet,40)
    round_bin(p,5.76,h,r,wrap if index%3 else nickel,40)
    for dz in (5.76,6.29,h*.5,h*.586,h-.72,h-.235):
        round_bin(p,dz,dz+.115,r+.121,steel,40)
    for i in range(20):
        d=rotate(i*pi/10)@X
        axial(p+d*r+Z*5.84,p+d*r+Z*(h-.22),.058,oxide,6)
    taper(p+Z*h,r,1.428,1.434,weathered,40)
    round_bin(p,h+1.42,h+1.78,1.491,alu)
    round_bin(p,h+1.719,h+3.45,.841,wrap)
    round_bin(p,h+3.41,h+3.56,1.041,dark)
    ladder(p-X*(r+.452)+Z*.76,p-X*(r+.452)+Z*(h+.71),Y)
    for j in range(16):
        d=rotate(j*pi/8)@X
        next_d=rotate((j+1)*pi/8)@X
        a=p+d*(r+.408)+Z*(h-.519)
        b=p+next_d*(r+.408)+Z*(h-.519)
        chord(a,b,1.29,.172,steel)
        deckrail(a+d*.49,b+next_d*.49,1.18)
    end=V((279,161,19.18)) if x>0 else V((-213,-236,15.08))
    vertical=p+Z*(h+2.17)
    axial(end,vertical,.686,steel,20)
    for j in range(7):
        a=end.lerp(vertical,(j+.4)/7)
        axial(a,a+(vertical-end).normalized()*.209,.781,alu,20)
    finish('Screened fraction '+str(index+1))

# Final discharge into the block line and rail-borne lifting heads.
section("34   /   Sintering and mould yard")
p=V((-57,-222,0))
screenhouse(p,13.42,'S-2')
for y in [-241,-213.45]:
    a=V((-66,y,0))
    for k in range(9):
        foot=a+X*4.18*k
        box(foot,(1.655,1.626,.981),ceramic)
        box(foot+Z*.538,(1.089,1.096,.171),oxide)
        for sign in (-1,1):
            axial(foot+X*sign*.422+Z*.643,foot+X*sign*.422+Z*.84,.065,alu,8)
    for z,w in [(.69,.41),(.79,.173),(.891,.286)]:
        box(a+X*16.72+Z*z,(34.72,w,.156),steel)
for i in range(2):
    x=-37.9-8.1*i
    for y in [-241,-213.45]:
        a=V((x,y,1.18))
        box(a,(5.493,1.252,.576),cermet,.076)
        for sign in [-1,1]:
            axial(a+X*2.15*sign-Y*.77,a+X*2.15*sign+Y*.77,.356,oxide)
            chord(a+X*2.241*sign,a+Z*13.81,.756,.768,weathered)
        box(a+Z*13.82,(2.34,2.733,.538),ochre_oxide)
    lattice((x,-243,16.4),(x,-211.45,16.4),1.97,2.23,3.28,.149,steel)
    for j in (-1,1):
        box((x+j*.983,-227.225,15.166),(.223,32,.266),ochre)
    box((x,-232,14.676),(2.715,2.87,.812),oxide)
    for j in (-1,1):
        for k in (-1,1):
            v=V((x+j*.853,-232+k*.783,14.51))
            axial(v,v-Z*8.049,.05,alu,8)
    box((x,-232,6.45),(2.474,2.241,.41),yellow)
    box((x,-232,6.223),(2.556,1.886,.211),gasket)
for y in [-232,-222.7]:
    for i in range(4):
        p=V((-46.43+i*3.81,y,0))
        if y==-232 and i==3:
            continue
        box(p+Z*.191,(3.55,6.41,.445),weathered)
        for j in range(1+(i%3)):
            for side in [-1,1]:
                v=p+Z*(.997+j*1.19)+Y*side*1.546
                box(v,(3.372,2.891,1.106),ceramic,.096)
                for k in (-1,1):
                    box(v+X*k*1.47+Z*.566,(.119,2.838,.064),steel)
                    q=v+X*k*1.698+Y*side*.816
                    axial(q-X*.04,q+X*.04,.123,gasket,14)
    for sign in (-1,1):
        lattice((-60,y+sign*2.31,2.34),(-49,y+sign*2.31,2.34),.711,1.188,1.87,.084,alu)
    for x in range(-59,-48):
        a=V((x,y,2.649))
        axial(a-Y*2.29,a+Y*2.29,.26,cermet,14)
        if x%4==0:
            for j in (-1,1):
                box(a+Y*2.31*j-Z*1.488,(.314,.471,3.21),oxide)
                box(a+Y*j*2.327+Z*1.061,(.412,.781,2.344),steel)
finish("Mould wagon and rail portal")

section("35   /   West switchyard")
for i,(x,y) in enumerate([(-376,-21),(-328,-27),(-302,4),(-370,16),
                            (-385,69),(-352,106),(-297,119),(-285,81)]):
    solar(V((x,y,0)),[31,29,25,22,37,28,31,28][i],39.4,5+i%3,False)
for path in [
    [(-376,-21),(-377,-36),(-312,-36),(-312,5),(-302,5)],
    [(-370,16),(-370,28),(-273,28),(-273,103),(-216,103),(-216,110)],
    [(-385,69),(-385,83),(-365,83),(-365,119),(-297,119),(-297,83),(-285,83),(-273,83)],
    [(-352,106),(-352,119)],[(-328,-27),(-328,-36)],
    [(-312,5),(-312,28)],[(-376,-21),(-376,16),(-370,16)]]:
    rackway(path,5.291,3)
for i,(x,y) in enumerate([(-338,19),(-318,19),(-342,75),(-284,-26),(-349,-19),(-314,128)]):
    p=V((x,y,0))
    box(p+Z*.229,(10.792,8.882,1.064),ceramic,.176)
    for j in (-1,1):
        switchboard(p+X*j*2.349+Z*.758,3.578,4.282)
    box(p+Z*5.516,(10.477,6.181,.267),nickel)
    for j in (-1,1):
        for k in (-1,1):
            a=p+X*j*4.724+Y*k*2.636
            axial(a+Z*.548,a+Z*5.516,.149,alu)
    for k in range(9):
        box(p+X*(k-4)*1.116+Z*5.714,(.115,6.216,.188),steel)
    finish("Dust screened transformer bank "+str(i))

