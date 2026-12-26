"""Vertical roll-out arrays and the western shielded power station, in metres."""

# The PV laminates use their own metre-space coordinates. A strip stays registered
# with its printed cells when the azimuth and elevation of the head change.
pv_glass = material("PV / ceria cover glass", (.009, .017, .037), .25, .302)
pv_nodes = pv_glass.node_tree
pv_surface = pv_nodes.nodes["Principled BSDF"]
pv_surface.inputs["IOR"].default_value = 1.32
pv_surface.inputs["Specular IOR Level"].default_value = .18
pv_uv = pv_nodes.nodes.new("ShaderNodeTexCoord")
pv_uv.location = (-800, 300)
pv_dies = pv_nodes.nodes.new("ShaderNodeTexBrick")
pv_dies.location = (-570, 300)
pv_dies.offset = 0
pv_dies.inputs[1].default_value = (.006, .013, .029, 1)
pv_dies.inputs[2].default_value = (.015, .021, .042, 1)
pv_dies.inputs[3].default_value = (.067, .069, .071, 1)
pv_dies.inputs["Scale"].default_value = 1
pv_dies.inputs["Brick Width"].default_value = .233
pv_dies.inputs["Row Height"].default_value = .151
pv_dies.inputs["Mortar Size"].default_value = .0013
pv_nodes.links.new(pv_uv.outputs["Object"], pv_dies.inputs["Vector"])
pv_nodes.links.new(pv_dies.outputs["Color"], pv_surface.inputs["Base Color"])
pv_foil = material("PV / polyimide backsheet", (.489, .238, .063), .412, .451, 71)
pv_sleeve = material("PV / basalt carbon tow", (.057, .057, .049), .285, .472, 97)


pv_tandem = pv_glass.copy()
pv_tandem.name = "EV / thin film laminate"
pv_dark_dies = pv_tandem.node_tree.nodes[pv_dies.name]
pv_dark_dies.inputs[1].default_value = (.007, .012, .014, 1)
pv_dark_dies.inputs[2].default_value = (.018, .024, .029, 1)
pv_back = material("PV / silica cloth cover", (.639, .616, .529), .119, .603, 56)


def grid_pad(x, y, radius):
    # The buried toe and the bearing seat follow the low and high side of each
    # footing separately. The loose skirt meets the local slope all around.
    shoe = survey_foot(x, y)
    bank = []
    samples = []
    for j in range(20):
        v = rotate(j*tau/20) @ X
        width = min(radius, 1.72) * (.71 + .12*sin(5*j+x) + .07*cos(2*j+y))
        at = shoe + v*(radius + .42*width)
        grade = survey_foot(at.x, at.y)
        samples.append(grade.z)
        bank.extend((grade-v*.59*width-.31*Z, grade-v*.23*width+.31*width*Z,
                     grade+v*.63*width-.49*Z))
    faces = []
    for j in range(20):
        a, b = j*3, (j+1)%20*3
        faces.extend(((a, a+1, b+1, b), (a+1, a+2, b+2, b+1)))
    solid(bank, faces, crush)
    top = max(samples) + .49
    round_bin(shoe, min(samples)-shoe.z-1.04, top-shoe.z, radius, ceramic, 20)
    seat = V((x, y, top))
    taper(seat, radius, radius*.78, .29, weathered, 20)
    round_bin(seat, .27, .391, radius*.79, steel, 20)
    return seat + .391*Z


