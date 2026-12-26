"""Displaced crater walls, slumps and their block fields, in world metres."""
from functools import cache
from math import atan2, cos, sin, radians, pi
from pathlib import Path

import numpy as np


# Crown centre, downhill bearing from +X, runout, half-span and headwall throw.
SLIDES = [
    (842, -166, -154, 255, 127, 23), (749, -332, 151, 153, 59, 12),
    (903, -554, 139, 314, 161, 29), (722, -610, 164, 212, 91, 18),
    (604, -704, 133, 143, 53, 11), (561, -895, 179, 197, 91, 16),
    (644, -968, -125, 182, 84, 14), (929, 44, -169, 248, 109, 18),
    (871, 309, 174, 289, 131, 26), (784, 582, -152, 198, 87, 17),
    (1083, 694, 145, 302, 167, 23), (-976, 552, -33, 244, 128, 19),
    (-1101, 222, -7, 249, 95, 16), (-859, -225, 60, 188, 127, 17),
    (-736, -453, 29, 273, 124, 24), (-611, -624, 14, 206, 81, 14),
    (-604, -784, -25, 241, 136, 22), (-543, -963, -17, 179, 73, 13),
    (-447, -1436, 63, 277, 113, 18), (216, -1532, 101, 301, 154, 23),
    (466, -668, 148, 124, 67, 9), (449, -426, -136, 125, 54, 8),
    (557, 319, 168, 108, 48, 7),
]

# Centre, radius, freshness and main ejecta bearing. These first bowls
# already exist in terrain.relief. Leave their floors at the surveyed level.
APRONS = [
    (275, -545, 239, .75, -7), (428, 375, 155, .69, 33),
    (-375, 333, 102, .58, 144), (-899, 918, 158, .51, -101),
    (-276, -1431, 163, .78, 26), (-1210, 1440, 569, .43, -79),
]
# Older subdued outlines first. The smaller strikes excavate the earlier
# rims and drape them with their own lobes of fresh material.
IMPACTS = [
    (1272, -745, 241, .31, -28), (-1375, -509, 194, .39, 103),
    (-936, 369, 152, .35, 29), (789, -818, 128, .67, 159),
    (-698, -481, 98, .46, -28), (896, -204, 88, .48, 52),
    (1244, 430, 136, .53, 166), (-529, -823, 74, .56, -57),
    (538, -589, 69, .76, 65), (646, -332, 49, .67, 154),
    (554, 405, 48, .65, -12), (-839, 268, 54, .75, 15),
    (-1018, -282, 79, .82, -136), (676, -756, 41, .87, 154),
    (401, -767, 39, .74, -36), (712, 157, 38, .79, 133),
    (-621, -542, 33, .78, 81), (592, -563, 24, .91, -32),
    (631, -720, 19, .65, 135), (596, -701, 13, .56, -152),
    (616, 385, 22, .78, 44), (-490, -891, 27, .81, 46),
]


