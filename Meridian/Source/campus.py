"""Meridian West. Pressure junctions, thermal bridges, berms and vaults."""
from math import sqrt,ceil,atan2
basalt=material("agglutinated fill",(.105,.098,.089),.02,.89,12)
ceramic=material("sintered arch",(.25,.237,.209),.18,.6,36)
oxide=material("oxidized titanium",(.134,.135,.125),.68,.39,87)
wrap=material("beta cloth, installed",(.428,.415,.374),.16,.73,74)
mirror=material("silvered FEP",(.61,.607,.566),.86,.265,18)
coating=material("ivory epoxy",(.56,.53,.445),.28,.39,160)
glass=material("baffled viewport",(.014,.023,.036),.61,.166)
ochre=material("handling lugs",(.632,.269,.049),.42,.53,80)
tube=material("wrapped nitrogen line",(.322,.355,.369),.6,.43,74)
nickel=material("nickel foil",(.426,.417,.39),.735,.36,15)
warm=material("sodium task light",(.96,.606,.257),glow=175)
corners=V((0,0,0))
def rotate(a):
    return Matrix.Rotation(a,3,"Z")
def axis_frame(d):
    d=d.normalized()
    return Matrix((d,d.cross(Z)*-1,Z)).transposed()

def chord(a,b,w,h,m):
    a,b=V(a),V(b)
    box((a+b)/2,(w,h,(b-a).length),m,0,(b-a).to_track_quat('Z','Y').to_matrix())

def flange(p,d,outer,wide,m):
    axial(p-d*wide*.5,p+d*wide*.5,outer,m,36)
def round_bin(p,z0,z1,r,m,n=36):
    axial(p+Z*z0,p+Z*z1,r,m,n)

def ladder(a,b,u):
    a,b=V(a),V(b)
    for j in (-1,1):
        off=u*(j*.32)
        axial(a+off,b+off,.036,alu,8)
    for i in range(int((b-a).length/.31)):
        p=a+Z*(.17+i*.31)
        box(p,(.67,.046,.046),steel,0,axis_frame(u))
        
def deckrail(a,b,h=1.12,m=ochre):
    a,b=V(a),V(b)
    count=max(1,ceil((b-a).length/2.54))
    for i in range(count+1):
        p=a.lerp(b,i/count)
        axial(p,p+h*Z,.032,steel,6)
    for dz in [h*.48,h]:
        axial(a+Z*dz,b+Z*dz,.036,m,8)

def taper(p,r1,r2,h,mat,n=48):
    vv=[p+dz*Z+r*V((cos(i*tau/n),sin(i*tau/n),0)) for r,dz in [(r1,0),(r2,h)] for i in range(n)]
    solid(vv,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)],mat,n)

def lightning(p,h):
    for j in range(3):
        d=rotate(j*tau/3)@X
        axial(p+d*.82,p+d*.17+Z*h,.068,steel,8)
        for k in range(5):
            t=k/5
            q=p+d*(.82-.65*t)+Z*h*t
            axial(q,q.lerp(p+rotate((j+1)*tau/3)@X*(.69-.65*t)+Z*h*(t+.2),1),.035,alu,6)
    round_bin(p,h-.27,h+.63,.168,alu,16)
    round_bin(p,h+.63,h+.87,.125,red,16)

"""Pressure spine with a continuous walkable floor, open collars and fitted rooms."""
from math import asin
inner_skin=material("honeycomb inner wall",(.32,.346,.352),.12,.55,94)
tile_floor=material("phenolic floor",(.158,.142,.118),.34,.52,143)
blanket=material("woven silica reinforcement",(.391,.319,.224),.065,.77,48)
strip=material("milky diffuser",(.91,.881,.814),glow=7.4)
def ceiling_light(p,power,size):
    light=bpy.data.lights.new("Bay fixture","AREA")
    light.energy=power
    light.color=(1,.914,.808)
    light.shape='DISK'
    light.size=size
    ob=bpy.data.objects.new("Bay fixture",light)
    group.objects.link(ob)
    ob.location=p

