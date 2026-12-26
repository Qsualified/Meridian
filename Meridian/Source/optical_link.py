"""Far-side of the eastern power field: optical uplink and azimuth calibration masts."""
section("81   /   R17 • optical communications")
optic_skin=material('Alumina optical wrap',(.714,.686,.602),.254,.555,33)
optic_mirror=material('Protected silver mirror',(.618,.603,.555),.965,.042,0)
black_flock=material('Optics / flocked light trap',(.007,.009,.011),.016,.882,105)
servo=material('Azimuth gear case',(.116,.144,.16),.566,.494,55)
shortwave=material('High-gain bearing marks',(.543,.386,.127),.872,.384,49)
# The R17 pointing aperture follows Earth, lying one valley east of the main dishes.
# R18 is a differently sized neutral sight for the surface traverse.
for k,(cx,cy,radius,tall,az,el) in enumerate([
        (463.1,-240.3,3.34,33.4,8,10),(531.4,-311.4,4.75,44.1,-23,31)]):
    az=math.radians(az)
    el=math.radians(el)
    heading=Y*cos(az)+X*sin(az)
    right=heading.cross(Z)
    axis=heading*cos(el)+Z*sin(el)
    up=right.cross(axis)
    feet=[survey_foot(cx+side*6.421,cy+front*5.11) for side in (-1,1) for front in (-1,1)]
    seat=V((cx,cy,max(q.z for q in feet)+2.021))
    top=seat+tall*Z
    for q in feet:
        pier(q,seat.z,.926)
        a=V((q.x,q.y,seat.z))
        chord(a,seat,.716,.734,alu)
        chord(a,seat+(a-seat)*.21+tall*.717*Z,1.015,.954,servo)
        chord(a+Z*3.4,seat+tall*.397*Z,.354,.429,steel)
    box(seat,(14.17,12.065,.967),light_course)
    # Separate the instrument pedestal from its drive-room reaction loads.
    axial(seat,top-Z*3.476,2.548 if k else 2.021,neutral,24)
    for h in [.041,.333,.708,.918]:
        p=seat+Z*(tall-4.17)*h
        axial(p,p+Z*.441,2.76 if k else 2.252,servo,32)
    # Central cable carrier and equipment cooling spine.
    for i in (-1,1):
        p=seat+i*3.685*Y+Z*2.012
        box(p,(7.776,2.61,3.106),structure)
        for j in range(5):
            v=p+i*1.33*Y+(j-2)*1.498*X
            box(v,(1.456,.307,2.752),neutral if j!=2 else heatpaint)
            box(v+i*.183*Y+.972*Z,(.973,.092,.284),structure)
            for m in range(3):
                box(v+i*.189*Y+Z*(m*.14-.615),(.912,.174,.04),alu)
    for j in range(5):
        q=seat+X*(j-2)*.254+Y*(2.906 if k else 2.463)
        axial(q+3.41*Z,q+Z*(tall-4.771),.128 if j<2 else .078,polished if j==1 else steel,10)
        for i in range(7):
            a=q+Z*(4.59+(tall-11.4)*i/7)
            axial(a,a+.118*Z,.17,bracket,8)
    p=top-5.833*Z
    axial(p-Z,p+Z*.317,6.18 if k else 5.144,servo,48)
    axial(p,p+Z*.523,5.373 if k else 4.122,alu,48)
    axial(p+.407*Z,p+Z*1.67,4.346 if k else 3.384,shortwave,40)
    # Two moving bearings carry a baffled reflector assembly. No textured disk.
    for sign in (-1,1):
        q=top+right*sign*(radius+.841)
        for other in (-1,1):
            a=p+right*sign*2.444+heading*other*1.332+Z*1.417
            chord(a,q,.893,1.144,neutral)
        axial(q-1.364*sign*right,q+.966*sign*right,1.724,servo,20)
        axial(q+.933*sign*right,q+1.093*sign*right,1.343,alu,24)
        axial(q+1.087*sign*right,q+1.137*sign*right,.961,bracket,24)
        for i in range(12):
            a=q+sign*right*1.109+1.168*(Z*cos(i*tau/12)+heading*sin(i*tau/12))
            axial(a,a+.141*sign*right,.083,steel,6)
    focus=top+axis*(radius*2.376)
    back=top-axis*(radius*.955)
    axial(back,focus,radius,optic_skin,56,radius*.942)
    axial(back+.13*axis,focus-.025*axis,.939*radius,black_flock,48,radius*.917)
    axial(back-.764*axis,back,radius*1.027,alu,56)
    axial(back-.912*axis,back-.742*axis,radius*.779,black_flock,32)
    # Individual vanes block glancing light without covering the entrance pupil.
    for i in range(8):
        q=back.lerp(focus,(i+.55)/8)
        axial(q-.026*axis,q+.023*axis,.941*radius,black_flock,48,.859*radius)
        if i in (0,3,4,7):
            axial(q-.173*axis,q+.173*axis,1.045*radius,alu,48,.979*radius)
    axial(focus-.366*axis,focus+.206*axis,radius*1.04,servo,56,radius*.899)
    axial(focus+.198*axis,focus+.276*axis,radius*1.026,alu,48,.967*radius)
    # Parabolic primary with a central obscuration and a four-vane secondary.
    verts,faces=[],[]
    for r_i in range(12):
        r=radius*(.163+.693*r_i/11)
        for j in range(48):
            side=right*cos(j*tau/48)+up*sin(j*tau/48)
            v=back+side*r+axis*(.13+r*r/(8.96*radius))
            verts.append(v)
            if r_i:
                a=(r_i-1)*48+j
                b=(r_i-1)*48+(j+1)%48
                faces.append((a,b,b+48,a+48))
    solid(verts,faces,optic_mirror,len(faces))
    secondary=top+axis*(1.287*radius)
    axial(secondary-.54*axis,secondary+.739*axis,.173*radius,black_flock,28)
    for j in range(4):
        d=right*cos(j*tau/4+.38)+up*sin(j*tau/4+.38)
        chord(secondary,secondary+d*radius*.934,.081,.098,bracket)
    # External sun hood leads, fitted thermal blankets and focus motor.
    for j in range(16):
        d=right*cos(j*tau/16)+up*sin(j*tau/16)
        a=back+d*radius*1.011
        b=focus+d*radius*1.011
        axial(a,b,.074,neutral if j%2 else steel,8)
        if j%4==1:
            axial(a+.239*d,a.lerp(b,.283)+.239*d,.314,polished,12)
            chord(a+.082*axis,a+.46*d,.171,.189,alu)
            chord(a.lerp(b,.256),a.lerp(b,.256)+.42*d,.131,.173,alu)
    finish("R1%d  /  acquisition drive"%(7+k))