# Detached massifs behind the occupied basin. The strikes below cut
# into specific wall segments; younger secondaries breach the old rims.
HEADWALLS = [
    (-3580, 1370, -71, 690, 264, 95), (-2825, 1332, -66, 703, 304, 111),
    (-2300, 1427, -48, 639, 217, 82), (-1755, 1775, -32, 608, 216, 66),
    (-1512, 2214, -48, 574, 187, 62), (-987, 3019, -37, 537, 176, 54),
    (-1316, 2722, -26, 805, 298, 78), (-2371, 4871, -87, 1034, 367, 94),
    (516, 3124, -113, 902, 330, 68), (1470, 3248, -125, 845, 236, 79),
    (2083, 3950, -103, 1362, 488, 141), (3041, 4098, -127, 1271, 499, 156),
    (3623, 3334, -135, 1158, 351, 135), (4680, 3436, -147, 1544, 544, 174),
    (3895, 2386, -136, 913, 287, 102), (3047, 1748, -117, 779, 308, 79),
]
OUTER_BOWLS = [
    (-3485, 1430, 318, .42, -49), (-2397, 1356, 189, .43, -93),
    (-1207, 2788, 253, .38, -44), (-1336, 4894, 402, .46, 153),
    (803, 2663, 241, .53, -68), (3106, 3491, 460, .57, -119),
    (4326, 3424, 373, .46, -174), (2282, 2274, 286, .69, -114),
    (-3222, 1190, 145, .74, -36), (-2164, 1518, 103, .69, -59),
    (-865, 2843, 116, .73, 106), (979, 2517, 97, .84, 169),
    (3470, 3217, 171, .82, -137), (4750, 3278, 138, .77, 12),
    (2479, 2073, 97, .76, 53), (3019, 1647, 157, .73, 37),
    (-3071, 1103, 63, .78, -28), (-2944, 1049, 47, .66, -19),
    (-2866, 1039, 39, .69, -52), (-2806, 996, 29, .46, -55),
    (3322, 3071, 84, .67, -94), (3234, 2953, 67, .56, -101),
    (3176, 2825, 53, .62, -86), (3148, 2754, 47, .74, -134),
    (3088, 2727, 24, .67, -108), (-3766, 1388, 74, .62, 43),
    (-2471, 1322, 61, .74, -34), (-1193, 2127, 107, .76, -54),
    (-1110, 2026, 49, .68, -86), (-1085, 1947, 32, .52, 41),
    (2873, 3643, 123, .53, 39), (3054, 3508, 72, .77, -52),
    (3109, 3440, 37, .73, -85), (2068, 2202, 63, .74, 55),
]

# Finite exposures in the basin wall, measured in terrain coordinates:
# centre XYZ, length and breadth radii, dip along X/Y, broken thickness.
BEDS = [
    (-3410, 1147, 311, 623, 323, -.19, .07, 58),
    (-2990, 1010, 165, 588, 288, .095, -.065, 41),
    (-2616, 1268, 423, 570, 297, .105, .04, 66),
    (-2190, 1186, 304, 459, 266, -.207, .12, 53),
    (-1977, 1504, 473, 530, 391, .125, -.096, 41),
    (-1264, 2475, 366, 403, 568, -.074, .107, 55),
    (-1360, 1892, 218, 412, 325, .164, -.051, 51),
    (-921, 2652, 237, 302, 445, -.103, .104, 46),
    (1184, 2937, 387, 704, 510, -.18, .056, 61),
    (1829, 3714, 644, 930, 606, .092, .069, 83),
    (2213, 2777, 366, 823, 518, -.062, -.018, 80),
    (2790, 3868, 779, 1065, 721, -.086, .052, 75),
    (3453, 2963, 591, 1162, 730, -.148, -.026, 112),
    (4277, 3421, 731, 970, 730, -.076, -.031, 98),
    (2677, 1857, 317, 916, 581, -.134, -.072, 67),
]


def clearance(x, y):
    # The industrial yards, access roads, ridge pads and telescope footings.
    gap = np.full_like(x, np.inf)
    for xmin, xmax, ymin, ymax in [
        (-440, 433, -300, 258), (-238, 93, -1165, -255),
        (0, 288, -935, -334), (-306, 375, 148, 705),
        (-87, 275, 637, 848), (360, 620, -132, 245), (-640, -440, 0, 245),
    ]:
        outside = np.maximum(np.maximum(xmin-x, x-xmax), np.maximum(ymin-y, y-ymax))
        gap = np.minimum(gap, outside)
    return gap


def residual(name, radius):
    # Subtract the broad slope of a measured wall so its channels, spurs
    # and regolith aprons can run across an existing regional divide.
    with np.load(Path(__file__).with_name(name+'.npz')) as scan:
        if name == 'tycho':
            dem = scan['height_dm'].astype('f4')*.1
        else:
            dem = np.cumsum(scan['d'], axis=1, dtype='f4')*.25
    width = 2*radius+1
    mean = dem
    for _ in range(2):
        sums = np.pad(mean, ((radius+1, radius), (0, 0)), mode='edge')
        np.cumsum(sums, axis=0, out=sums)
        mean = ((sums[width:] - sums[:-width]) / width).T
    dem -= mean
    return dem


