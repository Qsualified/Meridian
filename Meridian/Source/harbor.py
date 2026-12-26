"""Southern freight port, in metres. Executed after vehicles.py and port.py."""
import numpy as np

rng = random.Random(317982)
noise_rng = np.random.default_rng(52076)
floor_z = .18
charred = finish("Kiln joint / glassy fines", (.033, .031, .029), .08, .71, .21)
sulphur = finish("Hoist enamel / ochre", (.449, .221, .039), .23, .53, .67)
strap = finish("Black aramid / woven edge", (.041, .037, .03), .035, .68, .31)
kapton = finish("Gold MLI / exposed face", (.771, .353, .076), .929, .236, .346, foil=True)
amber_curve = next(node.color_ramp for node in kapton.node_tree.nodes if node.type == 'VALTORGB')
amber_curve.elements[0].color = (.218, .065, .008, 1)
amber_curve.elements[1].color = (.757, .409, .079, 1)
aged = finish("Worn ceramic skins", (.367, .349, .301), .196, .602, .823)
navy = finish("Slate machinery enamel", (.046, .064, .078), .221, .563, .539)
seal = finish("Copper textile seal", (.248, .117, .043), .458, .473, .642)
brushed = finish("Stainless retaining band", (.493, .479, .424), .83, .286, .39)
clast = finish("Broken anorthosite", (.179, .169, .153), .018, .86, .48)

# Share the angular bins of the four archived specimens with the terrain.
# Preserve the landing marks and each original clast's sampling location.
import runpy
specimen_profiles,cap_faces=runpy.run_path(str(Path(__file__).with_name('scarp.py')))['clast_templates'](8,5)
cap_faces=cap_faces.tolist()
cap_rng=np.random.default_rng(241376)

def fractured_capstone(part,point,radius,height,aspect,bearing,material):
    stock=specimen_profiles[cap_rng.integers(len(specimen_profiles)),:,:3].copy()
    stock=np.roll(stock,int(cap_rng.integers(3)),axis=1)
    stock*=cap_rng.uniform(.912,1.084,(len(stock),1))
    # A worn cleavage plane cuts obliquely through only part of a stone.
    strike=cap_rng.uniform(-.38,.41)
    plane=cap_rng.uniform(.38,.88)+strike*stock[:,0]-.23*stock[:,1]
    stock[:,2]=np.minimum(stock[:,2],plane)
    stock[:,0]*=radius*.594
    stock[:,1]*=radius*aspect*.571
    stock[:,2]*=height*cap_rng.uniform(.48,.72)
    stock[:,2]-=np.quantile(stock[:,2],cap_rng.uniform(.317,.559))
    a,b=cos(bearing),sin(bearing)
    stock[:,:2]=stock[:,:2]@np.array([[a,b],[-b,a]])
    stock+=point
    part.add(stock.tolist(),cap_faces,material)


def field_noise(shape, cells):
    """Continuous two-dimensional noise in image or terrain space."""
    ny, nx = shape
    sy, sx = cells
    samples = noise_rng.standard_normal((sy+1, sx+1), dtype=np.float32)
    x = np.arange(nx, dtype=np.float32) * (sx / nx)
    y = np.arange(ny, dtype=np.float32) * (sy / ny)
    ix, iy = x.astype(int), y.astype(int)
    u, v = x-ix, (y-iy)[:, None]
    u, v = (u*u*(3-2*u)).astype('f'), (v*v*(3-2*v)).astype('f')
    row = samples[:, ix]*(1-u) + samples[:, ix+1]*u
    return row[iy]*(1-v) + row[iy+1]*v


def apron_finish(tag, limits, loaded):
    stations, left, right = np.asarray(limits, dtype="f").T
    west, east = left.min(), right.max()
    south, north = stations[0], stations[-1]
    # Continuous marks across the slab boundaries. Pack linear colour into
    # the blend so that wear follows a pad if its root is repositioned.
    nx, ny = (1792, 1152) if loaded else (2048, 1216)
    x = west + (np.arange(nx, dtype='f') + .5) * ((east-west)/nx)
    y = south + (np.arange(ny, dtype='f')[:, None] + .5) * ((north-south)/ny)
    shape = ny, nx
    drift = field_noise(shape, (12, 17))
    grit = field_noise(shape, (111, 190))
    fleck = field_noise(shape, (622, 853))
    radial = np.hypot(x, y)
    tone = .146 + .019*drift + .013*grit + .011*fleck
    # Fused scan passes overlap and darken locally. Their faint registration
    # remains between the cuts of the larger thermal expansion joints.
    scan = (y + .043*grit + .013*fleck) % 2.169
    reheated = np.exp(-np.square((scan-.35)/.244))
    tone -= reheated*.014*np.clip(.713+.441*drift, 0, 1)
    tone += .009*np.cos(tau*(x+.018*grit)/.426)*np.clip(.478-.232*drift, 0, 1)

    # Rays use the direction from each touchdown, so worn sectors spread
    # outwards. Two offset old burns show through on the vacant stand.
    visits = [(0, 0, 1)] if loaded else [(-9, 6, .43), (8, -3, .52), (0, 0, 1)]
    for cx, cy, strength in visits:
        heading = np.arctan2(y-cy, x-cx) + .008*drift + .003*grit
        r = np.hypot(x-cx, y-cy)
        ray = np.zeros(shape, dtype='f')
        for count, gain in [(21, .18), (67, .12), (224, .07), (497, .043)]:
            values = noise_rng.standard_normal(count, dtype=np.float32)
            ray += gain*np.interp(
                heading, np.linspace(-pi, pi, count, endpoint=False), values, period=tau).astype('f')
        spread = 25 if loaded else 34
        jet = np.exp(-np.square(r / spread))
        blasted = np.exp(-np.square(r/(8.6 if loaded else 11.3)))
        tone += strength * (jet*(.021 + ray*.143 + .008*grit) - blasted*.096)
        tone -= strength*.024*np.exp(-np.square((r+1.63*drift-5)/3.4))
    # Dust progressively covers the sintered edge where the roller ran off.
    verge = np.minimum(x-np.interp(y, stations, left).astype('f'),
                       np.interp(y, stations, right).astype('f')-x)
    verge = np.minimum(verge, np.minimum(north-y, y-south))
    fines = np.clip((3.941-verge+.891*drift+.723*grit)*.244, 0, 1)
    tone += fines*(.074-.363*tone+.019*grit+.011*fleck)
    if tag=='S1':
        # The scraped shoulder overlaps the last two courses in interrupted
        # lobes. Break up the colour boundary without repainting the flight lane.
        overlap=np.clip((6.45-verge+2.83*drift+1.22*grit+.45*fleck)/6.39,0,1)
        overlap*=np.clip((x+121)/19,0,1)
        tone+=overlap**1.38*(.056+.011*drift+.014*grit+.018*fleck)
    tone = np.clip(tone, .029 + .007*grit, .246)
    # The sidewalls push pale dust outwards. Lugs leave interrupted dark
    # chevrons along the curved freight routes and the turn into the yard.
    def tracks(along, across, mask, gauge, weight):
        offset = abs(across-.044*grit) - gauge
        bed = np.exp(-np.square(offset/.343))
        lip = np.exp(-np.square((abs(offset)-.443)/.173))
        phase = (along/.527 + .82*abs(offset) + .073*grit) % 1
        bite = np.exp(-np.square((phase-.48)/.167))
        pressure = mask * weight * np.clip(.844+.178*grit+.202*fleck, .143, 1.12)
        tone[:] += pressure*(lip*.032 - bed*(.048+.051*bite))
    road = np.clip((-x-7)/17, 0, 1)
    tracks(x, y-.48*np.sin(.11*x), road, 1.786, .93)
    tracks(x, y+.63*np.sin(.071*x)+.994, road, 1.711, .47)
    if loaded:
        t = np.clip((x+31.3)/20.82, 0, 1)
        turns = y+18.73*t*t*(3-2*t)
        tracks(x, turns, np.clip((11-x)/9, 0, 1)*t, 1.478, .878)
        tracks(y, x+27.7+.19*np.sin(y*.17), np.clip((21-abs(y))/5, 0, 1), 1.72, .584)
    else:
        t = np.clip((x+111.3)/38.42, 0, 1)
        turns = y-15.34*t*t*(3-2*t)
        tracks(x, turns, np.clip((-34-x)/11, 0, 1)*t, 1.773, .933)
        for axle in (47.6, 62.4):
            mask = np.clip((y-3)/13, 0, 1)*np.clip((34-y)/7, 0, 1)
            tracks(y, x+axle+.137*np.cos(y*.441), mask, 1.774, .879)
    if loaded:
        for sign in (-1, 1):
            # Dust and shoe impressions at the four bearing dishes.
            for u, v in [(x, y), (y, x)]:
                dist = np.hypot(u - sign*5.942*1.93, v)
                tone -= .029*np.exp(-np.square((dist-1.87+.09*grit)/.43))
    # Only remnants of the landing box, centreline and access paint remain.
    span = 23 if loaded else 34
    u, v = abs(x), abs(y)
    corner = (abs(np.maximum(u, v) - span) < .474) & (np.minimum(u, v) > span-9)
    cross = (np.minimum(u, v) < .314) & (np.maximum(u, v) < span-2) & (radial > 9)
    hold = (abs(v-6.7) < .232) & (x < -span) & ((x % 5.1) > 1.12)
    wear = np.clip(.586 + .211*grit + .32*fleck + .18*drift, 0, 1)
    if loaded:
        stall = (abs(abs(y+13)-3.287)<.138) & (x < -34) & (x > -69)
    else:
        stall = (abs(x+38.1)<.243) & (y>8) & (y<39) & (y%3.78>.431)
    trace = (corner | cross | hold | stall)*wear
    hazard = (abs(x+span+1.41) < .84) & (v < 6.3) & ((y-.8*x) % 1.23 < .58)
    rgba = np.ones((ny, nx, 4), dtype='f')
    for channel, tint in enumerate((1, .945, .877)):
        c = tone*tint + (.022-.009*channel)*grit*.14
        c += trace*((.339, .309, .246)[channel]-c)
        c += hazard*wear*((.398, .207, .056)[channel]-c)
        rgba[:, :, channel] = np.clip(2.31*c, .018, .999)
    image = bpy.data.images.new(tag+"   /   Sintering, plume and cart tracks",
                                width=nx, height=ny, alpha=False, is_data=True)
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()

    surf = finish(tag+"   /   Sintered glass-ceramic", (.124, .119, .107), .045, .802)
    graph = surf.node_tree
    link = graph.links.new
    bsdf = graph.nodes['Principled BSDF'].inputs

    def node(kind, px, py):
        n = graph.nodes.new("ShaderNode"+kind)
        n.location = (px, py)
        return n

    coords = node('TexCoord', -1330, 420)
    uv = node('VectorMath', -1110, 489)
    uv.operation = 'MULTIPLY_ADD'
    uv.inputs[1].default_value = (1/(east-west), 1/(north-south), 0)
    uv.inputs[2].default_value = (-west/(east-west), -south/(north-south), 0)
    link(coords.outputs['Object'], uv.inputs[0])
    im = node('TexImage', -898, 551)
    im.image = image
    im.extension = 'EXTEND'
    link(uv.outputs[0], im.inputs[0])
    point = node('NewGeometry', -1130, 156)
    island = node('MapRange', -899, 202)
    island.inputs['To Min'].default_value = .36
    island.inputs['To Max'].default_value = .502
    link(point.outputs['Random Per Island'], island.inputs[0])
    tint = node('VectorMath', -547, 437)
    tint.operation = 'SCALE'
    link(im.outputs[0], tint.inputs[0])
    link(island.outputs[0], tint.inputs['Scale'])
    roughness = node('MapRange', -295, 594)
    roughness.inputs['From Min'].default_value = .032
    roughness.inputs['From Max'].default_value = .171
    roughness.inputs['To Min'].default_value = .56
    roughness.inputs['To Max'].default_value = .908
    link(tint.outputs[0], roughness.inputs[0])
    link(roughness.outputs[0], bsdf['Roughness'])
    normal = None
    for j, (scale, depth) in enumerate([(3.2, .012), (53, .0043), (243, .0012)]):
        grain = node('TexNoise', -935+220*j, -163-270*j)
        grain.inputs['Scale'].default_value = scale
        grain.inputs['Detail'].default_value = 4.3
        grain.inputs['Roughness'].default_value = .699
        link(coords.outputs['Object'], grain.inputs[0])
        bump = node('Bump', -701+206*j, -186-205*j)
        bump.inputs['Strength'].default_value = .568
        bump.inputs['Distance'].default_value = depth
        link(grain.outputs[0], bump.inputs['Height'])
        if j == 0:
            grain_mix = node('MixRGB', -275, 249)
            grain_mix.blend_type = 'MULTIPLY'
            grain_mix.inputs[0].default_value = .36
            link(tint.outputs[0], grain_mix.inputs[1])
            link(grain.outputs[0], grain_mix.inputs[2])
            link(grain_mix.outputs[0], bsdf['Base Color'])
        else:
            link(normal, bump.inputs['Normal'])
        normal = bump.outputs['Normal']
    link(normal, bsdf['Normal'])
    return surf


def saw_cut(poly, limit, sign, skew):
    # Saw cuts follow each course's setting-out angle.
    cut = []
    prev = poly[-1]
    a = prev.x + skew*prev.y - limit
    for p in poly:
        b = p.x + skew*p.y - limit
        if a*b < 0:
            cut.append(prev.lerp(p, a/(a-b)))
        if sign*b >= 0:
            cut.append(p)
        prev, a = p, b
    return cut


def paving(tag, limits, loaded):
    part = Part()
    west = min(p[1] for p in limits)
    material = apron_finish(tag, limits, loaded)
    # S1 uses replaceable pallet-size pavers with narrower grooves. Keep
    # a continuous dark restraint course below the individual wearing faces.
    small = tag == 'S1'
    base_mix = finish(tag+"   /   recessed bedding", (.069,.063,.058), .013, .91, .72)
    for (y0, w0, e0), (y1, w1, e1) in zip(limits, limits[1:]):
        pitch = rng.uniform(1.22,1.54) if small else rng.uniform(2.5,3.49)
        rows = max(1,round((y1-y0)/pitch))
        for row in range(rows):
            strip = []
            for i in (row, row+1):
                t = i/rows
                y = y0 + t*(y1-y0)
                strip.extend([V((w0+t*(w1-w0), y, 0)), V((e0+t*(e1-e0), y, 0))])
            strip[2:] = reversed(strip[2:])
            skew = rng.uniform(-.071,.083) if small else rng.uniform(-.133,.143)
            stop = max(p.x+skew*p.y for p in strip)
            left = min(p.x+skew*p.y for p in strip)
            while left < stop:
                right = left + (rng.uniform(1.49,2.29) if small else rng.uniform(3.05,7.75))
                if stop-right < (.64 if small else 1.6):
                    right = stop
                corners = saw_cut(saw_cut(strip, left, 1, skew), right, -1, skew)
                centre = sum(corners, V((0, 0, 0))) / len(corners)
                tilt = V((rng.uniform(-.00054, .00054), rng.uniform(-.00048, .00048), 0))
                top = floor_z + rng.uniform(-.0026, .0022)
                ring = []
                for j, p in enumerate(corners):
                    before = corners[j-1]-p
                    after = corners[(j+1) % len(corners)]-p
                    edge = min(.046 if small else .092, before.length*.17, after.length*.17)
                    ring += [p+v.normalized()*edge*rng.uniform(.26, 1) for v in (before, after)]
                verts = []
                # Small tilted faces beside each spall catch the grazing sun.
                for p in ring:
                    inward = (centre-p).normalized()
                    chip = rng.random()**5
                    level = top + (p-centre).dot(tilt)
                    level *= max(.09, min(1, (p.x-west)/3.2))
                    if small and p.x+origin.location.x < 29:
                        # Establish the haul ramp before depositing fracture dust.
                        level = min(level, .18*max(.09,(p.x+origin.location.x-3)/26))
                    setback = min(.024+.031*chip if small else .044+.073*chip,
                                  .163*(centre-p).length)
                    verts.extend([p+inward*.003-Z*.093,
                                  p+inward*.007+Z*(level-.012-.014*chip),
                                  p+inward*setback+Z*level])
                n = len(verts)
                faces = [tuple(range(2, n, 3)), tuple(reversed(range(0, n, 3)))]
                faces.extend((k, (k+3) % n, (k+4) % n, k+1) for j in range(2)
                             for k in range(j, n, 3))
                part.add(verts, faces, material)
                left = right
    if tag in ('S1','S2'):
        part.box((0,0,.083),(47.32,43.74,.162),base_mix)
    part.build(tag+"  /  Sintered courses, bevels and thermal joints")


