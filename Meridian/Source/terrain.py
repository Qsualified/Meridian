"""Metric lunar terrain. Run once inside Blender after creating the scene."""
import math
import json
import time
from pathlib import Path

import bpy
import numpy as np

started = time.perf_counter()
rng = np.random.default_rng(176118)
collection = bpy.data.collections.new("GEO • Breccia plateau")
bpy.context.scene.collection.children.link(collection)

# The same tracks are used for adaptive tessellation, impressions and ejecta clearance.
wheel_axes = (-7.1, -4.9)
heelprints = []
for route in [
    [(-4.08, -14.25), (-3.87, -11.35), (-3.0, -8.0), (-1.1, -6.2), (0.0, -5.1)],

]:
    line = np.array(route)
    length = np.cumsum([0, *np.linalg.norm(np.diff(line, axis=0), axis=1)])
    steps = np.cumsum(rng.uniform(.47, .71, 100))
    s = np.r_[0, steps[steps < length[-1]]]
    s *= length[-1] / s[-1]
    left = np.where(np.arange(len(s)) % 2, 1, -1)
    path_x = np.interp(s, length, line[:, 0])
    path_y = np.interp(s, length, line[:, 1])
    heading = np.arctan2(np.gradient(path_x), np.gradient(path_y))
    side = left * rng.uniform(.115, .17, len(s))
    heelprints.extend(zip(
        path_x + np.cos(heading) * side, path_y - np.sin(heading) * side,
        heading + left * .12 + rng.uniform(-.09, .09, len(s)), left,
    ))


# A previous return from the tool lock crossed the final approach. It
# survives in patches, with a more heavily scuffed outside foot at the turn.
older=[]
old_rng=np.random.default_rng(1004)
for route in [[(2.889,-4.41),(1.711,-5.92),(-.972,-6.627),(-2.865,-7.77),
               (-3.148,-9.71),(-2.724,-11.16),(-3.12,-13.964)],
              [(-2.988,-7.039),(-1.549,-8.774),(-1.384,-10.339)]]:
    path=np.asarray(route)
    marks=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    step=np.cumsum(old_rng.uniform(.43,.684,60))
    step=step[step<marks[-1]]
    u,v=[np.interp(step,marks,xy) for xy in path.T]
    angle=np.arctan2(np.gradient(u),np.gradient(v))
    for i,(a,b,az) in enumerate(zip(u,v,angle)):
        side=1 if i%2 else -1
        older.append((a+side*.146*math.cos(az),b-side*.146*math.sin(az),
                      az+side*.13+old_rng.uniform(-.19,.178),side))
heelprints=older+heelprints

# Foundation limits follow the built array coordinates. Only the support
# patches are cleared, leaving gaps between the south-west banks undisturbed.
supports = [
    (-226,-128), (-196,-150), (-158,-146), (-116,-163), (-79,-143),
    (-193,-85), (-148,-84), (-97,-82), (-235,-36), (123,-57),
    (171,-34), (203,-12), (204,38), (180,119),
    (105,-137), (160,-103), (-178,171), (-110,168),
]

# Continuous haul roads and narrower branches. A six-metre turning fillet
# keeps the end of a long traverse on its centreline until the actual bend.
roads = [
    [(-234,-59),(-26,-59),(15,-46),(34,-54),(50,-54),(58,-51),(58,137),(166,137)],
    [(-78,-59),(-78,132),(-7,139),(58,137)],
    [(100,120),(79,157)],
    [(-6,-89),(-6,-78),(-10,-67),(-26,-59)],
    [(-6,-89),(-15,-103),(-11,-158),(3,-194)],
    [(-234,-59),(-251,-49),(-251,105),(-228,144),(-84,146),(-57,138),(-37,162)],
    [(-7,139),(0,156)], [(166,137),(158,156)],
    [(58,137),(58,146),(75,153),(79,159)],
    [(58,-51),(94,-55),(119,-71),(142,-71),(193,-45),(193,20),(190,45),(200,61),(218,74),(245,84)],
    [(-234,-59),(-249,-87),(-247,-142),(-211,-169),(-158,-172),(-128,-187),
     (-83,-175),(-56,-154),(-15,-112)],
    [(-251,51),(-221,49),(-204,39),(-185,37),(-165,37),(-157,39),(-147,42.64),(-130,49),(-114,51),(-93,50),(-78,50)],
    [(-78,-4),(-109,-4),(-127,-5),(-136,-9),(-136,-21),(-132,-39),(-146,-53),(-166,-53),(-210,-53),(-229,-39),(-232,-24),(-251,-12)],
    [(-75,-59),(-72,-93),(-57,-126),(-56,-154)],
    [(-249,-106),(-219,-105),(-191,-107),(-164,-114),(-102,-114),(-66,-111)],
    [(-158,-172),(-177,-192),(-205,-207),(-202,-220),(-187,-228)],
    [(58,14),(69,26),(82,29),(99,12),(112,8),(123,12),(143,16),(193,18)],
    [(99,14),(101,46),(98,77),(100,120),(126,129),(135,137)],
    [(163,17.1),(162.4,43),(164,58),(168,88),(170,104),(166,137)],
    [(168,88),(191,89),(218,74)],
    [(-130,49),(-128,58),(-129,64),(-135.5,75),(-140,88),(-140.5,110),(-134,129),(-127,143)],
    [(18,-46),(18,-82),(25,-114),(65,-144),(93,-129),(127,-66)],
    [(58,-51),(61,-96),(65,-144)],
    [(-28,-59),(-31,-97),(-54,-123)],
    # Access declines lead below the mine benches. The other routes stay on grade.
    [(245,84),(252,99),(261,106),(353,106)],
    [(-187,-228),(-177,-237),(-103,-237)],
    [(245,84),(259,78),(273,53),(305,41),(380,42),(409,68),(418,128),(394,171),(353,182),(294,182),(247,179),(223,155),(218,74)],
    [(-205,-207),(-193,-263),(-153,-277),(-72,-276),(-22,-250),(-26,-202),(3,-194)],
    [(-251,51),(-306,42),(-362,48),(-399,29),(-423,-4),(-417,-32),(-347,-56),(-291,-60),(-251,-49)],
    [(-306,42),(-321,89),(-331,127),(-295,167),(-228,144)],
    [(245,84),(231,61),(244,23),(274,-28),(261,-62),(193,-45)],
    [(218,74),(236,112),(252,143),(259,169),(279,184)],
    [(-26,-202),(-96,-187),(-128,-187)],
    [(-193,-263),(-230,-262),(-266,-229),(-264,-159),(-247,-142)],
    # Southern freight valley and northern ring service roads.
    [(-72,-276),(-84,-318),(-84,-1136),(-154,-1136),(-174,-1108),(-174,-369),(-92,-321),(-84,-318)],
    [(-174,-1010),(-84,-1010),(6,-1010),(6,-826),(-14,-745),(-84,-745),(-174,-745)],
    [(-174,-598),(-84,-598),(-12,-598),(-12,-376),(-84,-376),(-174,-376)],
    [(223,155),(226,238),(224,304),(224,617),(239,681),(309,681),(332,628),(332,308),(309,264),(226,238)],
    [(224,330),(332,330)],[(224,504),(332,504)],[(224,617),(332,617)],
    [(-22,-250),(-17,-264),(-13,-276),(-13,-288)],
    # East solar rolls, radiator branch, west power vault and S-port ramps.
    [(418,128),(432,113),(440,62),(444,6),(445,-82),(448,-126),(442,-163),(437,-191),(413,-196)],
    [(440,62),(493,69),(566,60)],
    [(-399,29),(-447,47),(-470,72),(-470,138)],
    [(-14,-745),(-11,-737),(0,-730),(22,-727)],
    [(-12,-439),(-9,-432),(1,-428),(7,-428)],
    # The cut at the foot of R07 now also serves the northern vaults.
    [(-144,192),(-138,212),(-119,222),(-91,227),(-53,231),(-9,233),(43,233),
     (85,233),(134,234),(180,242),(203,245),(226,238)],
    [(43,233),(44,264),(44,287),(37,299),(14,301),(9,306)],
    [(-91,227),(-91,196),(-80,184),(-77,175)],
    # Oxygen works, two independently accessible shade pits and the tanker dock.
    [(65,-144),(65,-156),(78,-165),(137,-165),(156,-150),(191,-120),
     (246,-120),(292,-120),(328,-120),(343,-136),(344,-194),(334,-210),(322,-210)],
    [(193,-45),(190,-80),(191,-120)],[(261,-62),(247,-81),(246,-120)],
    [(246,-120),(249,-142),(251,-168),(247,-184)],
    [(343,-136),(344,-90),(318,-71),(290,-70),(261,-62)],
    # West quarry. Haulers return on a parallel lane clear of the extractor.
    [(-174,-598),(-229,-597),(-273,-611),(-305,-604),(-323,-574),
     (-321,-508),(-323,-419),(-310,-390),(-291,-375),(-244,-368),(-174,-376)],
    [(-273,-611),(-291,-571),(-299,-523),(-298,-424),(-291,-375)],
    [(-291,-571),(-302,-583),(-323,-574)],
    [(-298,-424),(-296,-459),(-274,-465),(-231,-463),(-215,-439),(-218,-392),(-244,-368)],
    # Separate the powered heavy arrival from the two freight berths.
    [(-84,-1136),(-57,-1161),(-21,-1170),(71,-1160),(141,-1180),
     (213,-1173),(290,-1196),(350,-1237),(414,-1255),(487,-1272),
     (539,-1273),(614,-1294),(660,-1326),(738,-1349),(806,-1380),(872,-1380)],
    # Climb continuously to R20 from the field shops. Keep this service
    # route immediately before the long north traverse so both retain grade.
    [(437,-191),(443,-212),(440,-238),(448,-259),(479,-270),(512,-296),
     (512,-329),(505,-354),(505,-378),(484,-399),(465,-410),(448,-431),(446,-454)],
]
routes=[]
for path in roads:
    p=np.array(path,dtype=float)
    points=[p[0]]
    for before,vertex,after in zip(p,p[1:],p[2:]):
        a,b=before-vertex,after-vertex
        s,t=np.linalg.norm(a),np.linalg.norm(b)
        corner=min(6.,s*.32,t*.32)
        for f in (0,.25,.5,.75,1):
            points.append(vertex+corner*((1-f)**2*a/s+f*f*b/t))
    routes.append(np.array([*points,p[-1]]))


# Elevated traverse surveyed from the north-west road to the relay installations.
# Height control stations follow the bench cuts and the uphill return around the
# east end of the exposed scarp. Keep the old route IDs stable.
rise_path=np.array([
    (-144,145.17,.0),(-144,192,.04),(-167,249,-.16),(-178,296,.35),
    (-164,329,4.1),(-107,361,9.07),(-59,378,9.14),
    (-42,390,9.51),(-42,403,11.07),(-62,411,14.32),
    (-110,406,21.55),(-161,401,19.23),(-204,403,18.07),
    (-242,398,23.41),(-263,409,26.1),(-267,432,29.66),
    (-230,447,34.13),(-163,453,36.51),(-117,485,37.95),
    (-111,522,38.13),(-152,546,44.31),(-209,551,48.09),
    (-253,578,52.98),(-252,611,56.73),(-244,632,56.73),
    (-206,632,60.29),(-184,617,64.04),(-161,615,64.29),
    (-144,632,63.16),(-143,651,63.16),(-119,660,63.16),
    (-101,660,60.87),(-88,669,58.39),(-74,673,56.42)
])
stations=[rise_path[0]]
for a,b,c in zip(rise_path,rise_path[1:],rise_path[2:]):
    u,v=a-b,c-b
    lu,lv=np.linalg.norm(u[:2]),np.linalg.norm(v[:2])
    radius=min(14,.41*lu,.41*lv)
    for f in np.linspace(0,1,8):
        stations.append(b+radius*((1-f)**2*u/lu+f*f*v/lv))
climb=np.array([*stations,rise_path[-1]])
climb_at=np.cumsum(np.r_[0,np.linalg.norm(np.diff(climb[:,:2],axis=0),axis=1)])
bpy.context.scene['Haul roads']=json.dumps(roads)
ridge_id=len(routes)
routes.append(climb[:,:2])
bpy.context.scene["Ridge road length m"]=float(climb_at[-1])
bpy.context.scene["Ridge waypoints"]=list(climb.ravel())
print("Ridge climb", round(climb_at[-1],2),"m, max grade",round(np.max(np.abs(np.diff(climb[:,2])/np.diff(climb_at))),3))