traverses=[]
# Leave the driven centre of each haul route free of vertical bents.
road_spans=[]
ways=json.loads(scene['Haul roads'])
rise_points=scene['Ridge waypoints']
ways.append([tuple(rise_points[j:j+2]) for j in range(0,45,3)])
for way in ways:
    for head,tail in zip(way,way[1:]):
        begin=V((*head,0))
        segment=V((*tail,0))-begin
        road_spans.append((begin,segment,segment.length_squared))
def roadway(foot):
    for begin,segment,span2 in road_spans:
        d=foot-begin
        if (d-segment*min(1,max(0,d.dot(segment)/span2))).length_squared<3.48**2:
            return True
    return False


def bridge(a,b,r=2.28,elevated=False,blanket=wrap):
    a,b=V(a),V(b)
    d=(b-a).normalized()
    u=d.cross(Z).normalized()
    length=(b-a).length
    rot=axis_frame(d)
    midspan_crossing=any(roadway(V((q.x,q.y,0))) for q in (a.lerp(b,t/10) for t in range(2,9)))
    lift=3.08 if elevated else 1.71 if midspan_crossing else 0
    elevated=lift>0
    # Raised centres clear the road. Horizontal end rings mate to the bulkheads.
    def at(t):
        h=0
        if elevated:
            f=min(1,min(t,1-t)*2.9)
            h=lift*f*f*(3-2*f)
        return a.lerp(b,t)+Z*h
    traverses.append([tuple(at(t)) for t in [0,1]] if not elevated else [tuple(at(t/80)) for t in range(81)])
    count=max(3,ceil(length/2.43))
    steps=2*count
    segments=28
    radial=[u*sin(tau*i/segments)+Z*cos(tau*i/segments) for i in range(segments)]
    faces=[]
    for j in range(steps):
        for i in range(segments):
            a0=j*segments+i
            a1=j*segments+(i+1)%segments
            faces.append((a0,a0+segments,a1+segments,a1))
    for radius,mat,outer in [(r,blanket,True),(r-.243,inner_skin,False)]:
        points=[at(j/steps)+ray*radius for j in range(steps+1) for ray in radial]
        solid(points,[f[::-1] for f in faces] if outer else faces,mat)
    for j in range(count+1):
        q=at(j/count)
        axial(q-.083*d,q+.083*d,r+.087,alu,28,r-.306)
        for side in [-1,1]:
            v=q+side*u*1.56
            axial(v-.036*d,v+.036*d,.087,ochre,8)
            axial(v,v+side*.48*u,.048,alu,6)
        # Field joint bands, witness marks and overhead emergency circuits.
        if j%2:
            for k in (-1,1):
                a0=q+u*k*1.61+Z*.496
                box(a0,(.331,.149,.395),bay_plate,0,rot)
                box(a0-u*k*.081,(.178,.031,.18),bay_blue,0,rot)
                box(a0-u*k*.101+Z*.148,(.195,.038,.034),bay_amber,0,rot)
        if j>0 and j<count:
            box(q-Z*1.284,(.045,2.729,.027),alu,0,rot)
            for side in (-1,1):
                v=q+u*side*.944-Z*1.275
                box(v,(.176,.094,.013),oxide,0,rot)
                v=q+u*side*1.095+Z*1.28
                box(v,(.126,.293,.136),alu,0,rot)
        if j>0 and j<count and j%3==1:
            box(q+Z*(r-.396),(.668,1.149,.147),strip,0,rot)
            ceiling_light(q+Z*(r-.51),57,1.65)

        if j%3==1 and 1<j<count-1 and abs(q.x+78)>5.9 and not any(
                roadway(V((q.x,q.y,0))+side*u*(r-.34)) for side in (-1,1)):
            for side in (-1,1):
                v=q+side*u*(r-.34)
                footpad=V((v.x,v.y,-.14))
                round_bin(footpad,-.28,.429,.876,ceramic,12)
                box((v+footpad)/2,(.443,.453,q.z+.14),steel,0,rot)
                chord(footpad+.55*Z,q+side*u*(r+.34)-Z*.45,.264,.27,alu)
            box(q-Z*(r+.19),(1.13,2*r+.4,.52),oxide,0,rot)
    for j in range(steps):
        q,w=at(j/steps),at((j+1)/steps)
        deck=[q-u*1.47,q+u*1.47,w+u*1.47,w-u*1.47]
        solid([p-1.296*Z for p in deck]+[p-1.393*Z for p in deck],[(0,1,2,3),(4,7,6,5),(0,3,7,4),(1,5,6,2)],tile_floor if j%5 else steel)
        for side in [-1,1]:
            off=side*u*1.56
            axial(q+off,w+off,.037,ochre,6)
            off=side*u*1.14-Z*1.287
            axial(q+off,w+off,.022,alu,6)
            off=side*u*.81+Z*(r-.57)
            axial(q+off,w+off,.086,steel,7)
        for k,m in enumerate((bay_blue,alu,dark,ochre)):
            off=u*1.147+Z*(1.028+k*.09)
            axial(q+off,w+off,.035 if k!=1 else .047,m,6)
        if j%2==0:
            v=(q+w)*.5-Z*.55-u*1.637
            box(v,(.904,.123,.694),bay_plate,0,rot)
            box(v+u*.079,(.827,.041,.592),wrap,0,rot)
            box(v+u*.107-d*.29,(.068,.061,.21),oxide,0,rot)
        for k,m in enumerate([dark,alu,tube]):
            off=u*(r+.129)+Z*(k-1)*.319
            axial(q+off,w+off,.119,m,8)
        off=-u*.46+Z*(r+.076)
        axial(q+off,w+off,.112,steel,6)
    for q,sign in [(a,-1),(b,1)]:
        axial(q-d*.071,q+d*.074,r+.077,steel,48,1.503)
        axial(q-d*.084,q+d*.087,1.558,alu,48,1.407)
        for k in range(12):
            off=radial[(k*7)//3]*1.613
            axial(q+off-.111*d,q+off+.111*d,.057,oxide,8)
    finish("Lifted services" if elevated else "Transfer spine")

def arc_panel(p,r1,r2,start,stop,z0,z1,mat):
    segments=max(1,ceil((stop-start)*12))
    pts=[]
    for j in range(segments+1):
        v=rotate(start+(stop-start)*j/segments)@X
        pts.extend([p+v*radius+Z*h for radius,h in ((r1,z0),(r2,z0),(r2,z1),(r1,z1))])
    faces=[]
    for j in range(0,segments*4,4):
        faces.extend([(j+k,j+(k+1)%4,j+4+(k+1)%4,j+4+k) for k in range(4)])
    faces.extend([(0,1,2,3),tuple(range(len(pts)-1,len(pts)-5,-1))])
    solid(pts,[f[::-1] for f in faces],mat)

# Each bay shares a pressure standard, with a raised cable floor and an
# accessible service annulus. Printed information is set into the instrument face.
bay_lining=material('bay / low-smoke fabric',(.476,.461,.417),.085,.58)
bay_plate=material('bay / epoxy',(.412,.437,.437),.175,.412)
bay_blue=material('bay / service indigo',(.047,.095,.146),.214,.516,163)
bay_lamp=material('bay / inspection white',(.803,.888,.93),glow=14.3)
bay_amber=material('bay / inspection amber',(.913,.605,.371),glow=11.6)
bay_lcd=material('bay / inspection LCD',(.28,.29,.31),.08,.253)
t=bay_lcd.node_tree
texture=t.nodes.new('ShaderNodeTexImage')
texture.location=(-415,288)
texture.image=bpy.data.images.load(str(cabin/'telemetry.png'),check_existing=True)
for key in ['Base Color','Emission Color']:
    t.links.new(texture.outputs[0],t.nodes['Principled BSDF'].inputs[key])
t.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=4.312

def node_display(p,d,w,i):
    x,y,sx,sy=rectangles['lcd'+str(i%12)]
    u=Z.cross(d)
    orient=axis_frame(d)
    box(p-d*.033,(.074,w+.089,.61*w+.081),oxide,0,orient)
    box(p-d*.064,(.115,w+.118,.61*w+.102),alu,0,orient)
    coords=[(0,0),(1,0),(1,1),(0,1)]
    panel=part("Systems monitor",[p+d*.007+u*(s-.5)*w+Z*(t-.5)*.61*w for s,t in coords],[(0,1,2,3)],bay_lcd)
    uv=panel.data.uv_layers.new()
    for loop,(s,t) in zip(uv.uv,coords):
        loop.vector=(x+s*sx,1-y-(1-t)*sy)

def service_level(p,r,h,code,ports):
    bay=r-.392
    large=code in ("B14","H22","B06","H21","C32")
    height=min(6.985,h-.69)
    axial(p+Z*(height-.164),p+Z*height,bay,bay_plate,72,r-2.09)
    axial(p+Z*(height-.186),p+Z*(height-.029),r-2.012,steel,72,r-2.157)
    for dz,rr,m in [(-.206,1.85,bay_amber),(-.28,.61,oxide),(-.277,1.02,alu)]:
        axial(p+Z*(height+dz-.042),p+Z*(height+dz),r-rr,m,72,r-rr-.113)
    if h>9.77:
        for dz,m in [(.71,alu),(1.106,ochre)]:
            axial(p+Z*(height+dz),p+Z*(height+dz+.045),r-2.06,m,64,r-2.104)
    for i in range(24):
        a=i*pi/12
        rot=rotate(a)
        d=rot@X
        u=rot@Y
        v=p+d*(r-2.081)+Z*height
        width=(r-1.3)*.25
        if h>9.77:
            round_bin(v,-.057,1.14,.037,steel,7)
            top=p+d*(r-1.086)+Z*(height+.85)
            if (i+ord(code[-1]))%4 in (0,3):
                for k in [-1,1]:
                    q=top+u*k*width*.243
                    box(q,(1.031,width*.456,1.6),bay_blue if i%3 else wrap,0,rot)
                    box(q-d*.529-Z*.423,(.066,width*.395,.182),graphite_plate,0,rot)
                    box(q-d*.551+Z*.514,(.046,width*.369,.088),alu,0,rot)
                if large and i%2:
                    decal('STOWED',top-d*.52+Z*.044+u*.246*width,-d,.383)
            else:
                box(top,(1.018,width*.915,1.612),bay_lining,0,rot)
                for k in range(5):
                    box(top-d*.539+Z*(k-2)*.257,(.078,width*.853,.08),weathered_inner,0,rot)
        a0=p+d*(r-.565)+Z*(h-.444)
        a1=p+d*(r*.186)+Z*(h-.889)
        chord(a0,a1,.23,.172,alu)
        if not i%2:
            chord(v+Z*.055,p+d*(r-.482)+Z*(h-.712),.134,.143,oxide)
        if i%3==1:
            q=p+d*(r*.69)+Z*(height-.313)
            box(q,(.472,1.731,.19),oxide,0,rot)
            box(q-Z*.098,(.369,1.52,.037),bay_lamp if i%2 else bay_amber,0,rot)
            for j in [-1,1]:
                chord(q+u*j*.71,a0+u*j*.68,.044,.052,alu)
            if i%6==1:
                ceiling_light(q-Z*.154,65+8*r,1.58)
        if any((d-t).length*r<2.27 for t in ports):
            continue
        q=p+d*(r-1.772)
        box(q+Z*4.997,(.127,.14,2.998),alu,0,rot)
        box(q-d*.072+Z*4.738,(.052,.073,.615),ochre if i%3 else bay_blue,0,rot)
        box(q+Z*3.574,(.177,width*1.06,.107),steel,0,rot)
        chord(q+Z*5.967,v,.169,.11,bay_plate)
        if i%4==1:
            a0=q+Z*4.882
            box(a0-d*.125,(.282,.292,1.157),oxide,0,rot)
            for j in range(4):
                v2=a0-d*.283+Z*(j-1.5)*.21
                axial(v2+d*.06,v2,.085,alu,10)
                axial(v2,v2-d*.043,.068,bay_blue if j%2 else ochre,10)
    # Floor tiles follow radial splices. The centre is reinforced for heavy loads.
    for i in range(32):
        d=rotate(tau*i/32)@X
        a0=p+d*r*.434+Z*3.504
        a1=p+d*r*.842+Z*3.504
        chord(a0,a1,.014,.006,oxide)
        if i%2==0:
            v=p+d*r*.654+Z*3.508
            box(v,(.384,.168,.013),steel,0,axis_frame(d))
            for k in (-1,1):
                box(v+d*.127*k+Z*.008,(.033,.096,.007),dark,0,axis_frame(d))
    for index,v in enumerate(ports):
        if index%2==0 and large:
            # Labels and oxygen lines over the removable pressure collars.
            q=p+v*(r-1.583)+Z*6.382
            box(q,(.566,1.793,.513),oxide,0,axis_frame(v))
            decal("VENTED",q-v*.289,-v,1.28)
    if large:
        # Rail-mounted work surfaces and the cart dedicated to this module.
        for index in range(4):
            d=rotate(index*pi/2+.417)@X
            u=Z.cross(d)
            rot=axis_frame(d)
            q=p+d*(r*.327)+Z*3.513
            if index in [0,2] and r>12:
                for k in [-1,1]:
                    a0=q+u*k*.744
                    box(a0+Z*.377,(.812,.523,.763),bay_blue,0,rot)
                    for t in range(4):
                        box(a0+d*.421+Z*(.148+t*.166),(.089,.394,.122),bay_lining,0,rot)
                box(q+Z*.804,(1.189,2.227,.113),oxide,0,rot)
                box(q+Z*.878,(.996,1.982,.056),steel,0,rot)
                v=q-d*.324
                round_bin(v,.911,1.545,.072,alu,12)
                node_display(v+d*.139+Z*1.367,d,.964,index+ord(code[0]))
                for k in range(5):
                    v=q+Z*.915+u*(k-2)*.294+d*.188
                    round_bin(v,0,.31-.027*k,.111,alu,12)
                    round_bin(v,.307-.027*k,.347-.027*k,.117,ochre if k%2 else dark,12)
            elif index==1 or r>12:
                for j in [-1,1]:
                    for k in [-1,1]:
                        v=q+u*.489*j+d*.299*k
                        round_bin(v,.059,1.102,.036,alu,8)
                        axial(v+Z*.088-d*.047,v+Z*.088+d*.047,.099,dark,14)
                for z in [.202,.654,1.064]:
                    box(q+Z*z,(.724,1.116,.089),oxide,0,rot)
                    box(q+Z*(z+.178),(.607,.87,.266),bay_lining if z<.9 else blanket,.038,rot)
                    for j in [-1,1]:
                        box(q+Z*(z+.178)+u*.28*j,(.614,.038,.281),bay_blue,0,rot)

graphite_plate=material("bay / stowage webbing",(.035,.041,.039),.06,.726)
weathered_inner=material("bay / nickel spine",(.244,.251,.257),.756,.374)


def occupied(p,r,h,code,style,ports):
    # Gaps leave a clear 2.8 m circular internal connection.
    angles=sorted(atan2(v.y,v.x)%tau for v in ports)
    c=p+Z*4.8
    traverses.append([tuple(c+rotate(tau*i/72)@X*r*.536) for i in range(73)])
    for v in ports:
        traverses.append([tuple(c+v*(r-1.12)),tuple(c+v*r*.536)])
    half=asin(1.53/(r-.53))
    for a,b in zip(angles,angles[1:]+[angles[0]+tau]):
        assert b-a>2*half,(code,a,b,half)
        arc_panel(p,r-.38,r,a+half,b-half,3.46,h-.34,wrap if style!=2 else steel)
        arc_panel(p,r-.38,r,a-half,a+half,6.29,h-.34,steel)
    service_level(p,r,h,code,ports)
    round_bin(p,1.11,3.47,r,ceramic,48)
    round_bin(p,3.47,3.502,r,tile_floor,72)
    round_bin(p,h-.39,h,r,inner_skin,48)
    axial(p+Z*(h-.42),p+Z*(h-.39),r*.73,strip,48,r*.73-.19)
    for rr in (r*.426,r*.843,r*.86):
        axial(p+Z*3.503,p+Z*3.508,rr,oxide,48,rr-.065)
    for j in range(4):
        u=rotate(pi*j*.5+.47)@X
        v=Z.cross(u)
        center=p+u*r*.471+Z*(h-.86)
        if j%2==0:
            ceiling_light(center-.092*Z,39*r,4.1)
        box(center,(1.32,2.44,.136),strip,0,axis_frame(u))
        for sign in [-1,1]:
            chord(center+v*1.11*sign,center+Z*.533+v*sign*1.237,.071,.06,steel)
    for i in range(24):
        rot=rotate(tau*(i+.5)/24)
        d=rot@X
        u=rot@Y
        if any((d-v).length*r<3.21 for v in ports):
            continue
        q=p+d*(r-1.22)+Z*3.505
        direction=(i+len(code)+ord(code[-1]))%7
        width=(r-1.1)*.24
        box(q+Z*1.25,(1.01,width,2.5),steel,0,rot)
        if direction in (0,3,5):
            for j in range(4):
                v=q+Z*(.357+j*.586)-d*.573
                box(v,(.25,width-.071,.563),coating if j!=1 else inner_skin,0,rot)
                box(v-d*.14-u*width*.345,(.062,.089,.21),oxide,0,rot)
                box(v-d*.131+u*width*.312+Z*.062,(.012,.208,.079),blanket if j!=1 else white_label,0,rot)
        elif direction in (1,2,6):
            box(q-d*.526+Z*1.45,(.204,width-.081,.826),dark,0,rot)
            node_display(q-d*.776+Z*1.47,-d,min(width*.84,1.195),i+ord(code[-1]))
            if i%3==0:
                decal('SERVICE',q-d*.748+Z*.485,-d,.377)
            box(q-d*.873+Z*.915,(.768,width,.114),alu,0,rot)
            for j in range(9):
                box(q-d*.932+u*(j-4)*.102+Z*.998,(.235,.089,.038),dark if j!=2 else ochre,0,rot)
            box(q-d*.55+Z*.337,(.365,width-.13,.657),wrap,0,rot)
        else:
            for sign in [-1,1]:
                v=q+u*width*.215*sign-d*.67
                round_bin(v,.1,2.05,.315,coating,12)
                round_bin(v,.516,.576,.344,ochre if sign>0 else steel,12)
                round_bin(v,1.636,1.695,.344,steel,12)
                round_bin(v,2.04,2.226,.156,alu,12)
                axial(v+2.19*Z,v+2.37*Z+d*.744,.057,dark,8)
    # Bench, laboratory drum or cargo bank inset to leave a continuous circulation path.
    q=p+Z*3.505
    if style==0:
        for side in [-1,1]:
            box(q+side*X*1.52+.48*Z,(.83,2.32,.944),steel)
            box(q+side*X*1.52+.982*Z,(1.05,2.57,.117),coating)
            for j in range(4):
                v=q+side*1.66*X+Y*(j-1.5)*.52
                round_bin(v,1.04,1.315,.172,nickel,12)
                round_bin(v,1.285,1.34,.178,ochre,12)
    elif style==1:
        round_bin(q,0,.441,1.807,steel)
        round_bin(q,.432,2.83,1.317,inner_skin)
        for z in [.73,1.193,1.76,2.63]:
            round_bin(q,z,z+.092,1.412,nickel)
        for j in range(11):
            v=q+rotate(tau*j/11)@X*1.466
            round_bin(v,.44,2.971,.061,ochre if j==3 else oxide,8)
    else:
        for j in range(7):
            v=q+Y*((j%4)-1.5)*1.238+X*((j//4)-.5)*1.441
            height=1.038 if j%2 else 1.583
            box(v+Z*height*.5,(1.29,1.114,height),blanket,.084)
            for k in [-1,1]:
                box(v+Z*height*.5+Y*k*.31,(1.308,.046,height+.064),steel)
    finish(code+" | internal")
white_label=material("service tag",(.69,.701,.649),.03,.468,116)


def pressure_hub(x,y,r,h,code,style,ports):
    p=V((x,y,0))
    round_bin(p,-.35,.68,r+.54,basalt,24)
    round_bin(p,.68,1.19,r+.2,ceramic,24)
    occupied(p,r,h,code,style,ports)
    round_bin(p,1.42,1.77,r+.26,alu,24)
    round_bin(p,h-.45,h+.06,r+.25,steel,24)
    n=24
    for i in range(n):
        a=tau*(i+.5)/n
        rot=rotate(a)
        d=rot@X
        u=rot@Y
        if any((d-v).length*r<2.81 for v in ports):
            continue
        q=p+d*(r-.08)
        box(q+Z*(h/2+.44),(.295,.164,h-.82),alu,0,rot)
        if i%4!=0 and style==2:
            box(q+Z*(h-1.53),(.211,r*.211,1.42),glass,0,rot)
        if i%3==1:
            q+=d*.42
            for j in [-1,1]:
                round_bin(q+u*j*.224,.45,h+.43,.106,steel if j==1 else alu,8)
            for j in range(4):
                box(q+Z*(1.34+j*(h-1.9)/3),(.59,.772,.12),oxide,0,rot)
    if style==1:
        # Stepped ballistic cover with loose, graded fines between radial retainers.
        count=64
        rows=22
        pts=[]
        faces=[]
        for j in range(rows+1):
            t=j/rows
            rr=r*(1.12-t*.988)
            for i in range(count):
                a=tau*i/count
                rise=h-.2+r*.57*sin(t*pi*.5)
                dr=.118*sin(a*6+t*11)+rng.uniform(-.178,.178)
                pts.append(p+(rr+dr)*V((cos(a),sin(a),0))+Z*(rise+dr*.68))
                k=j*count+i
                k1=j*count+(i+1)%count
                if j<rows:
                    faces.append((k,k1,k1+count,k+count))
        part("Graded debris overburden",pts,faces,basalt)
        taper(p+Z*(h-1.03),r,r*1.129,.88,ceramic)
        for j in [1,5,9,13,17]:
            t=j/rows
            a=h-.23+r*.57*sin(t*pi*.5)
            axial(p+Z*a,p+Z*(a+.173),r*(1.12-t*.988)+.115,ceramic,64,r*(1.12-t*.988)-.12)
        cap=h+r*.57
        round_bin(p,h-1,cap+.1,r*.16,steel)
    else:
        taper(p+h*Z,r,r*.53,r*.367,mirror if style==2 else wrap)
        cap=h+r*.367
        round_bin(p,cap-.12,cap+.24,r*.539,steel)
        for i in range(24):
            d=rotate(tau*i/24)@X
            chord(p+Z*h+d*r,p+Z*cap+d*r*.538,.154,.102,alu)
        for i in range(8):
            q=p+Z*cap+rotate(i*pi/4)@X*(r*.371)
            round_bin(q,.21,.74,.669,alu,16)
            round_bin(q,.74,.83,.589,dark,16)
    q=p+Z*cap
    round_bin(q,0,.66,1.574,coating,36)
    round_bin(q,.54,.83,1.24,oxide,24)
    lightning(q+.75*Z,3.18+rng.random()*4.18)
    t=p-Y*(r+.6)+Z*(h-1.48)
    box(t,(3.53,1.29,1.193),coating,.044)
    mark(t-Y*.652,code,.685,dark)
    finish(code)

section("20   /   Western campus")
nodes=[(-43,-32,8.35,10.8,'B11',0),(-45,9,9.5,10.3,'B12',2),(-46,66,10,11.7,'B14',0),
       (-51,111,11.5,8.2,'B15',1),(-111,-28,13.1,11.2,'H21',1),(-114,24,18.3,14.2,'H22',1),
       (-114,72,12.7,13.66,'H23',2),(-123,111,10.7,8.4,'H24',0),(-165,1,11.2,8.4,'C31',0),
       (-160,64,18.72,15.5,'C32',1),(-211,88,15,9.4,'C34',1),(-208,19,12.7,11.84,'C35',2),
       (40,-39,8.12,8.71,'B04',0),(42,-5,10.43,9.1,'B05',1),(42,24,8.18,12.42,'B06',2)]
links=[(0,1),(1,2),(2,3),(0,4),(1,5),(2,6),(3,7),(4,5),(5,6),(6,7),
       (4,8),(5,8),(6,9),(7,9),(8,9),(9,10),(8,11),(10,11),(12,13),(13,14)]
ports=[[] for node in nodes]
for i,j in links:
    xa,ya,ra,*_=nodes[i]
    xb,yb,rb,*_=nodes[j]
    a,b=V((xa,ya,4.8)),V((xb,yb,4.8))
    d=(b-a).normalized()
    ports[i].append(d)
    ports[j].append(-d)
    bridge(a+d*(ra-1.12),b-d*(rb-1.12),2.29 if i%3 else 2.61,xa>-78 and xb<-78)
north_link=(V((-76.4,160,0))-V((-51,111,0))).normalized()
ports[3].append(north_link)
ports[2].append(X)
bridge((-37.12,66,4.8),(-16.05,66,4.8),2.19)
diagonal=(-X+Y).normalized()
ports[14].append(diagonal)
# Less specular cloth on the B06 diagonal, opposite the open east hatch.
return_wrap=material('B06 / heat-aged beta cloth',(.332,.335,.308),.075,.67,114)
bridge(V((42,24,4.8))+diagonal*7.06,V((0,66,4.8))-diagonal*16.05,2.19,blanket=return_wrap)
for i,data in enumerate(nodes):
    pressure_hub(*data,ports[i])
for v in [-X,-diagonal]:
    c=V((0,66,4.8))
    traverses.append([tuple(c+v*16.07),tuple(c+v*12.802)])
scene["Transfer waypoints"]=json.dumps(traverses)
# Two closed side spools connect the independent sleeping and stowage hulls.
for start,stop in [((-36.6,9,3.66),(-16.08,9,3.66)),((34,24,3.13),(15.47,24,3.13))]:
    a,b=V(start),V(stop)
    axial(a,b,1.34,wrap,40)
    for i in range(11):
        flange(a.lerp(b,i/10),X,1.408,.14,alu)
    finish('Isolated stub')

# Dry assembly and service vaults on the outer ring.
section("21   /   Shielded hangars")
for x,y,r,length,label in [(-206,-43,13,43,'A6'),(-164,-44,12.1,28,'A7'),(-188,45,8.9,22,'M2'),(-61,29,10.52,21,'R7'),(-157,94,8.65,26,'B9')]:
    p=V((x,y,3.48))
    for s in [-1,1]:
        box(p+Y*length/2+X*r*s-Z*1.59,(1.54,length,4.42),ceramic)
    n=16
    profile=[r*V((cos(pi*i/n),0,sin(pi*i/n))) for i in range(n+1)]
    bays=math.ceil(length/5.8)
    for i in range(bays):
        q=p+Y*length*(i+.5)/bays
        for j in range(n):
            e1=profile[j]
            e2=profile[j+1]
            v=q+(e1+e2)/2
            rot=Matrix.Rotation(pi/2-pi*(j+.5)/n,3,'Y')
            box(v,((e1-e2).length+.04,length/bays,.36),ceramic if j not in (7,8) else alu,0,rot)
            box(v+Z*0+Y*length*.49/bays,((e1-e2).length+.12,.347,.82),steel,0,rot)
            if j not in (7,8):
                box(v+rot@Z*.23,((e1-e2).length-.13,length/bays-.36,.225),basalt if i%4 else dust,0,rot)
        for j in [-1,1]:
            chord(q+X*(r+2.42)*j-Z*3.74,q+X*(r-.28)*j+Z*2.9,.88,1,ceramic)
    for v,s in [(p,-1),(p+Y*length,1)]:
        solid([v]+[v+k for k in profile],[(0,i+1,i+2) if s<0 else (0,i+2,i+1) for i in range(n)],wrap)
        box(v-Z*1.79,(r*2,.23,3.85),steel)
        v+=Y*s*.27
        box(v+Z*.29,(1.59*r,.495,8.65),oxide)
        for j in range(18):
            box(v+Z*(j*.402-2.98)+Y*s*.272,(r*1.34,.15,.375),alu if j!=11 else ochre)
        for a in [-1,1]:
            q=v+X*r*.73*a
            box(q+Y*s*.39,(.874,.77,8.67),steel)
            for k in range(8):
                box(q+Z*(k-.5)*.821+Y*s*.81,(.789,.09,.079),led if k==5 else dark)
        box(v+Z*5.038,(1.4*r,.613,1.364),coating)
        mark(v+Z*5.033+Y*s*.312,'ASSEMBLY   /   '+label,.804,dark,s>0)
    for i in range(3):
        q=p+Y*(i+.68)*length/3.4+Z*r
        box(q,(2.23,3.4,1.5),wrap,.1)
        for j in range(8):
            box(q+Y*(j-3.5)*.387+Z*.79,(2.063,.21,.11),oxide)
    finish(label+' / arch')