def wall_sample(dem, sx, sy):
    i, j = sx.astype('i4'), sy.astype('i4')
    s, t = sx-i, sy-j
    return ((1-t)*((1-s)*dem[j, i] + s*dem[j, i+1])
            + t*((1-s)*dem[j+1, i] + s*dem[j+1, i+1]))


def highlands(x, y, z, albedo, smooth):
    # The western shoulder takes a narrow Tycho spur. North of the
    # relay the cratered valley floor grades into Taurus-Littrow slopes.
    for name, radius, cx, cy, col, row, angle, scale, gain, bounds in [
        ('tycho', 83, -2420, 1260, 1120, 422, -19, 2.77, .385, (-4610, -1120, 244, 2590)),
        ('taurus', 89, 2640, 3260, 1280, 826, -8, 3.17, .605, (-860, 5950, 1170, 5180)),
        # Traverse the other faces of the basin with different measured
        # cross sections. Vary the strike and length of the depositional fans.
        ('aristarchus',63,-807,3043,918,536,23,2.91,.393,(-2970,752,1478,4524)),
        ('taurus',54,-1402,-2257,792,443,-48,2.76,.31,(-2870,110,-3630,-1288)),
        ('tycho',68,1127,-1020,681,504,41,1.82,.329,(556,2470,-1860,-212)),
    ]:
        dem = residual(name, radius)
        a, b = cos(radians(angle))/scale, sin(radians(angle))/scale
        xmin, xmax, ymin, ymax = bounds
        region = np.flatnonzero((x>xmin) & (x<xmax) & (y>ymin) & (y<ymax) & (z>23))
        for start in range(0, len(region), 75000):
            part = region[start:start+75000]
            u, v = x[part], y[part]
            sx = col + a*(u-cx) - b*(v-cy)
            sy = row - b*(u-cx) - a*(v-cy)
            edge = np.minimum.reduce([sx, sy, dem.shape[1]-1-sx, dem.shape[0]-1-sy])
            keep = np.flatnonzero(edge>14)
            ii = part[keep]
            skirt = np.minimum.reduce([u-xmin, xmax-u, v-ymin, ymax-v])
            blend = smooth(skirt[keep]/342)*smooth((edge[keep]-14)/79)*smooth((z[ii]-23)/107)
            relief = wall_sample(dem, sx[keep], sy[keep])
            i, j = sx[keep].astype('i4'), sy[keep].astype('i4')
            lip = relief-.25*(dem[j, i+12]+dem[j, i-12]+dem[j+12, i]+dem[j-12, i])
            ledge = np.tanh(lip*gain*.27)
            rock = smooth((abs(gain*relief)-5)/31)
            # Use the measured channels in broken rock. In intervening
            # scree, replace isolated maxima by a broad, softer fall line.
            talus=smooth((-.08*relief+.48*ledge+.6)*.58)
            z[ii] += blend*(gain*relief+(2.81+4.16*rock)*(1-.51*talus)*ledge)
            albedo[ii] += blend*(.46*(.103-albedo[ii]) + .019*ledge - .016*np.tanh(gain*relief/31))
        del dem