def road_lanes(x,y,margin):
    order=np.argsort(x)
    east=x[order]
    lateral=np.full(len(x),1.e6)
    shortest=np.full(len(x),1.e6)
    station=np.zeros(len(x))
    spine=np.zeros(len(x),dtype=np.int16)
    for rid,p in enumerate(routes):
        reach=0
        for (a,b),(c,d) in zip(p,p[1:]):
            lo,hi=np.searchsorted(east,[min(a,c)-margin,max(a,c)+margin])
            part=order[lo:hi]
            near=part[(y[part]>=min(b,d)-margin)&(y[part]<=max(b,d)+margin)]
            dx,dy=c-a,d-b
            length=math.hypot(dx,dy)
            u,v=x[near]-a,y[near]-b
            t=np.clip((u*dx+v*dy)/(length*length),0,1)
            l=np.hypot(u-dx*t,v-dy*t)
            pick=l<shortest[near]
            hit=near[pick]
            shortest[hit]=l[pick]
            lateral[hit]=np.where((u*dy-v*dx)[pick]<0,-1.,1.)*l[pick]
            station[hit]=reach+t[pick]*length
            spine[hit]=rid
            reach+=length
    return lateral, station, spine


rollers=[
    (340.3,116.6,-6.762,.312,"E14"),
    (326.3,99.18,-6.762,2.95,"E27"),
    (347.2,98.61,-6.762,1.875,"E32"),
    (-111,-230.06,-4.512,-.046,"S08"),
    (-122,-243.85,-4.512,3.216,"S06")]
bpy.context.scene["Drum poses"]=json.dumps(rollers)


def sample_tiles():
    # One lattice index = 5 mm, outer radius 10.49 km. Keep transitions 2:1.
    tile = 1 << 22
    x0 = y0 = np.array([0], dtype=np.int64)
    retained = []
    while tile > 1:
        x = (x0 + tile/2 - (1 << 21)) * .005
        y = (y0 + tile/2 - (1 << 21)) * .005
        width = tile * .005
        radius = np.hypot(x, y - 9)
        split = (radius < 90*width) & (width > 1.28)
        # Resolve secondary craters and fracture scarps in the LROC DEMs.
        peak = np.maximum(abs(x)-7300, abs(y-4080)-2900)
        split |= (peak < width*6) & (width > 20.48)
        crest=np.maximum(abs(x+720)-5560,abs(y-4240)-2330)
        split |= (crest < width*6) & (width > 10.24)
        north=np.maximum(abs(x+590)-2680,abs(y-3470)-1020)
        split |= (north < width*6) & (width > 5.12)
        wall=np.maximum(abs(x+2710)-1290,abs(y-1330)-696)
        split |= (wall < width*6) & (width > 10.24)
        focus=np.maximum(abs(x+2190)-635,abs(y-1230)-464)
        split |= (focus < width*6) & (width > 5.12)
        # The departing camera looks along this strike from the S1 apron.
        headwall=np.maximum(abs(x+2024)-348,abs(y-1306)-204)
        split |= (headwall < width*6) & (width > 2.56)
        crown=np.maximum(abs(x-2730)-730,abs(y-3160)-850)
        split |= (crown < width*6) & (width > 5.12)
        south=np.maximum(abs(x+1050)-4700,abs(y+4440)-2080)
        split |= (south < width*6) & (width > 20.48)
        foot=np.maximum(abs(x+70)-1210,abs(y-808)-840)
        split |= (foot < width*6) & (width > 5.12)
        # Resolve the near scarps on the rim facing the processing plant and port.
        spur=np.maximum(abs(x-959)-443,abs(y-203)-423)
        near_west=np.maximum(abs(x+724)-244,abs(y-439)-471)
        split|=(np.minimum(spur,near_west)<width*6)&(width>2.56)
        # Preserve the SE wall's minor ridges seen from the plant. Use
        # more of the measured high-frequency relief on the distal slopes.
        east_face=np.maximum(abs(x-1030)-621,abs(y+789)-588)
        lower_face=np.maximum(abs(x-1173)-1456,abs(y+1384)-1179)
        split |= (east_face < width*5) & (width>2.56)
        split |= (lower_face < width*5) & (width>5.12)
        shoulder=np.maximum(abs(x-3711)-1782,abs(y+1764)-1440)
        split |= (shoulder < width*5) & (width>10.24)
        shelf=np.maximum(abs(x+28)-352,abs(y-30)-325)
        split |= (shelf < width*6) & (width > 1.28)
        ring=np.maximum(abs(x-43)-135,abs(y-38)-168)
        split |= (ring < width*6) & (width > .64)
        # Observation platforms occupy a small split ridge north of camp.
        lip = np.maximum(abs(x+163)-216,abs(y-614)-125)
        split |= (lip<width*6) & (width > 2.56)
        apron = np.maximum(abs(x+4)-33,abs(y+39)-57)
        split |= (apron < width*7) & (width > .32)
        pit1=np.maximum(abs(x-320)-111,abs(y-109)-87)
        pit2=np.maximum(abs(x+136)-113,abs(y+238)-61)
        split |= (np.minimum(pit1,pit2)<width*5) & (width > .64)
        # The outboard lowland berth and its sloping approach road.
        remote=np.maximum(abs(x-1036)-220,abs(y+1380)-202)
        split|=(remote<width*4)&(width>1.28)
        abscissa,ordinate=np.asarray(roads[-2]).T
        spur=np.maximum(abs(y-np.interp(x,abscissa,ordinate))-26,np.maximum(-x-84,x-876))
        split|=(spur<width*5)&(width>1.28)
        link_road=np.maximum(abs(x-491)-79,abs(y+330)-158)
        split |= (link_road<width*4)&(width>1.28)
        quarry=np.maximum(abs(x+340)-114,abs(y+488)-148)
        split |= (quarry<width*4)&(width>.64)
        depot=np.maximum(abs(x-251)-99,abs(y+175)-75)
        split |= (depot<width*5)&(width>.64)
        access=np.maximum(abs(x+154)-115,abs(y-450)-238)
        split |= (access<width*6) & (width>1.28)
        spine=np.maximum(abs(x+92)-113,abs(y+712)-444)
        port=np.maximum(abs(x-269)-107,abs(y-469)-226)
        split |= (np.minimum(spine,port)<width*4) & (width>1.28)
        # Shared compaction continues under the raised sintered port.
        south=np.maximum(abs(x-140)-166,abs(y+600)-270)
        split |= (south<width*4)&(width>1.28)
        # Sample the saddle where the S1 spoil toes meet the old impact rim
        # at the north-east corner. Keep the haul ramp lattice unchanged.
        saddle=np.maximum(abs(x-259)-61,abs(y+570)-57)
        split |= (saddle<width*4)&(width>.64)
        horn=np.maximum(abs(x-498)-48,abs(y+562)-76)
        split|=(horn<width*5)&(width>.64)
        # Resolve the outer toe between the S1 bank and the far crater lip.
        outside_berth=np.maximum(abs(x-269)-42,abs(y+704)-102)
        split|=(outside_berth<width*5)&(width>.64)
        service=np.maximum(abs(x-480)-106,abs(y-56)-172)
        west=np.maximum(abs(x+470)-50,abs(y-82)-82)
        split |= (np.minimum(service,west)<width*4)&(width>1.28)
        if .04<width<=1.28:
            for a,b,_,_,code in rollers:
                extent=np.maximum(abs(x-a)-9.31,abs(y-b)-6.81)
                split|=(extent<width*4.7)&(width>(.04 if code=="E14" else .08))
        if .16 < width <= 1.28:
            lateral,_,route=road_lanes(x,y,7+width*4)
            split |= (abs(lateral) < 4.99+width*3) & (width > .32)
            split |= (abs(lateral) < 2.46+width*2.7) & (route<5)

        # Only the two high-speed haul approaches require cleat-scale sampling.
        hauling=np.minimum(np.maximum(abs(x+84)-5.65,abs(y+722)-413),
                           np.maximum(abs(x-224)-5.65,abs(y-471)-159))
        split|=(hauling<width*3.2)&(width>.16)
        if width==.16:
            rails=np.minimum(abs(abs(x+84)-1.19),abs(abs(x-224)-1.19))
            split|=(hauling<.61)&(rails<1.02)
        lane = np.maximum(np.abs(x + 6) - 3.2, np.abs(y + 35) - 31)
        gate = np.maximum(np.abs(x + 2.7) - 3, np.abs(y + 7) - 6.6)
        split |= (np.minimum(lane,gate)<width*5) & (width>.16)
        split |= (gate < width * 5) & (width > .08)
        tyre = np.maximum(np.abs(np.abs(x + 6) - 1.1) - .384, np.abs(y + 51.15) - 38.85)
        split |= (tyre < 2.5 * width) & (width > .02)
        split |= (np.maximum(tyre, np.abs(y + 23.2) - 6.8) < 2.5 * width) & (width > .01)

        cross=np.maximum(abs(x+6.12)-6.209,abs(y+24.3)-7.983)
        split|=(cross<width*4.3)&(width>.04)
        old_lane=np.maximum(abs(x+6.12)-4.82,abs(y+23.7)-5.88)
        split|=(old_lane<width*4)&(width>.02)
        access=np.maximum(abs(x+16)-6.38,abs(y+147)-55)
        split|=(access<width*4)&(width>.16)
        east_steps=np.maximum(abs(x-1.56)-1.93,abs(y+5.51)-1.729)
        split|=(east_steps<width*4)&(width>.08)
        if width <= .32:
            candidate = np.flatnonzero(np.minimum(gate,east_steps) < width * 5 + .8)
            px = x[candidate]
            py = y[candidate]
            for cx, cy, heading, side in heelprints:
                min_step = .005 if -10 < cy < -5 else .01
                if width <= min_step:
                    continue
                close = np.maximum(abs(px-cx), abs(py-cy)) < .25 + width * 2.6
                pick = candidate[close]
                dx = x[pick] - cx
                dy = y[pick] - cy
                u = dx * math.cos(heading) - dy * math.sin(heading)
                v = dx * math.sin(heading) + dy * math.cos(heading)
                split[pick] |= np.maximum(abs(u) - .158, abs(v) - .23) < width*1.9

        retained.append((x0[~split], y0[~split], tile))
        tile //= 2
        x0 = np.repeat(x0[split], 4) + np.tile([0, tile, tile, 0], split.sum())
        y0 = np.repeat(y0[split], 4) + np.tile([0, 0, tile, tile], split.sum())
    retained.append((x0, y0, 1))
    return retained



def terrain_grid():
    # Pack XY in one index for exact vertex sharing at the LOD transitions.
    cells = []
    for x0, y0, tile in sample_tiles():
        code = (x0 << 24) + y0
        xstep = tile << 24
        cells.append(code[:, None] + np.array([0, xstep, xstep+tile, tile]))
    cells = np.concatenate(cells)
    code, corners = np.unique(cells.ravel(), return_inverse=True)
    corners = corners.astype(np.int32).reshape(-1, 4)
    x = ((code >> 24) - (1 << 21)) * .005
    y = ((code % (1 << 24)) - (1 << 21)) * .005
    # A transition edge includes the adjacent finer cell's midpoint.
    mids = (cells + np.roll(cells, -1, 1)) // 2
    mid_i = np.searchsorted(code, mids)
    exists = (code[mid_i] == mids) & ((cells[:, 3] - cells[:, 0])[:, None] > 1)
    transition = np.any(exists, axis=1)
    regular = corners[~transition]
    rim = np.empty((transition.sum(), 8), dtype=np.int32)
    rim[:, ::2] = corners[transition]
    rim[:, 1::2] = np.where(exists[transition], mid_i[transition], -1)
    lengths = (rim >= 0).sum(axis=1)
    center = np.arange(len(x), len(x)+len(rim), dtype=np.int32)
    opposite = corners[transition][:, [0, 2]]
    x = np.r_[x, x[opposite].mean(axis=1)]
    y = np.r_[y, y[opposite].mean(axis=1)]
    first = rim[rim >= 0]
    second = np.roll(first, -1)
    second[lengths.cumsum()-1] = rim[:, 0]
    triangles = np.column_stack((first, second, np.repeat(center, lengths)))
    return x, y, regular, triangles


def smooth(value):
    t = np.clip(value, 0, 1)
    return t*t*(3-2*t)


texture = rng.uniform(-1, 1, size=(512, 512)).astype(np.float32)


def field(x, y, wavelength):
    # Rotated value noise, with scale offsets to keep octave origins unrelated.
    a = ((.924*x - .383*y) / wavelength + 59.31*wavelength) % 512
    b = ((.383*x + .924*y) / wavelength + 31.76*wavelength) % 512
    i = a.astype(np.int32)
    j = b.astype(np.int32)
    u = smooth(a - i)
    v = smooth(b - j)
    # A negative coordinate just below zero can round up to 512.0.
    i %= 512
    j %= 512
    east = (i + 1) % 512
    north = (j + 1) % 512
    return ((1-u) * ((1-v)*texture[i,j] + v*texture[i,north])
            + u * ((1-v)*texture[east,j] + v*texture[east,north]))


def staging_distance(x, y):
    # Contact areas for sample kit, cargo pallets and four survey stations.
    pads = [
        (-3.8, -15.65, .71, .97),
        (-3.7, -4.1, 1.04, .76),
        (3.7, -3.42, 1.22, 1.4),
        (7.4, 44.1, 1.16, .97),
        (-6.3, 44.7, 1.16, .97),
    ]
    footprint = [np.maximum(abs(x-cx)-a, abs(y-cy)-b) for cx,cy,a,b in pads]

    return np.minimum.reduce(footprint)