# A service lift can reach the R17 fork even when the optics are stowed.
ax=V((469.41,-244.18,0))
seat=survey_foot(ax.x,ax.y)
for j in (-1,1):
    foot=seat+Y*j*1.34
    pier(foot,seat.z+1.03,.71)
    box(foot+Z*16.41,(.569,.571,31.616),servo)
    axial(foot+.323*X+Z*.74,foot+.323*X+Z*32.21,.11,alu,12)
for j in range(15):
    high=seat+Z*(1.533+j*2.074)
    chord(high-Y*1.298,high+Y*1.298,.368,.258,steel)
    a=high+Y*1.298*(-1)**j
    b=high-Y*1.298*(-1)**j+2.074*Z
    chord(a,b,.15,.23,alu)
bridge=seat+Z*31.741
box(bridge-X*2.295,(5.767,2.722,.327),steel)
for side in (-1,1):
    p=bridge+side*Y*1.311
    for i in range(6):
        u=p-i*X
        axial(u,u+Z*1.433,.064,alu,8)
    for level in (1.403,.757):
        axial(p+Z*level,p+Z*level-5.112*X,.069,cadmium,8)
p=seat+19.654*Z+2.003*X
box(p,(3.247,3.998,3.138),servo)
for k in range(4):
    q=p+(k-1.5)*Y*.917+X*1.664
    box(q,(.217,.875,2.759),enamel_q if k==1 else optic_skin)
    for j in range(2):
        box(q+.143*X+Z*(j-.5)*1.442,(.104,.756,.144),alu)
box(p+Z*1.737,(3.841,4.216,.33),alu)
axial(p+Z*1.828,bridge+Z*1.142+2*X,.066,bracket,8)
finish("R17  /  service lift and waveguides")