def erode(x, y, z, albedo, distance, field, smooth):
    highlands(x, y, z, albedo, smooth)
    dem = residual('aristarchus', 45)

    # The transition triangles are appended after the sorted lattice.
    # Re-index the active terrain once so each cut works on its own XY patch.
    selected = np.flatnonzero((x > -4750) & (x < 6100) & (y < 5380) & (y > -2020) & (distance > 8))
    selected = selected[np.argsort(x[selected], kind='stable')]
    east = x[selected]
    weight = np.empty(len(selected), dtype='f4')
    for start in range(0, len(selected), 80000):
        chunk = slice(start, start + 80000)
        ii = selected[chunk]
        u, v = east[chunk], y[ii]
        near = np.minimum(np.minimum(2600-abs(u), 2710-v), v+2020)
        far = np.minimum.reduce([u+4750, 6100-u, v-130, 5380-v, np.maximum(-u-1040, v-905)])
        clear = smooth(np.minimum(clearance(u, v)-7, distance[ii]-8) / 42)
        weight[chunk] = clear*smooth(np.maximum(near/167, far/223))
        if not np.any(near > 0):
            continue
        # Two separate, non-tiled wall sections. Align the measured strike
        # with the local crest and blend back into mobile fines at its foot.
        for cx, cy, row, col, angle, scale in [
            (700, -510, 807, 1510, 138, 1.28), (-683, -433, 363, 508, -60, 1.72)
        ]:
            a, b = cos(radians(angle))/scale, sin(radians(angle))/scale
            sx = col + a*(u-cx) - b*(v-cy)
            sy = row + b*(u-cx) + a*(v-cy)
            edge = np.minimum.reduce([sx, sy, dem.shape[1]-1-sx, dem.shape[0]-1-sy])
            keep = np.flatnonzero((edge > 0) & (u*cx > 0) & (near > 0) & (weight[chunk] > 0) & (z[ii] > 4))
            idx = ii[keep]
            relief = wall_sample(dem, sx[keep], sy[keep])
            cover = (clear[keep]*smooth(near[keep]/167)).astype('f4')
            cover = cover*smooth(edge[keep]/124)*smooth(abs(x[idx])/240)
            cover *= smooth((z[idx]-4)/37)
            exposure = smooth((relief-2.6)/6.9)
            # Tilted beds crop out only where the regolith is thin. A dark
            # lens runs below the resistant cap and pinches out along strike.
            joint = field(x[idx], y[idx], 73)
            slip = field(y[idx], x[idx], 18)
            datum = z[idx] - .052*(x[idx]-cx) + .043*(y[idx]-cy)
            datum += 7.4*joint + 1.85*slip + .22*relief
            outcrop = smooth((joint+.54*slip+.33)/.85)
            bed = np.interp(datum, [14, 29, 33, 39, 53, 67, 72, 78, 95, 111, 115, 121],
                            [0, -.18, -.29, .08, 0, -.21, -.38, .12, 0, -.23, -.34, 0])
            z[idx] += cover*(.39*relief + 2.3*exposure + 4.9*outcrop*bed)
            albedo[idx] *= 1 + cover*(.092*np.tanh(relief*.19)-.045+outcrop*bed)
    del dem

    def patch(cx, cy, radius):
        lo, hi = np.searchsorted(east, [cx-radius, cx+radius])
        hit = np.flatnonzero((abs(y[selected[lo:hi]]-cy) < radius) & (weight[lo:hi] > 0)) + lo
        return selected[hit], weight[hit]

    for cx, cy, bearing, run, span, throw in SLIDES + HEADWALLS:
        angle = radians(bearing)
        radius = np.hypot(.74*run, 1.32*span)
        ii, mask = patch(cx+.42*run*cos(angle), cy+.42*run*sin(angle), radius)
        dx, dy = x[ii]-cx, y[ii]-cy
        down = (cos(angle)*dx + sin(angle)*dy)/run
        side = (cos(angle)*dy - sin(angle)*dx)/span
        active = (down > -.3) & (down < 1.1) & (abs(side) < 1.32)
        ii, mask, down, side = ii[active], mask[active], down[active], side[active]
        joint = field(x[ii], y[ii], .29*span)
        chip = field(y[ii], x[ii], .084*span)
        side += .079*joint + .041*chip
        along = down - .22*side**2 + .047*joint + .016*chip
        face = smooth((1.1-abs(side))/.41)
        failure = smooth((along+.026)/.084) * smooth((.49-along)/.405)
        # A coherent bench rotated below the lip. Loose material spreads
        # into a broader tongue with a short, broken toe farther downslope.
        slab = np.maximum(0, 1 - abs(along-.172-.042*joint)*8.2)
        crest = np.maximum(0, 1 - abs(along+.043)*6.6)
        fan = smooth((down-.192)/.36) * smooth((1.03-down-.13*side**2+.055*joint)/.19)
        fan *= smooth((.46+.66*down-abs(side))/.39)
        recess = smooth((.23-joint-.46*chip)/.72)
        cut = face*(.26*crest - (.52+.29*recess)*failure + .31*slab)
        z[ii] += mask*throw*(cut*(.94+.15*joint+.08*chip) + fan*(.204+.053*chip))
        albedo[ii] *= 1 + mask*(face*(.11*crest-.27*failure+.19*slab) + fan*(.14*chip-.12))

    # Jointing offsets the bed and interrupts its outcrop. A harder bench
    # leaves a short steep face and a longer fall of broken pale scree.
    for cx, cy, datum, extent, span, dip_x, dip_y, thickness in BEDS:
        ii, mask = patch(cx, cy, 1.18*max(extent, span))
        dx, dy = x[ii]-cx, y[ii]-cy
        joints = field(x[ii], y[ii], thickness*1.52)
        veins = field(x[ii]*1.24, y[ii]*.71, thickness*.42)
        lens = (dx/extent)**2 + (dy/span)**2
        exposed = mask*smooth((1.05-lens+.19*joints)/.51)
        exposed *= smooth((.59+joints+.24*veins)/.82)
        bed = (z[ii]-datum-dx*dip_x-dy*dip_y)/thickness
        bed += .35*joints + .148*veins + .23*np.tanh(8*joints)
        step = np.interp(bed, [-1.6, -.22, .118, .54, 1.68], [0, -.23, .41, .29, 0])
        z[ii] += exposed*thickness*step
        tone = np.interp(bed, [-1.47, -.68, -.24, .171, .279, .69, 1.45], [0, .22, -.35, -.49, .18, .07, 0])
        albedo[ii] *= 1 + exposed*tone

    for crater in APRONS + IMPACTS + OUTER_BOWLS:
        cx, cy, radius, fresh, bearing = crater
        distant = crater in OUTER_BOWLS
        oblique = distant and radius < 118
        ii, mask = patch(cx, cy, (3.05 if oblique else 2.45)*radius)
        dx, dy = (x[ii]-cx)/radius, (y[ii]-cy)/radius
        angle = np.arctan2(dy, dx) - radians(bearing)
        if oblique:
            axis = radians(bearing)
            stretch = .23*(dx*cos(axis)+dy*sin(axis))
            dx -= stretch*cos(axis)
            dy -= stretch*sin(axis)
        broken = field(dx+cx*.013, dy, .34) + .58*field(dy, dx+cy*.021, .127)
        dist = np.hypot(dx, dy)*(1+.029*broken+.023*np.sin(3*angle+cx))
        breach = smooth((.71-np.cos(angle+.36)-.37*broken)/.95)
        lip = np.exp(-((dist-1.01)/(.339-.201*fresh))**2)*(.31+.69*breach)
        bank = np.exp(-((dist-.751+.041*broken)/.161)**2)
        if crater not in APRONS:
            # Fresh impacts erase more of the older relief. Partial levelling
            # retains the regional slope where the bowl cuts a steep ridge.
            cavity = smooth((1.39-dist)/.54)
            if np.any(cavity):
                fill = mask*cavity
                plane = np.column_stack([np.ones_like(dx), dx, dy])
                weighted = fill[:, None]*plane
                level, tilt_x, tilt_y = np.linalg.lstsq(weighted, z[ii]*fill, rcond=None)[0]
                lean = (tilt_x*dx + tilt_y*dy)*smooth((dist-.18)/.96)
                datum = level + lean
                buried = np.clip(datum-z[ii], -.28*radius, .28*radius)
                depth = (.073+.247*fresh)*np.minimum(1, 1.13*np.maximum(0, 1-dist**2)**1.21)
                # Broad, old depressions retain the pre-impact massif's
                # longer relief. Only small recent bowls are fully resurfaced.
                cover = .62 if distant and radius > 180 else 1.
                z[ii] += cover*fill*(.34+.58*fresh)*buried - mask*radius*depth
                albedo[ii] += cover*fill*(.48+.36*fresh)*(.092+.019*broken-albedo[ii])
        else:
            lip *= .51
        # One oblique sector of thick ejecta, split into discontinuous rays.
        sector = smooth((np.cos(angle)-.38+.24*broken)/.61)
        streak = field(np.cos(angle)+cx*.007, np.sin(angle)+dist*.041, .113)
        spray = sector*smooth((streak+.33*broken+.21)/.61)
        skirt = smooth((dist-.91)/.29)*smooth((2.13+.16*broken-dist)/.79)
        ejecta = skirt*(.014+.034*spray+.011*broken)
        wall = bank*np.clip(broken+.34, -.65, 1)*(.034-.013*fresh)
        z[ii] += mask*radius*fresh*(wall + lip*(.076+.024*broken) + ejecta)
        if distant:
            # Discontinuous slumps interrupt the interior wall. The thicker
            # ejecta lobes alternate with patches of exposed impact melt.
            swing = field(np.cos(angle)+cy*.019, np.sin(angle), .46)
            sector = smooth((swing+.32)/.69)
            fault = dist-.817+.056*broken+.055*swing
            shelf = np.interp(fault, [-.33, -.046, .018, .112, .185], [0, -.026, .023, .014, 0])
            z[ii] += mask*radius*fresh*sector*shelf
            glass = smooth((broken+.66)/1.08)
            drape = .63*lip - .43*bank*glass - .084*smooth((.91-dist)/.44)
            drape += skirt*(.715*spray+.176*broken-.108)
            albedo[ii] *= 1 + mask*fresh*drape
        else:
            albedo[ii] *= 1 + mask*fresh*(.25*lip+3.17*wall+skirt*(.32*spray+.11*broken-.067))