def works_distance(x, y, staging):
    # Clear the actual equipment envelopes and the cable trenches. The open
    # ground between them keeps its own relief, clast fields and impact bowls.
    distances = [
        staging - .6,
        np.maximum(abs(x)-22.0, abs(y-21)-19.5),
        np.maximum(abs(x)-2.65, abs(y-21)-26.6),
        np.maximum(abs(x+6)-1.77, abs(y+51)-41),
        np.maximum(abs(x+5.25)-2.68, abs(y+14)-3),
        np.hypot(x+2.84,y+8)-3.27,
        np.hypot(x-38,y-85)-18.35,
    ]
    grade = np.minimum.reduce(distances)
    blocks=[
        (-41,199,144,243), (-238,-36,-54,131),(-155,-11,-146,-60),
        (63,184,-77,137), (27,61,-71,43),(-21,25,41,86),
        (-34,-21,89,103),(-34,66,50,72)
    ]
    blocks.extend([(97,113,-147,-83),(108,170,-110,-84),(-193,-95,143,183),(-228,-153,-101,-88),(-158,-16,-96,-88),(102,183,-6,14),(163,181,1,98)])
    blocks.extend([(236,277,43,141),(251,327,144,177),(269,403,43,173),
                   (222,256,-23,44),(254,299,-53,24),(-181,-43,-272,-202),
                   (-233,-194,-253,-207),(-76,-25,-249,-212),
                   (-396,-283,-42,34),(-414,-338,50,135),(-329,-276,66,142)])
    blocks.extend([(-217,13,-1147,-1022),(-211,20,-996,-879),
                   (-224,2,-857,-754),(-215,5,-710,-613),
                   (-197,7,-590,-460),(-45,24,-329,-261),(-225,18,-458,-304),
                   (186,362,262,371),(179,354,389,499),
                   (193,351,511,615),(217,341,621,674)])
    # The two aprons have independent cut and fill limits. Round the
    # shoulders beyond the retaining toes, leaving a natural saddle between.
    for cx,cy,rx,ry in [(154.5,-727,133.5,125),(101,-437.5,98,97.5)]:
        dx=abs(x-cx)-rx
        dy=abs(y-cy)-ry
        run=np.hypot(np.maximum(dx,0),np.maximum(dy,0)) + np.minimum(0,np.maximum(dx,dy))
        grade=np.minimum(grade,run*.51)
    blocks.extend([(15,82,-1061,-969),(5,79,-246,-169)])
    blocks.extend([(-12,28,-749,-705),(-12,28,-454,-402)])
    blocks.extend([(-86,-66,149,231),(-136,-20,236,335),(-22,94,237,306),
                   (-26,21,305,348),(33,89,302,357)])
    blocks.extend([(-354,-217,-578,-388),(-331,-219,-609,-372)])
    # Level the utility rack, the cryocooler terrace and individual tank foundations.
    blocks.extend([(71,184,-184,-171),(171,260,-191,-142),(265,329,-213,-151),
                   (199,235,-112,-88),(266,325,-113,-78),(230,326,-145,-125)])
    for xmin,xmax,ymin,ymax in blocks:
        dx=np.maximum(xmin-x,x-xmax)
        dy=np.maximum(ymin-y,y-ymax)
        grade=np.minimum(grade,np.maximum(dx,dy))
    for cx,cy in supports:
        patch = np.flatnonzero((abs(x-cx)<20)&(abs(y-cy)<20))
        grade[patch]=np.minimum(grade[patch],np.hypot(x[patch]-cx,y[patch]-cy)-7.1)
    corridors = [
        (2.45, [(5,4),(9,-4)]),
        (2.45, [(-5,39),(-28,96)]),
        (2.45, [(17,32),(20,39)])
    ]
    for radius, path in corridors:
        for (ax,ay), (bx,by) in zip(path, path[1:]):
            spread = radius + 9
            near = np.flatnonzero((x >= min(ax,bx)-spread) & (x <= max(ax,bx)+spread)
                                  & (y >= min(ay,by)-spread) & (y <= max(ay,by)+spread))
            dx,dy = bx-ax,by-ay
            u,v = x[near]-ax,y[near]-ay
            k = np.clip((u*dx + v*dy)/(dx*dx+dy*dy),0,1)
            edge = np.hypot(u-k*dx,v-k*dy)-.94
            node = np.hypot(x[near]-bx,y[near]-by)-radius
            grade[near] = np.minimum(grade[near],np.minimum(edge,node))
    return grade