def revetment(tag, size, limits, centre_lines):
    # Evaluate the actual fill depth on a grid. Intersecting banks share one
    # surface, including the slumped ends at each opening. The crest has
    # several blade passes, with the loose apron tapering into the terrain.
    west, east, south, north = size
    step = .625
    x = np.arange(west, east+.001, step, dtype='f')
    y = np.arange(south, north+.001, step, dtype='f')
    shape = len(y), len(x)
    blade = field_noise(shape, (29, 34))
    grade = field_noise(shape, (11, 12))
    wash = field_noise(shape, (63, 74))
    grit = field_noise(shape, (148, 165))
    close = noise_rng.standard_normal(shape, dtype=np.float32)
    xx = x + 1.36*field_noise(shape, (11, 13)) + .46*blade + .122*grit
    yy = y[:, None] + 1.41*field_noise(shape, (13, 11)) + .32*wash + .126*grit
    cut = np.full(shape, -99, dtype='f')
    level = np.zeros(shape, dtype='f')
    for spine in centre_lines:
        for (ax, ay, ha), (bx, by, hb) in zip(spine, spine[1:]):
            dx, dy = bx-ax, by-ay
            tx, ty = xx-ax, yy-ay
            q = np.clip((tx*dx+ty*dy)/(dx*dx+dy*dy), 0, 1)
            rx, ry = tx-q*dx, ty-q*dy
            distance = np.hypot(rx, ry)
            height = ha+(hb-ha)*q
            # The rollers work a broad north-east backslope, in successive
            # lifts. The south-west face is a shorter, rougher dumped fill.
            side = np.maximum(0, (rx*.61+ry*.79)/np.maximum(distance, 2))
            slope = .649/(1+.927*side)
            run = np.hypot(distance, 2.46)-2.46
            depth = height - slope*run
            # Round intersections between adjacent passes of the grader.
            shoulder = np.maximum(0, 1.83-abs(depth-cut))
            level = np.where(depth > cut, height, level)
            cut = np.maximum(cut, depth) + shoulder*shoulder/7.32
    # Roll the edges of the fill over into spoil fans. A soft intersection
    # with the apron leaves a ragged strip of cleared ground, no planar cut.
    station, left, right = np.array(limits).T
    room = np.maximum(np.interp(y, station, left)[:, None]-x, x-np.interp(y, station, right)[:, None])
    room = np.maximum(room, np.maximum(station[0]-y, y-station[-1])[:, None])
    border = np.minimum(np.minimum(x-west, east-x), np.minimum(y[:, None]-south, north-y[:, None]))
    clearance = np.minimum(room, border)
    blade_limit = .505*clearance-.674
    grade_depth = np.minimum(cut, blade_limit) - np.maximum(0, 3.2-abs(cut-blade_limit))**2/12.8
    foot = np.exp(-np.square(grade_depth/1.63))
    lift = grade_depth - level*.471 - .46*blade
    bench = np.exp(-np.square(lift/.891))
    spill = np.clip(.47+.45*grade+.52*blade+.35*wash, 0, 1.65)
    variation = .42*grade+.217*blade+.145*wash+.041*grit+.017*close
    variation += .098*np.sin(grade_depth*5.73+1.082*blade) + .32*bench
    variation += foot*(spill*.529-.341)
    z = grade_depth + variation*np.clip((clearance-.693)/4.18, 0, 1)
    # Roll the broad backslope to a 1:3 haul grade. The final pass leaves
    # loose aggregate and blade marks above the compacted fill.
    for j in range(len(y)-2, -1, -1):
        ahead = np.maximum(0, z[j+1])
        limit = .75*ahead[1:] + .25*ahead[:-1] + step*(.398+.028*grade[j, :-1]+.038*blade[j, :-1])
        np.minimum(z[j, :-1], limit, out=z[j, :-1])
    z += .051*grit+.036*close+.054*np.sin(z*7.16+.741*wash)
    z = np.maximum(z, .49*z-.147)
    z = np.minimum(z, (clearance-1.08)*.7)
    # A feathered strip of rolled aggregate buries most of the 180 mm edge.
    # Allow shallow accumulations outside it without covering a load surface.
    # Broad, irregular windrows left by the last pass over the apron lip.
    ridge = .5+.5*np.sin(.183*x+.137*y[:,None]+.73*blade+.287*grade)
    strip = .158+.024*wash+.019*grit+.027*grade-.046*np.maximum(room,0)
    strip += (.071+.135*ridge)*np.exp(-np.square((room-.84-.53*blade)/1.19))
    strip = np.minimum(strip, .187+.265*np.minimum(room,0)+.124*np.clip(room,0,2))
    strip = np.where((room<0)&(room>-1.6),np.minimum(strip,.171+.047*ridge+room*.129),strip)
    strip = np.minimum(strip,.117+.27*np.clip((np.abs(y[:,None])-6.77)*.26,0,1)+.3*(x>west+34))
    if tag=='S1':
        drifts=np.clip(.433+.491*grade+.394*blade+.21*wash,0,1)
        ash=.133+.082*drifts+.031*grit+.014*close
        ash+=.11*np.minimum(0,room+1.77*drifts+.61*wash)
        ash-=.19*np.maximum(0,room-1.73)
        ash-=.35*np.clip((-x-83)/9,0,1)
        strip=np.maximum(strip,ash)
    strip = np.minimum(strip, (border-1.686)*.238)
    z = np.maximum(z, strip)
    # Sparse mesh. Keep a submerged row around the toe, never an exposed edge.
    high = z > -.08
    near = high[:-1, :-1] | high[1:, :-1] | high[1:, 1:] | high[:-1, 1:]
    iy, ix = np.nonzero(near)
    base = iy*len(x)+ix
    cells = base[:, None]+np.array([0, 1, len(x)+1, len(x)])
    keep, remap = np.unique(cells.ravel(), return_inverse=True)
    ids = remap.reshape((-1, 4))
    points = np.column_stack([x[keep % len(x)], y[keep // len(x)], z.ravel()[keep]])
    mesh = bpy.data.meshes.new(tag+"   /   Rammed berm, blade steps and slough")
    # Keep the same metre coordinates as terrain.py for the scanned lunar
    # normals. Both reflectance and compaction vary across the packed lifts.
    mesh.from_pydata((points+np.array(origin.location)).tolist(), [], ids.tolist())
    mesh.materials.append(bpy.data.materials["Mature regolith | compacted tracks"])
    mesh.polygons.foreach_set("use_smooth", np.ones(len(ids), dtype=bool))
    mesh.update()
    disturbed = np.clip(.19+.539*bench+.31*np.exp(-np.square((z-level)/1.06))+.074*grit, 0, 1)
    disturbed = np.maximum(disturbed, np.clip((4.4-room)*.215, 0, .92))
    tone = .111+.015*grade+.017*wash+.012*grit+.008*close-.012*disturbed
    tone += .008*np.sin(z*3.81+blade) + .014*foot*(spill-.42)
    for name, channel in (("reflectance", np.clip(tone, .049, .203)), ("disturbance", disturbed)):
        attribute = mesh.attributes.new(name, "FLOAT", "POINT")
        attribute.data.foreach_set("value", channel.ravel()[keep].astype('f'))
    ob = bpy.data.objects.new(mesh.name, mesh)
    layer.objects.link(ob)
    ob.parent = origin
    ob.location = -origin.location

    # Broken cap rock collects in runs and at the toe. Sample actual sloping
    # quads, and set the clasts partly into the fill instead of on their tips.
    fringe = np.exp(-np.square((z-.42)/1.53))
    rubble = .068 + .071*fringe + .176*np.maximum(0, wash+.48*grade-.321)
    select = (noise_rng.random(len(ix)) < rubble[iy, ix]) & (z[iy, ix] > .08)
    select &= clearance[iy, ix] > 1.592
    samples = points[ids[select]]
    part = Part()
    facets = [(0, 1, 5), (1, 6, 5), (1, 2, 6), (2, 7, 6), (2, 3, 7),
              (3, 8, 7), (3, 4, 8), (4, 9, 8), (4, 0, 9), (0, 5, 9),
              (5, 6, 9), (6, 7, 9), (7, 8, 9), (4, 3, 2, 1, 0)]
    for quad in samples:
        u, v = rng.random(), rng.random()
        px, py, pz = (1-v)*((1-u)*quad[0]+u*quad[1]) + v*((1-u)*quad[3]+u*quad[2])
        span = .076 + .337*rng.random()**2 + 1.483*rng.random()**17
        tall = span*rng.uniform(.43, 1.27)
        rot = rng.uniform(-pi, pi)
        ratio = rng.uniform(.53, .96)
        verts = []
        skew = rng.uniform(-.31, .31)
        for row in range(2):
            for i in range(5):
                angle = rot + i*tau/5 + rng.uniform(-.24, .24)
                radius = span*rng.uniform(.43, .69)*(1-row*.32)
                verts.append((px + radius*cos(angle) + row*span*skew,
                              py + radius*sin(angle)*ratio,
                              pz + tall*(row*.86-.386+rng.uniform(-.13, .11))))
        mineral=rng.choices([charcoal, clast, berm, regolith],weights=(4,2,2,3))[0]
        if tag=='S1' and span>.346:
            fractured_capstone(part,(px,py,pz),span,tall,ratio,rot,mineral)
        else:
            part.add(verts,facets,mineral)
    # Fresh chips extend into the stripped shoulder in local fans. Use a
    # shallow fractured tetrahedron for the fine fraction, not more boulders.
    foot_cells = ((z < -.054) & (cut > -3.51) & (clearance > 1.401)
                  & (noise_rng.random(shape) < .16*spill))
    rows, cols = np.nonzero(foot_cells)
    for j, i in zip(rows, cols):
        for _ in range(rng.randint(2, 5)):
            px = x[i] + rng.uniform(-.583, .583)
            py = y[j] + rng.uniform(-.571, .571)
            size = .062 + rng.random()**3*.353
            a = rng.uniform(-pi, pi)
            base = [(px+size*cos(a+t), py+size*.763*sin(a+t), -.033) for t in (0, 2.17, 4.348)]
            base.append((px+size*.318*cos(a), py+size*.196*sin(a), size*rng.uniform(.31, .92)))
            part.add(base, [(0, 1, 3), (1, 2, 3), (2, 0, 3)], rng.choice((charcoal, clast, regolith)))
    part.build(tag+"  /  Broken capstone and toe rubble")


def markers(tag, locators, extent):
    part = Part()
    for i, (x, y, h) in enumerate(locators):
        p = V((x, y, floor_z))
        part.box(p+Z*.093, (1.92, 1.68, .231), wirecoat, .043)
        part.tube(p+Z*.194, p+Z*.431, .581, graphite, 12, .398)
        part.bolts(p+Z*.242, Z, .526, 8, .063)
        part.tube(p+Z*.34, p+Z*h, .181, ivory, 16, .096)
        for top, r, mat in ((.47, .298, titanium), (.98, .206, redoxide),
                            (1.41, .194, graphite), (h-.42, .151, redoxide)):
            part.tube(p+top*Z, p+(top+.188)*Z, r, mat, 16)
        part.box(p+Z*.681-X*.269, (.39, .517, .638), wirecoat, .031)
        part.box(p+Z*.712-X*.491, (.083, .389, .399), paint, .017)
        part.cable([p-X*.33+Z*.87, p-X*.332+Z*1.177, p-X*.207+Z*1.35,
                    p-X*.144+Z*(h-.43), p+Z*h], .028, gasket)
        q = p+Z*h
        part.box(q, (1.204, .411, .266), titanium, .033)
        for side in (-1, 1):
            v = q+side*.491*X
            part.tube(v+.123*Z, v+.29*Z, .162, beacon, 12)
            part.tube(v+.29*Z, v+.334*Z, .184, graphite, 12)
            part.tube(p+Z*1.185, p+side*.733*X+Z*.213, .044, titanium)
        if h > 5:
            direction = V((-x, -y, 0)).normalized()
            head = q+.75*Z
            part.tube(q, head, .097, alu)
            part.box(head, (.652, .526, .441), ivory, .052, frame(direction))
            part.tube(head, head+.397*direction, .207, graphite, 24)
            part.tube(head+.384*direction, head+.41*direction, .139, glass, 24)
            part.tube(q+.176*X, q+.176*X+1.878*Z, .026, graphite, 8)
    # Retractable anchors and flush range prisms. The drive lane stays clear.
    for side in (-1, 1):
        for axis, across in ((X, Y), (Y, X)):
            for k in (-2, -1, 0, 1, 2):
                if side == -1 and axis is X and abs(k) < 2:
                    continue
                p = axis*(extent*side) + across*(k*extent*.358) + Z*floor_z
                part.box(p, (.912, .736, .052), heated, .008)
                part.tube(p+.021*Z, p+.048*Z, .279, graphite, 16)
                part.tube(p+.044*Z, p+.057*Z, .228, charred, 16)
                part.box(p+.061*Z, (.303, .057, .038), titanium, .006)
                for s in (-1, 1):
                    part.box(p+X*(s*.164)+.063*Z, (.071, .171, .051), alu, .007)
                    part.box(p+X*(s*.367)+.03*Z, (.064, .422, .017), paint, .003)
    part.build(tag+"   /   Optical approach gates, tie sockets and reflectors")


layer = collection("54   /   South port   ·   heavy landings")
origin = group("S1   /   Stand-by berth", (154, -727, 0))
limits = [(-68, -45, 43), (-54, -67, 64), (-36, -76, 78),
              (-21, -79, 81), (-16, -98, 81), (-13, -151, 81),
              (13, -151, 81), (16, -98, 81), (21, -79, 81),
              (38, -76, 76), (57, -63, 58), (67, -42, 37)]
paving("S1", limits, False)
revetment("S1", (-132, 133, -124, 124), limits, [
    [(-105, -54, 11.3), (-86, -84, 12.1), (-51, -99, 10.4), (-4, -103, 11.8),
     (40, -101, 11.1), (78, -86, 13.1), (102, -52, 12.5), (106, -14, 10.1),
     (103, 29, 11.1), (89, 63, 10.3), (66, 80, 9.7), (35, 88, 11),
     (-14, 88, 10.6), (-57, 86, 10.8), (-85, 73, 12.1), (-105, 52, 10.8)],
    [(-117, -63, 5.6), (-95, -85, 6.7), (-55, -108, 6.4)],
    [(-105, 69, 6.1), (-74, 95, 7.2), (-52, 102, 5.6)],
    [(63, 89, 5.1), (89, 75, 6.9), (108, 47, 5.4)]
])
markers("S1", [(-72, -29, 4.2), (-43, -63, 3.1), (33, -63, 3.1),
               (75, -27, 5.8), (76, 27, 4.2), (19, 64, 3.1),
               (-36, 64, 3.1), (-74, 26, 6.7)], 39)
mark("S  1", (-34, -44, floor_z+.008), Z, 6.7, paint, Y)
mark("S  1", (39, 41, floor_z+.008), Z, 5.6, paint, -Y)

origin = group("S2   /   Oversize freight hatch", (86, -428, 0))
limits = [(-49, -25, 27), (-44, -39, 41), (-35, -54, 52),
              (-26, -63, 59), (-19, -83, 62), (19, -83, 62),
              (25, -63, 61), (32, -51, 54), (42, -26, 31)]
paving("S2", limits, True)
revetment("S2", (-82, 112, -106, 87), limits, [
    [(-64, -54, 8.2), (-46, -71, 9.2), (-21, -81, 10.6)],
    [(18, -82, 10.2), (56, -70, 11.3), (80, -43, 11.8), (86, -17, 9.8),
     (85, 21, 9.4), (71, 45, 9.2), (43, 61, 8.6), (14, 64, 8.1), (-9, 62, 8.9)],
    [(-65, 44, 6.3), (-54, 52, 7.3)],
    [(92, 30, 5.2), (79, 52, 5.6), (59, 66, 4.8)]
])
markers("S2", [(-50, -34, 3.1), (-24, -46, 2.6), (23, -46, 2.6),
               (56, -22, 5.6), (56, 22, 3.6), (25, 39, 2.6),
               (-9, 39, 2.6), (-52, 29, 4.2)], 26)
mark("S  2", (21, -36, floor_z+.007), Z, 4.7, paint, Y)
mark("S  2", (-13, 31, floor_z+.007), Z, 4.1, paint, -Y)


# Four retained D2 subassemblies leave the original intact. This derivative
# gets a second bearing pan, covered struts and a drum-shaped freight stage.
layer = collection("55   /   South port   ·   H9 freight lander")
origin = group("H9   /   Surface configuration", (86, -428, floor_z))
lander_scale = 1.93
mount = .141 - .085*lander_scale
d2 = next(ob for ob in bpy.data.objects if ob.name.startswith("D2   |"))
for source in d2.children:
    if source.type == 'MESH' and source.name[:2] in ('03', '04', '05', '06'):
        copy = bpy.data.objects.new("H9  /  "+source.name.split('|')[-1].strip(), source.data)
        layer.objects.link(copy)
        copy.parent = origin
        copy.scale = (lander_scale,)*3
        copy.location.z = mount
        # Per-object slots preserve the flight article's original finish.
        coatings = {foil: kapton, ivory: aged}
        for slot in copy.material_slots:
            if slot.material in coatings:
                replacement = coatings[slot.material]
                slot.link = 'OBJECT'
                slot.material = replacement


def ratchet(part, p, normal, upright, scale):
    # A webbing throat, paired cheeks, two load pins, a fold-over keeper.
    basis = frame(normal, upright)
    along = basis.col[0].copy()
    vertical = basis.col[1].copy()
    centre = p + normal*(.025*scale)
    part.box(centre, (.347*scale, .196*scale, .041*scale), graphite, .009*scale, basis)
    for side in (-1, 1):
        part.box(centre+vertical*(side*.093*scale)+normal*(.032*scale),
                 (.343*scale, .028*scale, .094*scale), brushed, .006*scale, basis)
        spindle = centre+along*(side*.117*scale)+normal*(.047*scale)
        part.tube(spindle-vertical*(.122*scale), spindle+vertical*(.122*scale),
                  .029*scale, titanium, 10)
        part.tube(spindle-vertical*(.129*scale), spindle+vertical*(.129*scale),
                  .021*scale, graphite, 6)
    keeper = centre+normal*(.093*scale)
    part.box(keeper, (.164*scale, .139*scale, .032*scale), alu, .009*scale, basis)
    part.box(keeper+normal*(.019*scale), (.058*scale, .14*scale, .011*scale),
             orange, .003*scale, basis)


def thermal_coat(part, centre, axis, radius, length, panels, film):
    """Tensioned gores. Seams and straps pinch off the loose diagonal folds."""
    basis = frame(axis)
    a, b, up = [basis.col[i].copy() for i in range(3)]
    large = panels == 12
    nx, ny = (52, 96) if large else (22, 46)
    clips = [0, round(.232*ny), round(.732*ny), ny]
    k = 1 if large else .493
    nu = nx+1
    u = np.linspace(0, 1, nu)[None, :]
    v = np.linspace(0, 1, ny+1)[:, None]
    tension = np.minimum(1, np.minimum(u, 1-u)*12.4)
    for row in clips:
        free = np.maximum(0, abs(v-row/ny)-.107*k/length)
        tension = tension * (1-np.exp(-np.square(free*37)))
    faces = [(i, i+1, i+1+nu, i+nu) for i in range(ny*nu) if i % nu != nx]
    for j in range(panels):
        t = tau*(j-.5)/panels
        theta = t + u*tau/panels
        side = a*cos(t)+b*sin(t)
        # Creases converge on the tape and turn between anchor points.
        broad = field_noise((ny+1, nu), (8, 4))
        grain = field_noise((ny+1, nu), (31, 20))
        slack = .053 + .024*broad + .008*grain
        slack += .027*(1-abs(np.sin(u*11.7+v*rng.uniform(-29, 28)+broad*.52)))
        # Two long creases pull away from each end of a retained web.
        for m, row in enumerate(clips):
            for hand in (-1, 1):
                dv = v-row/ny
                pull = hand*(u-.5)+dv*rng.uniform(-1.94, 1.94)
                w = .033+.013*m
                ridge = (pull+.32+.016*broad)/w
                slack += .075*np.exp(-np.square(dv/.247))*(np.exp(-ridge**2)-.51*np.exp(-(ridge-1.67)**2))
        for _ in range(15 if large else 9):
            offset = rng.uniform(.065, .935)
            y0 = rng.choice(clips)/ny
            bias = rng.uniform(-2.6, 2.6)
            width = rng.uniform(.022, .071)
            fold = (u-offset + (v-y0)*bias + .014*broad)/width
            falloff = np.exp(-np.square((v-y0)/rng.uniform(.203, .527)))
            slack += rng.uniform(.032, .087)*falloff*(np.exp(-fold**2)-.63*np.exp(-(fold-1.4)**2))
        r = radius + k*tension*np.maximum(slack, -.059)
        radial = np.cos(theta)[:, :, None]*np.array(a) + np.sin(theta)[:, :, None]*np.array(b)
        verts = np.array(centre) + radial*r[:, :, None] + np.array(up)*(v*length)[:, :, None]
        fabric_mat = silver if large and j in (1, 4) else (foil if large and j in (3, 9) else film)
        part.add(verts.reshape((-1, 3)).tolist(), faces, fabric_mat, True)
        if large and j in (4, 6, 7, 8, 10):
            # Two repairs sit over the creases, with a separately bound edge.
            for x0, y0, w, h, material in [
                    (rng.randrange(6, 19), rng.randrange(29, 49), 13, 9, brass),
                    (rng.randrange(24, 36), rng.randrange(75, 81), 8, 6, charfoil)]:
                sample = verts[y0:y0+h, x0:x0+w] + .006*radial[:, x0:x0+w]
                patch = [(i, i+1, i+w+1, i+w) for i in range(w*(h-1)) if i % w != w-1]
                part.add(sample.reshape((-1, 3)).tolist(), patch, material, True)
                part.cable(sample[0].tolist(), .005, web, 5)
                part.cable(sample[-1].tolist(), .005, brass, 5)
        start = centre+side*(radius+.009*k)
        part.bar(start, start+up*length, .072*k, .031*k, brass, .004*k, side)
        if large:
            tangent = up.cross(side)
            for sign in (-1, 1):
                edge = start + tangent*sign*.034 + side*.013
                part.tube(edge, edge+up*length, .006, web, 6)
            for m in range(13):
                stud = start+up*((m+.5)*length/13)+side*.013
                part.box(stud, (.111, .051, .021), brushed, .005, frame(side))
                part.tube(stud, stud+side*.023, .016, graphite, 6)
    for i, row in enumerate(clips):
        center = centre + up*(length*row/ny)
        mat = strap if i in (1, 2) else brass
        width = (.099 if i in (1, 2) else .073)*k
        part.lathe(center, up, [(-width, radius-.028*k), (-width, radius+.021*k),
                                (-width*.89, radius+.034*k), (width*.89, radius+.034*k),
                                (width, radius+.021*k), (width, radius-.028*k)], mat, panels*22)
        for sign in (-1, 1):
            q = center + up*sign*width*.826
            part.loop(q, up, radius+.036*k, .006*k, web, panels*16)
        if i in (1, 2):
            for j in range(0, panels, 2 if large else 3):
                t = tau*(j+.072*(-1)**i)/panels
                radial = a*cos(t)+b*sin(t)
                ratchet(part, center+radial*(radius+.034*k), radial, up, k*1.241)


gear = Part()
for leg in range(4):
    d = V((cos(leg*pi/2), sin(leg*pi/2), 0))
    sideways = Z.cross(d)
    foot = d*(5.942*lander_scale)
    # The upper D2 dish seats on a larger, pressed and ribbed load shoe.
    gear.lathe(foot, Z, [(-.019, .011), (-.019, 1.29), (.014, 1.54), (.161, 1.95),
                         (.249, 2.06), (.317, 2.092), (.338, 1.961), (.227, 1.83),
                         (.151, 1.45), (.145, .011)], tread, 72)
    gear.loop(foot+.32*Z, Z, 2.048, .038, titanium, 72)
    gear.loop(foot+.235*Z, Z, 1.76, .023, heated, 64)
    for i in range(18):
        r = V((cos(tau*i/18), sin(tau*i/18), 0))
        p = foot+r*1.498+Z*.322
        end = foot+r*1.993+Z*.335
        gear.bar(p, end, .065, .073, titanium, .008)
        gear.bar(p, foot+r*1.78+Z*.218, .056, .051, heated, .008)
        gear.tube(end-Z*.009, end+Z*.067, .044, graphite, 6)
    # Packed accumulations only on parts of the rim. The toe fades below
    # the pad, making contact visible even at a very shallow incidence.
    for i in range(6):
        first = i*tau/6 + rng.uniform(.043, .117)
        angle = rng.uniform(.27, .89)
        rocks = []
        for j in range(20):
            t = first + j*angle/19
            direction = V((cos(t), sin(t), 0))
            weight = sin(j*pi/19)
            for r, h in [(1.22, -.021), (1.47, .093), (1.739, .046), (2.13, -.019)]:
                rocks.append(foot+direction*(r+rng.uniform(-.089, .13)) +
                             Z*(min(0, h)+weight*max(h, 0)*rng.uniform(.56, 1.4)-.009))
        gear.add(rocks, [(j, j+1, j+5, j+4) for j in range(76) if j % 4 != 3],
                 regolith, True)
    base = foot + Z*((.085+.27)*lander_scale + mount)
    socket = d*(3.093*lander_scale) + Z*(4.25*lander_scale+mount)
    axis = (socket-base).normalized()
    boot = base.lerp(socket, .326)
    cover = (socket-base).length*.472
    thermal_coat(gear, boot, axis, .537, cover, 3, kapton if leg != 1 else silver)
    # Dust bellows, a lower compression witness and a forked upper clevis.
    profile = [(.841+(i+v)*.129, r) for i in range(8)
               for v, r in ((0, .247), (.339, .329), (.701, .331))]
    gear.lathe(base, axis, profile, gasket, 24)
    for h in (.827, 1.854):
        gear.tube(base+axis*(h-.038), base+axis*(h+.061), .351, brushed, 24)
    gear.tube(boot-.556*axis, boot-.346*axis, .372, redoxide, 24)
    gear.tube(socket-axis*1.262, socket-axis*.568, .409, steel_blue, 24, .456)
    gear.tube(socket-axis*.831, socket-axis*.699, .471, aged, 20)
    gear.tube(socket-.746*sideways, socket+.746*sideways, .384, graphite, 20)
    for sign in (-1, 1):
        w = sideways*sign
        pin = socket+w*.729
        gear.tube(pin, pin+w*.153, .317, brushed, 16)
        gear.tube(pin+w*.131, pin+w*.213, .192, wirecoat, 8)
        gear.bolts(pin+w*.157, w, .243, 8, .039, heated)
        gear.bar(pin, pin-Z*.504-d*.351, .198, .218, titanium, .023, w)
        gear.bar(pin-Z*.504-d*.351, socket-axis*.913+.381*w, .206, .179, heated, .011, w)
        # Match the inherited D2 lengths so every new clamp seats on a rod.
        a0 = base.lerp(socket, .145)+w*(.098*lander_scale)
        a1 = (d*2.779+w*1.072+Z*1.661)*lander_scale + mount*Z
        stay = (a1-a0).normalized()
        gear.tube(a0.lerp(a1, .278), a0.lerp(a1, .471), .216, wirecoat, 16)
        for t in (.273, .466, .718, .879):
            band = a0.lerp(a1, t)
            gear.tube(band-.061*stay, band+.061*stay, .236, seal if t == .466 else brushed, 16)
        wirepoints = [a0.lerp(a1, t)+Z*dt for t, dt in
                      ((.07, .123), (.161, .312), (.278, .275), (.466, .259),
                       (.718, .263), (.842, .337), (.943, .183))]
        gear.cable(wirepoints, .051, gasket, 8)
        for q in wirepoints[2:5]:
            gear.box(q, (.097, .12, .164), titanium, .009, frame(stay))
    for p, sign in ((boot, -1), (boot+axis*cover, 1)):
        gear.tube(p, p+axis*sign*.14, .559, steel_blue, 32, .41)
        gear.tube(p+axis*sign*.137, p+axis*sign*.208, .39, brushed, 32, .355)
    cross = sideways.cross(axis)
    for sign in (-1, 1):
        ear = base+sideways*sign*.363
        gear.tube(ear-sideways*.07, ear+sideways*.07, .168, graphite, 20)
        gear.tube(ear-sideways*.091, ear+sideways*.091, .103, titanium, 6)
        gear.bar(ear, foot+sideways*sign*.721+Z*.272, .153, .138, heated, .023)
        gear.bar(ear, foot+d*.416+sideways*sign*.501+Z*.244, .095, .121, alu, .013)
        # Armoured sensors and slack loops clamped clear of the crush sleeve.
        offset = sideways*sign*.567 + cross*.282
        path = [base+sideways*sign*.339, base+axis*.361+sideways*sign*.416,
                base+axis*.77+offset, boot-axis*.345+offset, boot+offset,
                boot+axis*cover*.409+offset+cross*.042, boot+axis*cover+offset,
                socket-axis*.522+offset, socket+sideways*sign*.381]
        gear.cable(path, .062, gasket if sign < 0 else sleeve, 9)
        for v in (0, .232, .732, 1):
            anchor = boot+axis*cover*v
            gear.bar(anchor+sideways*sign*.392, anchor+offset, .056, .081, brushed, .008, axis)
            gear.loop(anchor+offset, axis, .071, .017, orange if not v else alu, 14)
    # Laced-on abrasion runner and a displacement transducer along the boot.
    runner = cross*.648+sideways*.083
    for t in (.014, .232, .732, .992):
        q = boot+axis*(cover*t)
        gear.bar(q+cross*.469, q+runner, .212, .083, titanium, .014, axis)
    gear.tube(boot+runner, boot+runner+axis*cover, .063, mirror, 12)
    gear.tube(boot+runner, boot+runner+axis*cover*.469, .116, navy, 12)
    gear.tube(boot+runner+axis*cover*.418, boot+runner+axis*cover*.491, .139, alu, 12)
    gear.tube(base+axis*.624, base+axis*.838, .251, titanium, 24)
    gear.loop(base+axis*.664, axis, .254, .026, graphite, 24)
    gear.bolts(foot+Z*.254, Z, .765, 14, .059, heated)
    for i in range(4):
        direction = V((cos(i*pi/2+.241), sin(i*pi/2+.241), 0))
        tangent = Z.cross(direction)
        stop = foot+direction*1.647+Z*.541
        gear.bar(stop-tangent*.217, stop+tangent*.217, .134, .123, wirecoat, .019)
        gear.bar(stop+Z*.063, foot+direction*2.018+Z*.321, .143, .083, seal, .012)
        gear.tube(stop-.227*tangent, stop+.227*tangent, .047, brushed, 10)
gear.build("H9  /  Extended bearing pans, pinned MLI sleeves and sensor looms")


stage = Part()
# Oversize pallet interface. Eight radial bearers land on the retained rails.
for j in range(8):
    d = V((cos(j*pi/4), sin(j*pi/4), 0))
    across = Z.cross(d)
    q = 4.19*d+9.459*Z
    stage.bar(q-.837*across, q+.837*across, .466, .291, steel_blue, .024)
    for sign in (-1, 1):
        pin = q+sign*.574*across
        stage.tube(pin-.118*Z, pin+.278*Z, .164, brushed, 20)
        stage.tube(pin+.089*Z, pin+.159*Z, .207, graphite, 16)
        stage.bar(pin, 3.11*d+9.692*Z, .141, .116, titanium, .012)
stage.tube((0, 0, 9.552), (0, 0, 9.806), 4.886, graphite, 24)
stage.tube((0, 0, 9.792), (0, 0, 9.987), 4.736, brushed, 48, 4.44)
stage.tube((0, 0, 9.948), (0, 0, 14.36), 4.13, graphite, 64)
thermal_coat(stage, Z*9.986, Z, 4.326, 4.205, 12, kapton)
stage.tube((0, 0, 14.17), (0, 0, 14.347), 4.43, steel_blue, 48)
stage.tube((0, 0, 14.345), (0, 0, 15.162), 4.27, ivory, 48, 3.112)
stage.tube((0, 0, 15.156), (0, 0, 15.26), 3.121, graphite, 48)
stage.tube((0, 0, 15.246), (0, 0, 15.302), 3.077, ivory, 48)
for z, r, mat in [(9.651, 4.845, redoxide), (9.803, 4.73, titanium),
                  (14.279, 4.415, alu), (14.383, 4.192, brushed), (15.212, 3.093, alu)]:
    stage.loop(Z*z, Z, r, .048, mat, 80)
for j in range(24):
    t = (j+.5)*tau/24
    d = V((cos(t), sin(t), 0))
    side = Z.cross(d)
    stage.bar(4.338*d+14.326*Z, 3.052*d+15.26*Z, .086, .074, titanium, .009)
    stage.bar(3.058*d+15.303*Z, 2.02*d+15.303*Z, .069, .043, wirecoat, .006)
    for z, r in [(9.692, 4.839), (14.251, 4.393)]:
        q = d*r+z*Z
        stage.box(q, (.327, .166, .149), titanium, .018, frame(d))
        for sign in (-1, 1):
            bolt = q+d*.064+sign*.091*side
            stage.tube(bolt, bolt+d*.04, .037, graphite, 6)
    if j % 4 == 0:
        pivot = d*4.81 + Z*9.665
        stage.tube(pivot-.238*side, pivot+.238*side, .125, graphite, 16)
        for sign in (-1, 1):
            stage.bar(pivot+.157*side*sign, d*4.436+14.27*Z+.076*side*sign,
                      .096, .135, ivory, .016, d)
            stage.bar(pivot+.157*side*sign, d*5.22+9.44*Z+.371*side*sign,
                      .118, .149, alu, .013, d)
stage.bolts(Z*15.305, Z, 2.691, 36, .049, titanium)
stage.build("H9  /  Floating blanket gores, folded repairs and pallet collar")

systems = Part()
for i in (0, 3, 5, 7, 9):
    t = i*tau/12
    d = V((cos(t), sin(t), 0))
    across = Z.cross(d)
    basis = frame(d)
    # External service cassettes with stand-offs, covers and service lines.
    base = d*4.793 + Z*11.482
    high = i in (0, 3, 5)
    height = 2.773 if high else 1.674
    for sign in (-1, 1):
        foot = 4.733*d + sign*.613*across + Z*9.745
        systems.bar(foot, foot+Z*3.51, .105, .115, brushed, .008, d)
        systems.bar(foot+Z*2.21, foot+Z*4.526-.384*d, .092, .099, titanium, .009, d)
        systems.bar(foot, foot+d*.552-Z*.346, .113, .131, alu, .011, d)
    systems.box(base, (1.312, height+.077, .448), graphite, .049, basis)
    systems.box(base+.222*d, (1.356, height, .173), aged if high else wirecoat, .038, basis)
    if high:
        for row in range(13):
            p = base+d*.312 + Z*((row-6)*.168)
            systems.bar(p-.526*across, p+.526*across, .068, .063, alu, .008, d)
            systems.bar(p-.521*across-.052*Z, p+.521*across-.052*Z, .034, .017, steel_blue, 0, d)
    else:
        panel = base+.317*d+.284*Z
        service = {7:("H 9","FREIGHT"),9:("AUX","PWR  02")}
        panel_label,legend_text=service[i]
        systems.box(panel, (1.093, .637, .026), white if i==7 else steel_blue, .006, basis)
        mark(panel_label,panel+.017*d,d,.448 if i==7 else .294,black if i==7 else ivory)
        mark(legend_text,base+.317*d-.106*Z,d,.103,white)
        for j in range(3):
            p = base+d*.298 - Z*.482 + (j-1)*.341*across
            systems.tube(p, p+.098*d, .147, titanium, 16)
            systems.tube(p+.088*d, p+.151*d, .108, gasket, 16)
            systems.loop(p+.143*d, d, .096, .015, orange if j == 0 else brushed, 24)
    for sign in (-1, 1):
        port = base+sign*.449*across - Z*(height*.5)
        systems.tube(port+Z*.056, port-.164*Z, .093, titanium, 12)
        systems.tube(port-.093*Z, port-.182*Z, .113, graphite, 12)
        systems.cable([port-.171*Z, port-.263*Z, port-.32*Z+d*.15,
                       d*5.198+9.68*Z+sign*.449*across, d*5.294+9.348*Z+sign*.449*across],
                      .064, sleeve if sign > 0 else gasket, 9)
    for sign in (-1, 1):
        for row in range(5):
            p = base + d*.309 + sign*.609*across + Z*(height*(row-2)*.216)
            systems.tube(p, p+.024*d, .029, graphite, 6)

# Exposed umbilicals leave the west-side connector bank and split around
# the leg hinge. Keep the diagonal gold blankets in view between the runs.
for sign in (-1, 1):
    bus = V((-5.153, sign*1.744, 9.579))
    systems.box(bus, (.825, .924, .496), steel_blue, .046)
    systems.box(bus-X*.421, (.119, .869, .418), ivory, .021)
    for i in range(3):
        p = bus - X*.46 + (i-1)*Y*.257
        systems.tube(p, p-X*.122, .101, graphite, 16)
        systems.loop(p-.116*X, X, .087, .016, brass, 20)
        y = p.y
        systems.cable([p-.113*X, p-.52*X, V((-6.42, y, 9.298)),
                       V((-6.497, y, 8.808)), V((-6.411, y, 8.279)),
                       V((-6.299, y, 7.51)), V((-6.032, y, 7.277)),
                       V((-5.824, y, 7.192))], .059, (gasket, sleeve, graphite)[i], 10)
    for x, z in ((-6.43, 9.198), (-6.491, 8.596), (-6.318, 7.664)):
        point = V((x, bus.y, z))
        systems.box(point, (.171, .748, .083), titanium, .014)
        systems.box(point-.088*X, (.026, .643, .046), brass, .006)
        systems.bar(point, V((-5.918, bus.y, z)), .069, .061, steel_blue, .008)
# Central cover with clamp dogs, a high-gain array and inertial boxes.
systems.tube(Z*15.287, Z*15.394, 2.02, titanium, 40)
systems.tube(Z*15.377, Z*15.442, 1.898, paint, 40)
systems.loop(Z*15.454, Z, 1.824, .043, graphite, 48)
for j in range(12):
    d = V((cos(j*tau/12), sin(j*tau/12), 0))
    systems.bar(d*1.689+Z*15.483, d*2.15+Z*15.374, .106, .089, alu, .013)
relay = V((-.76, 1.182, 15.411))
systems.tube(relay, relay+.313*Z, .466, steel_blue, 24, .298)
systems.tube(relay+.272*Z, relay+2.27*Z, .176, ivory, 24)
for i in range(3):
    d = V((cos(i*tau/3), sin(i*tau/3), 0))
    systems.tube(relay+d*.713-Z*.088, relay+1.315*Z, .062, titanium, 12)
systems.tube(relay+2.217*Z-.291*X, relay+2.217*Z+.291*X, .208, graphite, 16)
antenna(systems, relay+2.417*Z, (-.61, -.582, .539), 1.211)
hardcase(systems, (.523, -.717, 15.713), (1.054, .953, .538), ivory, True)
for sign in (-1, 1):
    p = V((1.594*sign, -1.581, 15.305))
    systems.tube(p, p+.179*Z, .143, graphite)
    systems.tube(p+.163*Z, p+Z*(1.626+sign*.257), .036, alu, 12)
    systems.tube(p+Z*(1.417+sign*.257), p+Z*(1.637+sign*.257), .044, redoxide, 12)
# Trunk cables leave the cap manifold at bonded seams. The two accumulator
# packs sit on the structural ribs, outside the floating blanket gores.
for j in (1, 3, 5, 6, 7, 8, 10):
    a = (j+.5)*pi/6
    d = V((cos(a), sin(a), 0))
    tangent = Z.cross(d)
    for side, mat, r in [(-1, gasket, .077), (0, sleeve, .084), (1, seal, .061)]:
        line = [d*radius+Z*height+tangent*(side*.153+shift) for radius, height, shift in
                [(4.575, 9.831, .246), (4.716, 10.102, .241), (4.647, 10.373, .114),
                 (4.563, 10.855, 0), (4.602, 11.819, -.081), (4.504, 13.074, 0),
                 (4.59, 14.196, .087), (4.481, 14.476, .183), (4.087, 14.624, .204)]]
        systems.cable(line, r, mat, 10)
        for idx in (2, 6):
            clamp = line[idx]
            systems.tube(clamp-.069*Z, clamp+.088*Z, r+.026, brushed, 12)
    for z, r, shift in ((10.854, 4.574, 0), (13.077, 4.513, 0), (14.212, 4.616, .087)):
        clip = d*r+Z*z+tangent*shift
        systems.box(clip-.058*d, (.584, .156, .351), steel_blue, .016, frame(d))
        systems.box(clip+.119*d, (.562, .076, .073), titanium, .009, frame(d))
        for sign in (-1, 1):
            p = clip+sign*.251*tangent
            systems.tube(p+.139*d, p+.194*d, .038, graphite, 6)
for r, height, mat in ((4.611, 9.887, gasket), (4.478, 14.243, wirecoat),
                       (4.118, 14.623, titanium), (3.871, 14.791, graphite)):
    systems.loop(Z*height, Z, r, .074, mat, 72)
for t in (1.041*pi, 1.702*pi):
    d = V((cos(t), sin(t), 0))
    p = d*5.039+Z*10.606
    systems.lathe(p, Z, [(0, .127), (.074, .302), (.218, .409), (.347, .433),
                         (2.535, .433), (2.746, .369), (2.924, .172), (2.939, .117)],
                  titanium, 28)
    systems.lathe(p, Z, [(.286+i*.107, .446) for i in range(22)], silver, 32, .033)
    for h in (.359, .816, 2.188, 2.489):
        q = p+h*Z
        systems.tube(q-.041*Z, q+.041*Z, .463, strap if h < 2 else navy, 20)
        systems.bar(q-d*.344, q-d*.639, .294, .136, steel_blue, .018)
    systems.tube(p+2.891*Z, p+3.142*Z, .159, graphite, 16)
    systems.cable([p+3.136*Z, p+3.354*Z, p+3.567*Z-d*.238,
                   p+3.593*Z-d*.589], .074, seal, 9)

# Independent service runs across the lower taped shield. Use the actual
# D2 tank contour to keep each bend of the harness close to the insulation.
for j in (1, 3, 5, 7):
    t = j*pi/4
    d = V((cos(t), sin(t), 0))
    tangent = Z.cross(d)
    spine = d*6.096+Z*8.213
    systems.box(spine, (3.29, .482, .251), navy, .036, frame(d))
    systems.box(spine+.149*d+tangent*.873, (1.286, .385, .092), aged, .014, frame(d))
    utility = {1:"O2   /  A",3:"P 03",5:"N2   /  B",7:"28 V"}
    mark(utility[j], spine+.202*d+tangent*.874, d, .175, black)
    for i in range(6):
        point = spine+.121*d+tangent*(-1.359+i*.26)
        systems.tube(point, point+.176*d, .106, brushed, 12)
        systems.tube(point+.149*d, point+.208*d, .078, gasket if i % 3 else redoxide, 12)
    for line in range(3):
        path = []
        for m in range(15):
            u = m/14
            x = -.896 + .672*u + .146*sin(pi*u) + line*.093
            z = 1.812+2.349*u
            tank_radius = 1.877+sqrt(max(0, 1.114**2*(1-((z-3.082)/1.308)**2)-x*x))
            skin = max(tank_radius+.101, 2.89+.158*u-.14*sin(pi*u))
            p = (x*tangent+skin*d+Z*z)*lander_scale + Z*mount+d*(.157+.039*line)
            path.append(p)
        systems.cable(path, (.079, .054, .064)[line], (gasket, seal, sleeve)[line], 9)
        if line == 1:
            for m in (0, 4, 8, 12):
                systems.box(path[m]-.039*d, (.61, .103, .36), wirecoat, .012, frame(d))
                systems.box(path[m]+.116*d, (.574, .074, .067), brushed, .009, frame(d))
    # Small optics bench and bracket below the rail, aimed at the ground.
    p = d*6.359+Z*8.621-tangent*1.986
    systems.bar(p, p-d*.551+Z*.244, .229, .18, titanium, .019)
    systems.box(p, (.803, .436, .537), wirecoat, .04, frame(d))
    for sign in (-1, 1):
        lens = p+tangent*sign*.19
        direction = (d-.427*Z).normalized()
        systems.tube(lens, lens+direction*.414, .181, ivory, 16)
        systems.tube(lens+direction*.389, lens+direction*.531, .163, graphite, 16)
        systems.tube(lens+direction*.502, lens+direction*.552, .119, glass, 20)
    q = d*5.934+tangent*1.833+Z*7.883
    systems.cable([q-d*.381, q, q-.326*Z+.157*d, q-.791*Z+.248*d,
                   q-1.519*Z+.154*d-.169*tangent, q-1.813*Z-.307*d-.411*tangent],
                  .077, strap, 9)

# The outboard optical mast and radiator feed bridge break the upper profile.
mast = V((-2.247, -1.267, 15.277))
systems.tube(mast, mast+.211*Z, .319, wirecoat, 20)
systems.tube(mast+.181*Z, mast+1.983*Z, .124, alu, 16)
for sign in (-1, 1):
    systems.tube(mast+Y*sign*.689, mast+1.51*Z, .049, titanium, 10)
    camera = mast+Y*sign*.341+Z*1.93
    systems.box(camera, (.563, .619, .453), aged, .041)
    systems.tube(camera-X*.273, camera-X*.513, .222, graphite, 16)
    systems.tube(camera-X*.493, camera-X*.533, .142, glass, 20)
    systems.box(camera+.236*Z-X*.101, (.738, .631, .067), titanium, .012)
systems.bar(mast+1.738*Z-.676*Y, mast+1.738*Z+.676*Y, .138, .116, steel_blue, .013)
systems.cable([mast+Y*.236+Z*1.753, mast+Y*.281+Z*1.391, mast+Y*.113+Z*.697,
               mast+Y*.144+Z*.349, mast+Y*.771+Z*.128], .041, gasket, 8)
systems.build("H9  /  External service cassettes, tied umbilicals and relay head")


# A fold-down service stair to the pallet deck, clear of both crush struts.
# The two flights hinge at the splice and bear on a low levelling shoe.
boarding = Part()
a = 204*pi/180
forward = V((cos(a), sin(a), 0))
lateral = Z.cross(forward)
orient = frame(Z, -forward)
sill = 7.192*forward+9.368*Z
shoe = 11.826*forward+.597*Z
outboard = (shoe-sill).normalized()
for p, radius in ((sill-forward*.519, .883), (shoe+forward*.446, .699)):
    boarding.box(p-Z*.093, (1.534, radius*2, .171), wirecoat, .023, orient)
    for j in range(9):
        boarding.box(p+forward*(radius*(j-4)*.217), (1.48, .094, .057), titanium, .008, orient)
    for sign in (-1, 1):
        edge = p+sign*lateral*.763
        boarding.bar(edge-forward*radius, edge+forward*radius, .081, .139, sulphur, .011)
for side in (-1, 1):
    offset = lateral*side
    foot = shoe+forward*.592+offset*.616
    boarding.tube(foot-Z*.52, foot, .094, brushed, 12)
    boarding.tube(foot-Z*.599, foot-Z*.491, .259, graphite, 16, .166)
    boarding.bar(foot-Z*.423, foot-forward*.721-Z*.116, .082, .081, titanium, .011)
    bracket = sill+offset*.623
    boarding.bar(bracket-forward*1.429, bracket-Z*.092, .164, .183, titanium, .021)
    boarding.bar(bracket-Z*.136, bracket-forward*1.362-Z*.764, .134, .125, steel_blue, .011)
    boarding.tube(bracket-.154*offset, bracket+.186*offset, .158, graphite, 16)
    boarding.bolts(bracket+.193*offset, offset, .104, 5, .033, titanium)
    rail = offset*.578
    boarding.bar(sill+rail, shoe+rail, .108, .164, titanium, .013)
    boarding.bar(sill+rail+offset*.062, shoe+rail+offset*.062, .036, .107, navy, .006)
    for f in (.041, .481, .519, .917):
        stop = sill.lerp(shoe, f)+rail
        boarding.bar(stop-outboard*.141, stop+outboard*.141, .198, .247, redoxide, .014)
        boarding.tube(stop+.064*offset, stop+.141*offset, .067, alu, 6)
    middle = sill.lerp(shoe, .5)+rail
    boarding.tube(middle-.116*offset, middle+.176*offset, .173, graphite, 20)
    boarding.tube(middle+.159*offset, middle+.197*offset, .098, brushed, 16)
    at = sill.lerp(shoe, .221)+rail+offset*.148
    boarding.tube(at, at-1.731*outboard, .089, wirecoat, 12)
    boarding.tube(at, at+.891*outboard, .066, mirror, 12)
    for p in (at-1.711*outboard, at+.868*outboard):
        boarding.bar(p, p-offset*.193, .133, .094, steel_blue, .01)
    # Outboard handholds rise clear of the line of the treads at both ends.
    for lo, hi in ((.023, .474), (.524, .969)):
        a0 = sill.lerp(shoe, lo)+rail
        a1 = sill.lerp(shoe, hi)+rail
        outer = forward*.428+Z*.323
        boarding.cable([a0, a0+outer*.856, a0+outer+outboard*.108,
                        a1+outer-outboard*.108, a1+outer*.854, a1], .052, sulphur, 9)
        halfway = a0.lerp(a1, .497)
        boarding.tube(halfway, halfway+outer, .036, titanium)
    stem = sill+offset*.708
    boarding.cable([stem-forward*.841, stem-forward*.841+1.074*Z,
                    stem-forward*.721+1.211*Z, stem+1.21*Z,
                    stem+.132*forward+1.039*Z, stem+.132*forward], .056, titanium, 10)
    boarding.tube(stem-forward*.663+1.21*Z, stem+1.21*Z, .061, redoxide, 10)
for j in range(1, 26):
    step = sill.lerp(shoe, j/26)
    boarding.box(step, (1.121, .244, .071), steel_blue, .011, orient)
    for shift in (-.077, 0, .077):
        boarding.box(step+forward*shift+Z*.041, (1.048, .041, .014),
                     aged if j % 5 else sulphur, 0, orient)
    for sign in (-1, 1):
        q = step+sign*lateral*.644
        boarding.tube(q, q+sign*lateral*.046, .037, graphite, 6)
boarding.build("H9  /  Hinged access stair, levelling feet and deck locks")

deployed = Part()
# The tile-faced radiator opens over the two far quadrants. Coolant passes
# the roots on flexible loops and returns along the exposed tip manifold.
for index, angle in enumerate((.411, 1.786)):
    d = V((cos(angle), sin(angle), 0))
    tangent = Z.cross(d)
    slope = .233 if index == 0 else .376
    rail = d*cos(slope) + Z*sin(slope)
    normal = rail.cross(tangent)
    orient = Matrix((rail, tangent, normal)).transposed()
    root = d*5.713 + Z*10.723
    for sign in (-1, 1):
        hinge = root + sign*1.101*tangent
        deployed.tube(hinge-.207*tangent, hinge+.207*tangent, .174, graphite, 16)
        deployed.bar(hinge, hinge-.617*d-1.379*Z, .157, .141, titanium, .023, d)
        deployed.bar(hinge, hinge-1.201*d-1.111*Z, .156, .117, alu, .014)
        deployed.cable([hinge-1.093*Z, hinge-.47*Z+.333*d,
                        hinge+.468*d, hinge+.264*rail+.163*Z, hinge+.831*rail+.139*Z],
                       .051, gasket, 9)
    deployed.tube(root-1.694*tangent, root+1.694*tangent, .126, titanium, 16)
    for j in range(2):
        pivot = root+rail*(.074+j*4.162)
        mid = pivot+rail*2.011
        deployed.box(mid, (3.994, 3.318, .153), steel_blue, .032, orient)
        for row in range(10):
            q = mid+tangent*((row-4.5)*.317)
            deployed.box(q+normal*.093, (3.873, .306, .071), ivory, .012, orient)
            deployed.bar(q-rail*1.921-normal*.092, q+rail*1.921-normal*.092,
                         .076, .061, alu, .007, normal)
        for sign in (-1, 1):
            edge = mid+tangent*(1.628*sign)
            deployed.tube(edge-rail*2.078, edge+rail*2.078, .102, brushed, 12)
            deployed.box(edge, (4.067, .131, .224), titanium, .014, orient)
            hinge = pivot + tangent*sign*1.164
            deployed.tube(hinge-.199*tangent, hinge+.199*tangent, .154, graphite, 16)
            deployed.tube(hinge-.239*tangent, hinge+.239*tangent, .114, alu, 16)
            deployed.bar(mid-normal*.336, edge+rail*(1.887*sign)-normal*.093,
                         .089, .055, titanium, .008, normal)
        deployed.bar(mid-normal*.301-1.994*rail, mid-normal*.301+1.994*rail,
                     .133, .111, wirecoat, .013, normal)
        for sign in (-1, 1):
            deployed.bar(mid-normal*.304+1.916*sign*rail, mid+1.916*sign*rail,
                         .093, .088, titanium, .01, rail)
deployed.build("H9  /  Twin hinged radiator wings, bearer trusses and flexible returns")

arm = Part()
pivot = V((1.364, -5.122, 9.328))
arm.tube(pivot, pivot+.471*Z, .691, steel_blue, 24, .546)
arm.tube(pivot+.429*Z, pivot+.596*Z, .598, brushed, 24)
arm.tube(pivot+.578*Z, pivot+1.229*Z, .411, ivory, 24)
arm.bolts(pivot+.598*Z, Z, .519, 12, .043, graphite)
nodes = [pivot+1.21*Z, V((2.583, -7.945, 13.712)), V((5.094, -10.363, 10.438)),
         V((5.77, -11.761, 6.386)), V((5.77, -11.761, 4.885))]
for i, (p, q) in enumerate(zip(nodes, nodes[1:])):
    along = (q-p).normalized()
    side = V((.8, .6, 0))
    edge = side.cross(along).normalized()
    k = 1-i*.131
    arm.tube(p, q, .181*k, mirror, 20)
    arm.tube(p+along*.159, p.lerp(q, .811), .261*k, ivory, 24)
    for fraction, mat in [(.117, graphite), (.172, redoxide), (.716, brushed), (.801, graphite)]:
        start = p.lerp(q, fraction)
        arm.tube(start-along*.041, start+along*.041, .297*k, mat, 20)
    axis = along.cross(edge)
    for sign in (-1, 1):
        rail = axis*(sign*.298*k)
        arm.bar(p+rail, p.lerp(q, .679)+rail, .083*k, .171*k, titanium, .014, edge)
        arm.bar(p.lerp(q, .679)+rail, q+rail*.76, .091*k, .105*k, alu, .012, edge)
        at = p+axis*sign*.407*k
        arm.tube(p, at, .326*k, graphite, 20)
        arm.tube(at, at+axis*.049*sign, .243*k, ivory, 16)
        arm.bolts(at+axis*.051*sign, axis*sign, .171*k, 8, .028*k, titanium)
    if i < 3:
        start = p+edge*.314*k + along*.317
        end = q+edge*.226*k - along*.164
        arm.tube(start, end, .073*k, mirror, 12)
        arm.tube(start, start.lerp(end, .586), .107*k, wirecoat, 12)
        arm.bar(start, p+along*.288, .077, .085, alu, .012)
        arm.bar(end, q-along*.153, .078, .082, alu, .01)
    arm.cable([p-edge*.218, p-edge*.415+along*.083,
               p.lerp(q, .38)-edge*(.424*k), p.lerp(q, .809)-edge*.348*k,
               q-edge*.411*k-along*.21, q-edge*.212*k], .043*k, gasket, 9)
q = nodes[-1]
arm.tube(q+.186*Z, q-.273*Z, .247, graphite, 20)
arm.box(q-.349*Z, (1.903, .837, .248), sulphur, .039)
for sign in (-1, 1):
    p = q+sign*.79*X-.406*Z
    arm.tube(p-.476*Y, p+.476*Y, .129, titanium, 16)
    for s in (-1, 1):
        finger = p+s*.324*Y
        arm.bar(finger, finger-.671*Z+sign*.206*X, .108, .132, steel_blue, .014)
        arm.bar(finger-.669*Z+sign*.206*X, finger-.724*Z-sign*.126*X,
                .105, .109, titanium, .014)
arm.build("H9  /  Deployed pallet manipulator and open cargo grapple")


def tied_cover(part, top, dimensions, film, binding):
    """A loose four-sided freight cover pulled tight by two external belts."""
    width, depth, drop = dimensions
    hx, hy = width*.5+.044, depth*.5+.044
    top = V(top)
    for normal, length, offset in ((-Y, hx, hy), (X, hy, hx), (Y, hx, hy), (-X, hy, hx)):
        tangent = Z.cross(normal)
        nx, ny = round(length*11), 11
        points = []
        folds = [(rng.uniform(-.81, .81), rng.uniform(-.41, .41), rng.uniform(.036, .11))
                 for _ in range(7)]
        for j in range(ny+1):
            v = j/ny
            for i in range(nx+1):
                u = 2*i/nx-1
                edge = min(1, 8*(1-abs(u)))
                pinch = min(1, abs(abs(u)-.481)*13) if abs(normal.y) > .5 else 1
                draw = sum(h*exp(-((u-c+slope*v)/.049)**2) for c, slope, h in folds)
                hem = .122*sin(u*7.281)+.076*sin(u*16.63)+.041*cos(u*31.19)
                slack = .061+.025*sin(u*21.17+v*4.72)+draw+rng.uniform(-.012, .012)
                sag = edge*pinch
                z = (v-1)*(drop+hem*sag)
                radius = offset+slack*sag*sin(v*(pi-.453)+.453)
                points.append(top+tangent*(u*length)+normal*radius+Z*z)
        faces = [(i, i+1, i+nx+2, i+nx+1) for i in range((nx+1)*ny) if i % (nx+1) != nx]
        part.add(points, faces, film, True)
        part.cable([p+normal*.009 for p in points[:nx+1]], .024, binding, 6)
        part.cable([p+normal*.006 for p in points[nx+1:(nx+1)*2]], .011, web, 5)
    roof = []
    for j in range(13):
        v = j/6-1
        for i in range(25):
            u = i/12-1
            slack = .087*min(1, 7*abs(abs(u)-.481))*sin(i*pi/24)*sin(j*pi/12)
            roof.append(top+X*(hx*u)+Y*(hy*v)+Z*slack*rng.uniform(.619, 1.396))
    part.add(roof, [(i, i+1, i+26, i+25) for i in range(300) if i % 25 != 24], film, True)
    for sign in (-1, 1):
        centre = top+X*(hx*.481*sign)
        part.box(centre+.041*Z, (.161, 2*hy+.091, .058), binding, .006)
        for face in (-1, 1):
            outer = Y*face
            p = centre+outer*(hy+.054)
            part.box(p-.517*Z*drop, (.157, .071, drop*1.221), binding, .007)
            ratchet(part, p+outer*.036-Z*(drop*.716), outer, Z, .837)
            part.box(p-.594*Z*drop+.041*outer, (.091, .023, .193), seal, .004)


def rounded_lead(line):
    for _ in range(2):
        line = [line[0]]+[a.lerp(b, f) for a, b in zip(line, line[1:]) for f in (.23, .77)]+[line[-1]]
    return line


def deck_truck(part, p):
    """Six individually steered wheels and a low pallet saddle."""
    part.box(p+.586*Z, (4.463, 1.949, .489), navy, .067)
    part.box(p+.867*Z, (4.922, 2.441, .181), wirecoat, .029)
    for side in (-1, 1):
        outward = Y*side
        part.box(p+outward*1.227+Z*.923, (4.702, .121, .147), sulphur, .014)
        part.box(p+X*side*2.319+Z*.664, (.229, 1.621, .422), aged, .031)
        for x in (-1.669, 0, 1.669):
            axle = p+X*x+outward*1.082+Z*.421
            part.tube(axle-outward*.419, axle+outward*.181, .204, graphite, 16)
            part.lathe(axle, outward, [(-.18, .216), (-.18, .351), (-.138, .393),
                                      (.149, .393), (.19, .359), (.189, .221)], wire, 24)
            for i in range(17):
                ray = X*cos(i*tau/17)+Z*sin(i*tau/17)
                q = axle+ray*.402
                part.bar(q-.153*outward, q+.153*outward+.064*X, .061, .044, tread, 0, ray)
            part.tube(axle+.171*outward, axle+.211*outward, .272, navy, 20)
            part.tube(axle+.191*outward, axle+.248*outward, .153, titanium, 16)
            part.bolts(axle+.213*outward, outward, .219, 6, .029, brushed)
        for sign in (-1, 1):
            cradle = p+X*sign*2.164+outward*1.063+.984*Z
            part.box(cradle, (.221, .254, .247), steel_blue, .023)
            part.box(cradle+.124*Z, (.17, .221, .064), redoxide, .011)
            lamp = p+X*sign*2.428+outward*.564+Z*.701
            part.box(lamp, (.109, .262, .149), graphite, .017)
            part.tube(lamp, lamp+X*sign*.068, .058, beacon, 12)


def container(part, at, dimensions, skin, code):
    """Stackable pallet with hollow corner fittings and opposed locking rods."""
    x, y, h = dimensions
    x *= .5
    y *= .5
    at = V(at)
    mid = at+h*.5*Z
    part.box(mid, (2*x-.183, 2*y-.22, h-.311), skin, .062)
    for sign in (-1, 1):
        for row in (0, 1):
            p = at+Z*(.111 if not row else h-.111)
            part.box(p+Y*sign*(y-.078), (2*x-.21, .156, .189), wirecoat, .016)
            part.box(p+X*sign*(x-.093), (.176, 2*y-.197, .207), titanium, .019)
            for end in (-1, 1):
                lock = p+X*sign*(x-.128)+Y*end*(y-.122)
                part.box(lock, (.286, .273, .222), steel_blue, .021)
                part.box(lock+X*sign*.144, (.012, .151, .085), gasket, .006)
                part.box(lock+Y*end*.137, (.158, .013, .084), graphite, .005)
        for end in (-1, 1):
            upright = mid+X*(x-.109)*sign+Y*(y-.104)*end
            part.box(upright, (.176, .158, h-.368), wirecoat, .012)
            part.box(upright+X*.088*sign, (.031, .136, .564), redoxide, .006)
        # Pressed ribs on the long faces, each with an unbroken folded edge.
        p = at+sign*Y*(y-.11)
        ribs = round(2*x/.355)
        verts = []
        for j in range(ribs):
            for dx, dy in ((0, 0), (.204, .069), (.482, .069), (.671, 0)):
                q = p+X*((2*(j+dx)/ribs-1)*(x-.22))+sign*Y*dy
                verts += [q+Z*.223, q+Z*(h-.229)]
        panels = [(i, i+1, i+3, i+2) for i in range(0, len(verts)-2, 2)]
        part.add(verts, panels if sign > 0 else [q[::-1] for q in panels], skin)
        end = mid+X*sign*(x-.08)
        for side in (-1, 1):
            door = end+Y*side*(y*.5-.048)
            part.box(door, (.065, y-.123, h-.479), skin, .017)
            rod = door+sign*X*.072-Y*side*y*.241
            part.tube(rod-Z*(h*.5-.161), rod+Z*(h*.5-.161), .038, titanium, 10)
            for delta in (-1, 1):
                hold = rod+Z*delta*(h*.5-.276)
                part.box(hold, (.127, .174, .069), graphite, .011)
                hinge = door+Y*side*(y*.5-.191)+Z*delta*h*.247
                part.box(hinge+sign*.053*X, (.085, .277, .118), titanium, .012)
            part.bar(rod-Z*.224, rod+Y*side*.354-Z*.284, .043, .059, alu, .006)
        # Wear plates, removable lashing bars and a filtered breather
        # give even a covered load visible handling points.
        face = at+Y*sign*(y-.013)
        part.box(face+Z*.382, (2*x-.251, .103, .282), navy, .016)
        part.box(face+Z*(h-.294), (2*x-.264, .097, .163), steel_blue, .013)
        for loc in (-.833, .833):
            outside = face+X*x*loc+.501*Z
            part.box(outside, (.294, .138, .554), sulphur, .013)
            part.tube(outside, outside+Y*sign*.114, .076, graphite, 8)
            part.loop(outside+Y*sign*.098-Z*.157, Y, .126, .024, titanium, 14)
        cabinet = face-sign*X*x*.518+Z*.994
        part.box(cabinet, (1.117, .127, .774), wirecoat, .022)
        part.box(cabinet+Y*sign*.074, (.954, .049, .603), gasket, .008)
        for i in range(5):
            part.box(cabinet+Y*sign*.111+Z*(i-2)*.102, (.851, .059, .044), titanium)
        for side in (-1, 1):
            latch = mid+Y*side*(y-.081)+X*sign*(x-.041)
            part.box(latch, (.139, .156, h*.464), seal, .019)
            handle = latch+.112*X*sign
            part.cable([handle-Y*side*.024-Z*.291, handle+X*sign*.094-Z*.21,
                        handle+X*sign*.094+Z*.21, handle-Y*side*.024+Z*.291], .031, brushed, 8)
        label = face+sign*X*x*.542+Z*.991+Y*sign*.077
        part.box(label, (1.417, .097, .582), navy, .014)
        mark(code, label+Y*sign*.054, sign*Y, .258, white)
        part.box(label+Y*sign*.012-Z*.364, (1.074, .044, .096), redoxide, .006)
    for i in range(6):
        part.box(at+Z*(h-.149)+X*x*(i-2.5)*.292, (.094, 2*y-.347, .094), skin, .009)
    for s in (-1, 1):
        pad = at+X*s*x*.543
        part.box(pad+.086*Z, (.197, 2*y-.117, .161), steel_blue, .013)


layer = collection("56   /   South port   ·   Travelling crane and freight")
origin = group("S2   /   Cargo transfer", (86, -428, floor_z))
stores = Part()
# MX042 is an exposed, shock-mounted process skid, already on its receiver.
skid = V((5.77, -11.761, 0))
deck_truck(stores, skid)
for sign in (-1, 1):
    outside = Y*sign
    p = skid+outside*1.082
    stores.box(p+Z*1.107, (4.381, .176, .196), titanium, .019)
    stores.box(p+Z*3.096, (4.348, .173, .146), navy, .012)
    for side in (-1, 1):
        q = p+X*side*2.056
        stores.box(q+Z*2.091, (.169, .172, 2.068), wirecoat, .017)
        stores.box(q+Z*2.764, (.212, .226, .353), redoxide, .016)
        stores.bar(q+Z*1.184, q-X*side*.711+Z*1.886, .096, .103, titanium, .009)
    tank = skid+Y*sign*.548+Z*1.912-X*1.638
    stores.tube(tank, tank+3.121*X, .519, steel_blue, 32)
    stores.lathe(tank, X, [(.067+i*.108, .547) for i in range(28)], silver if sign > 0 else kapton, 40, .039)
    for h in (.081, .842, 2.134, 2.941):
        mid = tank+h*X
        stores.tube(mid-X*.064, mid+X*.064, .563, strap, 24)
        stores.box(mid-.583*Z, (.18, .769, .354), navy, .023)
    stores.tube(tank-X*.227, tank+X*.076, .244, brushed, 16, .539)
    stores.tube(tank-X*.339, tank-X*.209, .139, graphite, 12)
    stores.cable([tank-X*.343, tank-X*.492, tank-X*.617+.217*Z,
                  tank-X*.617+.546*Z, tank-X*.393+.697*Z, tank-X*.261+.774*Z], .081, gasket, 9)
    stores.box(skid+X*sign*2.071+Z*3.09, (.164, 2.22, .161), steel_blue, .018)
    stores.box(skid+X*sign*2.071+Z*1.121, (.137, 2.196, .22), steel_blue, .014)
    stores.box(skid+X*sign*.795+Z*3.203, (.238, 2.136, .179), sulphur, .018)
hardcase(stores, skid+X*.137+Z*2.731, (3.297, 1.796, .534), aged, True)
tied_cover(stores, skid+X*.037+Z*3.131, (3.832, 2.163, .669), fabric, strap)
stores.box(skid-Y*1.201+Z*1.239, (1.477, .071, .358), navy, .013)
mark("MX  042", skid-Y*1.242+Z*1.239, -Y, .216, white)

# The low flatrack beneath the crane has clear twistlock lands at its corners.
# No travel through the parked stacks is required to reach the landing stage.
covers = {0: aged, 1: silver, 3: fabric, 5: wirecoat, 8: fabric}
for i, (x, y, count, coating) in enumerate([
        (-55, -13.18, 2, aged), (-46.71, -13.18, 1, navy),
        (-55, -8.361, 1, steel_blue), (-37.94, -12.276, 1, redoxide),
        (-55, 12.317, 1, steel_blue), (-46.56, 12.317, 2, redoxide),
        (-37.91, 12.317, 1, wirecoat), (-47.6, 7.274, 1, paint),
        (-68.94, 12.731, 1, ivory), (-68.94, -12.764, 1, wirecoat)]):
    for row in range(count):
        container(stores, (x, y, 2.552*row), (6.277, 3.104, 2.552),
                  coating if row == 0 else paint, "SC  "+str(51+i+10*row))
    if i in covers:
        tied_cover(stores, (x, y, 2.552*count+.057), (6.276, 3.109, 1.018), covers[i], strap)
for x, y in [(-44.4, -8.11), (-37.8, 7.22), (-68.92, 7.771), (-20.78, 13.57)]:
    p = V((x, y, 0))
    stores.box(p+.164*Z, (4.483, 3.206, .345), steel_blue, .046)
    for i in (-1, 1):
        stores.box(p+i*1.54*Y+.346*Z, (4.424, .105, .126), alu, .018)
        for j in (-1, 1):
            q = p+X*j*2.119+Y*i*1.477
            stores.box(q+1.143*Z, (.166, .174, 2.261), titanium, .019)
            stores.box(q+2.214*Z, (.218, .234, .237), redoxide, .013)
            body = ivory if i*j == 1 else paint
            hardcase(stores, p+X*j*.946+Y*i*.656+Z*.933, (1.821, 1.241, 1.197), body, True)
        stores.bar(p+X*i*2.115+1.473*Y+Z*2.118, p+X*i*2.115-1.473*Y+Z*2.118,
                   .088, .126, titanium, .014)
for i in range(3):
    p = V((-28.82+i*1.624, 12.183, 0))
    stores.tube(p-.014*Z, p+.33*Z, .763, graphite, 20)
    stores.tube(p+.312*Z, p+2.771*Z, .591, steel_blue, 24)
    thermal_coat(stores, p+.343*Z, Z, .656, 2.437, 3, silver if i != 1 else kapton)
    stores.tube(p+2.77*Z, p+2.96*Z, .681, titanium, 24, .384)
    stores.tube(p+2.937*Z, p+3.121*Z, .223, graphite, 16)
    stores.tube(p+3.099*Z, p+3.146*Z, .129, redoxide, 12)
    for s in (-1, 1):
        stores.bar(p+Y*s*.763+Z*.093, p+Y*s*.702+Z*2.88, .074, .105, titanium, .01)
for side in (-1, 1):
    for height in (.246, 2.344):
        stores.box((-27.196, 12.183+side*.748, height), (4.792, .156, .139), wirecoat, .012)
stores.build("S2  /  Interlocked flatracks, vented stores and vacuum drums")

# The temporary ground-support cart remains connected between the west
# and south shoes. The centre of each slack hose is one radius off the pad.
service = V((-13.758, -15.433, 0))
umbilicals = Part()
deck_truck(umbilicals, service)
for index, x in enumerate((-.572, 1.361)):
    spool = service+X*x+Z*1.927
    jacket = gasket if index else sleeve
    umbilicals.tube(spool-.821*Y, spool+.821*Y, .449, graphite, 24)
    for j in range(10):
        centre = spool+Y*((j-4.5)*.131)
        umbilicals.loop(centre, Y, .713-.021*sin(j), .081, jacket, 24)
    for sign in (-1, 1):
        flange = spool+Y*sign*.732
        umbilicals.tube(flange-.043*Y, flange+.043*Y, .841, navy, 28)
        umbilicals.loop(flange, Y, .839, .048, titanium, 28)
        umbilicals.tube(flange, flange+.321*sign*Y, .243, brushed, 16)
        umbilicals.tube(flange+.232*sign*Y, flange+.366*sign*Y, .167, redoxide, 16)
        for i in range(8):
            r = X*cos(tau*i/8)+Z*sin(tau*i/8)
            umbilicals.bar(flange+r*.211+Y*sign*.061, flange+r*.786+Y*sign*.061,
                           .108, .093, wirecoat, .013, Y)
        for side in (-1, 1):
            umbilicals.bar(flange+Y*sign*.233, flange+X*side*.581+Y*sign*.233-Z*.953,
                           .124, .121, sulphur, .014, Y)
cabinet = service-1.917*X+Z*1.799
umbilicals.box(cabinet, (.848, 1.869, 1.671), aged, .091)
umbilicals.box(cabinet-.937*Y, (.769, .134, 1.482), wirecoat, .042)
for i in range(5):
    umbilicals.box(cabinet-Y*1.018+Z*(i-2)*.159, (.603, .053, .094), graphite, .011)
umbilicals.tube(cabinet+.71*Z, cabinet+1.768*Z, .064, titanium, 12)
umbilicals.tube(cabinet+1.523*Z, cabinet+1.799*Z, .126, beacon, 12)
umbilicals.tube(cabinet+1.788*Z, cabinet+1.831*Z, .149, graphite, 12)
outward = V((-1, -1, 0)).normalized()
across = Z.cross(outward)
panel = outward*5.727 + Z*3.561 + across*1.124
umbilicals.box(panel, (1.843, .712, .503), wirecoat, .042, frame(outward))
umbilicals.box(panel+outward*.234, (1.621, .513, .222), navy, .026, frame(outward))
for i, (radius, mat) in enumerate(((.119, gasket), (.088, sleeve), (.061, seal))):
    sign = i-1
    offset = across*(sign*.429)
    plug = panel + offset + outward*.379
    umbilicals.tube(plug-.156*outward, plug+.182*outward, .204, brushed, 16)
    umbilicals.tube(plug+.132*outward, plug+.263*outward, .168, graphite, 12)
    umbilicals.loop(plug+.251*outward, outward, .164, .024, orange if i == 1 else titanium, 18)
    start = service+X*2.316+Y*(.298+sign*.347)+Z*1.451
    umbilicals.box(start-.189*X-Z*.194, (.321, .367, .619), steel_blue, .033)
    umbilicals.tube(start-.061*X, start+.268*X, .149, brushed, 12)
    # A short mechanical strain relief, then a broad curved rest on the ground.
    line = [start+X*.241, start+.594*X, start+1.038*X-.372*Z,
            V((-9.992, -14.861, .234))+offset, V((-9.363, -14.341, radius))+offset,
            V((-8.441, -13.641, radius))+offset, V((-7.983, -12.14, radius))+offset,
            V((-8.651, -10.916, radius))+offset, V((-8.717, -9.247, radius))+offset,
            V((-7.459, -7.462, radius))+offset, V((-6.419, -7.142, .341))+offset,
            plug+outward*1.473-1.556*Z, plug+outward*1.238-.581*Z,
            plug+outward*.751, plug+outward*.223]
    line = rounded_lead(line)
    umbilicals.cable(line, radius, mat, 10)
    for k in (4, 8, 21, 38, 47, 54):
        centre = line[k]
        axis = (line[k+1]-line[k-1]).normalized()
        umbilicals.tube(centre-axis*.076, centre+axis*.076, radius*1.149, wirecoat, 10)
        umbilicals.tube(centre-axis*.024, centre+axis*.024, radius*1.187, web, 10)
for sign in (-1, 1):
    stand = V((-8.27+sign*1.01, -6.516, 0))
    umbilicals.box(stand+.093*Z, (.717, .436, .217), wirecoat, .017)
    umbilicals.tube(stand+.171*Z, stand+1.083*Z, .049, titanium, 10)
    umbilicals.tube(stand+.664*Z, stand+1.017*Z, .081, redoxide, 12)
    umbilicals.tube(stand+1.039*Z, stand+1.169*Z, .105, white, 12)
umbilicals.build("S2  /  Portable supply reels, swivel connectors and restrained hoses")

# Transport drums sit behind the inbound crane rail. The shaft is held
# in split bearing pedestals, with a removable tie over each winding.
reels = Part()
for j, (x, radius, finish_mat) in enumerate([(-55.771, 2.242, navy), (-49.927, 1.91, wirecoat),
                                            (-44.989, 1.763, redoxide)]):
    base = V((x, -24.418, 0))
    p = base+(radius+.281)*Z
    reels.box(base+.122*Z, (radius*1.943, 4.262, .267), steel_blue, .044)
    reels.tube(p-Y*1.91, p+Y*1.91, .413, titanium, 20)
    reels.tube(p-Y*1.232, p+Y*1.232, radius*.719, graphite, 28)
    for i in range(15):
        q = p+Y*(i-7)*.146
        reels.loop(q, Y, radius*.754, .087, seal if j == 1 else gasket, 28)
    for side in (-1, 1):
        outward = side*Y
        disc = p+outward*1.233
        reels.tube(disc-outward*.107, disc+outward*.105, radius, finish_mat, 32)
        reels.loop(disc+.084*outward, Y, radius*.972, .065, titanium, 32)
        reels.loop(disc+.102*outward, Y, radius*.68, .031, wirecoat, 32)
        for k in range(10):
            ray = X*cos(k*tau/10)+Z*sin(k*tau/10)
            reels.bar(disc+.13*outward+ray*.382, disc+.13*outward+ray*(radius-.197),
                      .146, .081, wirecoat, .011, outward)
        post = disc+outward*.496
        reels.box(post-Z*.098, (.912, .396, .634), steel_blue, .052)
        reels.tube(post+outward*.191, post+outward*.318, .339, brushed, 16)
        reels.tube(post+outward*.289, post+outward*.411, .218, graphite, 12)
        for sign in (-1, 1):
            end = base+outward*1.693+X*sign*radius*.673+Z*.26
            reels.bar(end, post, .199, .219, paint, .023, outward)
            reels.box(end, (.362, .468, .321), sulphur, .028)
    p0 = base+X*radius*.772-Y*1.301+Z*.285
    reels.cable([p+Y*.368+X*(radius*.751), p+.287*Y+X*(radius*.913)-Z*.329,
                 p+Y*.181+X*radius*.972-Z*1.192, p0+.873*Y+Z*.123, p0], .081, gasket, 9)
    reels.tube(p0-.174*Y, p0+.118*Y, .134, brushed, 12)
reels.build("S2  /  Umbilical drums on removable transport saddles")

# Power enters the travelling frame through a guided chain at the inner
# rail. Its return bend and connector are both supported on the guide.
feed = Part()
cabinet = V((-29.361, -18.222, .137))
feed.box(cabinet, (2.97, 4.92, .298), wirecoat, .041)
for j in range(3):
    bay = cabinet+Y*((j-1)*1.397)+Z*1.311
    feed.box(bay, (1.758, 1.347, 2.389), navy, .054)
    feed.box(bay+X*.907, (.139, 1.23, 2.159), aged, .024)
    for z in (-.826, .783):
        feed.box(bay+X*.994+Z*z, (.124, .946, .147), graphite, .016)
    for i in range(5):
        feed.box(bay+X*.994+Z*((i-2)*.119), (.074, .704, .061), steel_blue, .006)
    feed.box(bay-Z*.39+1.009*X, (.079, .538, .146), redoxide, .011)
    feed.box(bay+Z*1.271, (1.976, 1.342, .209), titanium, .023)
guide = V((-30.802, -10.47, .124))
feed.box(guide, (.617, 13.616, .271), graphite, .031)
for sign in (-1, 1):
    feed.box(guide+X*sign*.322+.147*Z, (.086, 13.514, .373), wirecoat, .008)
for i in range(38):
    feed.box((-30.802, -16.541+i*.303, .368), (.454, .271, .207), steel_blue if i % 3 else heated, .007)
for side in (-1, 1):
    p = V((-30.802+side*.117, -5.393, .378))
    path = [p+Y*(.589*sin(i*pi/12))+Z*(.589-.589*cos(i*pi/12)) for i in range(13)]
    path.extend([p-Y*.621+Z*1.177, p-Y*.966+Z*1.244, p-X*.561-Y*.976+Z*1.391])
    feed.cable(path, .104, gasket, 9)
    feed.tube(path[-1]-.277*X, path[-1]+.161*X, .153, titanium, 12)
for i in range(6):
    p = V((-30.802, -5.393, .379))+Y*(.58*sin(i*pi/5))+Z*(.58-.58*cos(i*pi/5))
    feed.tube(p-X*.236, p+X*.236, .123, steel_blue, 10)
feed.build("S2  /  Bus isolators and rolling cable chain")

cart = Part()
cart.box((0, 0, .956), (8.71, 3.084, .771), graphite, .083)
cart.box((0, 0, 1.417), (8.859, 4.029, .281), wirecoat, .048)
cart.box((0, 0, 1.583), (8.794, 3.96, .095), paint, .018)
for sign in (-1, 1):
    cart.box((sign*4.359, 0, 1.121), (.188, 3.059, .522), sulphur, .024)
    cart.box((sign*4.462, 0, 1.121), (.094, 1.461, .341), gasket, .014)
    for k in range(8):
        cart.box((sign*4.517, (k-3.5)*.16, 1.124), (.031, .041, .29), titanium, .004)
    for side in (-1, 1):
        light = V((sign*4.471, side*1.293, 1.206))
        cart.box(light, (.124, .391, .227), graphite, .028)
        cart.tube(light, light+sign*.078*X, .089, beacon, 16)
        corner = V((sign*3.641, side*1.711, 1.627))
        cart.box(corner+.212*Z, (.318, .311, .451), steel_blue, .026)
        cart.box(corner+.428*Z, (.346, .343, .12), redoxide, .013)
        cart.tube(corner+.482*Z, corner+.537*Z, .082, titanium, 8)
    for j in range(5):
        wheel = V(((j-2)*1.517, sign*1.775, .701))
        outside = Y*sign
        cart.tube(wheel-.486*outside, wheel+.373*outside, .338, steel_blue, 20)
        cart.lathe(wheel, outside, [(-.302, .361), (-.291, .591), (-.238, .658), (.238, .658),
                                    (.307, .588), (.303, .367), (.197, .329)], wire, 36)
        for i in range(26):
            r = X*cos(tau*i/26)+Z*sin(tau*i/26)
            tangent = outside.cross(r)
            tip = wheel+r*.68
            for side in (-1, 1):
                cart.bar(tip+.063*tangent, tip+side*.284*outside-.038*tangent,
                         .076, .045, tread, 0, r)
        cart.tube(wheel+.278*outside, wheel+.336*outside, .456, graphite, 24)
        cart.loop(wheel+.336*outside, outside, .408, .029, alu, 28)
        cart.tube(wheel+.303*outside, wheel+.398*outside, .261, titanium, 16, .219)
        cart.bolts(wheel+.353*outside, outside, .316, 8, .034, alu)
        cart.tube(wheel+.393*outside, wheel+.438*outside, .139, wirecoat, 12)
    cart.box((0, sign*1.981, 1.511), (8.412, .111, .173), redoxide, .018)
for i in range(10):
    cart.box(((i-4.5)*.692, 0, 1.656), (.167, 3.322, .083), titanium, .008)
    for side in (-1, 1):
        cart.box(((i-4.5)*.692, side*1.421, 1.691), (.137, .391, .036), graphite, .006)
for sign in (-1, 1):
    # Swing arms, towing clevises, connector boots and side loom.
    end = X*sign*4.413
    for side in (-1, 1):
        hook = end+Y*side*.934+.94*Z
        cart.box(hook, (.357, .241, .263), steel_blue, .021)
        cart.loop(hook+X*sign*.186, Z, .132, .043, brushed, 16)
        cart.box(hook+Y*side*.297+.424*Z, (.104, .438, .071), white, .008)
    for j in range(5):
        hub = X*(j-2)*1.517+Y*sign*1.611+Z*.969
        cart.bar(hub+X*.553+Z*.179, hub-X*.213-Z*.153, .119, .14, steel_blue, .012, Y)
        cart.tube(hub-Y*sign*.21, hub+Y*sign*.298, .132, wirecoat, 14)
    for tier in (0, 1):
        cable = [V((x, sign*(1.554+.041*tier), .711+.156*tier)) for x in (-4.148, -3.613, -2.64, 2.636, 3.614, 4.129)]
        cart.cable(cable, .047, seal if tier else gasket, 8)
    for loc in (-2.48, -1.01, 1.074, 2.61):
        cart.box((loc, sign*2.042, 1.511), (.689, .043, .121), heated, .006)
        for j in (-1, 1):
            cart.box((loc+j*.261, sign*2.072, 1.511), (.093, .036, .091), ivory, .004)
carrier_obj = cart.build("S2  /  Steerable ten-wheel load table", (-27.531, 0, 0))

origin = group("S1   /   Remote staging", (154, -727, floor_z))
standby = bpy.data.objects.new("S1  /  Loaded return table", carrier_obj.data)
standby.parent = origin
standby.location = (-111.481, -9.316, 0)
layer.objects.link(standby)
remote = Part()
container(remote, (-111.481, -9.316, 1.707), (6.277, 3.104, 2.552), wirecoat, "RT  419")
for j in range(3):
    container(remote, (-132.92+j*8.011, 9.271, 0), (6.277, 3.104, 2.552),
              (paint, wirecoat, ivory)[j], "RT  "+str(426+j))
for j in range(2):
    p = V((-94.2-j*4.9, -9.45, .174))
    remote.box(p, (4.265, 3.629, .359), steel_blue, .034)
    for sign in (-1, 1):
        remote.box(p+sign*1.583*Y+1.666*Z, (3.886, .152, .141), titanium, .012)
        for side in (-1, 1):
            remote.box(p+side*1.867*X+sign*1.583*Y+.894*Z, (.159, .16, 1.876), brushed, .011)
            hardcase(remote, p+sign*.761*Y+side*.858*X+.921*Z, (1.611, 1.424, 1.461), paint, True)
remote.build("S1  /  Return cargo and recovery flats")


origin = group("S2   /   Twin-girder portal", (86, -428, floor_z))
track_x = (-62.49, -32.473)
head, crown = 15.74, 18.94
girder_ends = (-70.35, -23.52)
west, east = girder_ends
midpoint = (west+east)*.5
span = east-west
portal = Part()
for k, x in enumerate(track_x):
    # The centre crossing is flush to leave the load table a clear route.
    portal.box((x, 0, .012), (1.348, 45.07, .057), heated, .014)
    portal.box((x, 0, .047), (.311, 45.04, .022), brushed, .005)
    for sign in (-1, 1):
        h = V((x, 12.866*sign, .112))
        portal.box(h, (.721, 19.275, .146), graphite, .014)
        portal.box(h+.103*Z, (.147, 19.079, .162), titanium, .019)
        portal.box(h+.201*Z, (.244, 18.988, .073), brushed, .011)
        for i in range(16):
            p = V((x, sign*(3.831+i*1.16), .195))
            for side in (-1, 1):
                portal.box(p+side*.199*X, (.189, .19, .085), steel_blue, .008)
                portal.tube(p+side*.234*X, p+side*.234*X+Z*.081, .048, alu, 6)
        end = V((x, sign*21.686, .349))
        portal.box(end+.369*Z, (1.059, 1.17, .879), wirecoat, .061)
        portal.tube(end+.517*Z, end+.517*Z-sign*.849*Y, .283, graphite, 16)
        portal.box(end+.843*Z, (1.037, .674, .123), sulphur, .021)
        # Equalised bogie, bearing hubs, cable guide and beam-end pin.
        axle = V((x, sign*5.861, .763))
        portal.box(axle+.302*Z, (.883, 3.751, .664), steel_blue, .062)
        portal.box(axle+.783*Z, (1.46, 3.971, .493), sulphur, .046)
        for i in (-1, 0, 1):
            hub = axle+Y*i*1.207
            portal.tube(hub-.496*X, hub+.496*X, .416, graphite, 24)
            for side in (-1, 1):
                portal.tube(hub+.464*side*X, hub+.579*side*X, .31, titanium, 20)
                portal.tube(hub+.572*side*X, hub+.623*side*X, .166, wirecoat, 12)
                portal.bolts(hub+.582*side*X, side*X, .229, 6, .033, graphite)
        for side in (-1, 1):
            portal.box(axle+Y*side*1.967+Z*.423, (1.486, .17, .773), redoxide, .021)
            portal.box(axle+Y*side*2.059+Z*.473, (1.093, .039, .137), white, .007)
        base = axle+Z*1.066
        hinge = V((x, sign*1.674, head-.11))
        portal.tube(base-.836*X, base+.836*X, .352, graphite, 20)
        portal.tube(base-.926*X, base+.926*X, .219, alu, 16)
        portal.bar(base, hinge, 1.297, 1.682, paint, .072)
        for side in (-1, 1):
            a0, a1 = base+.669*side*X, hinge+.669*side*X
            portal.bar(a0, a1, .116, 1.748, wirecoat, .015)
            portal.bar(a0+side*.05*X, a1+side*.05*X, .068, 1.351, paint, .012)
            portal.bar(a0.lerp(a1, .121)+side*.097*X, a0.lerp(a1, .209)+side*.097*X,
                       .073, 1.358, redoxide, .008)
            for level in (.258, .653, .877):
                fastener = a0.lerp(a1, level)+side*.081*X
                portal.box(fastener, (.119, 1.168, .233), titanium, .014)
                for i in (-1, 0, 1):
                    pt = fastener+Y*i*.406
                    portal.tube(pt, pt+side*.091*X, .044, graphite, 6)
        # Knee braces carry the short cantilever beyond each rail.
        far = 1 if k == 1 else -1
        portal.bar(base.lerp(hinge, .688), hinge+X*far*5.419, .441, .556, sulphur, .038)
        portal.bar(base.lerp(hinge, .587), hinge-X*far*6.971, .441, .556, paint, .038)
        for offset in (-.167, .167):
            portal.cable([base+Y*sign*.986+X*offset, base+Y*sign*1.036+X*offset+Z*.331,
                          hinge+Y*sign*.973+X*offset-Z*.241, hinge+Y*sign*.467+X*offset+Z*.081],
                         .054, gasket, 8)
        portal.box(hinge-.089*Z, (2.391, 2.083, .668), steel_blue, .064)
        portal.box(hinge-.227*Z, (2.431, 2.117, .217), redoxide, .019)
    portal.box((x, 0, head-.439), (2.18, 4.671, .592), wirecoat, .061)
    portal.box((x, 0, head-.747), (1.574, 4.027, .126), titanium, .012)
    external = -1 if k == 0 else 1
    box = V((x+.781*external, -5.971, 2.029))
    portal.box(box, (.671, 1.799, 1.293), wirecoat, .049)
    portal.box(box+X*external*.346, (.133, 1.788, 1.263), ivory, .021)
    mark("G  07", box+X*external*.419+Z*.211, X*external, .363, black)
    for i in range(8):
        vent = box+X*.421*external+Y*(i-3.5)*.172-Z*.247
        portal.box(vent, (.061, .079, .337), graphite, .007)
    # Caged access ladder follows the slope up to the maintenance walk.
    foot = V((x+external*1.066, -6.01, 2.717))
    top = V((x+external*1.066, -2.374, head+.569))
    for offset in (-.332, .332):
        portal.tube(foot+offset*Y, top+offset*Y, .053, titanium)
    for j in range(39):
        p = foot.lerp(top, j/38)
        portal.tube(p-.335*Y, p+.335*Y, .027, brushed, 8)
        if j % 6 == 1:
            portal.bar(p, p-external*.441*X, .102, .098, steel_blue, .006)
            hoop = [p+Y*(.413*cos(i*pi/10))+X*(external*.599*sin(i*pi/10)) for i in range(11)]
            portal.cable(hoop, .024, sulphur, 7)
    for phase in (.26, .5, .74):
        offset = Y*(.413*cos(phase*pi))+X*(external*.599*sin(phase*pi))
        portal.tube(foot.lerp(top, 1/38)+offset, foot.lerp(top, 37/38)+offset, .021, wirecoat, 7)
portal.build("S2  /  Portal bogies, pinned trestles and recessed rail crossing")

truss = Part()
for sign in (-1, 1):
    y = sign*1.669
    for z in (head, crown):
        truss.box((midpoint, y, z), (span, .511, .414), wirecoat, .026)
        for side in (-1, 1):
            truss.box((midpoint, y, z+side*.224), (span+.021, .791, .087), paint, .012)
        for end in girder_ends:
            truss.box((end, y, z), (.237, .929, .679), redoxide, .017)
    truss.box((midpoint, y, crown+.314), (span-.151, .182, .111), brushed, .014)
    for j in range(16):
        x0, x1 = west+span*j/16, west+span*(j+1)/16
        lo, hi = (head, crown) if j % 2 else (crown, head)
        truss.bar((x0, y, lo), (x1, y, hi), .31, .289, sulphur, .018)
        truss.bar((x0, y, head), (x0, y, crown), .241, .198, paint, .016)
        joint = V((x0, y+sign*.282, lo))
        truss.box(joint, (.597, .09, .477), titanium, .017)
        for dx in (-.197, .197):
            for dz in (-.143, .143):
                bolt = joint+X*dx+Z*dz
                truss.tube(bolt, bolt+sign*.096*Y, .043, graphite, 6)
        if sign == 1 and j not in (13, 14, 15):
            truss.bar((x0, -y, head), (x0, y, head), .236, .181, wirecoat, .012)
            truss.bar((x0, y, head), (x1, -y, head), .097, .109, titanium, .009)
    truss.box((east, y, (head+crown)/2), (.362, .537, crown-head), paint, .021)
    truss.box((east, y, crown+.609), (.606, .638, .719), steel_blue, .037)
    truss.box((east-.323, y, crown+.548), (.148, .377, .471), graphite, .019)
    truss.tube((east, y, crown+.923), (east, y, crown+1.259), .136, beacon, 16)
    truss.tube((east, y, crown+1.24), (east, y, crown+1.294), .172, graphite, 16)
for z in (head, crown):
    truss.box((east, 0, z), (.441, 3.612, .442), paint, .023)
    truss.box((west, 0, z), (.441, 3.612, .442), paint, .023)
# One shadowed service walkway. Individual perforated treads at the camera end.
truss.box((midpoint, -2.431, head+.132), (span-.074, 1.032, .141), steel_blue, .014)
truss.box((midpoint, -2.893, head+.253), (span-.146, .081, .173), redoxide, .009)
for j in range(54):
    x = east-.234-j*.277
    truss.box((x, -2.463, head+.214), (.112, .806, .041), titanium, .003)
for j in range(22):
    p = V((west+.187+(span-.374)*j/21, -2.909, head+.168))
    truss.tube(p, p+1.168*Z, .044, sulphur, 10)
    if j != 21:
        for h in (.563, 1.137):
            truss.tube(p+h*Z, p+h*Z+X*((span-.374)/21), .041, sulphur, 10)
    if j % 3 == 0:
        truss.bar(p-Z*.136, p+.902*Y-Z*.698, .099, .071, wirecoat, .007)
        truss.box(p+Y*.186-Z*.169, (.544, .336, .244), graphite, .027)
        truss.box(p+Y*.186-Z*.291, (.481, .294, .046), ivory, .009)
# The trailing power festoon is most closely bunched beside its fixed end.
truss.box((midpoint, 2.236, crown-.133), (span, .197, .197), titanium, .012)
for j in range(13):
    x0 = west+.852+(j/13)**1.23*40.11
    x1 = west+.852+((j+1)/13)**1.23*40.11
    truss.box((x0, 2.236, crown-.209), (.313, .331, .366), graphite, .029)
    for offset in (-.091, .091):
        loop = [V((x0+(x1-x0)*i/17, 2.277+offset, crown-.317-(1.886-.077*j)*sin(pi*i/17)))
                for i in range(18)]
        truss.cable(loop, .047, gasket if offset > 0 else sleeve, 8)
truss.box((x1, 2.236, crown-.209), (.313, .331, .366), graphite, .029)
# Maintenance enclosure and a removable service deck on the counterweight
# end. Keep the trolley's two running rails continuous along the top chord.
enclosure = V((-65.176, -.223, head+1.291))
truss.box(enclosure-Z*.893, (5.616, 3.256, .31), steel_blue, .034)
truss.box(enclosure, (4.84, 2.351, 1.716), navy, .084)
for j in range(3):
    point = enclosure+X*((j-1)*1.513)-Y*1.181
    truss.box(point, (1.411, .104, 1.388), aged, .013)
    truss.box(point-Y*.053, (1.156, .093, .632), graphite, .018)
    for i in range(5):
        truss.box(point-Y*.119+Z*(i-2)*.111, (1.013, .066, .051), wirecoat, .006)
truss.box(enclosure+.928*Z, (5.232, 2.916, .158), titanium, .026)
for i in range(3):
    p = enclosure+X*(i-1)*1.317+1.031*Z
    truss.tube(p, p+Z*.269, .472, steel_blue, 20)
    truss.tube(p+.246*Z, p+.323*Z, .391, graphite, 20)
    for offset in (-.204, 0, .204):
        truss.box(p+.339*Z+X*offset, (.079, .736, .037), titanium)
for sign in (-1, 1):
    truss.bar(enclosure+sign*2.38*X-.881*Z, enclosure+sign*2.61*X-.737*Z+Y*1.73,
              .181, .184, titanium, .023)
    path = [enclosure+sign*X*2.31-Z*.079, enclosure+sign*X*2.72-Z*.296,
            enclosure+sign*X*2.93-Z*.577, enclosure+sign*X*2.93-Z*1.183,
            enclosure+sign*X*2.86-Z*1.39+Y*.728]
    truss.cable(path, .087, gasket, 8)
truss.build("S2  /  Double girders, catwalk and trailing power festoon")


hoist = Part()
cargo_x = -27.531
bottom = 3.238
box_top = bottom+2.75
trolley_z = crown+.858
container(hoist, (cargo_x, 0, bottom), (6.277, 3.104, 2.75), paint, "HX  117")
tied_cover(hoist, (cargo_x, 0, box_top+.016), (6.241, 3.087, .901), aged, strap)
for sign in (-1, 1):
    # Head carriage, wheel flanges and the split drums on its upper deck.
    p = V((cargo_x, sign*1.669, trolley_z))
    hoist.box(p+.189*Z, (5.623, .829, .579), wirecoat, .043)
    hoist.box(p+sign*.442*Y+Z*.163, (5.574, .136, .391), sulphur, .019)
    for side in (-1, 1):
        wheel = p+X*side*2.128-Z*.149
        hoist.tube(wheel-Y*.358, wheel+Y*.358, .338, graphite, 24)
        hoist.tube(wheel-Y*.44, wheel+Y*.44, .216, titanium, 20)
        hoist.bolts(wheel+Y*sign*.442, Y*sign, .138, 6, .03, graphite)
        hoist.box(wheel+Z*.618, (.801, .942, .364), steel_blue, .021)
    drum = V((cargo_x, sign*.736, trolley_z+1.183))
    hoist.tube(drum-2.177*X, drum+2.177*X, .464, graphite, 28)
    for j in range(32):
        q = drum+X*((j-15.5)*.113)
        hoist.tube(q-.046*X, q+.047*X, .49, steel_blue, 20)
    for side in (-1, 1):
        stop = drum+X*side*1.833
        hoist.tube(stop-.054*X, stop+.054*X, .596, redoxide, 24)
        stop = drum+X*side*2.144
        hoist.box(stop-.214*Z, (.323, .879, .938), titanium, .049)
        hoist.tube(stop, stop+.313*side*X, .351, graphite, 20)
        hoist.tube(stop+.264*side*X, stop+.564*side*X, .273, ivory, 20)
        hoist.bolts(stop+.567*side*X, X*side, .217, 8, .029, graphite)
    rail = V((cargo_x, 1.359*sign, box_top+.263))
    hoist.box(rail, (6.204, .287, .378), sulphur, .033)
    hoist.box(rail-Z*.178, (6.211, .322, .071), steel_blue, .009)
    for side in (-1, 1):
        lock = rail+side*3.006*X
        hoist.box(lock-.046*Z, (.338, .332, .453), graphite, .022)
        hoist.tube(lock-.214*Z, lock+.329*Z, .107, titanium, 12)
        hoist.tube(lock+.283*Z, lock+.417*Z, .151, redoxide, 12)
        # Each sheave is reeved back to the carriage, so the hanging load
        # is suspended at four actual pins rather than by virtual lines.
        headblock = V((cargo_x+1.911*side, .736*sign, box_top+.887))
        hoist.tube(headblock-.23*Y, headblock+.23*Y, .319, steel_blue, 24)
        hoist.loop(headblock, Y, .323, .039, graphite, 28)
        hoist.tube(headblock-.256*Y, headblock+.256*Y, .177, titanium, 16)
        for delta in (-1, 1):
            cheek = headblock+.231*delta*Y
            hoist.bar(cheek, cheek-.614*Z, .153, .121, wirecoat, .013)
            line = headblock+.33*delta*X
            target = V((cargo_x+side*1.871+delta*.328, .736*sign, trolley_z+.946))
            hoist.tube(line, target, .059, wire, 10)
            hoist.tube(target-.267*Z, target, .086, titanium, 12)
        hoist.bar(headblock-.532*Z, lock, .173, .149, brushed, .013)
for sign in (-1, 1):
    hoist.box((cargo_x+sign*1.911, 0, box_top+.369), (.512, 2.858, .297), sulphur, .027)
    hoist.box((cargo_x+sign*.857, 0, trolley_z+.521), (.671, 3.947, .291), wirecoat, .033)
hoist.box((cargo_x, 0, box_top+.442), (4.34, .527, .258), steel_blue, .031)
hoist.box((cargo_x, 0, box_top+.645), (1.051, .689, .343), ivory, .047)
hoist.box((cargo_x-.842, 0, box_top+.621), (.491, .474, .209), graphite, .027)
hoist.cable([V((cargo_x-.842+.188*sin(tau*j/9), .185*cos(tau*j/9), box_top+.713+j*.071))
             for j in range(190)], .029, gasket, 7)
hoist.box((cargo_x, 0, trolley_z+.421), (2.873, 1.84, .271), wirecoat, .033)
hoist.box((cargo_x-2.623, 0, trolley_z+.976), (.68, 3.9, 1.094), paint, .081)
for i in range(7):
    hoist.box((cargo_x-2.984, 0, trolley_z+.654+i*.106), (.068, 3.117, .051), graphite, .007)
# An independent service hook parks outboard of the working spreader.
# The two drive falls run around a pinned sheave in the lower block.
hook_pivot = V((-24.474, -2.793, head-.747))
hook_block = V((-24.474, -2.793, 5.874))
hoist.box(hook_pivot+.299*Z, (1.726, 1.298, .424), steel_blue, .051)
for sign in (-1, 1):
    p = hook_pivot+sign*.641*X
    hoist.bar(p, p+1.18*Y+.797*Z, .203, .247, paint, .021)
    hoist.bar(p, p+.751*Z, .173, .253, titanium, .019)
    hoist.tube(hook_pivot+.464*X*sign, hook_pivot+.609*X*sign, .414, redoxide, 24)
    hoist.tube(hook_pivot+.539*X*sign, hook_pivot+.719*X*sign, .239, graphite, 20)
    hoist.tube(hook_pivot+.33*X*sign, hook_block+.33*X*sign, .047, wire, 10)
    side = hook_block+Y*sign*.213
    hoist.box(side-.107*Z, (.837, .163, .883), sulphur, .063)
    hoist.tube(side, side+Y*sign*.171, .241, wirecoat, 16)
    hoist.tube(side+Y*sign*.151, side+Y*sign*.225, .137, brushed, 8)
    for j in range(3):
        tile = side-.392*Z+X*(j-1)*.229+Y*sign*.089
        hoist.bar(tile-X*.064-Z*.089, tile+X*.064+Z*.089, .091, .034, navy, .004, Y)
hoist.tube(hook_pivot-.551*X, hook_pivot+.551*X, .351, graphite, 24)
for i in range(9):
    p = hook_pivot+(i-4)*.091*X
    hoist.loop(p, X, .351, .036, wire, 18)
hoist.tube(hook_block-.164*Y, hook_block+.164*Y, .309, titanium, 24)
hoist.tube(hook_block-.261*Z, hook_block-.793*Z, .209, graphite, 20, .146)
hoist.tube(hook_block-.674*Z, hook_block-.826*Z, .189, brushed, 20)
bend = hook_block-Z*.794
hook_path = [bend, bend-Z*.157, bend-X*.217-Z*.373, bend-X*.287-Z*.565,
             bend-X*.229-Z*.757, bend-X*.076-Z*.839, bend+X*.143-Z*.804,
             bend+X*.317-Z*.617, bend+X*.353-Z*.43]
hoist.cable(hook_path, .112, heated, 12)
hoist.tube(hook_path[-1]-.046*Z, hook_path[-1]+.199*Z, .113, titanium, 12, .029)
hoist.bar(bend-.113*Z, hook_path[-1]+.037*Z, .068, .096, sulphur, .016)
# Gearbox heat shields, hanging maintenance line and terminal power cabinet.
motor = V((-29.976, 0, trolley_z+1.478))
hoist.box(motor, (1.017, 3.492, .573), navy, .113)
for sign in (-1, 1):
    p = motor+sign*1.142*Y
    hoist.box(p+.281*Z, (1.349, 1.081, .178), aged, .047)
    for i in range(4):
        q = p+Z*.423+X*(i-1.5)*.223
        hoist.box(q, (.131, .979, .139), titanium, .013)
    hoist.cable([p+Z*.111+X*.457, p+Z*.194+X*.839, p-.027*Z+X*1.063,
                 p-.426*Z+X*1.236], .084, gasket, 9)
hoist.build("S2  /  Reeved lifting carriage, twistlock spreader and HX 117")


origin = group("S1   /   Protected transfer", (154, -727, floor_z))

# The unloaded transfer tunnel stays folded in its transport cradles behind
# the western blast screen. Two coupled tables can carry it sideways.
s1axis = V((-55, 31.631, 6.819))
for x in (-62.4, -47.6):
    unit = bpy.data.objects.new("S1  /  Coupled tunnel transporter", carrier_obj.data)
    unit.parent = origin
    unit.location = (x, s1axis.y, 0)
    unit.rotation_euler.z = pi/2
    layer.objects.link(unit)

drum = Part()
drum.tube(s1axis-10.49*X, s1axis+10.49*X, 4.206, graphite, 48)
for side in (-1, 1):
    mount_face = s1axis+X*(side*7.4)
    pedestal = mount_face-Z*5.014
    drum.box(pedestal, (3.701, 6.189, .256), wirecoat, .046)
    drum.box(pedestal+.193*Z, (3.591, 4.299, .192), sulphur, .023)
    for sign in (-1, 1):
        root = pedestal+Y*sign*3.318
        brace = mount_face+Y*sign*3.829-Z*2.611
        drum.box(root, (2.998, 1.086, .237), steel_blue, .027)
        for shift in (-1.19, 1.19):
            drum.bar(root+X*shift, brace+X*shift, .324, .422, paint, .026)
            drum.bar(root+X*shift-sign*1.119*Y, brace+X*shift, .184, .238, sulphur, .019)
            drum.bar(root+X*shift, mount_face+X*shift*.33+Y*sign*3.644-Z*2.98,
                     .136, .165, brushed, .014)
        drum.bar(brace-1.52*X, brace+1.52*X, .611, .519, graphite, .049)
        drum.bar(brace-1.594*X, brace+1.594*X, .427, .443, redoxide, .031)
        drum.tube(brace-1.66*X, brace+1.66*X, .164, titanium, 12)
    drum.lathe(mount_face, X, [(-.711, 4.19), (-.624, 4.607), (-.527, 4.731),
                               (.527, 4.731), (.624, 4.607), (.711, 4.19)], wirecoat, 64)
    for row in (-1, 1):
        drum.loop(mount_face+X*(.509*row), X, 4.729, .083, brushed, 56)
    for step in range(20):
        ray = Y*cos(tau*step/20)+Z*sin(tau*step/20)
        q = mount_face+4.744*ray
        drum.bar(q-.417*X, q+.417*X, .166, .057, titanium, 0, ray)

# Compressed Beta-cloth folds nest between rigid collars. Their pitch closes
# up at both ends where the flights of the folded section pack together.
for start, end, ribs in ((-10.37, -7.948, 6), (-6.852, 6.852, 27), (7.948, 10.37, 6)):
    profile = []
    for j in range(ribs):
        for u, r in ((0, 4.264), (.132, 4.336), (.683, 4.581), (.859, 4.566)):
            position = (j+u)/ribs
            q = position-.017*sin(position*tau)
            profile.append((start+(end-start)*q, r+rng.uniform(-.023, .019)))
    profile.append((end, 4.27))
    drum.lathe(s1axis, X, profile, fabric if ribs > 10 else silver, 72, .062)
for dx in (-9.113, -5.214, -2.617, 1.413, 4.931, 9.189):
    collar = s1axis+X*dx
    drum.lathe(collar, X, [(-.129, 4.453), (-.129, 4.636), (.129, 4.636), (.129, 4.453)],
               strap if dx < 0 else heated, 56)
    on_face = collar-4.653*Y
    ratchet(drum, on_face, -Y, X, 1.46)
for sign in (-1, 1):
    axis = X*sign
    cap = s1axis + axis*10.41
    drum.tube(cap, cap+.412*axis, 4.637, titanium, 48)
    drum.tube(cap+.398*axis, cap+.585*axis, 4.339, graphite, 48)
    drum.tube(cap+.571*axis, cap+.647*axis, 3.918, paint, 48)
    drum.loop(cap+.643*axis, X, 3.812, .131, alu, 48)
    drum.tube(cap+.639*axis, cap+.841*axis, 3.326, steel_blue, 40, 2.921)
    drum.tube(cap+.812*axis, cap+.939*axis, 2.911, titanium, 32)
    drum.tube(cap+.919*axis, cap+1.02*axis, 2.637, ivory, 24)
    drum.loop(cap+1.03*axis, X, 2.52, .094, graphite, 40)
    for j in range(16):
        ray = Y*cos(tau*j/16)+Z*sin(tau*j/16)
        anchor = cap+ray*4.313+.573*axis
        drum.bar(anchor, cap+ray*3.917+.701*axis, .183, .173, brushed, .013, axis)
        drum.bar(cap+ray*3.763+.661*axis, cap+ray*3.172+.853*axis,
                 .143, .121, titanium, .009, axis)
        drum.tube(anchor-.213*axis, anchor+.103*axis, .154, redoxide if j % 4 == 0 else wirecoat, 8)
        drum.tube(anchor, anchor+.157*axis, .081, alu, 6)
    for side in (-1, 1):
        rail = cap+axis*1.086+Y*side*1.038
        drum.bar(rail-2.486*Z, rail+2.486*Z, .182, .184, redoxide, .015)
        drum.bar(rail-2.471*Z, rail+2.476*Z, .061, .196, titanium, 0)
        for dz in (-2.316, .163, 2.316):
            drum.box(rail+dz*Z, (.313, .448, .242), graphite, .014)
            drum.tube(rail+dz*Z, rail+dz*Z+axis*.196, .087, brushed, 6)
    drum.box(cap+1.046*axis-.038*Z, (.113, 1.789, 1.069), wirecoat, .041)
    mark("T  17", cap+1.127*axis+.104*Z, axis, .507, white)
    mark("LOCKED", cap+1.124*axis-.294*Z, axis, .183, white)

# Folded service ladders and removable heat covers travel on the outside.
for side in (-1, 1):
    outward = side*Y
    p = s1axis+outward*4.661+.619*Z
    for height in (-.511, .511):
        drum.bar(p-9.913*X+height*Z, p+9.913*X+height*Z, .204, .187, graphite, .019)
    for i in range(18):
        start = p+X*(i-9)*1.084
        sign = 1 if i % 2 else -1
        drum.bar(start+Z*sign*.519, start+X*1.084-Z*sign*.519, .143, .104, titanium, .009)
    for dx in (-9.644, -7.4, -2.281, 2.175, 7.4, 9.644):
        q = p+dx*X
        drum.box(q, (.299, .588, 1.351), wirecoat, .028)
        drum.box(q+outward*.311, (.173, .092, 1.153), redoxide, .009)
    rail = s1axis + outward*2.52+Z*4.066
    drum.box(rail, (15.162, 1.079, .471), wirecoat, .033)
    for i in range(6):
        q = rail+X*(i-2.5)*2.456
        drum.box(q+Z*.282, (2.37, .94, .188), ivory, .023)
        drum.box(q+Z*.391, (.149, .977, .066), strap, .006)
    for dx in (-7.4, -2.61, 1.461, 7.4):
        drum.bar(rail+dx*X, s1axis+dx*X+outward*2.032+Z*3.871, .241, .206, titanium, .017)
drum.build("S1  /  Folded T17, twin saddles and transit locks")

lift_x, lift_y = -58.56, 15.384
crawler = bpy.data.objects.new("S1  /  Mobile derrick, outboard truck", carrier_obj.data)
crawler.parent = origin
crawler.location = (lift_x, lift_y, 0)
layer.objects.link(crawler)
derrick = Part()
mount_point = V((lift_x, lift_y, 1.703))
for side in (-1, 1):
    for sign in (-1, 1):
        jack = mount_point+X*side*3.197+Y*sign*3.197
        derrick.bar(jack, jack-Y*sign*1.986, .374, .384, wirecoat, .019)
        derrick.tube(jack-.423*Z, jack+.261*Z, .269, sulphur, 12)
        derrick.tube(jack+.079*Z, jack-1.56*Z, .139, mirror, 12)
        derrick.tube(jack-1.71*Z, jack-1.496*Z, .537, graphite, 12, .383)
derrick.tube(mount_point, mount_point+.418*Z, 1.449, graphite, 24)
derrick.tube(mount_point+.393*Z, mount_point+.759*Z, 1.36, sulphur, 24)
derrick.box(mount_point+Z*1.07, (3.77, 3.341, .781), wirecoat, .057)
derrick.box(mount_point+Z*1.561-Y*1.002, (3.768, 1.237, 1.182), redoxide, .079)
pivot = mount_point+.666*Y+1.995*Z
tip = mount_point-2.113*X+10.058*Y+9.756*Z
arm_axis = (tip-pivot).normalized()
arm_side = arm_axis.cross(Z).normalized()
arm_up = arm_side.cross(arm_axis)
for sign in (-1, 1):
    derrick.bar(pivot+.687*sign*arm_side, mount_point+1.062*Z+.721*sign*X, .473, .426, paint, .031)
    p = mount_point+X*sign*1.491+Z*1.579+Y*1.493
    q = pivot.lerp(tip, .471)+arm_side*sign*.496-arm_up*.411
    derrick.tube(p, q, .123, mirror, 16)
    derrick.tube(p, p.lerp(q, .659), .191, sulphur, 16)
    derrick.tube(p.lerp(q, .612), p.lerp(q, .691), .213, graphite, 16)
derrick.tube(pivot-arm_side*1.104, pivot+arm_side*1.104, .377, graphite, 20)
for i, (lo, hi, height, mat) in enumerate([(.0, .484, 1.05, sulphur), (.46, .757, .827, wirecoat),
                                            (.726, 1., .624, ivory)]):
    p, q = pivot.lerp(tip, lo), pivot.lerp(tip, hi)
    derrick.bar(p, q, height*.883, height, mat, .071, arm_up)
    derrick.bar(q-arm_axis*.24, q, height*.972, height*1.11, graphite, .023, arm_up)
    for sign in (-1, 1):
        path = sign*arm_side*height*.468
        derrick.tube(p+path, q+path, .049, brushed, 8)
for sign in (-1, 1):
    pulley = tip+arm_side*sign*.439
    derrick.tube(pulley-.144*arm_side, pulley+.144*arm_side, .413, steel_blue, 16)
    derrick.tube(pulley-.161*arm_side, pulley+.161*arm_side, .216, redoxide, 12)
    fairlead = pivot+arm_side*sign*.513+.599*arm_up
    derrick.tube(fairlead, pulley+.351*arm_up, .037, wire, 8)
    derrick.tube(pulley+.296*Y, tip+Y*.296+arm_side*sign*.21-4.738*Z, .039, wire, 8)
headblock = tip+Y*.296-4.858*Z
derrick.box(headblock, (.711, .481, .618), sulphur, .073)
derrick.loop(headblock-.452*Z, Y, .254, .071, steel_blue, 20)
derrick.box(mount_point-X*2.616+Z*.703, (1.282, 2.741, 1.378), ivory, .054)
for i in range(9):
    derrick.box(mount_point-X*3.266+Y*(i-4)*.253+Z*.739, (.061, .153, .921), graphite, .012)
derrick.tube(mount_point-X*2.438+1.311*Z, mount_point-X*2.438+3.83*Z, .071, titanium)
derrick.tube(mount_point-X*2.438+3.781*Z, mount_point-X*2.438+4.15*Z, .151, beacon)
# Pin the heel of the luffing boom above the two winding drums.
derrick.bar(pivot+.611*arm_up-.711*arm_side, pivot+.611*arm_up+.711*arm_side,
            .214, .184, graphite, .019, arm_axis)
for sign in (-1, 1):
    p = pivot+arm_side*sign*.514
    derrick.bar(p, p+.646*arm_up, .142, .141, wirecoat, .013, arm_axis)
    winch = mount_point+X*sign*.969-Y*1.031+2.387*Z
    derrick.tube(winch-.569*X, winch+.569*X, .339, graphite, 20)
    for k in range(9):
        derrick.loop(winch+X*(k-4)*.1, X, .333, .052, wire, 16)
    derrick.tube(winch+.304*Z, p+.608*arm_up, .042, gasket, 8)
    for hand in (-1, 1):
        derrick.tube(winch+hand*.543*X, winch+hand*.623*X, .422, steel_blue, 16)
derrick.build("S1  /  Jacked service derrick, telescoping jib and falls")

baffles = Part()
normal = V((.904, -.428, 0)).normalized()
along = Z.cross(normal)
basis = Matrix((normal, along, Z)).transposed()
for i in range(8):
    p = V((-42.77, 13.423, 0)) + along*(4.131*i)
    baffles.box(p+.163*Z, (2.671, 4.06, .361), wirecoat, .038, basis)
    baffles.box(p+normal*.823+1.532*Z, (.481, 4.081, 2.668), tread, .051, basis)
    for h in (.543, 1.414, 2.285):
        baffles.box(p+normal*1.089+Z*h, (.109, 3.963, .831), heated, .012, basis)
    for side in (-1, 1):
        joint = p+along*side*1.703
        baffles.bar(joint-normal*1.129+Z*.258, joint+normal*.616+Z*2.617,
                    .223, .269, titanium, .012)
        baffles.box(joint+normal*.587+Z*1.593, (.263, .241, 2.453), wirecoat, .013, basis)
    baffles.box(p+normal*.824+2.895*Z, (.598, 4.063, .149), redoxide, .012, basis)
baffles.build("S1  /  Removable deflectors between the hot zone and transit cargo")

# Stowage case and external test equipment for the sealed, unexpanded tunnel.
test = Part()
tester = V((-68.471, 22.143, 0))
deck_truck(test, tester)
hardcase(test, tester-X*.964+Z*1.711, (2.365, 1.908, 1.494), navy, True)
tied_cover(test, tester-X*.964+Z*2.533, (2.396, 1.947, .741), silver, strap)
for dx in (.742, 1.59):
    for sign in (-1, 1):
        p = tester+X*dx+Y*sign*.487+Z*.961
        test.tube(p, p+1.836*Z, .353, titanium, 20, .324)
        test.lathe(p, Z, [(.217+i*.084, .369) for i in range(18)], fabric, 22, .033)
        for h in (.219, .863, 1.56):
            test.tube(p+h*Z, p+(h+.099)*Z, .398, wirecoat, 20)
        test.tube(p+1.806*Z, p+1.94*Z, .243, redoxide, 12)
        test.tube(p+1.93*Z, p+2.119*Z, .118, graphite, 12)
for sign in (-1, 1):
    q = tester+Y*sign*.907+Z*1.951
    test.box(q+X*1.124, (2.018, .137, .274), sulphur, .019)
    test.box(q+X*1.97, (.162, .171, 1.983), steel_blue, .019)
    test.box(q+X*.293, (.163, .174, 1.983), steel_blue, .019)
test.box(tester+1.177*X+Y*1.03+1.697*Z, (1.977, .272, 1.237), wirecoat, .029)
source = s1axis - 11.12*X-3.736*Y-1.991*Z
test.box(source, (.691, 1.182, .747), navy, .039)
for sign in (-1, 1):
    q = source+Y*sign*.324
    start = tester+X*(1.093+sign*.338)+Y*1.177+Z*1.711
    test.tube(q+.084*X, q-.46*X, .235, titanium, 16)
    test.tube(q-.417*X, q-.631*X, .158, seal, 16)
    test.tube(start-.169*Y, start+.198*Y, .157, titanium, 16)
    loose = [start+.157*Y, start+.772*Y, start+Y*1.004-Z*.652,
             V((-67.416+sign*.301, 24.837, .106)), V((-68.977+sign*.239, 25.47, .106)),
             V((-69.029+sign*.203, 26.417, .106)), V((-68.596, 27.177+sign*.188, .838)),
             q-1.834*X-1.062*Z, q-1.343*X-.079*Z, q-.598*X]
    test.cable(rounded_lead(loose), .104, sleeve if sign > 0 else gasket, 10)
for side in (-1, 1):
    q = V((-74.831, 18.612+side*1.173, 0))
    test.box(q+.104*Z, (2.911, 2.017, .22), wirecoat, .018)
    hardcase(test, q+Z*.847, (2.662, 1.818, 1.276), paint, True)
test.build("S1  /  Ground test bottles, sealed cases and decoupling lines")