@cache
def clast_templates(sides, bands):
    # Average each Apollo scan in angular sectors. A shared ring
    # topology keeps the measured outlines and local reflectance compact.
    angles = np.arange(sides)*(2*pi/sides)
    latitude = np.linspace(-pi/2, pi/2, bands+2)[1:-1, None]
    rings = angles + (np.arange(bands)[:, None] % 2)*(pi/sides)
    levels = np.broadcast_to(np.sin(latitude), rings.shape)
    rays = np.stack([np.cos(rings)*np.cos(latitude), np.sin(rings)*np.cos(latitude), levels], axis=2)
    rays = rays.reshape(-1, 3)
    rays = np.vstack([rays, [0, 0, -1], [0, 0, 1]]).astype('f4')
    templates = []
    for sample, tone in [('60639-0', .122), ('67016-2', .155), ('70017-8', .083), ('78236-0', .112)]:
        scan = np.load(Path(__file__).parent/'rocks'/(sample+'.npz'))
        points = scan['points'][:, [2, 0, 1]]
        points -= points.mean(axis=0)
        points /= np.max(abs(points), axis=0)
        sector = (points @ rays.T).argmax(axis=1)
        count = np.bincount(sector)
        averages = [np.bincount(sector, weights=q)/count for q in (*points.T, scan['shade']*tone/150)]
        templates.append(np.column_stack(averages))
    faces = []
    for i in range(sides):
        j = (i+1) % sides
        for k in range(bands-1):
            a, b = i+k*sides, j+k*sides
            c, d = a+sides, b+sides
            if k % 2:
                faces.extend([(a, b, d), (a, d, c)])
            else:
                faces.extend([(a, b, c), (b, d, c)])
        top = (bands-1)*sides
        faces.extend([(bands*sides, j, i), (bands*sides+1, i+top, j+top)])
    return np.array(templates), np.array(faces, dtype='i4')