def relief(x, y, outside):
    radius = np.hypot(x, y)

    # Remove large rocks from the graded apron while retaining centimetre roughness.
    soil = .009 * field(x, y, 1.3) + .007 * field(y, x, .32)
    soil += .004 * field(x, y, .087) + .0015 * field(y, x, .025)
    albedo = .105 + .021*field(x, y, 13.4) + .019*field(y, x, 1.48)
    albedo += .009*field(x, y, .271)
    # Evaluate the regional topography only on ungraded ground.
    outer = np.flatnonzero(outside > 0)
    outer = outer[np.argsort(x[outer])]
    u, v, r = x[outer], y[outer], radius[outer]
    z = -r*r/(2*1737400.)
    # Blend three areas of lunar stereo topography over one buried basement.
    # The western and southern massif is the Apollo 17 valley. The eastern
    # crags are two distinct exposures from the Tycho central peak strip.
    # Aristarchus crater's SW wall forms a nearer, fractured northern spur.
    scarp=np.cumsum(np.load(Path(__file__).with_name('aristarchus.npz'))["d"],axis=1,dtype=np.int32)*.25+1250
    tycho=np.load(Path(__file__).with_name("tycho.npz"))["height_dm"]*.1+84
    delta=np.load(Path(__file__).with_name("taurus.npz"))["d"]
    taurus=np.cumsum(delta,axis=1,dtype=np.int32)*.25-393
    wx=u+field(u,v,350)*24
    wy=v+field(v,u,301)*21
    exposure=np.zeros_like(z)
    for dem,cx,cy,az,base_x,base_y,dx,dy,scale,setback in [
        (taurus,0,0,.18,1550,1460,6.52,6.7,.506,220),
        (scarp,-1960,2510,4.63,1140,837,1.95,1.95,.489,405),
        (tycho,3370,4620,.722,1190,446,7.4,7.4,.455,206),
        (tycho,5240,-1620,-1.61,1190,446,6.72,6.72,.41,221),
    ]:
        ix=((u-cx)*math.cos(az)+(v-cy)*math.sin(az))/dx+base_x
        iy=((u-cx)*math.sin(az)-(v-cy)*math.cos(az))/dy+base_y
        patch=np.flatnonzero((ix>=1)&(ix<dem.shape[1]-2)&(iy>=1)&(iy<dem.shape[0]-2))
        a,b=ix[patch].astype("i4"),iy[patch].astype("i4")
        sx,sy=ix[patch]-a,iy[patch]-b
        h=(dem[b,a]*(1-sx)+dem[b,a+1]*sx)*(1-sy)+(dem[b+1,a]*(1-sx)+dem[b+1,a+1]*sx)*sy
        slope=np.hypot((dem[b,a+1]-dem[b,a-1])/dx,(dem[b+1,a]-dem[b-1,a])/dy)*(.5*scale)
        edge=np.minimum.reduce((sx+a,sy+b,dem.shape[1]-sx-a,dem.shape[0]-sy-b))
        # Irregular run-out where faults breach the flank of the underlying massif.
        fan=field(u[patch],v[patch],374)+.56*field(v[patch],u[patch],145)
        margin=smooth(edge/(setback*(1+.114*fan)+8*field(u[patch],v[patch],88)))
        if dem is taurus:
            # A breached saddle between north and east crags exposes the older
            # basin floor and the low Earth line of sight.
            fault_x=u[patch]+106*field(u[patch],v[patch],307)
            margin*=1-smooth((fault_x+1550)/1940)*smooth((v[patch]-790)/989)
            margin*=smooth((r[patch]-995)/1380)
        h=margin*np.maximum(0,h)*scale-r[patch]**2/(2*1737400.)
        showing=h>z[patch]
        exposure[patch[showing]]=slope[showing]
        z[patch]=np.maximum(z[patch],h)
    del tycho, taurus, delta, dem, scarp
    # Broken scarps on the inner wall of the older circular basin. Ejecta and
    # slump terraces shorten toward the adjacent breach between ridges.
    outer_angle=np.arctan2(u,v)
    for theta, radius0, tangential, depth, height, skew in [
        (-.28,664,338,331,71,-.8),
        (.56,1185,530,357,131,.32),
        (-1.23,1420,700,540,167,.53),
        (1.37,989,507,380,134,-.24),
        (2.16,1119,749,525,118,.35),
        (-2.18,921,483,405,143,-.20),
        (-2.94,1800,950,638,193,.4),
    ]:
        dt=outer_angle-theta
        along=np.abs(np.arctan2(np.sin(dt),np.cos(dt)))*radius0/tangential
        focus=np.flatnonzero((along<1.5)&(abs(r-radius0)<1.25*depth))
        x1,y1=u[focus],v[focus]
        failure=field(x1,y1,78)
        flank=(r[focus]-radius0)/depth+skew*(along[focus]-.32)*.41+.067*failure+.031*field(x1,y1,29)
        slip=np.maximum(0,1-np.abs(flank))
        slump=.87*slip+.063*smooth((flank+.68)*16)-.063*smooth((flank-.19)*7)
        spur=np.clip(1-.78*along[focus]**2+.12*failure+.065*field(y1,x1,24),0,1)
        z[focus]+=height*slump*spur
    # Irregular avalanche channels and narrow fault scarps. The rockier
    # exposures occur on steeper stereo slopes. Angular ledges fade into
    # smooth mature fines and talus at the base of the mountains.
    z+=.46*field(u,v,10.1)+.146*field(v,u,3.57)+.076*field(u,v,1.25)+.031*field(v,u,.46)
    z+=.7*field(v,u,26.2)*smooth((r-157)/180)
    z+=smooth((r-288)/859)*(8.7*field(wx,wy,193)+3.64*field(wy,wx,75)+1.43*field(wy,wx,23))
    stain=smooth((r-112)/320)*(.015*field(wx,wy,160)+.014*field(wy,wx,48))
    cluster=np.flatnonzero((r>307)&(r<2010)&(z>3))
    px,py=u[cluster],v[cluster]
    shear=field(px,py,87)
    fracture=field(py+9*shear,px*.57,19)+.46*field(px,py,8.2)
    crack=field(px-3*shear,py*.38,11)+.44*field(py,px,3.3)
    bench=z[cluster]+.121*px-.046*py+3.1*fracture
    front=smooth((z[cluster]-3)/23)*smooth((2010-r[cluster])/310)
    active=front*(.31+.73*smooth((field(py,px,46)+.41)*1.8))
    broken=2.93*fracture + 1.68*crack + 1.32*np.tanh(3.3*crack)
    for datum in (-94,-36,12,64,111,183,277):
        slip=bench-datum
        broken+=2.95*np.tanh(.95*slip)*np.exp(-abs(slip)/6)
    z[cluster]+=active*broken*.79
    stain[cluster]+=active*(.023*crack+.012*fracture+.011*np.tanh(6*crack))
    remote=np.flatnonzero((r>1380)&(z>28))
    fx,fy=u[remote],v[remote]
    fall=field(fy,fx,92)
    bedding=field(fx+31*fall,fy*.54,56)+.4*field(fy*.47,fx,17)
    spall=field(fx,fy*.41,13.4)+.7*field(fy,fx,8.9)
    stratum=z[remote]-.088*fx+.19*fy+17*bedding
    debris=smooth((z[remote]-28)/143)*smooth((r[remote]-1380)/602)
    dip=debris*(.33+.77*smooth((exposure[remote]-.09)*4.3))
    cliff=8.46*bedding+3.33*fall+2.51*spall+3.87*np.tanh(4.8*spall)
    for datum in (194,336,412,628,901,1117,1340,1562):
        slip=stratum-datum
        cliff+=8.46*np.tanh(.35*slip)*np.exp(-abs(slip)/13.2)
    massif=smooth((field(fx,fy,441)+.7*field(fy,fx,169)+.38)/.72)
    dip*=.185+.415*massif
    z[remote]+=dip*cliff
    stain[remote]+=debris*(.016*fall+.012*bedding+.006*spall)+dip*(.009*np.tanh(5*spall)+.008)
    # LROC controlled photometry. East-west shading differences supply a
    # band-limited height field, independent of the higher Sun reflectance.
    # A low frequency warp prevents matching craters where the tile repeats.
    lunar=[]
    for key in ("TaurusMicrorelief","TaurusReflectance"):
        source=bpy.data.images.load(str(Path(__file__).parent/"maps"/(key+".png")))
        source.colorspace_settings.name="Non-Color"
        data=np.empty(1280*1280*4,dtype=np.float32)
        source.pixels.foreach_get(data)
        lunar.append(data.reshape(1280,1280,4)[:,:,0].copy()-.5)
        bpy.data.images.remove(source)
    del data
    belt=np.flatnonzero((r>115)&(r<9880))
    fx,fy=u[belt],v[belt]
    # Preserve the elevations surveyed on the short climb and at the dishes.
    road=smooth(np.maximum(abs(fx+165)-141,abs(fy-437)-257)/69)
    weight=road*smooth((r[belt]-115)/211)
    support=smooth((r[belt]-422)/1390)
    mx=fx+76*field(fx,fy,679)+15*field(fy,fx,198)
    my=fy+84*field(fy,fx,561)+16*field(fx,fy,187)
    for angle,scale,share in [(1.48,1.3,1-support),(.48,4.572,support)]:
        sx=(mx*math.cos(angle)-my*math.sin(angle))/scale+461
        sy=(my*math.cos(angle)+mx*math.sin(angle))/scale+227
        ix,iy=np.floor(sx).astype("i4"),np.floor(sy).astype("i4")
        tx,ty=sx-ix,sy-iy
        left,up=ix%1280,iy%1280
        right,down=(ix+1)%1280,(iy+1)%1280
        for k,image in enumerate(lunar):
            signals=((image[up,left]*(1-tx)+image[up,right]*tx)*(1-ty)
                     +(image[down,left]*(1-tx)+image[down,right]*tx)*ty)
            if k==0:
                z[belt]+=signals*share*weight*(11.05*scale)
            else:
                stain[belt]+=signals*share*weight*.141
    del lunar,image,signals
    # Broken headscarps, converging chutes and displaced talus below
    # the scar. Cross-section broadens and flattens on the downslope fan.
    for cx,cy,az,length,span,cut in [
        (1650,3800,.34,1550,440,93),(2240,3680,.51,1210,272,57),
        (2990,3330,.78,1830,596,142),(3180,3260,.68,1090,219,43),
        (-1420,3020,-.4,1260,288,66),(-942,3640,-.28,1140,219,62),
        (3480,-1670,2.01,1970,538,136),(3040,-2260,2.28,1343,392,91),
        (3530,-750,1.83,1410,324,83),(-423,-1560,3.32,650,205,43),
        (-1190,-2130,3.63,710,165,46),(50,-1640,3.052,735,261,49)]:
        select=np.flatnonzero((abs(u-cx)<1.12*length)&(abs(v-cy)<1.12*length))
        dx,dy=u[select]-cx,v[select]-cy
        cross=(dx*math.cos(az)-dy*math.sin(az))/span
        down=-(dy*math.cos(az)+dx*math.sin(az))/length
        local=(abs(cross)<1.77)&(abs(down)<.85)
        slots=select[local]
        px,py=u[slots],v[slots]
        joints=field(px,py,span*.32)
        blocks=field(py,px,span*.102)
        t=down[local]+.028*joints
        w=cross[local]+.149*np.sin(4.6*t+az)+.073*joints+.024*blocks
        head=t+.394-.287*w*w
        fault=smooth(head/.091)*smooth((.48-t)/.54)*smooth((1.14-abs(w))/.77)
        apron=smooth((t-.036)/.31)*smooth((.75-t-.17*w*w)/.346)
        apron*=smooth((.88+.71*t-abs(w))/.48)
        ribs=0
        for center,lean,width in [(-.64,-.36,.106),(-.319,.35,.08),(.058,-.53,.142),(.49,-.31,.097)]:
            off=(w-center-lean*t-.053*blocks)/width
            ribs+=np.exp(-off*off)-.31*np.exp(-((off-1.47)/.73)**2)
        gouge=fault*(.84+.125*joints+.18*ribs+.049*blocks)
        fill=apron*(.398+.066*blocks+.033*ribs)
        z[slots]+=cut*(fill-gouge)
        stain[slots]+=.013*fill+.028*fault*(blocks-.51*ribs)-.012*gouge
    # Overlapping impacts at several maturation stages. Resurface rims and
    # throw light-toned ejecta mainly outward from the younger bowls.
    craters = [(198, 240, 89, .56), (-248, 121, 65, .77),
               (-98, -142, 31, .68), (103, -79, 24, .56),
               (356, -506, 114, .62), (-1210, 1440, 569, .45)]
    craters += [(-16,-41,7.1,.59), (4.8,-55,7.6,.67), (-9.5,-21,1.57,.71),
                (6,-19,3.6,.65), (-27,-52,5.5,.33), (-34,-71,12,.42),
                (11,-35,4.1,.75), (20,-69,6.4,.48), (-19,-25,6.8,.57),
                (35,50,11.4,.56), (-12,65,9.3,.41), (-4,60,3.8,.55),
                (2.1,58.5,2.9,.69), (22,54.5,4.6,.6), (-24,25,2.1,.51)]
    craters += [(-375,333,102,.64),(-545,380,68,.48),(428,375,155,.71),
                (354,269,38,.68),(294,233,27,.53),(-397,-79,75,.86),
                (-326,-23,20,.77),(-65,-245,43,.47),(104,-263,61,.76),
                (-899,918,158,.57),(-803,942,42,.63),(-732,1006,37,.52)]
    # An oblique crater cluster breaches the eastern wall.
    craters += [(1478,3349,224,.66),(1587,3214,78,.52),(1641,3193,56,.65),
                (1698,3167,26,.53),(1738,3130,34,.39),(1322,3504,109,.77),
                (1942,3478,292,.59),(2150,3323,58,.76),(1211,3318,69,.65),
                (923,3200,112,.43),(852,3160,34,.84),(1007,3404,55,.79)]
    # Superposed bowls on the near wall have detached secondary pits.
    craters += [(2524,3131,296,.78),(2368,2934,69,.82),(2381,2820,22,.31),
                (2094,3454,136,.51),(1398,2611,106,.76),(1460,2549,43,.47),
                (-276,-1431,163,.75),(-182,-1374,52,.82),(-729,-1421,85,.51),
                (2540,-1367,235,.73),(2460,-1575,58,.65),(2667,-1396,33,.33)]
    for band in range(-2,7):
        distance = 115 * 2**band * rng.uniform(1, 2, 122)
        azimuth = rng.uniform(0, math.tau, len(distance))
        size = distance * (.011 + .116 * rng.random(len(distance))**3.7)
        age = .104 + .657 * rng.random(len(distance))**2.21
        craters.extend(zip(np.sin(azimuth)*distance, np.cos(azimuth)*distance, size, age))
    # Secondary chains have oblique, discontinuous rims and smaller,
    # progressively older impacts away from the parent.
    for a,b,theta,t0,t1 in [(-339,418,2.21,71,9),(-104,188,3.13,19,8),
                           (380,233,1.32,32,9),(115,-242,3.91,49,6),
                           (-408,486,2.51,38,7),(-277,-33,.11,27,4),
                           (147,281,1.79,17,7),(18,-128,-.74,8,4)]:
        for fraction in np.linspace(0,1,17):
            radius=(1-fraction)*t0+fraction*t1
            dx,dy=rng.normal(0,radius*.36,2)
            offset=radius*rng.uniform(.9,2.2)
            a+=offset*math.cos(theta)+dx
            b+=offset*math.sin(theta)+dy
            craters.append((a,b,radius*rng.uniform(.28,.81),rng.uniform(.23,.72)))
    for cx, cy, size, fresh in craters:
        lo, hi = np.searchsorted(u, (cx-2.2*size, cx+2.2*size))
        slot = np.flatnonzero(np.abs(v[lo:hi] - cy) < 2.2*size) + lo
        dx = (u[slot] - cx)/size
        dy = (v[slot] - cy)/size
        uneven = field(dx,dy,.4) + .57 * field(dy,dx,.14)
        angle=np.arctan2(dy,dx)
        breach=np.cos(angle*2+cx*.129)+.66*np.sin(angle*3+cy*.193)
        d = np.hypot(dx, dy) * (1+.052*uneven+.029*breach)
        profile=np.maximum(1-d*d,0)
        floor=.211+.048*breach+.015*uneven
        bowl=-np.minimum(.307*profile**(1.56-.49*fresh),floor)
        lip_width=.307-.15*fresh+.048*uneven
        rim=.061*np.exp(-((d-.979)/lip_width)**2)*np.clip(.823+.294*uneven+.162*breach,.32,1.44)
        flutes=np.sin(angle*13+dy*.7+uneven*4.4)+.51*np.sin(angle*33+3*uneven-5*dx)
        fallout=np.maximum(0,1-abs(d-1)/.821)**2
        ejecta=.013*fallout*(.85+uneven+.55*flutes*min(1,size/20))
        if size>9:
            concave=np.exp(-((d-.682)/.253)**2)
            bowl+=.0098*concave*(flutes+.67*uneven)
            slip=d-.772+.072*np.sin(3*angle)+uneven*.055
            bowl+=np.tanh(slip*27)*np.exp(-abs(slip)/.12)*.0185
            stain[slot]+=fresh*(.018*concave*flutes+.024*fallout*uneven)
        z[slot] += size * fresh * (bowl + rim + ejecta)
        lip = np.exp(-((d-1.025)/.43)**2)
        stain[slot] += np.maximum(0, .029*uneven+.023) * fresh * lip
    grade = smooth(outside[outer] / (5 + 2.5 * field(u, v, 16)))
    cap=.14+.5*outside[outer]+.0006*outside[outer]**2
    soil[outer] += grade * cap * np.tanh(z/cap)
    albedo[outer] += grade * stain
    return soil, albedo


x, y, quads, tris = terrain_grid()
print("TERRAIN grid", len(x), len(quads), len(tris), time.perf_counter()-started)
staging = staging_distance(x, y)
distance = works_distance(x,y,staging)
# Lanes only need evaluation outside the precision tread patch.
vicinity=np.flatnonzero((abs(x)<594)&((abs(y)<306)|((y>240)&(y<700))|((y<-260)&(y>-1160)&(x>-389)&(x<44))|((x>404)&(y>-480)&(y<-209)))&((abs(x)>15)|(y<-35)|(y>120)))
spur=np.flatnonzero((y<-1120)&(y>-1403)&(x>-104)&(x<899))
vicinity=np.union1d(vicinity,spur)
lateral,station,route=road_lanes(x[vicinity],y[vicinity],16)
local=route<ridge_id-2
distance[vicinity[local]]=np.minimum(distance[vicinity[local]],abs(lateral[local])-4.5)
z, albedo=relief(x, y, distance)
scarp_path=Path(__file__).with_name("scarp.py")
scarp={"__file__":str(scarp_path),"__name__":"scarp"}
exec(compile(scarp_path.read_text(encoding="utf-8-sig"),str(scarp_path),"exec"),scarp)
scarp["erode"](x,y,z,albedo,distance,field,smooth)
# Lace the exposed scarp above the dish with short, offset benches. The
# surface is continuous below the rockfall. Work pads and lanes remain level.
zone=np.flatnonzero((abs(x-498)<48)&(abs(y+562)<76))
u,v=x[zone]-498,y[zone]+562
amount=smooth((48-abs(u))/16)*smooth((76-abs(v))/24)*smooth((distance[zone]-5)/13)
drape=field(u,v,8.67)
scree=field(v+17,u-11,1.92)
bed=z[zone]+.164*u+.081*v+1.169*drape+.193*scree
step=np.tanh((bed-24.3)*3.2)-np.tanh((bed-25.8)*2.7)
second=np.tanh((bed-28.2-.21*scree)*4.1)-np.tanh((bed-29.3)*3.9)
scar=.243*step+.134*second+.107*scree+.071*field(u,v,.837)
z[zone]+=amount*scar
albedo[zone]*=1+amount*(.096*scree-.088*step+.061*second)
del zone,amount,drape,scree,bed,step,second,scar
# The ungraded sector between the S1 and S2 banks is a broken crater rim.
# A wide fan settles through the breach. Preserve the original lip at the
# two ends, then taper to the existing settled apron before the paving.
slot=np.flatnonzero((abs(x-260)<79)&(abs(y+570)<71))
u,v=x[slot]-260,y[slot]+570
along=.885*u+.465*v
across=.885*v-.465*u
wide=field(u+51,v-73,14.1)
shale=field(v,u,3.42)
dust=field(u,v,1.302)
tongue=smooth((72-abs(along))/36)*smooth((53-abs(across))/28)
tongue*=smooth((distance[slot]-1.07)/6.63)
lip=.36*wide+.079*shale+.027*dust
relief0=z[slot]
roll=.59+.15*np.tanh((along+4.3*wide)/13)
apron=np.exp(-((across+8.2-4.06*wide)/17.22)**2)
z[slot]+=tongue*((roll-1)*relief0+lip+.79*apron)
albedo[slot]*=1+tongue*(.057*shale-.041*apron+.069*wide)
# S0 sits on a different level below the natural southeast ridge.
# Lower the continuous floor; the sintered paving starts 18 cm above it.
slot=np.flatnonzero((abs(x-1036)<313)&(abs(y+1380)<303))
u,v=x[slot]-1036,y[slot]+1380
run=np.hypot(np.maximum(abs(u)-164,0),np.maximum(abs(v)-154,0))
edge=run-9.3+field(u,v,16)*2.7+field(v,u,4.6)
depth=z[slot]+19.2
width=np.clip(22+2.4*abs(depth),39,124)
blend=smooth(1-edge/width)
z[slot]+=blend*(-depth+.014*field(u,v,1.34)+.009*field(v,u,.392))
z[slot]+=blend*(1-blend)*(.77*field(u,v,6.25)+.51*field(v,u,2.37))
albedo[slot]*=1+blend*(.069*field(v,u,3.46)-.13)+.77*blend*(1-blend)
distance[slot]=np.minimum(distance[slot],edge)
# Outcrop Q02. A long working face is cut into the west wall of the
# valley. Five rock benches turn back into undisturbed strata at both ends.
qcut=np.flatnonzero((x>-493)&(x<-296)&(y>-656)&(y<-308))
u,v=x[qcut],y[qcut]
worn=field(v,u,5.16)+.41*field(u,v,1.31)
chips=field(u,v,.836)+.497*field(v,u,.322)
recess=abs(v+491)+.123*(u+355)
reach=-(u+360)+.0074*np.maximum(recess-55,0)**2+1.12*worn
margins=smooth((144-recess)/40)*smooth((104-reach)/31)*smooth((reach+25)/9)
bench,lip=np.zeros_like(u),np.zeros_like(v)
for i,(run,rise) in enumerate(((0,5.63),(14.9,6.37),(27.6,3.76),(40.3,7.14),(56.9,5.53))):
    offset=reach-run+1.29*np.sin(v*.068+2.713*i)+.86*field(u,v,3.52+i)
    taper=smooth((offset+.26)/(rise*.734))
    bench+=taper*rise
    lip+=4*taper*(1-taper)
    bench+=np.exp(-((offset+2.847)/2.776)**2)*(.793+.57*worn)