def pv_cassette(name, root, frame, width, travel, phase):
    # One reel, two rolled tape-spring guides and a tension bar. The working
    # surface is tangent to the drum. Shorter strokes retain more blanket.
    span, lift, face = frame.transposed()
    half = width*.5
    radius = .574 + .196*(1-travel/81)
    drum = root - face*radius
    header = root + lift*travel
    axial(drum-span*half, drum+span*half, radius, pv_foil, 24)
    axial(header-span*(half+.26), header+span*(half+.26), .181, nickel, 14)
    for side in (-1, 1):
        edge = span*side
        axle = drum + edge*(half+.106)
        axial(axle-edge*.19, axle+edge*.086, radius+.126, steel, 16)
        axial(axle+edge*.079, axle+edge*.194, .37, ochre, 12)
        axial(axle+edge*.18, axle+edge*.247, .196, dark, 10)
        chord(axle, axle-face*1.49, .297, .247, alu)
        rail = root + edge*(half+.098) - face*.18
        end = rail + lift*travel
        axial(rail, end, .085, pv_sleeve, 8)
        axial(rail+.075*face, end+.075*face, .033, mirror, 6)
        axial(end-face*.38, end+face*.18, .193, oxide, 10)
        axial(end, end-face*1.96, .113, alu, 8)
        axial(rail, rail+lift*1.73, .172, alu, 12)
        axial(rail+lift*1.68, rail+lift*2.08, .19, orange, 10)
        for h in (.19, .46, .81):
            join = rail + lift*travel*h
            axial(join-lift*.14, join+lift*.14, .121, nickel, 8)
        line([axle, axle-lift*.95+face*.11, axle-lift*1.14-face*.67,
              axle-lift*.43-face*1.52], .057, dark)
    for stripe in (-.35, .35):
        at = drum + span*(width*stripe)
        axial(at-span*.073, at+span*.073, radius+.012, ribbon, 24)

    # Physical laminate joints reveal the copper traces. Broad camber and
    # alternating folds die out at both rails and at the two clamped ends.
    segmented = not name.startswith("S10")
    columns = 2*round(width/3.06)
    rows = round((travel-.12)/1.19)
    sheet, front, tiles = [], [], []
    for j in range(rows+1):
        v = j/rows
        row = []
        for i in range(columns+1):
            u = i/columns
            wrinkle = .029*sin(13*u+phase+8*v) + .012*(-1)**j
            recess = (.159 + wrinkle)*sin(pi*u)*sin(pi*v)
            row.append(V((width*(u-.5), .01+(travel-.12)*v, -recess-.001)))
        sheet.append(row)
    for j in range(rows):
        for i in range(columns):
            corners = (sheet[j][i], sheet[j][i+1], sheet[j+1][i+1], sheet[j+1][i])
            backing = ribbon if (j//6+i+phase)%7 == 0 else pv_foil
            if segmented:
                if i in (0, columns-1):
                    backing = pv_foil
                else:
                    backing = wrap if (j//6+phase)%3 == 0 else pv_back
                if j and j%6 == 0:
                    # Open hinge gap above each batten. The side tapes and
                    # the return cables are continuous across the break.
                    corners = (corners[0]+Y*.466, corners[1]+Y*.466, *corners[2:])
            solid([root + frame@p for p in corners], [(0, 3, 2, 1)], backing)
            start = len(front)
            for p, dx, dy in zip(corners, (1,-1,-1,1), (1,1,-1,-1)):
                front.append(p + V((.012*dx, .011*dy, .009)))
            tiles.append((start, start+1, start+2, start+3))
        if j and j%6 == 0:
            cross = root + lift*sheet[j][0].y - face*.266
            axial(cross-span*(half+.097), cross+span*(half+.097), .061, alu, 8)
            if segmented:
                box(cross+lift*.106, (width+.159, .247, .206), nickel, 0, frame)
                lug = cross + span*half*(.735 if phase%2 else -.735)
                box(lug-face*.172, (.763, .617, .55), frame_dark, 0, frame)
                box(lug-face*.46, (.609, .527, .063), ochre, 0, frame)
                slack = min(6, rows-j)*travel/rows
                line([lug, lug-face*.697+lift*.831, lug-face*.497+lift*slack*.753,
                      lug+lift*slack], .088, dark)
                for sign in (-1, 1):
                    link = cross + span*sign*(half+.079)
                    axial(link, link-span*sign*1.59-lift*1.28, .091, alu, 8)
                    axial(link-span*sign*1.59-lift*1.28, link-lift*2.72, .088, steel, 8)
            for i in range(columns):
                a, b = (root + frame@p + face*.015 for p in sheet[j][i:i+2])
                solid([a, b, b+lift*.047, a+lift*.047], [(0, 1, 2, 3)], busbar)
    glass_type = pv_tandem if name.startswith(("E04", "E07")) else pv_glass
    obj = part(name + " / rolled cell strings", front, tiles, glass_type)
    obj.location = root
    obj.rotation_euler = frame.to_euler()

    # Collector strips, strain relief on the return face and terminal boxes.
    for side in (-1, 1):
        foot = root + span*side*(half-.044) + face*.019
        box(foot+lift*travel*.5, (.092, travel-.08, .031), ribbon, 0, frame)
        foot -= .308*face
        axial(foot, foot+lift*travel, .052, busbar, 6)
        box(foot+lift*.62, (.33, .75, .39), frame_dark, 0, frame)
    if segmented:
        for sign in (-1, 1):
            lead = root+sign*span*width*.242-face*.334
            axial(lead, lead+lift*travel, .115, busbar, 8)
            axial(lead, lead+lift*travel*.16, .174, ribbon, 8)
        for k in range(3):
            point = root - face*.488 + lift*(travel*(k+.5)/3)
            box(point, (.917, 1.737, .534), weathered, 0, frame)
            box(point-face*.294, (.802, 1.396, .084), pv_back, 0, frame)
            for sign in (-1, 1):
                axial(point, point+span*sign*(half+.073)+face*.317, .121, nickel, 8)
    for k in range(2):
        a = header - face*2.12 + span*(half+.098)*(2*k-1)
        b = root - face*1.99 + span*(half+.098)*(1-2*k)
        axial(a, b, .086 if segmented else .039, steel, 6)
        axial(a, a.lerp(b, .048), .084, alu, 8)

def pv_station(name, x, y, height, azimuth, tilt, pitch, west, east):
    span = rotate(-radians(azimuth)) @ X
    toward = span.cross(Z)
    lift = Z*cos(radians(tilt)) - toward*sin(radians(tilt))
    face = span.cross(lift)
    frame = Matrix((span, lift, face)).transposed()
    bearing = grid_pad(x, y, 3.84)
    center = bearing + Z*max(7.58, .147*height)
    length = (height - (center.z-bearing.z))/lift.z
    crown = center + lift*length
    bench = center - 3.08*Z

    # Four independently levelled outriggers take the overturning load.
    for j in range(4):
        reach = rotate((j+.5)*pi/2) @ span
        at = bearing + reach*(7.45 + height*.024)
        jack = grid_pad(at.x, at.y, 1.26)
        lug = bench + reach*1.58 - .45*Z
        round_bin(jack, 0, .67, .574, oxide, 12)
        leg = jack + .56*Z
        axial(leg, lug, .255, steel, 12)
        axial(leg, leg.lerp(lug, .49), .392, wrap, 12)
        axial(leg.lerp(lug, .449), leg.lerp(lug, .521), .436, ochre_oxide, 12)
        axial(leg.lerp(lug, .83), lug, .326, alu, 12)
        chord(leg, bearing+reach*2.29+.47*Z, .327, .472, weathered)
        for a in range(6):
            bolt = jack + (rotate(a*tau/6) @ X)*.792
            round_bin(bolt, -.065, .112, .087, alu, 6)
    axial(bearing, bench, 1.841, oxide, 24)
    for h, r, m in [(0, 2.62, steel), (.58, 2.16, wrap), (1.08, 2, orange)]:
        round_bin(bearing, h, h+.614, r, m, 28)
    round_bin(bench, -.65, -.11, 2.847, weathered, 24)
    round_bin(bench, -.14, .106, 3.88, steel, 32)
    round_bin(bench, .09, .618, 2.297, alu)
    round_bin(bench, .61, .82, 2.39, frame_dark)
    round_bin(bench, .8, 1.163, 2.237, ochre)
    for j in range(16):
        v = rotate(tau*j/16) @ span
        rail = bench + v*3.754
        round_bin(rail, .09, 1.24, .045, steel, 6)
        if j != 3:
            other = bench + (rotate(tau/16) @ v)*3.754
            for z in (.61, 1.22):
                axial(rail+Z*z, other+Z*z, .041, ochre, 6)
        box(bench+v*2.231+.42*Z, (.28, .37, .26), steel, 0, axis_frame(v))

    # A service ladder, geared turntable, twin elevation cheeks and clevis pins.
    climb = rotate(3.5*tau/16) @ span
    ladder_at = bench + climb*3.86
    start = grid_pad(ladder_at.x, ladder_at.y, .72)
    ladder(start, ladder_at+1.23*Z, Z.cross(climb))
    for side in (-1, 1):
        pin = center + span*side*1.78
        chord(pin-2.25*Z, pin, .63, 1.31, weathered)
        axial(pin-.51*span, pin+.51*span, .952, steel, 20)
        axial(pin-.563*span, pin+.563*span, .688, nickel, 16)
        axial(pin-.61*span, pin+.61*span, .374, dark, 12)
        clutch = pin + side*span*3.07
        a = bench + span*side*1.461 + .97*Z
        axial(a, clutch, .184, alu, 12)
        axial(a, a.lerp(clutch, .56), .274, ochre_oxide, 12)

    # Overlapping nested tubes, exposed chrome rams, wipers and keeper rings.
    stages = round(length/8.7)
    for j in range(stages):
        radius = 1.38 - .86*j/stages
        a = center + lift*length*j/stages
        b = center + lift*length*(j+1)/stages
        axial(a, b, radius, alu, 18)
        axial(a, a.lerp(b, .572), radius+.025, pv_sleeve, 18)
        axial(a+lift*.28, a+lift*.47, radius+.063, nickel, 18)
        axial(b-.414*lift, b-.103*lift, radius+.115, steel, 18)
        axial(b-.114*lift, b+.097*lift, radius+.083, orange if j%3==0 else wrap, 18)
        for side in (-1, 1):
            off = span*side*(radius+.077)
            axial(a+off, b+off, .088, nickel, 8)
            box(b+off-.303*lift, (.271, .94, .369), weathered, 0, frame)
    axial(crown-.32*lift, crown+.171*lift, 1.02, steel, 20)
    axial(crown, crown+1.41*lift, .117, nickel, 10)
    axial(crown+1.39*lift, crown+1.67*lift, .144, red, 10)

    for side, profile in [(-1, west), (1, east)]:
        along = span*side
        # Two strips of flexible conductor follow the sliding mast down into
        # the bearing. The slack loops avoid wrapping around the rotating joint.
        spine = center + along*.34
        axial(spine-face*1.56, crown+along*.34-face*.85, .105, dark, 8)
        line([spine-face*1.56, spine-.41*lift-face*2.37,
              bench+along*.73-face*2.4+1.23*Z, bench+along*.9-.49*Z], .137, ribbon)
        for k, extension in enumerate(profile):
            start = center + along*(2.38+k*pitch)
            tip = start + along*pitch
            bar = (start+tip)*.5
            reach = extension*length
            box(bar, (pitch, 1.105, .76), pv_sleeve, 0, frame)
            for offset in (-.47, .47):
                a = start + lift*offset
                axial(a, a+along*pitch, .156, nickel, 10)
            axial(tip-.702*lift, tip+.704*lift, .376, alu, 12)
            axial(tip-.167*lift, tip+.171*lift, .417, orange, 12)
            # Upper bridles suspend each independent header. The return stays
            # run behind the rolled sheets, clear of the working cell faces.
            apex = tip - along*.333 + lift*reach
            axial(crown, apex, .068, nickel, 8)
            axial(apex, apex.lerp(crown, .106), .122, weathered, 8)
            if k == 0 or k == len(profile)-1:
                stay = center + lift*(length*(.46 if k == 0 else .78)) - face*.695
                axial(tip, stay, .106, alu, 8)
                axial(tip, tip.lerp(stay, .082), .193, steel, 10)
            pv_cassette(name, bar + face*2.187, frame, pitch-.86, reach,
                        2*k + (side+1)//2)
        axial(center, center+along*2.49, .49, oxide, 16)
        axial(center+along*2.286, center+along*2.57, .733, alu, 16)
        line([center+along*2.019+face*.69, center+along*2.612+face*1.46-lift*.836,
              center+along*4.168+face*.41-lift*.533, tip+face*.405-lift*.425], .106, dark)

    # Each pair of DC cabinets sits on its own screw piles. The power and
    # control looms enter separate shielded glands below the azimuth joint.
    skid = bearing - toward*11.97
    legs = [grid_pad(skid.x+dx, skid.y+dy, .62) for dx in (-3.04, 3.04) for dy in (-1.31, 1.31)]
    deck = V((skid.x, skid.y, max(p.z for p in legs)+.72))
    for leg in legs:
        axial(leg, V((leg.x, leg.y, deck.z)), .189, steel, 10)
    box(deck-.18*Z, (7.31, 3.547, .378), weathered)
    for side in (-1, 1):
        cabinet = deck + X*1.743*side
        switchboard(cabinet, 3.17, 2.837 if side<0 else 3.658)
        entry = bench - toward*1.96 + span*side*.439
        line([entry+.177*Z, entry-.88*Z, bearing-toward*3.89+span*side*.49+1.63*Z,
              cabinet+toward*2.39+Z*.627, cabinet+Z*.875], .175, dark if side<0 else tube)
    finish(name)



def collector_mount(x, y, height, span):
    seat = grid_pad(x, y, 3.21)
    head = seat + Z*height
    axial(seat, head, 1.32, pv_sleeve, 24)
    for h, r, m in [(0, 2.64, steel), (.82, 2.11, ochre), (1.26, 2.3, wrap),
                    (height*.64, 1.57, nickel), (height-2.26, 1.84, orange),
                    (height-1.67, 2.078, steel)]:
        round_bin(seat, h, h+.911, r, m, 24)
    for k in range(3):
        d = rotate(k*tau/3) @ span
        p = seat + d*6.96
        foot = grid_pad(p.x, p.y, 1.087)
        at = seat + d*1.113 + .603*height*Z
        axial(foot, at, .366, weathered, 12)
        axial(foot, foot.lerp(at,.37), .49, wrap, 12)
        axial(foot.lerp(at,.34), foot.lerp(at,.41), .534, ochre_oxide, 12)
        chord(foot+.21*Z, seat+d*2.126+.42*Z, .367, .462, alu)
    axial(head-span*2.61, head+span*2.61, 1.433, nickel, 24)
    for side in (-1, 1):
        a = head+side*span*2.45
        axial(a-span*.31, a+span*.31, 1.624, steel, 20)
        axial(a-span*.424, a+span*.424, .852, ochre, 16)
        line([a, a+span*side*.46-Z*1.84, seat+span*side*1.67+height*.45*Z,
              seat+span*side*2.271+.64*Z], .189, dark)
    return head


def split_wings(name, x, y, yaw, tilt, width, blades):
    # Each cartridge is gimballed at its own heel. Separate end bars let the
    # outboard pair open first without sweeping through the inner blankets.
    span = rotate(-radians(yaw)) @ X
    lift = Z*cos(radians(tilt)) - span.cross(Z)*sin(radians(tilt))
    face = span.cross(lift)
    pivot = collector_mount(x, y, 11.56, span)
    crown = pivot + lift*(max(length for a,length in blades)*.85)
    axial(pivot, crown, .562, alu, 16)
    axial(pivot, pivot.lerp(crown,.624), .792, pv_sleeve, 16)
    axial(crown-lift*.77, crown+lift*.27, .926, ochre_oxide, 12)
    for sign in (-1, 1):
        elbow = pivot + span*sign*2.231
        for j, (cant, extension) in enumerate(blades):
            angle = sign*radians(cant)
            across = span*cos(angle) - lift*sin(angle)
            up = span*sin(angle) + lift*cos(angle)
            frame = Matrix((across, up, face)).transposed()
            at = pivot + span*sign*(2.69+(j+.5)*(width+1.17)) + lift*j*1.54
            chord(elbow, at, .913, 1.034, wrap)
            axial(at-face*.89, at+face*.87, .948, weathered, 16)
            axial(at-face*1.091, at, .643, ochre, 16)
            box(at, (width+.751, 1.157, .864), frame_dark, 0, frame)
            axial(at-across*width*.5+up*.47, at+across*width*.5+up*.47, .176, alu, 10)
            for side in (-1,1):
                bearing = at + across*side*(width*.5+.104)
                axial(bearing, at-lift*1.272, .187, steel, 10)
                tip = bearing+up*extension
                axial(tip, crown, .092, nickel, 8)
                axial(tip, tip.lerp(crown,.081), .159, ochre_oxide, 10)
            link = pivot + lift*(6.91+j*5.86)
            axial(at, link, .236, alu, 10)
            axial(at, at.lerp(link,.475), .314, steel, 10)
            line([elbow-face*.33, elbow-lift*1.637, at-lift*1.669, at+face*.445], .157, dark)
            pv_cassette(name, at+face*2.187, frame, width, extension, 2*j+(sign+1)//2)
            elbow = at
    finish(name)


def folding_bed(name, x, y, azimuth, elevation, width, height, angles):
    # The two translating rails share a common pitch. The valley knuckles
    # ride on the rails while the mountain folds rise as the carriages close.
    span = rotate(-radians(azimuth)) @ X
    rise = Z*sin(radians(elevation)) - span.cross(Z)*cos(radians(elevation))
    normal = span.cross(rise)
    hinges = [V((0,0,0))]
    for angle in angles:
        step = width*span*cos(radians(angle))
        high = width*normal*sin(radians(angle))
        hinges.extend((hinges[-1]+step+high, hinges[-1]+step*2))
    offset = hinges[-1]*.5 + rise*height*.5
    corner = V((x-offset.x, y-offset.y, 0))
    posts = []
    for link in hinges[::2]:
        row = []
        for edge in (0,height):
            p = corner + link + rise*edge
            row.append(survey_foot(p.x,p.y))
        posts.append(row)
    corner += Z*(max(p.z for row in posts for p in row) + 2.573)
    for link, row in zip(hinges[::2], posts):
        rail = corner+link
        for edge,p in zip((0,height), row):
            at = rail+rise*edge
            round_bin(p, -1.37, .431, .867, ceramic, 12)
            axial(p, at, .26, steel, 10)
            axial(p, p.lerp(at,.41), .349, wrap, 10)
            axial(at-.746*Z, at-.26*Z, .353, ochre, 10)
            box(at, (.728, .726, .751), weathered, 0, axis_frame(span))
        a = row[0]+Z*.31
        b = rail+rise*height*.713
        axial(a,b,.181,alu,10)
        axial(a,a.lerp(b,.527),.25,pv_sleeve,10)
        axial(rail,rail+rise*height,.21,alu,10)
    for edge in (0,height):
        a = corner+rise*edge-.13*Z
        chord(a, a+hinges[-1], .393, .469, steel)
        axial(a-.38*Z, a+hinges[-1]-.38*Z, .119, dark, 8)
        for pos in (a, a+hinges[-1]):
            box(pos, (1.334, 1.196, 1.076), ochre_oxide, 0, axis_frame(span))
    for i,(h0,h1) in enumerate(zip(hinges,hinges[1:])):
        across = (h1-h0).normalized()
        out = across.cross(rise)
        frame = Matrix((across, rise, out)).transposed()
        a = corner+h0
        b = corner+h1
        axial(a-rise*.207,a+rise*(height+.237),.164, nickel, 10)
        for end in (0,height):
            p = a+rise*end
            axial(p,b+rise*end,.114,steel,10)
            axial(p-rise*.157,p+rise*.157,.259,orange if i%2 else steel,12)
        # Thin glass islands are mounted on a stiff, subdivided back plate.
        front, indices = [], []
        rows = round(height/2.27)
        for j in range(rows):
            lo,hi = j*height/rows+.099, (j+1)*height/rows-.099
            mid = (a+b)*.5 + rise*(lo+hi)*.5
            box(mid-out*.119, (width-.291, hi-lo, .235), pv_back if i%3 else nickel, 0, frame)
            box(mid-out*.29, (.174, hi-lo, .108), ribbon, 0, frame)
            for left,right in ((.172,width*.5-.038),(width*.5+.038,width-.172)):
                idx = len(front)
                front.extend(((left,lo,0),(right,lo,0),(right,hi,0),(left,hi,0)))
                indices.append((idx,idx+1,idx+2,idx+3))
            if j:
                p = a+rise*(lo-.107)-out*.259
                axial(p,p+across*width,.087,steel,8)
        obj = part(name+" / hinged glass", front, indices, pv_tandem)
        obj.location = a
        obj.rotation_euler = frame.to_euler()
        for off in (.087, .911):
            anchor = a+across*width*off-out*.261
            axial(anchor,anchor+rise*height,.095,alu,8)
        lead = a-out*.257 + rise*height*.193
        line([lead,lead-out*.881-rise*.454,lead+across*width*.635-out*.91,
              lead+across*(width-.316)],.112,dark)
    finish(name)

def radial_array(name, x, y, yaw, elevation, radius, sectors):
    # Accordion-folded radial gores on a split hub. The opening between the
    # two combs leaves clearance for the folded stack and its two drive arms.
    span = rotate(-radians(yaw)) @ X
    rise = Z*cos(radians(elevation)) - span.cross(Z)*sin(radians(elevation))
    normal = span.cross(rise)
    frame = Matrix((span,rise,normal)).transposed()
    pivot = collector_mount(x, y, radius+4.38, span)
    center = pivot+normal*3.889
    axial(pivot, center, .921, steel, 20)
    axial(pivot+normal*1.34, center-normal*.437, 1.362, wrap, 24)
    axial(center-normal*.846, center+normal*.391, 2.129, weathered, 32)
    axial(center+normal*.347, center+normal*.49, 1.764, ochre_oxide, 32)
    axial(center+normal*.458, center+normal*.629, 1.381, wrap, 24)
    verts, faces = [], []
    delta = radians(15)
    start = radians(-49)
    for j in range(sectors+1):
        a = start+j*delta
        radial = span*cos(a)+rise*sin(a)
        tip = center+radial*radius
        axial(center, tip, .104, alu if j%3 else ochre, 8)
        axial(center+radial*1.87, center+radial*3.786, .173, steel, 10)
        if j%2 == 0:
            axial(pivot, tip, .068, steel, 8)
            axial(pivot, pivot.lerp(tip,.28), .126, nickel, 8)
        if j == sectors:
            continue
        next_ray = span*cos(a+delta)+rise*sin(a+delta)
        axial(tip, center+next_ray*radius, .106, nickel, 8)
        for k in range(8):
            inner = 2.081 + k*(radius-2.081)/8
            outer = 2.081 + (k+1)*(radius-2.081)/8
            for lo,hi in ((a,a+delta*.5),(a+delta*.5,a+delta)):
                plate = []
                for r,theta in ((inner,lo),(outer,lo),(outer,hi),(inner,hi)):
                    inset = (a+delta*.5-theta)*.059
                    rr = r+(.036 if r==inner else -.036)
                    depth = -.194*r/radius if theta==a+delta*.5 else 0
                    plate.append(V((rr*cos(theta+inset),rr*sin(theta+inset),depth)))
                idx = len(verts)
                verts.extend(plate)
                faces.append((idx,idx+1,idx+2,idx+3))
                backing = [center+frame@p-normal*.025 for p in plate]
                solid(backing,[(0,3,2,1)],pv_back if j%3 else pv_foil)
            if k in (2,5):
                a0 = center + radial*outer
                axial(a0, center+next_ray*outer, .071, busbar, 6)
    obj = part(name+" / radial strings", verts, faces, pv_tandem)
    obj.location = center
    obj.rotation_euler = frame.to_euler()
    for j in range(4):
        a = start-radians(1.67+j*1.896)
        ray = span*cos(a)+rise*sin(a)
        hinge = center+ray*1.67
        end = center+ray*(radius-j*.51)
        axial(hinge,end,.184,nickel if j%2 else pv_foil,12)
        axial(hinge,hinge.lerp(end,.256),.294,weathered,12)
    for a in (start,start+sectors*delta):
        ray = span*cos(a)+rise*sin(a)
        actuator = center+ray*radius*.728
        axial(actuator,pivot,.192,alu,10)
        axial(pivot,pivot.lerp(actuator,.427),.286,orange,10)
    finish(name)


section("64   /   South valley high mast")
pv_station("S10  /  Outpost roll-out", -142, -958, 94, 40, 4, 9.83,
           (.938, .841, .716), (.936, .901, .802))

section("65   /   East plateau power field")
for pv_layout in [
    ("E01  /  North saddle", 468, 114, 62, 34, 14, 11.56, (.946, .921, .794), (.946, .82, .61)),
    ("E02  /  Cut bank", 395, 4, 48, 32, 12, 10.64, (.924, .772, .424), (.924, .919, .827)),
    ("E04  /  Upper terrace", 451, 206, 76, 37, 11, 8.81, (.948, .204), (.679, .118)),
]:
    pv_station(*pv_layout)

folding_bed("E03  /  Rim concertina", 382, 207, 32, 24, 5.16, 15.8, (14, 23, 47, 68))
split_wings("E05  /  Split yoke", 573, 119, 35, 14, 9.23, ((7,43.1), (32,30.7)))
folding_bed("E06  /  Converter row", 499, 13, 16, 43, 5.06, 21.7, (12, 12, 21, 34, 50, 62))
split_wings("E07  /  Long ridge", 576, -20, 51, 21, 6.46, ((6,25.1), (26,23.7), (54,17.6)))
radial_array("E08  /  South petal drive", 487, -88, 84, 21, 16.45, 20)
folding_bed("E09  /  South basin", 400, -83, 7, 54, 5.31, 19.5, (49, 42, 17, 12, 17, 31))


# Change-out bay beside the spur. A spare blanket cartridge can move from the
# truck apron to either cradle without passing over the live converters.
grid_piles = [grid_pad(x, y, 1.07) for x in (457, 465, 473, 481, 489) for y in (39, 52)]
grid_deck = V((473, 45.5, max(p.z for p in grid_piles)+.66))
for grid_pile in grid_piles:
    at = V((grid_pile.x, grid_pile.y, grid_deck.z))
    axial(grid_pile, at, .37, steel, 10)
    chord(at, at+Y*(45.5-at.y), .462, .61, oxide)
for k in range(8):
    at = grid_deck + X*(k-3.5)*4.18
    box(at, (4.143, 14.617, .37), weathered)
    for sign in (-1, 1):
        box(at+Y*6.95*sign+.199*Z, (4.134, .159, .042), ochre)
for sign in (-1, 1):
    at = grid_deck + X*16.47*sign + Z*.23
    deckrail(at-Y*7, at+Y*7)
    deckrail(at-Y*7, at-X*sign*16.47-Y*7)
for k in range(3):
    offset = X*(k-1)*2.46
    landing = survey_foot(465+offset.x, 60.2)
    chord(grid_deck-8*X+7.16*Y+.05*Z+offset, landing-.19*Z, 2.424, .34, steel)
for k in range(4):
    at = grid_deck + X*(3.52+k*3.62) - 3.33*Y + .196*Z
    switchboard(at, 3.41, 4.32)
    for h in (1.34, 3.78):
        box(at+Y*1.601+Z*h, (2.521, .561, .179), steel)
    box(at+Y*2.01+Z*2.56, (2.97, .417, 2.96), frame_dark)
    for j in range(8):
        box(at+Y*2.28+X*(j-3.5)*.334+Z*2.56, (.104, .61, 2.861), alu)
    for h in (1.09, 3.09):
        line([at+Y*1.27+Z*h, at+X*1.46+Y*2.03+Z*h,
              at+X*1.53+Y*3.28+Z*.76, at+X*1.57+Y*4.4], .118, dark)
for y in (-2.84, 2.63):
    drum = grid_deck-X*8.052+Y*y+2.11*Z
    axial(drum-5.473*X, drum+5.473*X, .93, pv_foil if y<0 else woven, 32)
    for sign in (-1, 1):
        hub = drum+sign*X*5.58
        axial(hub-X*.16, hub+X*.16, 1.302, steel, 24)
        axial(hub, hub+X*sign*.81, .42, nickel, 16)
        for dy in (-1, 1):
            support = hub + X*sign*.55
            chord(support, support+Y*dy*1.19-2.01*Z, .39, .36, ochre_oxide)
        for offset in (1.52, 3.68):
            at = drum + X*offset*sign
            axial(at-.118*X, at+.118*X, .949, dark, 24)
for x in (-15.12, -.87):
    at = grid_deck+X*x
    for y in (-6.44, 6.44):
        column = at+Y*y
        box(column+4.188*Z, (.678, .716, 8.119), wrap)
        box(column+1.071*Z, (.841, .913, 1.8), orange)
    box(at+8.476*Z, (.651, 15.11, .73), steel)
    box(at+8.91*Z, (.331, 15.23, .164), alu)
    box(at+2.63*Y+9.37*Z, (1.44, 2.13, .917), weathered)
grid_beam = grid_deck - 8*X + 2.63*Y + 9.968*Z
box(grid_beam, (15.744, 1.42, 1.06), ochre)
box(grid_beam+.52*Z, (15.842, 1.63, .166), nickel)
for sign in (-1, 1):
    at = grid_beam+X*4.21*sign
    axial(at-.971*Y, at+.971*Y, .663, steel, 16)
    for side in (-1, 1):
        grip = at+Y*.646*side
        axial(grip, grip-6.73*Z, .056, steel, 8)
        axial(grip-6.87*Z, grip-6.38*Z, .191, ochre, 10)
    axial(at-Y*.798-6.702*Z, at+Y*.798-6.702*Z, .141, steel, 10)
finish("E10  /  Cartridge exchange")

heat_tile = material("FSP / white silicate emitter", (.641, .677, .691), .098, .557, 74)

def service_deck(x, y, yaw, length, width):
    axis = rotate(radians(yaw)) @ X
    side = Z.cross(axis)
    frame = axis_frame(axis)
    spans = ceil((length-1.5)/7)
    piles = []
    for i in range(spans+1):
        for sign in (-1,1):
            q = V((x,y,0))+axis*(i/spans-.5)*(length-1.5)+side*sign*(width*.5-.847)
            piles.append(survey_foot(q.x,q.y))
    deck = V((x,y,max(p.z for p in piles)+1.89))
    for foot in piles:
        cap = V((foot.x,foot.y,deck.z-.24))
        round_bin(foot, -1.01, .39, .839, ceramic, 12)
        axial(foot,cap,.238,steel,10)
        axial(cap-.753*Z,cap,.327,nickel,10)
        axial(cap-.347*Z,cap-.113*Z,.381,orange,10)
    for sign in (-1,1):
        girder = deck + side*sign*(width*.5-.847) - .425*Z
        box(girder,(length,.418,.55),oxide,0,frame)
        box(girder-.31*Z,(length,.648,.127),alu,0,frame)
    for k in range(2*spans):
        at = deck + axis*length*((k+.5)/(2*spans)-.5)
        box(at-.119*Z,(length/(2*spans)-.041,width,.238),weathered,0,frame)
        for sign in (-1,1):
            box(at+side*sign*(width*.5-.19), (length/(2*spans)-.077,.136,.069),ochre,0,frame)
    edge = deck+side*(width*.5-.13)
    deckrail(edge-axis*(length*.5-.23),edge+axis*(length*.5-.23))
    end = deck-axis*(length*.5+.079)
    step = survey_foot(end.x,end.y)
    box(step-.041*Z,(.659,1.086,.246),ceramic,0,frame)
    for sign in (-1,1):
        lug=end+.321*sign*side-.122*Z
        axial(lug-axis*.044,lug+axis*.647,.083,steel,8)
    ladder(step,end+Z*1.19,side)
    return deck,axis,side,frame


def storage_row(name, x, y, yaw, count, radius):
    # Regenerative fuel-cell stores. The central barrels rest on saddles and
    # the removable domed end jackets leave the common manifold accessible.
    length = 4.36*radius
    pitch = 2*radius+1.241
    deck,axis,side,frame = service_deck(x,y,yaw,length+2*radius+7.4,pitch*count+2.34)
    outlet = deck+axis*(length*.5+radius+2.413)
    low = outlet-side*count*pitch*.5
    high = outlet+side*count*pitch*.5
    for z,mat in ((1.07,steel),(2.61,tube)):
        axial(low+Z*z,high+Z*z,.226,mat,12)
    for end in (low,high):
        round_bin(end,0,3.09,.302,weathered,12)
        round_bin(end,2.78,3.23,.37,ochre,12)
    for i in range(count):
        off = side*(i-(count-1)*.5)*pitch
        center = deck+off + Z*(radius+1.264)
        coat = pv_back if i%2 else wrap
        axial(center-axis*length*.5,center+axis*length*.5,radius,coat,28)
        for sign in (-1,1):
            end = center+axis*sign*length*.5
            flange = end+axis*sign*radius*.781
            rings,faces = [],[]
            for j in range(6):
                a = j*.271
                base = end+axis*sign*radius*.8*sin(a)
                for k in range(24):
                    d = side*cos(tau*k/24) + Z*sin(tau*k/24)
                    rings.append(base+d*radius*cos(a))
                    if j:
                        p=(j-1)*24+k
                        b=(j-1)*24+(k+1)%24
                        quad=(p,b,b+24,p+24)
                        faces.append(quad if sign>0 else quad[::-1])
            solid(rings,faces,coat)
            axial(flange-axis*.154,flange+axis*.154,.341*radius,nickel,20)
            axial(flange-axis*.24,flange+axis*.24,.249*radius,steel,16)
            axial(end-axis*.121,end+axis*.121,radius+.036,alu,28)
            at = center+axis*sign*.312*length
            axial(at-.272*axis,at+.272*axis,radius+.117,steel,28)
            axial(at-.069*axis,at+.069*axis,radius+.136,ochre_oxide,28)
            foot = at-Z*(radius+.494)
            box(foot,(1.296,1.772*radius,1.53),oxide,0,frame)
            for hand in (-1,1):
                a = foot+side*hand*radius*.783
                b = at+side*hand*radius*.823-Z*radius*.553
                chord(a,b,.369,.701,alu)
            link = center+side*sign*.838*radius+Z*.578*radius
            axial(link-axis*length*.48,link+axis*length*.48,.089,steel,8)
            if sign>0:
                for k,z in enumerate((1.07,2.61)):
                    a = flange + side*(k-.5)*.71
                    b = outlet+off+Z*z
                    line([a,a+axis*1.14,b-axis*.87+1.31*Z,b],.147,tube if k else dark)
                    axial(b-.194*side,b+.194*side,.358,ochre,12)
            else:
                box(flange-axis*.384,(.624,radius*.579,radius*.569),frame_dark,0,frame)
                line([flange,flange-axis*1.31-.22*Z,
                      flange-axis*1.36-Z*radius,deck+off-axis*(length*.5+radius+1.31)],.128,dark)
        bracket = outlet+off
        box(bracket+1.39*Z,(.328,.536,2.821),alu,0,frame)
        for dz in (.41,.857,1.764):
            box(bracket+axis*.253+Z*dz,(.237,.691,.29),ochre_oxide,0,frame)
    finish(name)


def inverter_row(name,x,y,yaw,count):
    length = 5.132*count+3.42
    deck,axis,side,frame = service_deck(x,y,yaw,length,12.43)
    for k in range(count):
        base = deck+axis*(k-(count-1)*.5)*5.132
        box(base+Z*2.394,(4.531,4.921,4.811),oxide,0,frame)
        for j in (-1,1):
            cover = base+axis*j*2.277+Z*2.384
            box(cover,(.174,4.996,4.706),wrap,0,frame)
            for i in range(4):
                panel = base+side*j*2.504+axis*(i-1.5)*1.076+2.446*Z
                box(panel,(1.016,.142,4.408),pv_back if i!=0 else nickel,0,frame)
                box(panel+side*j*.143-.312*axis,(.079,.132,1.014),steel,0,frame)
                for h in (-1.74,-1.59,1.651):
                    box(panel+side*j*.089+Z*h,(.796,.061,.089),dark,0,frame)
        box(base+side*3.896-.726*Z,(3.504,.713,1.311),steel,0,frame)
        # Swing-out thermal plates. A shorter stroke on the last one exposes
        # the cold plate, feed lines and servicing gap below the hinge.
        tilt = radians(34 if k<count-1 else 71)
        run = side*cos(tilt)+Z*sin(tilt)
        out = axis.cross(run)
        hinge = base-side*2.15+4.997*Z
        axial(hinge-2.342*axis,hinge+2.342*axis,.279,steel,14)
        plane = Matrix((axis,run,out)).transposed()
        box(hinge+run*3.172,(4.573,6.271,.273),heat_tile,0,plane)
        for j in range(10):
            start = hinge+axis*(j-4.5)*.442+out*.157
            axial(start,start+run*6.281,.057,alu,6)
        for sign in (-1,1):
            a = base+axis*sign*1.957+side*1.937+4.778*Z
            b = hinge+axis*sign*1.957+run*4.671
            axial(a,b,.119,alu,10)
            axial(a,a.lerp(b,.536),.183,steel,10)
            lead = base+axis*sign*1.329+side*2.29+Z
            line([lead,lead+side*1.38-.14*Z,lead+side*1.67-1.154*Z,
                  lead+side*1.604-2.012*Z],.166,dark if sign>0 else ribbon)
        for j in range(3):
            p = base+axis*(j-1)*1.144-side*3.913
            round_bin(p,0,1.149,.342,steel,12)
            round_bin(p,1.112,3.937,.165,pv_back,10)
            for i in range(8):
                h=1.269+i*.284
                round_bin(p,h,h+.089,.327,wrap,12)
            line([p+3.885*Z,p+4.094*Z+side*.519,p+side*1.458+3.386*Z],.098,nickel)
    finish(name)


def feeder(name,path):
    # Low, covered power runs follow the ground between equipment pads.
    # Transverse expansion shoes support the separate return and supply lines.
    feet=[]
    for a,b in zip(path,path[1:]):
        a,b=V((*a,0)),V((*b,0))
        pieces=ceil((b-a).length/8.4)
        for k in range(pieces):
            q=a.lerp(b,k/pieces)
            feet.append(survey_foot(q.x,q.y))
    feet.append(survey_foot(*path[-1]))
    for i,p in enumerate(feet):
        root=p+Z*1.968
        direction=feet[min(len(feet)-1,i+1)]-feet[max(0,i-1)]
        along=V((direction.x,direction.y,0)).normalized()
        side=Z.cross(along)
        round_bin(p,-1.054,.426,.621,ceramic,12)
        axial(p,root-.316*Z,.184,weathered,10)
        box(root-.282*Z,(.611,1.938,.256),steel,0,axis_frame(along))
        if i in (0,len(feet)-1):
            box(root,(1.63,2.27,1.69),wrap,0,axis_frame(along))
            box(root-.914*Z,(1.47,2.161,.324),ochre,0,axis_frame(along))
            axial(p-.462*Z,root,.61,steel,12)
        if i:
            for k,mat in enumerate((tube,frame_dark,ribbon)):
                a=previous+last_side*(k-1)*.578
                b=root+side*(k-1)*.578
                axial(a,b,.211 if k!=1 else .262,mat,10)
                axial(b.lerp(a,.041),b,.267 if k!=1 else .319,steel,10)
            if i%5 in (1,2):
                chord(previous-.13*Z,root-.13*Z,1.987,.263,weathered)
                chord(previous+.262*Z,root+.262*Z,1.944,.139,wrap)
            elif i%5 == 3:
                box(root,(.953,1.92,.794),ochre_oxide,0,axis_frame(along))
        previous,last_side=root,side
    finish(name)

def transport_cradle(name,x,y,yaw,leaves):
    # The four corner pairs are independently sprung. Set each contact patch
    # before levelling the load bed, not the other way round.
    axis = rotate(radians(yaw)) @ X
    side = Z.cross(axis)
    frame = axis_frame(axis)
    contacts=[]
    center=V((x,y,0))
    for offset in (-5.86,-3.26,3.26,5.86):
        for sign in (-1,1):
            at=center+axis*offset+side*sign*2.733
            contacts.append((survey_foot(at.x,at.y)+1.056*Z,sign))
    deck=center+Z*(max(hub.z for hub,sign in contacts)+1.281)
    for hub,sign in contacts:
        out=side*sign
        mount=V((hub.x,hub.y,deck.z-.426))-out*1.524
        chord(mount,hub-out*.41,.37,.34,steel)
        axial(hub-out*.112, mount+axis*.99, .186, alu, 10)
        axial(hub-side*.386,hub+side*.386,1.046,pv_sleeve,24,.864)
        axial(hub-side*.417,hub+side*.417,.436,steel,16)
        axial(hub+out*.396,hub+out*.51,.321,ochre,12)
        for j in range(18):
            ray = axis*cos(j*tau/18)+Z*sin(j*tau/18)
            tip=hub+ray*1.041
            axial(tip-side*.369,tip+side*.369,.044,nickel,6)
            if j%2:
                axial(hub,hub+ray*.901,.077,alu,6)
    box(deck-.214*Z,(14.792,4.789,.442),weathered,0,frame)
    for sign in (-1,1):
        rail=deck+side*sign*2.183
        box(rail-.49*Z,(14.64,.367,.574),ochre,0,frame)
        box(rail-1.16*Z,(3.19,.887,1.103),wrap,0,frame)
        for dx in (-.856,.856):
            box(rail+side*sign*.473+axis*dx-Z*1.163,(1.312,.084,.942),steel,0,frame)
    for j in range(leaves):
        load=deck+Z*(.368+j*.436)
        box(load,(11.974,4.126,.325),pv_back if j%2 else nickel,0,frame)
        box(load+.181*Z,(11.759,3.921,.063),frame_dark,0,frame)
        if j:
            for dx in (-4.29,4.38):
                box(load+axis*dx-.193*Z,(.371,3.839,.091),pv_sleeve,0,frame)
        for sign in (-1,1):
            end=load+axis*sign*5.833
            axial(end-side*2.226,end+side*2.226,.168,ochre_oxide if j%2 else steel,12)
    for dx in (-4.29,-1.73,2.14,4.38):
        box(deck+axis*dx+.111*Z,(.524,4.233,.226),steel,0,frame)
        top=deck+axis*dx+Z*(leaves*.436+.193)
        box(top,(.196,4.484,.166),ribbon,0,frame)
        for sign in (-1,1):
            point=deck+axis*dx+side*sign*2.184
            chord(point,top+side*sign*2.184,.186,.137,ribbon)
            box(point+.445*Z,(.357,.321,.499),steel,0,frame)
    for sign in (-1,1):
        end=deck+axis*sign*6.782
        box(end+Z*.53,(.774,3.877,1.061),wrap,0,frame)
        for j in (-1,1):
            box(end+axis*sign*.412+side*j*1.473+Z*.641,(.123,.473,.212),ochre_oxide,0,frame)
    finish(name)

section("65B  /  Power conditioning and storage")
inverter_row("E11  /  Plateau switch house",437,157,5,4)
storage_row("E12  /  West cell stores",388,-40,-16,3,2.94)
inverter_row("E13  /  South converters",474,-29,74,3)
storage_row("E14  /  East cell stores",512,-42,13,2,3.67)
storage_row("E15  /  North reserve",525,103,82,2,2.44)
inverter_row("E16  /  Auxiliary converters",421,-34,78,2)
transport_cradle("E17  /  Change-out trailer",450,93,-76,4)
transport_cradle("E18  /  Return load",455,-61,-89,8)
feeder("F01  /  Rim circuit",[(403,209),(410,211),(426,203),(442,201)])
feeder("F02  /  Upper droppers",[(451,193),(453,183),(439,165)])
feeder("F03  /  Plateau bus",[(451,154),(463,151),(474,138),(475,127)])
# The east feeder terminates on the side of the F03 bus.
feeder("F04  /  East spur",[(465.6,150.5),(521,155),(559,147),(578,132)])
feeder("F05  /  Standby feed",[(569,112),(544,109),(534,105)])
feeder("F06  /  East return",[(515.3,99),(494,85),(469,89),(466,102)])
feeder("F07  /  Test spur",[(488,36.4),(503,33),(515,25)])
feeder("F08  /  Shop feed",[(465,36),(460,24),(456,-10),(466,-25)])
feeder("F09  /  Lower bank",[(505,0),(509,-14),(492,-24),(483,-26)])
feeder("F10  /  Storage manifold",[(481,-32),(489,-35),(495,-43)])
feeder("F11  /  Long ridge",[(528,-39),(538,-36),(551,-22),(567,-18)])
feeder("F12  /  Petal receiver",[(511,-54),(507,-67),(493,-75),(487,-79)])
feeder("F13  /  Lower return",[(467,-38),(461,-48),(463,-75),(475,-85),(478,-85)])
feeder("F14  /  Cut bank",[(394,-15),(386,-19),(383,-24.7)])
feeder("F15  /  West stores",[(404,-39),(411,-35),(413,-34)])
feeder("F16  /  Concertina",[(397,-56.6),(408,-61),(413,-72)])
feeder("F17  /  Field shop",[(384,-54),(374,-63),(369,-88),(380,-105),(382,-135),(392,-152)])


section("65C  /  South folding and stowage")
folding_bed("E19  /  Pleat locks",397,-134,28,58,5.42,17.16,(71,74,78,79))
radial_array("E20  /  Deployment fixture",407,-158,23,18,13.42,11)
transport_cradle("E21  /  Stowed stack",402,-189,-39,6)
feeder("F18  /  South chargers",[(389,-127),(387,-112),(398,-104),(416,-108),(425,-122)])
feeder("F19  /  Test supply",[(415,-151),(425,-148),(431,-163),(430,-177)])

# A two-leg travelling hoist follows the stowage lane. It can pick up a
# folded magazine from the transporter without crossing the haul road.
haul_head = V((380,-171,0))
haul_tail = V((426,-208,0))
crane_axis = (haul_tail-haul_head).normalized()
crane_side = Z.cross(crane_axis)
crane_frame = axis_frame(crane_axis)
crane_length = (haul_tail-haul_head).length
crane_feet = []
for end,spread in ((haul_head,8.71),(haul_tail,5.138)):
    for sign in (-1,1):
        at = end+crane_side*spread*sign
        crane_feet.append(grid_pad(at.x,at.y,1.876))
crane_z = max(foot.z for foot in crane_feet)+35.496
haul_head += crane_z*Z
haul_tail += crane_z*Z
for i,end in enumerate((haul_head,haul_tail)):
    knee = []
    for j,sign in enumerate((-1,1)):
        foot_at = crane_feet[2*i+j]
        top = end+crane_side*sign*1.217
        elbow = foot_at.lerp(top,.516)+crane_side*sign*1.02
        knee.append(elbow)
        axial(foot_at,foot_at+1.485*Z,1.246,steel,16)
        chord(foot_at+.87*Z,elbow,1.84,1.68,wrap)
        chord(elbow,top,1.341,1.437,ochre_oxide)
        for at in (elbow,top):
            axial(at-crane_axis*1.32,at+crane_axis*1.32,1.084,steel,16)
            axial(at-crane_axis*1.49,at+crane_axis*1.49,.769,alu,16)
        for t in (.179,.236,.824):
            at = foot_at.lerp(elbow,t)
            box(at,(2.091,2.041,.413),ochre if t<.5 else steel,0,crane_frame)
        for offset in (-.794,.794):
            a=elbow+crane_axis*offset
            b=top-crane_axis*(8.759 if i else -8.759)+crane_axis*offset
            axial(a,b,.298,alu,12)
            axial(a,a.lerp(b,.598),.417,weathered,12)
    chord(knee[0],knee[1],1.224,.911,steel)
    box(end,(3.972,4.069,2.491),weathered,0,crane_frame)
    box(end+Z*1.353,(4.314,4.403,.298),nickel,0,crane_frame)
    box(end+Z*2.576,(2.867,2.924,2.368),wrap,0,crane_frame)
    round_bin(end,3.722,5.43,.108,alu,10)
    round_bin(end,5.39,5.647,.146,red,10)

crane_mid = (haul_head+haul_tail)*.5
for sign in (-1,1):
    web = crane_mid+crane_side*sign*1.198
    box(web,(crane_length,.379,2.473),ochre,0,crane_frame)
    for z in (-1.29,1.29):
        box(web+Z*z,(crane_length,.893,.242),steel,0,crane_frame)
    box(web+1.487*Z,(crane_length,.273,.182),nickel,0,crane_frame)
    for k in range(1,16):
        q = web+crane_axis*(k/16-.5)*crane_length
        box(q+crane_side*sign*.211,(.237,.338,2.406),alu,0,crane_frame)
        if k%4==0:
            box(q-1.474*Z,(.961,.642,.292),frame_dark,0,crane_frame)
            box(q-1.646*Z,(.793,.538,.069),warm,0,crane_frame)
for k in range(1,8):
    p=haul_head.lerp(haul_tail,k/8)
    chord(p-crane_side*1.38,p+crane_side*1.38,.441,.535,steel)
rail = crane_mid+crane_side*1.937
box(rail,(crane_length,1.348,.211),weathered,0,crane_frame)
for sign in (-1,1):
    a=rail+crane_side*.603+crane_axis*sign*6.15
    b=rail+crane_side*.603+crane_axis*sign*(crane_length*.5-1.37)
    deckrail(a,b)

# Dual reeving carries the spreader from each end. The paired slings pass
# under the stack; the flatbed below carries the preceding folded unit.
trolley = haul_head.lerp(haul_tail,.476)
spreader = trolley-Z*19.87
load = spreader-Z*5.12
box(trolley+Z*2.162,(11.739,3.623,1.125),weathered,0,crane_frame)
box(trolley+Z*3.408,(4.662,3.039,1.472),pv_back,0,crane_frame)
box(spreader,(14.22,1.242,1.117),ochre,0,crane_frame)
box(load,(15.03,4.827,3.38),frame_dark,0,crane_frame)
for k in range(7):
    at=load+crane_axis*(k-3)*2.133
    box(at,(2.067,4.911,3.481),pv_back if k!=1 else pv_foil,0,crane_frame)
    for j in (-1,1):
        box(at+crane_side*j*2.474,(1.79,.117,2.712),nickel,0,crane_frame)
        for z in (-.91,0,.91):
            box(at+crane_side*j*2.576+z*Z,(1.496,.124,.064),steel,0,crane_frame)
for sign in (-1,1):
    carriage=trolley+crane_axis*4.746*sign
    sheave=spreader+crane_axis*4.746*sign
    axial(carriage+2.772*Z-crane_side*1.19,carriage+2.772*Z+crane_side*1.19,.89,steel,16)
    axial(sheave-crane_side*1.221,sheave+crane_side*1.221,.849,weathered,16)
    for hand in (-1,1):
        wheel = carriage+crane_side*hand*1.198+Z*1.952
        axial(wheel-crane_side*.236,wheel+crane_side*.236,.421,steel,14)
        for dx in (-.711,.711):
            offset=crane_axis*dx+crane_side*hand*.69
            axial(carriage+offset+2.87*Z,sheave+offset,.089,nickel,8)
        end=load+crane_axis*sign*5.983+crane_side*hand*2.512
        axial(spreader+crane_axis*sign*5.983,end+1.719*Z,.116,steel,10)
        box(end,(.386,.333,3.867),ochre_oxide,0,crane_frame)
        box(end+1.831*Z,(.586,.586,.525),steel,0,crane_frame)
    bottom=load+crane_axis*sign*5.983-1.891*Z
    box(bottom,(.39,5.392,.309),steel,0,crane_frame)
for j in range(6):
    a=haul_head+crane_axis*(2.21+3.355*j)+crane_side*1.51-1.171*Z
    b=a+crane_axis*3.355
    for i in (-1,1):
        off=crane_side*i*.135
        line([a+off,a+off+crane_axis*.62-2.97*Z,
              (a+b)*.5+off-3.562*Z,b+off-crane_axis*.62-2.97*Z,b+off],.093,dark)
finish("E22  /  Magazine hoist")


def reel_shed(name,x,y,yaw,bays,opening):
    # Sectional covers rotate around the longitudinal crown hinge to give
    # the change-out trolley overhead access to the removable drive drums.
    length = 11.12*len(bays)+2.38
    deck,axis,side,frame=service_deck(x,y,yaw,length,13.322)
    spine=deck+side*3.53+Z*6.417
    axial(spine-axis*length*.5,spine+axis*length*.5,.318,alu,16)
    for k in range(len(bays)+1):
        at=deck+axis*(k-len(bays)*.5)*11.12+side*3.53
        box(at+3.192*Z,(.58,.731,6.58),wrap,0,frame)
        chord(at+Z*4.95,at+side*2.005+Z*.18,.367,.419,steel)
        axial(at+Z*.192,at+Z*1.946,.57,ochre,12)
    for i,radius in enumerate(bays):
        base=deck+axis*(i-(len(bays)-1)*.5)*11.12
        spool=base-side*1.038+Z*(radius+1.403)
        axial(spool-axis*3.97,spool+axis*3.97,radius,pv_foil if not i else pv_back,24)
        for sign in (-1,1):
            disk=spool+axis*sign*4.092
            bracket=disk+axis*sign*.532
            axial(disk-axis*.157,disk+axis*.157,radius+.366,steel,24)
            axial(disk,disk+axis*sign*.789,.563,alu,12)
            for j in (-1,1):
                b=bracket-Z*(radius+1.406)+side*j*1.63
                chord(b,bracket,.451,.519,ochre_oxide)
            for h in (.97,2.87):
                a=spool+axis*sign*h
                axial(a-axis*.086,a+axis*.086,radius+.029,ribbon,24)
        angle = radians(opening if not i else 13)
        inward = -side*cos(angle)+Z*sin(angle)
        out = side*sin(angle)+Z*cos(angle)
        plane = Matrix((axis,-inward,out)).transposed()
        rail=base+side*3.53+Z*6.417
        for j in range(5):
            bar=rail+axis*(j-2)*2.137+inward*4.951
            box(bar,(2.077,9.817,.281),pv_back if i else nickel,0,plane)
            box(bar-out*.213,(.167,9.849,.202),steel,0,plane)
            for h in (-3.62,3.62):
                box(bar+out*.147+inward*h,(2.081,.146,.131),ochre_oxide,0,plane)
        for j in (-1,1):
            root=rail+axis*j*5.219
            tip=root+inward*9.92
            axial(root,tip,.141,alu,10)
            a=root-Z*3.041
            b=tip.lerp(root,.51)
            axial(a,b,.176,alu,10)
            axial(a,a.lerp(b,.521),.271,orange,10)
        line([spool+axis*4.55,spool+axis*4.863-side*1.51-Z*1.32,
              base+axis*4.61-side*3.721+.3*Z,base+axis*4.55-side*4.72],.122,dark)
    finish(name)


reel_shed("E23  /  Stored rolls",389,-206,0,(1.94,1.62),52)
reel_shed("E24  /  Drum recovery",477,-120,8,(2.19,1.89),58)
feeder("F20  /  Reel drive",[(480,-96),(472,-102),(474,-111)])

# Spare azimuth bearings are held on trunnions. One is vertical for fitting
# the teeth; the other is tilted back for access to both motor flanges.
for name,x,y,tilt,r in [("E25  /  Ring inspection",425,-132,7,3.46),
                        ("E26  /  Drive checkout",423,-170,48,3.216)]:
    deck,axis,side,frame=service_deck(x,y,90,15.24,9.77)
    center=deck+axis*.973+Z*(r+1.696)
    normal=axis*cos(radians(tilt))+Z*sin(radians(tilt))
    upright=Z*cos(radians(tilt))-axis*sin(radians(tilt))
    axial(center-normal*.407,center+normal*.407,r,weathered,36,r-.867)
    axial(center+normal*.412,center+normal*.523,r-.081,nickel,36,r-.539)
    axial(center-normal*.563,center-normal*.403,r-.439,ochre,36,r-.902)
    for i in range(32):
        ray=side*cos(i*tau/32)+upright*sin(i*tau/32)
        lug=center+ray*(r-.297)
        axial(lug+normal*.49,lug+normal*.617,.096,steel,6)
        chord(center+ray*(r-.051),center+ray*(r+.143),.274,.344,alu)
    for sign in (-1,1):
        joint=center+side*sign*(r+.509)
        axial(joint-side*.799,joint+side*.799,.59,ochre_oxide,16)
        for arm in (-1,1):
            support=joint-(r+1.717)*Z+axis*arm*2.112
            chord(joint,support,.544,.61,steel)
            box(support+Z*.219,(1.127,1.098,.474),wrap)
        line([joint,joint+axis*1.513-1.609*Z,joint+axis*3.891-Z*r,
              deck+axis*5.418+side*sign*1.241],.176,dark)
    switchboard(deck-axis*4.728,3.876,3.787)
    box(deck+axis*5.44+Z*.613,(1.947,6.233,1.246),wrap,0,frame)
    for sign in (-1,1):
        q=deck+axis*5.437+side*2.241*sign
        round_bin(q,1.232,1.467,.81,steel,16)
        round_bin(q,1.433,3.819,.69,ochre_oxide,16)
        for k in range(7):
            h=1.602+k*.312
            round_bin(q,h,h+.135,.793,nickel,16)
    finish(name)

section("66   /   West fission station")

# Only the external shield, handling deck and heat rejection plant are visible.
# On the approach from camp the crescent of retained fill covers the vault.
vault_seat = grid_pad(-554, 137, 16.37)
apron = []
for j in range(59):
    angle = radians(-78 + j*2.05)
    radial = rotate(angle) @ X
    falloff = min(1, j/7, (58-j)/7)
    crown_z = vault_seat.z + falloff*(8.08+.31*sin(j*1.8))
    for k, (radius, f) in enumerate(((20, 0), (24, .88), (26, 1), (29, 1),
                                     (33.7, .68), (35, .63), (41.8, .11), (45, 0))):
        p = vault_seat + radial*(radius+.49*sin(7*j+k)+.61*cos(j*.73))
        g = survey_foot(p.x, p.y)
        edge = 1 if k in (0, 7) or j in (0, 58) else 0
        apron.append(V((g.x, g.y, g.z+(crown_z-g.z)*f-.93*edge)))
for k in range(7):
    strip_points = [apron[j*8+k+side] for j in range(59) for side in (0, 1)]
    faces = []
    for i in range(0, 116, 2):
        faces.extend(((i, i+1, i+3), (i, i+3, i+2)))
    solid(strip_points, faces, basalt if k in (1, 4) else crush)
for j in range(21):
    angle = radians(-66+j*4.55)
    arc_panel(vault_seat, 20.31, 24.67, angle, angle+.078, -3.63, 7.86, fill_bag)
    arc_panel(vault_seat, 20.08, 24.73, angle, angle+.078, 7.86, 8.31, ceramic)

# Stepped shield ring, insulated upper casing and removable segmented roof.
for r, low, high, mat in [(14.62, 0, 8.11, basalt), (14.93, 8.08, 9.22, steel),
                          (13.84, 9.19, 12.81, weathered), (14.32, 12.77, 13.39, nickel),
                          (10.3, 13.34, 15.96, oxide), (7.3, 15.9, 17.73, wrap),
                          (5.53, 17.69, 18.39, steel), (4.83, 18.34, 18.72, ochre_oxide)]:
    round_bin(vault_seat, low, high, r, mat, 48)
for i in range(24):
    a = i*tau/24
    for level in range(3):
        angle = a+level*pi/24
        arc_panel(vault_seat, 14.46, 16.28-level*.574, angle, angle+.258,
                  .11+level*2.63, 2.676+level*2.63, ceramic if level!=1 else fill_bag)
    arc_panel(vault_seat, 13.73, 14.154, a+.013, a+.248, 9.32, 12.64, wrap)
    arc_panel(vault_seat, 7.15, 10.62, a+.004, a+.258, 15.881, 16.38, nickel)
    d = rotate(a) @ X
    at = vault_seat + 13.96*d + 13.43*Z
    deckrail(at, vault_seat + (rotate(a+tau/24) @ X)*13.96 + 13.43*Z)
    axial(at-1.06*d-.24*Z, at-6.86*d+3.71*Z, .182, alu, 10)
    round_bin(vault_seat+d*3.71, 18.71, 18.94, .294, steel, 8)

# Remote handling arm anchored outside the service ring.
boom_base = grid_pad(-579, 132, 3.61)
boom_elbow = boom_base + 28.64*Z + 3*X
boom_tip = vault_seat + 32.15*Z
boom_axis = (boom_tip-boom_elbow).normalized()
boom_side = Z.cross(boom_axis).normalized()
round_bin(boom_base, 0, 2.53, 2.69, oxide)
round_bin(boom_base, 2.46, 3.62, 2.11, ochre)
for sign in (-1, 1):
    side = boom_side*sign
    boom_foot = boom_base + 3.17*Z + side*1.38
    elbow = boom_elbow + side*.831
    chord(boom_foot, elbow, 1.14, 1.31, wrap)
    chord(elbow, boom_tip+side*.813, .66, 1.49, ochre_oxide)
    p = boom_foot.lerp(elbow, .57)
    q = elbow.lerp(boom_tip+side*.813, .432)
    axial(p, q, .267, alu, 12)
    axial(p, p.lerp(q,.64), .424, steel, 12)
    axial(boom_tip+side*.69, boom_tip+side*.69-9.06*Z, .082, steel, 8)
    axial(boom_tip+side*.69-9.06*Z, boom_tip+side*2.42-10.29*Z, .177, nickel, 8)
for point in (boom_elbow, boom_tip):
    axial(point-boom_side*1.69, point+boom_side*1.69, 1.243, steel, 20)
    axial(point-boom_side*1.81, point+boom_side*1.81, .72, orange, 16)
round_bin(boom_tip, -10.57, -10.18, 2.53, weathered, 24)
round_bin(boom_tip, -11.17, -10.4, 1.84, ochre, 20)
finish("W01  /  Shielded station")


def radiator_bank(name, x, y, count, height, side, angle):
    # Long axes nearly parallel to the incident sunlight. The two faces of each
    # blade have unobstructed views of space between the separated banks.
    along = rotate(radians(46)) @ X
    direction = along*side
    outward = along.cross(Z)
    rise = Z*cos(radians(angle)) - outward*sin(radians(angle))
    normal = along.cross(rise)
    axes = Matrix((along, rise, normal)).transposed()
    pitch = 6.58
    posts = []
    for k in range(count+1):
        q = V((x,y,0)) + direction*k*pitch
        posts.append(grid_pad(q.x, q.y, .936))
    end = V((x, y, max(p.z for p in posts)+4.11))
    for k, foot in enumerate(posts):
        base = end + direction*k*pitch
        axial(foot, base, .323, steel, 12)
        axial(foot, foot.lerp(base, .57), .431, wrap, 12)
        axial(base-normal*1.19, base+normal*1.19, .617, oxide, 12)
        if k == count:
            continue
        at = base + direction*.5*pitch
        length = height*(1-.165*(k/count)**2)
        chord(base, base+direction*pitch, .79, .813, steel)
        for sign in (-1, 1):
            inlet = base+normal*sign*.875
            axial(inlet, inlet+direction*pitch, .336, nickel if sign<0 else tube, 14)
            axial(inlet-direction*.096, inlet+direction*.106, .457, ochre_oxide, 12)
            rail = at+along*sign*(pitch*.5-.183)
            axial(rail, rail+rise*length, .156, steel, 10)
            axial(rail, rail+rise*length*.16, .232, alu, 12)
            axial(rail+rise*length, rail+rise*(length+.22), .217, nickel, 10)
        sections = round(length/4.78)
        for j in range(sections):
            tile = at + rise*length*((j+.5)/sections)
            box(tile, (pitch-.635, length/sections-.078, .19), heat_tile, 0, axes)
            for sign in (-1, 1):
                box(tile+normal*.115+along*sign*2.786,
                    (.152, length/sections-.148, .098), nickel, 0, axes)
        for i in range(-3,4):
            pipe = at + along*i*.801 + normal*.121
            axial(pipe, pipe+rise*length, .069, alu, 6)
        top = at + rise*length
        axial(top-along*3.12, top+along*3.12, .144, steel, 10)
        p = foot + 1.164*Z
        chord(p, at+rise*2.49-normal*.29, .22, .33, steel)

    # Protected returns leave the vault via the shielded passage. Intermediate
    # shoes are surveyed independently of the feet beneath the long header.
    run = V((x-vault_seat.x, y-vault_seat.y, 0)).normalized()
    root = vault_seat + run*13.76 + Z*5.54
    across = Z.cross(run)
    for sign in (-1,1):
        a = root + across*sign*.71
        b = end + normal*sign*.875
        axial(a, b, .412, tube if sign<0 else nickel, 14)
        for k in range(1, 10):
            p = a.lerp(b, k/10)
            axial(p-run*.083, p+run*.083, .492, steel, 10)
    for k in (.35, .74):
        at = root.lerp(end, k)
        foot = grid_pad(at.x, at.y, .95)
        axial(foot, at-.347*Z, .402, steel, 12)
        axial(at-across*1.43-.48*Z, at+across*1.43-.48*Z, .268, weathered, 10)
    round_bin(end, -.93, 1.71, 1.26, steel, 16)
    round_bin(end, 1.68, 2.14, 1.33, orange, 16)
    finish(name)


for heat_layout in [
    ("W02  /  Outer bank", -608, 159, 10, 31, 1, 22),
    ("W03  /  Main bank", -554, 178, 11, 39, 1, 14),
    ("W04  /  High bank", -505, 163, 9, 27, 1, 24),
    ("W05  /  Crater lip", -594, 112, 8, 24, -1, 16),
    ("W06  /  South bank", -550, 99, 5, 19, -1, 26),
    ("W07  /  Low bank", -507, 108, 4, 11, -1, 48),
]:
    radiator_bank(*heat_layout)