def talus(surface, stone, create_mesh):
    import bpy
    ground = bpy.data.objects[surface.name]
    rng = np.random.default_rng(120763)
    ledges, fragments = [], []
    for cx, cy, bearing, run, span, throw in SLIDES:
        angle = radians(bearing)
        a, b = cos(angle), sin(angle)
        for station in rng.uniform(-.86, .86, rng.integers(4, 8)):
            # The joints fracture across the slope. Where one gives way,
            # a narrow train of loose blocks follows the downhill vector.
            step = (.22*station**2-.036)*run
            head_x = cx + a*step - b*station*span
            head_y = cy + b*step + a*station*span
            strike = angle + pi/2 + rng.uniform(-.42, .32)
            for _ in range(rng.integers(3, 7)):
                along, across = rng.normal(0, [.24*throw, .71*throw])
                size = throw*rng.uniform(.21, .67)
                ledges.append((head_x+a*along-b*across, head_y+b*along+a*across,
                               strike+rng.uniform(-.24, .27), size, size*rng.uniform(.28, .63),
                               size*rng.uniform(.35, .78)))
            drift = rng.uniform(-.43, .47)
            count = int(rng.uniform(26, 76)*(.67+.023*throw))
            for t in .04 + 1.25*rng.beta(1.29, 1.76, count):
                fall = t*run
                scatter = span*(drift*t + rng.normal(0, .032+.161*t))
                size = .18 + throw*(.194+.067*t)*rng.random()**3.75
                fragments.append((head_x+a*fall-b*scatter, head_y+b*fall+a*scatter,
                                  strike+rng.normal(0, .76), size, size*rng.uniform(.41, .94),
                                  size*rng.uniform(.27, .87)))

    for cx, cy, radius, fresh, bearing in APRONS + IMPACTS:
        for offset in rng.uniform(-.79, .78, 4):
            for t in rng.random(int(22+29*fresh)):
                heading = radians(bearing) + offset + rng.normal(0, .044+.031*t)
                run = radius*(1.005+.97*t**1.82)
                size = .18 + min(5., radius*.056)*rng.random()**3.1*(1-.61*t)
                fragments.append((cx+run*cos(heading), cy+run*sin(heading), heading+rng.normal(0, .67),
                                  size, size*rng.uniform(.44, .91), size*rng.uniform(.32, .93)))

    def bed(x, y):
        hit, point, _, _ = ground.ray_cast((x, y, 1800), (0, 0, -1))
        assert hit
        return point.z

    # New summit placements leave the occupied basin's clasts unchanged.
    # The exposed beds emerge at different elevations around each summit.
    # Use the final triangle normal to align neighbouring detached plates.
    remote = np.random.default_rng(49627)
    outcrops, ejecta = [], []
    spalls = np.random.default_rng(49628)
    for cx, cy, datum, extent, span, dip_x, dip_y, thickness in BEDS:
        count = 0
        for dx, dy in remote.uniform(-.9, .9, (78, 2))*[extent, span]:
            px, py = cx+dx, cy+dy
            hit, point, normal, _ = ground.ray_cast((px, py, 1800), (0, 0, -1))
            assert hit
            offset = point.z-datum-dx*dip_x-dy*dip_y
            if abs(offset) > .84*thickness or normal.z > .936:
                continue
            strike = atan2(normal.x, -normal.y)
            for _ in range(remote.integers(4, 10)):
                ds, dt = remote.normal(0, [.62*thickness, .23*thickness])
                size = thickness*remote.uniform(.092, .39)
                outcrops.append((px+cos(strike)*ds-sin(strike)*dt, py+sin(strike)*ds+cos(strike)*dt,
                                 strike+remote.uniform(-.28, .31), size, size*remote.uniform(.36, .72),
                                 size*remote.uniform(.41, .85)))
            for t in spalls.uniform(.09, 2.46, 13):
                drift = spalls.normal(0, (.31+.14*t)*thickness)
                size = thickness*(.032+.115*spalls.random()**3)
                fall = t*thickness
                ejecta.append((px+sin(strike)*fall+cos(strike)*drift, py-cos(strike)*fall+sin(strike)*drift,
                               strike+spalls.normal(0, .74), size, size*spalls.uniform(.39, .9),
                               size*spalls.uniform(.36, .85)))
            count += 1
            if count == 11:
                break

    for cx, cy, radius, fresh, bearing in OUTER_BOWLS:
        if radius < 90:
            continue
        for offset in remote.uniform(-.94, .92, 3):
            for t in remote.random(27):
                angle = radians(bearing)+offset+remote.normal(0, .051+.059*t)
                reach = radius*(.97+.78*t*t)
                size = 1.43 + min(21, .069*radius)*remote.random()**2.65*(1-.54*t)
                ejecta.append((cx+reach*cos(angle), cy+reach*sin(angle), angle+remote.normal(0, .91),
                               size, size*remote.uniform(.39, .92), size*remote.uniform(.27, .78)))

    fragments = np.asarray(fragments)
    blocks = fragments[:, 3] > 2.55
    for name, sites, sides, bands in [
        ('Crown fractures / exposed beds', ledges, 11, 5),
        ('Detached slabs / boulder trains', fragments[blocks], 8, 5),
        ('Rockfall tongues / radial ejecta', fragments[~blocks], 5, 3),
        ('Upland scarps / detached beds', outcrops, 8, 5),
        ('Secondary impact / broken lobes', ejecta, 5, 3),
    ]:
        poses = np.asarray(sites)
        x, y = poses[:, :2].T
        # geology.py will later displace the far northern wall.
        radius = 2*poses[:, 3]
        keep = clearance(x, y) > 12+radius
        if sites is outcrops or sites is ejecta:
            keep &= (abs(x)-radius > 1971) | (y-radius > 2521) | (y+radius < 856)
            for cx, cy, size, _, _ in OUTER_BOWLS:
                keep &= (x-cx)**2 + (y-cy)**2 > (.83*size)**2
        else:
            keep &= y+radius < 856
        for cx, cy, radius, _, _ in IMPACTS:
            keep &= (x-cx)**2 + (y-cy)**2 > (.84*radius)**2
        x, y, angle, length, width, height = poses[keep].T
        templates, faces = clast_templates(sides, bands)
        chips = templates[rng.integers(0, len(templates), len(x))]
        vertices = chips[:, :, :3]
        vertices *= rng.uniform(.949, 1.051, (len(x), vertices.shape[1], 1))
        # Tabular outcrops share a cleavage plane. Fallen fragments tumble.
        if sites is ledges or sites is outcrops:
            tilt = (.19*np.sin(angle) + rng.uniform(-.15, .15, len(x)))[:, None]
            plane = rng.uniform(.46, .83, (len(x), 1)) + tilt*vertices[:, :, 0] + .09*vertices[:, :, 1]
            vertices[:, :, 2] = np.minimum(vertices[:, :, 2], plane)
        else:
            tumble = rng.integers(0, 3, len(x))
            for axis in (1, 2):
                vertices[tumble == axis] = np.roll(vertices[tumble == axis], axis, axis=2)
            spin = rng.uniform(-pi, pi, (len(x), 1))
            v, w = vertices[:, :, 1].copy(), vertices[:, :, 2].copy()
            vertices[:, :, 1] = np.cos(spin)*v - np.sin(spin)*w
            vertices[:, :, 2] = np.sin(spin)*v + np.cos(spin)*w
        u, v = vertices[:, :, 0]*length[:, None], vertices[:, :, 1]*width[:, None]
        a, b = np.cos(angle)[:, None], np.sin(angle)[:, None]
        vertices[:, :, 0] = x[:, None] + a*u - b*v
        vertices[:, :, 1] = y[:, None] + b*u + a*v
        floor = np.fromiter((bed(px, py) for px, py in zip(x, y)), dtype=float)
        vertices[:, :, 2] += rng.uniform(-.068, .33, (len(x), 1))
        vertices[:, :, 2] *= height[:, None]
        vertices[:, :, 2] += floor[:, None]
        if sites is ledges or sites is outcrops:
            for slab, thickness in zip(vertices, height):
                for p in slab[:sides]:
                    p[2] = min(p[2], bed(*p[:2])-.18*thickness)
        tone = chips[:, :, 3]*rng.uniform(.67, 1.07, (len(x), 1))
        offsets = np.arange(len(x), dtype='i4')*vertices.shape[1]
        triangles = faces[None] + offsets[:, None, None]
        create_mesh(name, vertices.reshape(-1, 3), np.empty((0, 4), dtype='i4'),
                    triangles.reshape(-1, 3), tone.ravel(), stone, False)