fracture=.27*chips+.37*worn
bedding=np.sin(v*1.637+.24*u+1.662*worn)
scratch=np.sin(8.2*(u+.13*worn)+.08*v)
bed=bench+lip*(fracture+.213*bedding)+.026*scratch+.052*chips
z[qcut]+=margins*(bed-z[qcut])
albedo[qcut]*=1+margins*(.051+.12*worn-.171*lip+.081*lip*bedding-.064*scratch)
# Shield the low portions of the thermal shrouds. The cut is continuous with
# the DEM. Two asymmetric crests face southwest and leave the north open.
for cx,cy,radius,height in ((214,-169,35,8.15),(293,-191,28,6.63)):
    slots=np.flatnonzero((abs(x-cx)<radius+21)&(abs(y-cy)<radius+21))
    u,v=x[slots]-cx,y[slots]-cy
    radial=np.hypot(u,v)
    bearing=np.arctan2(.8*u-.6*v,-.6*u-.8*v)
    grit=field(u,v,1.53)
    wander=field(v,u,8.63)+.438*field(u,v,4.21)
    limit=smooth((1.39-abs(bearing-.057)+.035*wander)/.39)
    summit=radius+.83*wander+.317*grit+1.17*np.sin(6*bearing)
    delta=radial-summit
    profile=np.clip(1-(abs(delta)-1.345)/(height*np.where(delta>0,1.85,1.61)),0,1)
    pile=limit*profile
    z[slots]=(1-pile)*z[slots]+pile*(height+.331*grit+.47*wander)
    albedo[slots]+=pile*(-.093+.161*grit+.028*np.sin(60*bearing+grit))
# Mine the same continuous surface as the roads. Each descending pass ends
# in a shallow flat working floor and crosses three successively wider benches.
mines=[(337,109,64,50,6.75,265,330,106),(-112,-237,55,30,4.5,-174,-119,-237)]
for cx,cy,rx,ry,cut,begin,end,lane_y in mines:
    extent=np.flatnonzero((abs(x-cx)<rx+13)&(abs(y-cy)<ry+11))
    u,v=x[extent],y[extent]
    scrape=field(u,v,2.47)+.41*field(v,u,.676)
    rough=field(v,u,12.4)+.64*field(u,v,4.71)
    rho=(abs((u-cx)/rx)**2.52+abs((v-cy)/ry)**2.52)**(1/2.52)
    rho+=.041*rough+.011*scrape
    slope=np.zeros_like(rho)
    for bench in (1.026,.833,.647):
        slope+=smooth((bench-rho)/.127)/3
    depth=cut*slope
    z[extent]-=depth
    edge=smooth((1.092-rho)/.151)
    track=np.exp(-((rho-.698)/.031)**2)+np.exp(-((rho-.874)/.029)**2)
    scar=(1-np.cos(5.43*v+.57*rough))*smooth((.579-rho)/.148)
    waste=np.exp(-((rho-1.061)/.08)**2)*smooth((.4+rough)*1.33)
    z[extent]+=edge*(.129*scrape+.181*rough-.034*scar)+waste*(1.49+.43*rough)
    albedo[extent]*=1+edge*(.13+.08*rough-.106*scar-.229*track)+.165*waste
    floor=smooth((.465-rho)/.109)
    z[extent]+=floor*(-cut+.022*scrape-z[extent])
    # Clear traction paths for the centreline and the adjacent working area.
    ramp=smooth((10.6-abs(v-lane_y))/6.22)*smooth((cx+.439*rx-u)/5.55)
    target=-cut*np.clip((u-begin)/(end-begin),0,1)+.009*field(u,v,1.87)
    z[extent]+=ramp*(target-z[extent])
    distance[extent]=np.minimum(distance[extent],rho*rx-rx)

# Actual cutting paths. Traction rolls follow each articulated vehicle,
# with a partial pass left behind where it backed up or changed its heading.
for k,(a,b,datum,yaw,tag) in enumerate(rollers):
    crop=np.flatnonzero((abs(x-a)<11.5)&(abs(y-b)<8.72))
    dx,dy=x[crop]-a,y[crop]-b
    longitudinal=dx*math.cos(yaw)+dy*math.sin(yaw)
    transverse=-dx*math.sin(yaw)+dy*math.cos(yaw)
    grit=field(dx,dy,.134)+.37*field(dy,dx,.047)
    grit2=field(dx,dy,.73)+.61*field(dy,dx,.31)
    # Blend the prepared working floor into the last uncompacted pass.
    active=smooth((8.33-np.hypot(dx,dy))/1.85)
    near=smooth((4.18-abs(longitudinal))/1.179)*smooth((2.97-abs(transverse))/.99)
    z[crop]+=near*(datum+.020+.008*grit-z[crop])
    plume=np.clip(-longitudinal-2.14,0,8)
    radius=transverse-(.017+.013*(k%2))*plume**2
    travel=smooth((longitudinal+10.1)/2.46)*smooth((1.29-longitudinal)/.27)
    for side in (-1,1):
        beam=abs(radius-side*1.156+.016*grit)
        pressure=travel*smooth((.263-beam)/.103)
        lug=smooth((.056-abs((longitudinal+.019*transverse+.009*grit)%.134-.067))/.023)
        spoil=travel*np.exp(-((beam-.279-.012*grit)/.062)**2)
        z[crop]+=active*(.033*spoil-pressure*(.012+.012*lug))
        albedo[crop]*=1+active*(.117*spoil-pressure*(.185+.125*lug-.082*grit))
    # A shallow harvested strip with scalloped edges, toe ridges and a
    # crescent of churned aggregate at each lip of the opposing bucket rows.
    recovery=smooth((-longitudinal-2.62)/.723)*smooth((10.11+longitudinal)/1.267)
    churn=recovery*smooth((1.211+.098*grit2-abs(radius))/.391)
    ripple=.52+.48*np.cos(longitudinal*13.36+grit*3+radius*.77)
    roll=recovery*np.exp(-((abs(radius)-1.36-.142*grit2)/.36)**2)
    spill=np.exp(-((abs(longitudinal)-3.385-.19*grit2)/.333)**2)*smooth((1.642-abs(transverse))/.631)
    z[crop]+=active*(-churn*(.053+.043*ripple)+(.171+.127*grit2+.064*grit)*roll+(.149+.124*grit2)*spill)
    albedo[crop]*=1+active*((.127*grit2+.016-.193*ripple)*churn+.187*roll-.236*spill)

# Digitised relief of a 3.1-m laboratory bed. Apply it to vertices with enough
# density to sample it, before compacting lanes or pressing soles into the soil.
lab=bpy.data.images.load(str(Path(__file__).parent/'maps'/'moon_01_disp_2k.jpg'))
lab.colorspace_settings.name="Non-Color"
pixels=np.empty(2048*2048*4,dtype=np.float32)
lab.pixels.foreach_get(pixels)
patch=pixels.reshape(2048,2048,4)[:,:,0]
area=np.flatnonzero((abs(x+5)<56)&(abs(y+27)<62))
fu=(x[area]+.23*field(x[area],y[area],2.2))/3.1
fv=(y[area]+.21*field(y[area],x[area],1.987))/3.1
sample=patch[(fv*2048).astype("i4")%2048,(fu*2048).astype("i4")%2048]-.517
weight=smooth((56-abs(x[area]+5))*.17)*smooth((62-abs(y[area]+27))*.19)
z[area]+=sample*(.012+.041*smooth(distance[area]*.29))*weight
del lab,pixels,patch,fu,fv,sample,weight


z*=smooth(staging/.33)
print("TERRAIN relief", z.min(), z.max(), albedo.mean(), time.perf_counter()-started)

# Linked front and rear wheel paths. The front pass is still visible at
# the outside of a steering correction. Both settle on the parked axles.
ejected = np.zeros(len(x), dtype=np.float32)
worked = np.zeros(len(x),dtype=np.float32)
# The diagonally crossing service hauler ran farther west on its way out.
# Its offset and earlier tread pitch are independent of the parked rover.
area=np.flatnonzero((abs(x+6.12)<6.18)&(abs(y+24.3)<7.89))
u,v=x[area]+6.12,y[area]+24.3
crumb=field(u,v,.116)
spread=field(v,u,1.064)
for phi,turn,cy,dwell in [(.368,-.028,2.392,.81),(.384,-.031,2.94,.44),(-.692,.046,-1.576,.52)]:
    travel=u*math.cos(phi)+v*math.sin(phi)
    bend=v*math.cos(phi)-u*math.sin(phi)-cy-turn*travel**2
    worn=smooth((6.08-abs(u))/1.47)*smooth((6.856-abs(v))/1.48)
    pressure=dwell*worn*smooth((spread+.58+.22*crumb)*1.46)
    for side in (-1,1):
        lat=bend-side*.958-.085*spread-.024*crumb
        border=abs(lat)-.186
        strip=smooth((.032-border)/.096)
        cut=smooth((.047-abs((travel+.156*lat+.013*crumb+.052*spread)%.179-.0895))/.038)
        trench=pressure*strip
        fines=np.exp(-((border-.027-.047*crumb)/.088)**2)*pressure
        z[area]+=fines*(.021+.019*crumb)-trench*(.011+.014*cut+.006*crumb)
        albedo[area]*=1+.194*fines-trench*(.141+.094*cut+.119*crumb)
        worked[area]=np.maximum(worked[area],.682*trench+.064*fines)
        ejected[area]=np.maximum(ejected[area],fines*.437)
for axle in wheel_axes:
    # Crossing turns of two older traverses sweeping into the service apron.
    region=np.flatnonzero((abs(x+5.9)<6.5)&(y>-65)&(y<-15.3))
    u,v=x[region],y[region]
    grains=field(u,v,.114)
    shear=field(v,u,.37)
    for knots,offsets,depth in [
            ([-65,-48,-36,-29,-22,-18,-15.3],[-.68,-1.5,-1.04,.08,1.49,2.79,3.9],.81),
            ([-65,-47,-33,-29,-23,-19,-15.3],[1.34,1.19,.76,.07,-.54,-.17,0],.59)]:
        lane=u-axle-np.interp(v,knots,offsets)-.081*shear-.025*grains
        width=abs(lane)
        aged=smooth((v+65)/5)*smooth((-v-15.51)/5.4)
        churn=aged*depth*smooth((.61+field(u,v,1.45)+.33*shear)*1.27)
        worn=churn*smooth((.29-width)/.155)
        berm=churn*np.exp(-((width-.272-.042*shear)/.095)**2)
        z[region]+=(.021+.011*grains)*berm-(.019+.007*shear)*worn
        albedo[region]*=1+(.129+.15*grains)*berm-(.177+.086*grains)*worn
        worked[region]=np.maximum(worked[region],.48*worn)
for axle in wheel_axes:
    region = np.flatnonzero((abs(x-axle) < .48) & (y >= -90.1) & (y <= -12.16))
    across = x[region] - axle
    along = y[region]
    contact = smooth((along+90)/.7) * smooth((-12.16-along)/.15)
    run = smooth((-along-15.83)/3.2)
    wheel = np.interp(along, [-90,-75,-61,-46,-35,-31,-27,-22,-18,-16],
                             [0,-.073,.074,-.052,.038,.098,.007,-.069,.022,0])
    xe = across - run*(wheel+.012*field(along,along*.03,1.15))
    offset = abs(xe)
    grain = field(x[region],along,.037)
    clods = field(along,x[region],.104)
    soft = field(along,x[region],.57)
    load = 1 + run*(.29*soft+.17*clods)
    edge = .222 + .016*clods + .01*grain + .009*soft
    bed = smooth((edge-offset+.019)/.049) * contact
    drag = .024*field(x[region],along,1.47)+.008*clods
    tread_axis = along + (offset/.21)*.068 + .003*grain + drag
    pitch=math.tau*.56/30
    groove=abs((tread_axis+.5*pitch)%pitch-.5*pitch)
    chevron = smooth((.025-groove)/.017)
    # Slip pushes a crescent of crumbs out at the tip of each cleat.
    shear = .5+.5*np.cos(52.62*(tread_axis-.026))
    drift = np.sign(xe)*run*(.36*soft+.3*clods)
    spill = np.exp(-((offset-edge-.029-.016*shear)/(.039+.01*clods))**2)*contact
    crest = spill*np.clip(.81+.32*shear+.77*grain+drift,.12,1.97)
    fan = np.exp(-((offset-edge-.065-.031*clods)/.071)**2)*contact
    fore = abs(xe-run*(.044*field(along,across*.15,1.68)-.021))
    ghost = smooth((.227-fore)/.038)*(1-bed)*run*contact
    # Collapse the sharp shoulder in interrupted stretches; the pattern
    # remains measurable even where the grader wiped the shoulder away.
    loose=smooth((field(along,x[region],1.023)+soft+.42*grain+.28)*.97)
    crest*=.127+.714*loose
    z[region] += .017*crest + (.005+.006*grain)*fan - .007*ghost
    z[region] -= bed*load*(.007+.016*chevron+.003*grain)
    albedo[region] *= 1 + .12*crest-.115*ghost-bed*(.066+.168*chevron+.127*grain+.076*soft)
    # Soft clods collapse into only some cleats. Vary the surviving ridge
    # depth independently of the regular mechanical pitch of the wheel.
    spall = smooth((soft+.71*clods+.42*grain-.21)*2.45)
    z[region] += bed*spall*chevron*.010 + crest*(.005*clods+.004*grain)
    worked[region]=np.clip(.81*bed+.23*ghost+.17*fan-.29*spall*bed,0,1)
    ejected[region]=np.maximum(ejected[region],(crest+.32*fan)*smooth((along+38)/6))

# Scarify the rising lane, leaving physical cut and fill slopes toward the
# untouched ground. Compacted wheels then traverse this continuous surface.
# Preserve a contact patch under all four loaded tyres. Leave the chevron
# clear of the bottom of the trench and support its lowest metal segments.
for axle in wheel_axes:
    for wheel_y in (-15.7,-12.3):
        ii=np.flatnonzero((abs(x-axle)<.28)&(abs(y-wheel_y)<.23))
        a,b=x[ii]-axle,y[ii]-wheel_y
        seal=smooth((.227-abs(a))/.064)*smooth((.185-abs(b))/.092)
        bearing=-.006+.002*field(a,b,.067)
        z[ii]+=seal*(bearing-z[ii])
ridge_mask=(route>=ridge_id-2)&(np.abs(lateral)<15.88)
slots=vicinity[ridge_mask]
ridge_side=lateral[ridge_mask]
centerline=np.interp(station[ridge_mask],climb_at,climb[:,2])
optical=route[ridge_mask]==ridge_id-1
centerline[optical]=np.interp(-y[slots[optical]],
    [191,212,238,259,270,296,329,354,378,399,410,431,454],
    [0,.22,.79,.954,1.35,2.162,2.65,4.28,7.441,10.585,12.068,12.3,10.861])
southern=route[ridge_mask]==ridge_id-2
centerline[southern]=np.interp(x[slots[southern]],np.array(roads[-2])[:,0],
    [0,.3,1,3,6,10,15,18,20,18,16,12,7,-2,-12.8,-19.2])
target=centerline-.022*abs(ridge_side)+.012*field(x[slots],y[slots],3.1)+.003*field(y[slots],x[slots],.37)
slope_width=np.clip(1.24+np.abs(z[slots]-target)*1.89,2.2,11.4)
blend=smooth(1-(abs(ridge_side)-4.11)/slope_width)
z[slots]+=blend*(target-z[slots])
fill_slope=4*blend*(1-blend)
z[slots]+=fill_slope*(.115*field(x[slots],y[slots],.827)+.069*field(x[slots],y[slots],2.55))
albedo[slots]*=1-.11*blend+.239*fill_slope
distance[slots]=np.minimum(distance[slots],np.abs(ridge_side)-3.644)


# Repeated traverses compact the bed. Wheels wander and lose definition near turnouts.
ix=np.flatnonzero(abs(lateral)<5.12)
region=vicinity[ix]
u,v=x[region],y[region]
s=station[ix]
lat=lateral[ix]
r=route[ix]
disturbance=field(v,u,.63)
seam=field(u,v,.27)
jitter=.17*disturbance+.46*field(u,v,2.8)
bed=smooth((4.3-abs(lat)+jitter)/1.35)
# The centre is swept clean at turns. Older return passes diverge on
# straights and break off irregularly where a subsequent grader cut the bank.
groove=np.zeros_like(lat)
raised=np.zeros_like(lat)
rib=np.zeros_like(lat)
haul=((r==34)|(r==37)) & (np.abs(lat)<3.26)
firm=field(u*.52,v,12.34)+.67*field(v,u,2.79)
cut=smooth((firm+.54)*1.29)
for side in [-1,1]:
    for center,strength in [(0,1),(-.58,.53),(.86,.31)]:
        drift=.21*np.sin(.151*s+r+5*center)+.106*np.sin(.059*s+2.5*center)
        drift+=center*(.45*field(v,u,14.4)+.27*np.sin(.104*s))
        lane=abs(lat-side*(1.09+center*.034)-center-drift-jitter*.26-.045*seam)
        width=.345+.071*disturbance+.036*seam+.037*firm
        imprint=smooth((width-lane)/.173)
        depth=strength*(.54+.53*cut) if not center else strength*smooth((.6-firm*center+disturbance*.27)*1.1)
        groove+=depth*imprint
        raised+=depth*np.exp(-((lane-width-.026)/.116)**2)
        if not center:
            t=s+.241*lane+.033*disturbance+.05*np.sin(s*.53)
            cleat=smooth((.102-abs((t+.2)%.4-.2))/.071)
            rib+=imprint*cleat*haul*(.33+.67*cut)
shelf=smooth((5.07-abs(lat)-jitter)/1.1)*smooth((abs(lat)+jitter-2.84)/1.43)
fade=smooth(np.maximum(abs(u+6)-1.72,np.maximum(v+39,-v-92))/2)
bank=field(u,v,5.16)+.57*field(v,u,1.59)
ridge=(.036+.208*smooth((bank+.16)*1.58))*shelf
z[region]+=fade*(ridge*(1+.22*seam)+.014*raised-.026*groove-.012*bed-.013*rib)
albedo[region]*=1+fade*(.108*shelf-.173*groove-.081*bed+.139*raised+.094*disturbance-.107*rib)
worked[region]=np.maximum(worked[region],fade*np.clip(.126*bed+.52*groove+.23*rib,0,1))
# Shoulder excavation has a broad tail and a narrow freshly exposed bright lip.
shoulder=np.flatnonzero(((abs(x+84)<17)&(y<-335)&(y>-1129))|((abs(x-224)<16)&(y>338)&(y<608)))
u,v=x[shoulder],y[shoulder]
a=np.where(v<0,u+84,u-224)
spoil=field(u,v,8.31)+.37*field(v,u,2.3)
d=abs(a)-5.51-.88*spoil
slope=np.exp(-(d/(1.06+.61*(d>0)))**2)
# Leave breaks for crossing vehicles at the haul road intersections.
crossings=np.array([-1010,-745,-598,-376,330,504,617])
slope*=smooth((np.min(abs(v[:,None]-crossings),axis=1)-5.9)/5.1)
hill=slope*smooth((spoil+.344)*1.81)
z[shoulder]+=hill*(.37+.137*field(u,v,.74)+.08*field(v,u,.37))
albedo[shoulder]*=1+hill*(.17+.24*field(v,u,.66))
del slope,hill,shoulder
# Blend compacted apron margins into windless dust without a circular colour cutoff.
for cx,cy,radius in [(38,85,18)]:
    radial=np.hypot(x-cx,y-cy)-radius
    arc=np.flatnonzero((radial>-1.05)&(radial<7.8))
    u,v=x[arc]-cx,y[arc]-cy
    a=np.arctan2(v,u)
    fine=field(v,u,.59)
    d=radial[arc]+.52*field(u,v,1.65)+.2*fine
    crust=smooth((5.14-d+.33*fine)/4.16)
    ridging=.42+.23*np.sin(a*47)+.11*np.sin(128*a+fine)
    albedo[arc]*=1+crust*(.195+.165*fine-.27*ridging)-.15*np.exp(-((d-.65)/.36)**2)
    z[arc]+=crust*(.009*fine+.023*np.exp(-((d-1.6)/.67)**2))*smooth(radial[arc]/.47)
north=np.flatnonzero((abs(x-79)<=120)&(abs(y-193.5)<=49.5))
z[north]*=.35
del lateral,station,route,vicinity

# Cut and fill only the ridge pads. The mesh remains continuous through the berm.
platforms=[]
for a,b,radius in [(-235,611,23),(-176,602,15),(-121,642,22),(-64,661,16)]:
    rho=np.hypot(x-a,y-b)
    level=np.median(z[rho<radius])
    band=np.flatnonzero(rho<radius+14.5)
    z[band]+=smooth((radius+14.5-rho[band])/14.5)*(level-z[band])
    albedo[band]*=1-.14*smooth((radius+2-rho[band])/3)
    platforms.append((a,b,float(level)))

# Maintain the surveyed slope of the slip road through the apron shoulder.
finish_lane=smooth((7.8-abs(ridge_side))/4.1)*smooth((y[slots]-555)/22)
z[slots]+=finish_lane*(target-z[slots])
# The tread is cut into the shared surface. Heels and toes vary with footfall.
ordered_y = np.argsort(y)
sorted_y = y[ordered_y]
# A heel plant, a rotating toe and a partial shuffle near the steps.
# Keep the sole profile and rib pitch fixed as the load shifts.
for step,(cx,cy,heading,side) in enumerate(heelprints):
    lo,hi=np.searchsorted(sorted_y,[cy-.34,cy+.34])
    around=ordered_y[lo:hi]
    hit=around[abs(x[around]-cx)<.31]
    dx,dy=x[hit]-cx,y[hit]-cy
    u=dx*math.cos(heading)-dy*math.sin(heading)
    v=dx*math.sin(heading)+dy*math.cos(heading)
    grain=field(x[hit],y[hit],.017)
    lump=field(y[hit],x[hit],.044)
    twist=side*(.23 if (step-len(older)) in (1,5,10,13,16) else .046)
    pivot=smooth((v+.128)/.27)
    yaw=twist*pivot
    toe=u-yaw*(v+.084)
    fore=v+yaw*u
    width=.091+.008*np.tanh(fore*19)-.009*np.exp(-((fore+.047)/.039)**2)
    edge=np.hypot(np.maximum(abs(toe)-width+.048,0),np.maximum(abs(fore)-.132,0))-.048
    edge+=.007*grain+.005*lump+.004*side*np.sign(toe)*np.exp(-((fore+.034)/.03)**2)
    bed=smooth((.008-edge)/.019)
    tread=smooth((.016-abs((fore+.02+toe*.025*side+.002*grain)%.039-.0195))/.011)
    vintage=step<len(older)
    foot_rng=old_rng if vintage else rng
    load=foot_rng.uniform(.013,.019)*(1+fore*foot_rng.uniform(-1.8,1.8))
    collapse=smooth((lump+.66*grain-.073)*2.1)
    pressure=np.clip(.87-.28*collapse+.29*side*toe/.09+.28*math.sin(step*2.3)*fore/.157,.28,1.27)
    rim=np.exp(-((edge-.015-.007*grain)/.018)**2)*(1+.56*grain+.36*lump)
    trail=np.hypot(np.maximum(abs(u)-width+.048,0),np.maximum(abs(v)-.132,0))-.048
    smear=smooth((.014-trail)/.038)*pivot*min(1,abs(twist)*5)
    # Dirt pushed outside the toe arc breaks up the last three ribs.
    lip=np.exp(-((edge-.027-.013*lump)/.034)**2)*pivot*smooth((toe*side+.047)/.113)
    tread*=1-.78*collapse-.22*smear
    if vintage:
        survivor=smooth(.468+.51*lump+.4*grain+.229*math.cos(step))
        rim*=survivor*.63
        bed*=survivor*.58
        smear*=.46
        lip*=.421
        tread*=.53
    z[hit]+=.009*rim+.013*lip*(1+grain)-.006*smear-bed*pressure*(load+.011*tread)
    albedo[hit]*=1+.126*rim-.123*smear-bed*pressure*(.21+.162*tread+.09*grain)
    worked[hit]=np.maximum(worked[hit],np.clip(.81*bed*pressure+.19*smear,0,1))
    ejected[hit]+=rim+1.6*lip
del ordered_y, sorted_y


def mineral_shader(name, stone):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (.118, .115, .111, 1)
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    nodes.clear()
    coord = nodes.new("ShaderNodeTexCoord")
    coord.location = (-950, 60)
    reflectance = nodes.new("ShaderNodeAttribute")
    reflectance.attribute_name = "reflectance"
    reflectance.location = (-920, 370)
    diffuse = nodes.new("ShaderNodeBsdfDiffuse")
    diffuse.location = (700, 180)
    diffuse.inputs["Roughness"].default_value = .58 if stone else .44
    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (940, 180)
    links.new(diffuse.outputs[0], out.inputs[0])
    previous = None
    for i, (freq, detail, height) in enumerate([
        (.084, 5.8, .53), (1.93, 4.6, .069), (13.2, 4.35, .013), (106., 2.55, .00125)
    ]):
        noise = nodes.new("ShaderNodeTexNoise")
        noise.location = (-670, 140-i*370)
        noise.inputs["Scale"].default_value = freq
        noise.inputs["Detail"].default_value = detail
        noise.inputs["Roughness"].default_value = .69
        noise.inputs["Distortion"].default_value = .19
        links.new(coord.outputs["Object"], noise.inputs["Vector"])
        bump = nodes.new("ShaderNodeBump")
        bump.location = (-425+i*232, -230-i*230)
        bump.inputs["Strength"].default_value = .68 if stone else (.63,.52,.352,.238)[i]
        bump.inputs["Distance"].default_value = height
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        if previous:
            links.new(previous, bump.inputs["Normal"])
        previous = bump.outputs["Normal"]
        if i == 0:
            grain = noise.outputs["Fac"]
        if i == 1:
            mix = nodes.new("ShaderNodeMath")
            mix.operation = "ADD"
            mix.location = (-410, 150)
            links.new(grain, mix.inputs[0])
            links.new(noise.outputs["Fac"], mix.inputs[1])
    if not stone:
        # Rotate local XY microfacets onto the actual mineral surface. Coarse
        # face normals, tread impressions and large crater walls are preserved.
        coords=nodes.new("ShaderNodeTexCoord")
        coords.location=(-2270,-758)
        shear=nodes.new("ShaderNodeTexNoise")
        shear.location=(-2010,-214)
        shear.inputs['Scale'].default_value=.26
        shear.inputs['Detail'].default_value=2
        links.new(coords.outputs['Object'],shear.inputs[0])
        point=nodes.new("ShaderNodeVectorMath")
        point.operation='MULTIPLY_ADD'
        point.location=(-1731,-439)
        links.new(shear.outputs['Color'],point.inputs[0])
        point.inputs[1].default_value=(.33,.36,0)
        links.new(coords.outputs['Object'],point.inputs[2])
        def capture(key,width,amplitude,y):
            level='2k' if key=='moon_01' else '1k'
            metres=nodes.new("ShaderNodeVectorMath")
            metres.location=(-1431,y)
            metres.operation="SCALE"
            metres.inputs["Scale"].default_value=1/width
            links.new(point.outputs[0],metres.inputs[0])
            images=[]
            for i,channel in enumerate(["nor_gl","diff"]):
                tile=nodes.new("ShaderNodeTexImage")
                tile.location=(-1173,y-i*347)
                tile.image=bpy.data.images.load(str(Path(__file__).parent/'maps'/f'{key}_{channel}_{level}.jpg'))
                tile.image.colorspace_settings.name='Non-Color'
                links.new(metres.outputs[0],tile.inputs[0])
                images.append(tile)
            delta=nodes.new('ShaderNodeVectorMath')
            delta.operation='MULTIPLY_ADD'
            delta.location=(-871,y)
            links.new(images[0].outputs[0],delta.inputs[0])
            delta.inputs[1].default_value=(amplitude*2,amplitude*2,0)
            delta.inputs[2].default_value=(-amplitude,-amplitude,0)
            mask=nodes.new("ShaderNodeMapRange")
            mask.location=(-863,y-287)
            base=.466 if level=='2k' else .494
            mask.inputs["From Min"].default_value=base-.045
            mask.inputs["From Max"].default_value=base+.045
            mask.inputs["To Min"].default_value=.749
            mask.inputs["To Max"].default_value=1.245
            links.new(images[1].outputs[0],mask.inputs[0])
            return delta.outputs[0],mask.outputs[0]
        field_normal,field_value=capture('moon_01',3.10,.621,-1362)
        dust_normal,dust_value=capture('moon_dusted_02',.40,.527,-2096)
        offsets=nodes.new("ShaderNodeVectorMath")
        offsets.operation='ADD'
        offsets.location=(-603,-1711)
        links.new(field_normal,offsets.inputs[0])
        links.new(dust_normal,offsets.inputs[1])
        proj=nodes.new('ShaderNodeVectorMath')
        proj.location=(-412,-1479)
        proj.operation='PROJECT'
        links.new(offsets.outputs[0],proj.inputs[0])
        links.new(previous,proj.inputs[1])
        lateral=nodes.new('ShaderNodeVectorMath')
        lateral.operation='SUBTRACT'
        lateral.location=(-124,-1663)
        links.new(offsets.outputs[0],lateral.inputs[0])
        links.new(proj.outputs[0],lateral.inputs[1])
        facets=nodes.new('ShaderNodeVectorMath')
        facets.operation='ADD'
        facets.location=(117,-1594)
        links.new(previous,facets.inputs[0])
        links.new(lateral.outputs[0],facets.inputs[1])
        unit=nodes.new("ShaderNodeVectorMath")
        unit.operation='NORMALIZE'
        unit.location=(357,-1549)
        links.new(facets.outputs[0],unit.inputs[0])
        previous=unit.outputs[0]
        for k,ratio in enumerate([field_value,dust_value]):
            modulate=nodes.new("ShaderNodeMath")
            modulate.location=(-212+k*217,-2015)
            modulate.operation="MULTIPLY"
            links.new(mix.outputs[0],modulate.inputs[0])
            links.new(ratio,modulate.inputs[1])
            mix=modulate


    if not stone:
        # Broken crust changes microfacet orientation. Foot pressure smooths
        # exposed tips, while torn edges retain their local granular normals.
        packed=nodes.new("ShaderNodeAttribute")
        packed.attribute_name="disturbance"
        packed.location=(396,-1008)
        slope=nodes.new("ShaderNodeMapRange")
        slope.location=(581,-1014)
        slope.inputs["To Min"].default_value=.47
        slope.inputs["To Max"].default_value=.262
        links.new(packed.outputs["Fac"],slope.inputs[0])
        links.new(slope.outputs[0],diffuse.inputs["Roughness"])
    links.new(previous, diffuse.inputs["Normal"])
    color = nodes.new("ShaderNodeMath")
    color.operation = "MULTIPLY"
    color.location = (-190, 290)
    links.new(reflectance.outputs["Fac"], color.inputs[0])
    links.new(mix.outputs[0], color.inputs[1])
    tint = nodes.new("ShaderNodeVectorMath")
    tint.operation = "SCALE"
    tint.location = (90, 270)
    tint.inputs[0].default_value = (1.015, .99, .947)
    # Rock fragments cast real shadows. Add a small regolith-only retroreflection
    # lobe for unresolved grain shadow hiding and coherent backscatter. The two
    # half-widths (9.1 and 1.8 deg) are illustrative, not a fitted Hapke inversion.
    tint.location=(300,500)
    if stone:
        links.new(color.outputs[0], tint.inputs["Scale"])
    else:
        incident=nodes.new("ShaderNodeNewGeometry")
        incident.location=(-1530,1020)
        dot=nodes.new('ShaderNodeVectorMath')
        dot.location=(-1340,1020)
        dot.operation='DOT_PRODUCT'
        links.new(incident.outputs['Incoming'],dot.inputs[0])
        dot.inputs[1].default_value=tuple(np.array([-.602,-.799,.36])/np.linalg.norm([-.602,-.799,.36]))
        phase=nodes.new("ShaderNodeMath")
        phase.operation="SUBTRACT"
        phase.inputs[0].default_value=1
        phase.location=(-1140,1040)
        links.new(dot.outputs['Value'],phase.inputs[1])
        terms=[]
        for i,(scale,gain) in enumerate([(79,.47),(2000,.24)]):
            denom=nodes.new("ShaderNodeMath")
            denom.operation="MULTIPLY_ADD"
            denom.location=(-930,1080-250*i)
            denom.inputs[1].default_value=scale
            denom.inputs[2].default_value=1
            links.new(phase.outputs[0],denom.inputs[0])
            term=nodes.new("ShaderNodeMath")
            term.operation="DIVIDE"
            term.location=(-735,1080-250*i)
            term.inputs[0].default_value=gain
            links.new(denom.outputs[0],term.inputs[1])
            terms.append(term.outputs[0])
        lobes=nodes.new("ShaderNodeMath")
        lobes.operation="ADD"
        lobes.location=(-505,902)
        links.new(terms[0],lobes.inputs[0])
        links.new(terms[1],lobes.inputs[1])
        reflected=nodes.new("ShaderNodeMath")
        reflected.operation="MULTIPLY_ADD"
        reflected.location=(70,700)
        links.new(lobes.outputs[0],reflected.inputs[0])
        links.new(color.outputs[0],reflected.inputs[1])
        links.new(color.outputs[0],reflected.inputs[2])
        # A bounded mixture of cosine and Lommel-Seeliger disk functions.
        # Cycles already accounts for the incidence cosine in diffuse lighting.
        # A small denominator floor bounds the approximation near the limb.
        def term(kind,a,b,x,y):
            op=nodes.new("ShaderNodeMath")
            op.location=(x,y)
            op.operation=kind
            for index,socket in enumerate([a,b]):
                if isinstance(socket,(float,int)):
                    op.inputs[index].default_value=socket
                else:
                    links.new(socket,op.inputs[index])
            return op.outputs[0]
        cosines=[]
        for i in range(2):
            view=nodes.new("ShaderNodeVectorMath")
            view.location=(-1520,1703+i*235)
            view.operation="DOT_PRODUCT"
            links.new(previous,view.inputs[0])
            if i==0:
                view.inputs[1].default_value=dot.inputs[1].default_value
            else:
                links.new(incident.outputs["Incoming"],view.inputs[1])
            cosines.append(term('MAXIMUM',view.outputs["Value"],0,-1292,1704+i*238))
        both=term('ADD',cosines[0],cosines[1],-1084,1719)
        denom=term('ADD',both,.119,-881,1731)
        disk=term('DIVIDE',.528,denom,-655,1756)
        factor=term('ADD',disk,.468,-445,1700)
        local=term('MULTIPLY',reflected.outputs[0],factor,-164,1578)
        # Relative phase curve near the visible green-orange transition.
        # M3 "not mare" empirical polynomial (Hicks et al., table 2, 580.76 nm)
        # sampled ONLY on its observed interval 24..90 degrees.  Cycles'
        # rough diffuse lobe already contributes a backscattering component.
        # Continue the end values softly outside the interval without fitting
        # them to the polynomial. The narrow opposition lobes are independent.
        phase_points=[(0,1.966),(10,1.792),(19,1.553)]
        for deg in (24,28,34,41,48,54,60,68,76,82,87,90):
            a=deg*.01
            f=.433+a*(-.951+a*(.548+a*(.515+a*(-.225+a*(-.575+a*.286)))))
            phase_points.append((deg,.55+.45*f/.11043))
        phase_points.extend([(99,.713),(114,.646),(137,.563),(160,.516),(180,.497)])
        ramp=nodes.new('ShaderNodeValToRGB')
        ramp.label='M3 | relative phase, 24–90 deg'
        ramp.location=(-736,1336)
        curve=ramp.color_ramp
        curve.elements.remove(curve.elements[1])
        for j,(theta,val) in enumerate(reversed(phase_points)):
            coord_phase=(1+math.cos(math.radians(theta)))*.5
            e=curve.elements.new(coord_phase) if j else curve.elements[0]
            e.color=(val*.5,val*.5,val*.5,1)
        toward=term('MULTIPLY',dot.outputs['Value'],.5,-1164,1352)
        links.new(term('ADD',toward,.5,-962,1351),ramp.inputs[0])
        # Keep non-solar bounce light neutral. Secondary diffuse rays do
        # not need the fitted solar viewing correction.
        path=nodes.new('ShaderNodeLightPath')
        path.location=(-161,1137)
        blend=nodes.new('ShaderNodeMixRGB')
        blend.location=(238,1221)
        blend.inputs[1].default_value=(.5,.5,.5,1)
        links.new(term('ADD',path.outputs['Is Camera Ray'],path.outputs['Is Glossy Ray'],38,1276),blend.inputs[0])
        links.new(ramp.outputs['Color'],blend.inputs[2])
        scale=term('MULTIPLY',blend.outputs[0],1.873,459,1200)
        local=term('MULTIPLY',local,scale,647,1366)
        # A non-directional deposit mask is registered to physical metres.
        # It modulates the local albedo rather than replacing the topography.
        patch=nodes.new("ShaderNodeTexImage")
        patch.location=(-732,2231)
        patch.image=bpy.data.images.load(str(Path(__file__).parent/'maps'/'SurfaceImperfections015_1K-JPG_Opacity.jpg'),check_existing=True)
        patch.image.colorspace_settings.name="Non-Color"
        metres=nodes.new("ShaderNodeVectorMath")
        metres.operation='SCALE'
        metres.location=(-1003,2213)
        metres.inputs['Scale'].default_value=.115
        links.new(coord.outputs['Object'],metres.inputs[0])
        links.new(metres.outputs[0],patch.inputs["Vector"])
        flecks=term('MULTIPLY',patch.outputs[0],.529,-393,2148)
        speckled=term('ADD',flecks,.854,-191,2128)
        # A restrained view-dependent change in the disturbed bed. This is
        # an artistic fit for one solar angle, not a calibrated soil model.
        grazing=term('MULTIPLY',cosines[1],.164,1110,1722)
        disturbed=term('SUBTRACT',grazing,.191,1316,1609)
        adjusted=term('MULTIPLY',packed.outputs['Fac'],disturbed,1496,1623)
        gain=term('ADD',adjusted,1.,1677,1634)
        shade=term('MULTIPLY',local,speckled,26,1488)
        links.new(term('MULTIPLY',shade,gain,1888,1636),tint.inputs["Scale"])



    links.new(tint.outputs[0], diffuse.inputs["Color"])
    return material


def create_mesh(name, coords, quads, triangles, values, shader, smooth_faces):
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(coords))
    mesh.vertices.foreach_set("co", np.ascontiguousarray(coords, dtype=np.float32).ravel())
    starts = np.r_[np.arange(len(quads))*4, len(quads)*4 + np.arange(len(triangles))*3]
    loops = np.r_[quads.ravel(), triangles.ravel()].astype(np.int32)
    mesh.loops.add(len(loops))
    mesh.loops.foreach_set("vertex_index", loops)
    mesh.polygons.add(len(starts))
    mesh.polygons.foreach_set("loop_start", starts.astype(np.int32))
    if smooth_faces:
        mesh.polygons.foreach_set("use_smooth", np.ones(len(starts), dtype=bool))
    mesh.update(calc_edges=True)
    attr = mesh.attributes.new("reflectance", "FLOAT", "POINT")
    attr.data.foreach_set("value", values.astype(np.float32))
    mesh.materials.append(shader)
    body = bpy.data.objects.new(name, mesh)
    collection.objects.link(body)
    return mesh


coords = np.column_stack((x, y, z))
surface = create_mesh("Lunar highlands | regolith • EVA routes", coords, quads, tris, albedo,
                      mineral_shader("Mature regolith | compacted tracks", False), True)
imprint=surface.attributes.new("disturbance","FLOAT","POINT")
imprint.data.foreach_set("value",worked)
del worked
bpy.context.scene["Ridge pads / XYZ"]=[v for p in platforms for v in p]
print("TERRAIN mesh", len(surface.edges), time.perf_counter()-started)


# Sample on the tessellation Blender actually draws, including the split quads.
terrain_faces = np.empty((len(surface.loop_triangles), 3), dtype=np.int32)
surface.loop_triangles.foreach_get("vertices", terrain_faces.ravel())
terrain_faces = terrain_faces[np.hypot(x[terrain_faces[:,0]], y[terrain_faces[:,0]]) < 1270]
area_xy = coords[terrain_faces[:,1], :2] - coords[terrain_faces[:,0], :2]
area_xz = coords[terrain_faces[:,2], :2] - coords[terrain_faces[:,0], :2]
area = abs(area_xy[:,0]*area_xz[:,1] - area_xy[:,1]*area_xz[:,0]) * .5
mx = x[terrain_faces].mean(axis=1)
my = y[terrain_faces].mean(axis=1)
range_from_base = np.hypot(mx, my)
beyond = distance[terrain_faces].mean(axis=1)
apron_mask=smooth((np.hypot(mx-38,my-85)-18.15)/1.4)
apron_mask*=smooth((np.maximum(abs(mx-79)-115,abs(my-190)-39))/4.)
apron_mask*=smooth(np.maximum(abs(mx-154.5)-134,abs(my+727)-126)/4.)
apron_mask*=smooth(np.maximum(abs(mx-101)-99,abs(my+437.5)-98)/4.)
structure_mask = smooth(np.maximum(abs(mx)-3.2, abs(my-21)-23)/2.7)
lane = abs(abs(mx+6)-1.1)
wheel_mask = np.where((my > -90) & (my < -12), smooth((lane-.225)/.095), 1)
scatter = (.58 + .42*field(mx, my, 4.7) + .32*field(my, mx, .84)).clip(.025)**2.1
sample_mask = smooth((staging_distance(mx, my)-.06)/.19)
weight = area * scatter * apron_mask * structure_mask * wheel_mask * sample_mask
weight[my>253]*=smooth((beyond[my>253]+.43)/1.82)
close_band = np.maximum(abs(mx+6) - 4, abs(my+34) - 30)
eva = np.maximum(abs(mx - np.interp(my, [47,55,73], [0,10,24])) - 3, abs(my - 60) - 13)
gate = np.hypot(mx+2.5, my+8)-4.6
fine_zone = np.minimum(close_band, np.minimum(gate, eva))
# Ejecta lies in local concentrations instead of a uniform scatter.
shoals = np.zeros(len(mx))
for cx,cy,spread in [
    (-13,-28,4.5),(-10,-47,3.5),(-23,-27,9.8),(2,-53,8),(-14,-71,5),
    (1.8,-16,2.8),(-14,-12,2.5),(7.5,-25,3.6),(-2.2,-34,3.3),
    (-3,53,4.3),(6.1,60,3.6),(24,48,9),(13.8,53.1,3),(32.5,61,5.8),
]:
    near = np.flatnonzero((abs(mx-cx)<spread*2) & (abs(my-cy)<spread*2))
    shoals[near] += np.exp(-1.6*((mx[near]-cx)**2+(my[near]-cy)**2)/spread**2)
natural = smooth((beyond-.24)/1.4)
bluff=smooth((range_from_base-376)/102)*smooth((926-range_from_base)/109)
for px,py,pz in platforms:
    bluff*=smooth((np.hypot(mx-px,my-py)-25)/7)
bluff*=smooth((field(mx,my,22)+.18)*2)*natural
groups = [
    (7400, smooth((1.5-fine_zone)/3), .006, .047),
    (2800, smooth(-gate/2), .0045, .024),
    (4100, smooth((110-range_from_base)/30), .024, .102),
    (3900, natural*(.09+shoals)*smooth((118-range_from_base)/35), .043, .30),
    (260, natural*(.031+shoals*shoals)*smooth((112-range_from_base)/30), .217, .99),
    (1600, smooth((beyond+2)/25)*smooth((270-range_from_base)/80), .081, .43),
    (1130, smooth((beyond-6)/42)*smooth((560-range_from_base)/80), .215, 1.88),
    (925, bluff, 1.06, 5.27),
]


def fractures(count, distribution, smallest, largest):
    probabilities = distribution * weight
    sample = rng.choice(len(probabilities), count, p=probabilities/probabilities.sum())
    basis = np.sort(rng.uniform(0, 1, (count,2)), axis=1)
    bary = np.column_stack((basis[:,0], basis[:,1]-basis[:,0], 1-basis[:,1]))
    base = np.einsum('ij,ijk->ik', bary, coords[terrain_faces[sample]])
    # Angular fragments, scaled and cut by two irregular fracture planes.
    phi = (1 + 5**.5) / 2
    seed = np.array([(-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
                     (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
                     (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)])
    faces = np.array([
        (0,11,5), (0,5,1), (0,1,7), (0,7,10), (0,10,11),
        (1,5,9), (5,11,4), (11,10,2), (10,7,6), (7,1,8),
        (3,9,4), (3,4,2), (3,2,6), (3,6,8), (3,8,9),
        (4,9,5), (2,4,11), (6,2,10), (8,6,7), (9,8,1)
    ], dtype=np.int32)
    if largest > .15:
        edges = np.sort(np.stack((faces, np.roll(faces,-1,axis=1)), axis=-1), axis=2)
        distinct, edge_id = np.unique(edges.reshape(-1,2), axis=0, return_inverse=True)
        a, b, c = faces.T
        ab, bc, ca = (edge_id.reshape(-1,3)+len(seed)).T
        seed = np.vstack((seed, seed[distinct].mean(axis=1)))
        faces = np.vstack((np.column_stack((a,ab,ca)), np.column_stack((b,bc,ab)),
                           np.column_stack((c,ca,bc)), np.column_stack((ab,bc,ca))))
    seed /= np.linalg.norm(seed, axis=1)[:,None]
    points = seed[None,:,:] * rng.uniform(.79,1.17,(count,len(seed),1))
    for cut in range(4):
        normal = rng.normal(size=(count,3))
        normal /= np.linalg.norm(normal, axis=1)[:,None]
        plane = rng.uniform(.42,.84,(count,1))
        excess = np.einsum('ijk,ik->ij', points, normal) - plane
        points -= normal[:,None,:] * np.maximum(0,excess)[:,:,None]
    radii = smallest + (largest-smallest) * rng.random((count,1))**3.0
    points[:,:,0] += points[:,:,2] * rng.uniform(-.45,.45,(count,1))
    points[:,:,1] *= rng.uniform(.44, .96, (count,1))
    points[:,:,2] *= rng.uniform(.35, .89, (count,1))
    points[:,:,2] += rng.uniform(-.16,.14,(count,1))
    theta = rng.uniform(0, math.tau, (count,1))
    c = np.cos(theta)
    s = np.sin(theta)
    px, py = points[:,:,0], points[:,:,1]
    points[:,:,0], points[:,:,1] = c*px - s*py, s*px + c*py
    points = base[:,None,:] + points * radii[:,:,None]
    indices = faces[None,:,:] + np.arange(count)[:,None,None]*len(seed)
    tone = rng.uniform(.053,.186,(count,1)) * rng.uniform(.81,1.16,(count,len(seed)))
    return points.reshape(-1,3), indices.reshape(-1,3), tone.ravel()


stone = mineral_shader("Impact breccia | angular clasts", True)
for label, group in zip(["Close gravel", "EVA apron chips", "Regolith clasts",
                         "Rubble fields", "Exposed fragments", "Excavated rim breccia", "Highland boulders", "Scarp foot talus"], groups):
    points, faces, tones = fractures(*group)
    create_mesh(label, points, np.empty((0,4)), faces, tones, stone, False)
# Place actual crumbs on the displaced surface, including the partial
# ridges inside the old wheel mask. Do not fill the newly exposed tread.
spoil=ejected[terrain_faces].mean(axis=1)
weight=area*spoil**1.6
for label,mask,count,largest in [
    ("Crumbled tyre shoulders",my<-14,2380,.021),
    ("Loose heel and toe spoil",my>=-14,715,.012)]:
    points,faces,tones=fractures(count,mask,.0026,largest)
    create_mesh(label,points,np.empty((0,4)),faces,tones,stone,False)
del spoil,ejected
# Mounds broken by the scraper, angular fines scattered over the messier
# outer edge and larger loose chips down the sides of the high-speed roads.
track=np.where(my<0,mx+84,mx-224)
corridor=(((my<-328)&(my>-1128))|((my>337)&(my<612)))&(abs(track)<18)
narrow=np.flatnonzero(corridor)
u,v=mx[narrow],my[narrow]
approach=np.zeros(len(area),dtype=np.float32)
d=abs(track[narrow])-5.5
pockets=smooth((.51+field(u,v,7.91)+.62*field(v,u,1.24))*.92)
approach[narrow]=pockets*(.18*np.exp(-((d-3.4)/4.3)**2)+np.exp(-(d/.992)**2))
weight=area*approach
for label,count,small,big in [("Grader tailings",5328,.029,.132),("Shoulder breakouts",1086,.103,.301)]:
    points,faces,tones=fractures(count,1.,small,big)
    create_mesh(label,points,np.empty((0,4)),faces,tones,stone,False)
# Several concentrated rockfalls rather than an even fringe of loose stones.
bars=np.zeros(len(area),dtype=np.float32)
for a,b,length,width in [(112,658,89,38),(47,743,81,36),(-49,707,74,23),
                         (349,-413,92,32),(-334,-731,107,42),(-296,-824,66,33),
                         (-276,-1086,97,64),(422,547,119,31),(413,411,99,44)]:
    ii=np.flatnonzero((abs(mx-a)<length*1.3)&(abs(my-b)<width*1.3))
    bars[ii]+=np.exp(-2.56*(((mx[ii]-a)/length)**2+((my[ii]-b)/width)**2))
weight=area*bars*natural*scatter
for label,count,small,big in [("Ejecta fans",2405,.097,1.16),("Talus blocks",449,.44,2.27)]:
    points,faces,tones=fractures(count,1.,small,big)
    create_mesh(label,points,np.empty((0,4)),faces,tones,stone,False)
del narrow,approach,bars
bpy.context.view_layer.update()
scarp["talus"](surface,stone,create_mesh)
print("TERRAIN complete", len(collection.objects), "meshes in", round(time.perf_counter()-started, 2), "s")






