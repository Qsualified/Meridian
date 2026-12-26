
section("10   /   Geodesy and field work")
glass=material("AR fused silica",(.034,.089,.099),.62,.126)
# Stand-off debris shielding and service stripes on the sun-facing quarters.
section("11   /   Service panels and impact shields")
shield=material('ceramic impact bumper',(.415,.408,.378),.31,.54,47)
for x,y0,z,r,count in [(-14,5,2.84,2.59,4),(0,0,2.65,2.48,6),(14,10,2.44,2.18,3)]:
    for i in range(count):
        y=y0+7*i
        for side in [-1,1]:
            if x==0 and (i in [0,5] or (i==2 and side<0) or (i==3 and side>0)):
                continue
            for j in range(4):
                a=radians(side*(62 if x!=14 else 58))
                rot=Matrix.Rotation(a,3,'Y')
                radial=rot@Z
                u=rot@X
                q=V((x,y+.875+1.75*j,z))+radial*(r+.226)
                box(q,(1.294,1.635,.061),shield if x<0 else chalk,.027,rot,"Whipple bumper")
                for k in [-1,1]:
                    v=q+k*.588*u
                    box(v+radial*.038,(.044,1.612,.034),alu,0,rot)
                    for sign in [-1,1]:
                        b=v+Y*sign*.706
                        axial(b-radial*.33,b+radial*.081,.034,steel,8)
                        axial(b+radial*.055,b+radial*.072,.063,alu,16)
                    if j in (0,3):
                        box(q+Y*(.72 if j==3 else -.72)+radial*.032,(1.078,.073,.006),orange,0,rot)
                if (i+j)%3==0:
                    for k in range(3):
                        box(q+radial*.038+Y*(k-1)*.048-u*.38,(.149,.021,.009),steel,0,rot)
            for k in range(2):
                a=radians(side*(27+k*5))
                radial=V((sin(a),0,cos(a)))
                q=V((x,y,z))+radial*(r+.153)
                axial(q,q+7*Y,.048,dark if k else alu)
                for j in range(7):
                    v=q+Y*(j+.333)
                    axial(v,v+Y*.078,.064,orange if j==0 else steel)
        finish('Bumper bay '+str(i))

# Local lighting only. The isolated radiator bays remain in vacuum shadow.
section("12   /   Service lighting")
for x,y,s,z in [(-14,5,-1,2.84),(-14,33,1,2.84),(14,10,-1,2.44),(14,31,1,2.44),(0,0,-1,2.65)]:
    c=V((x,y,z))
    for j in [-1,1]:
        if x:
            p=c+X*j*1.08+Y*s*.773+Z*1.16
            box(p,(.313,.458,.162),steel,.026)
            box(p-Z*.079,(.261,.274,.034),led,.009)
            axial(p,p-Y*s*.516,.058,alu)
        else:
            p=c+X*j*1.45+Z*1.36+Y*s*.578
            box(p-Z*.111,(.295,.097,.027),led,.006)
        lamp=bpy.data.lights.new("Service light","AREA")
        lamp.shape='RECTANGLE'
        lamp.size=.26
        lamp.size_y=.13
        lamp.energy=82
        lamp.color=(.85,.91,1)
        ob=bpy.data.objects.new('Hatch light',lamp)
        group.objects.link(ob)
        ob.location=p-.151*Z
        ob.rotation_euler=V((-.38*j,.41*s,-1)).to_track_quat('-Z','Y').to_euler()
    finish("Service lights")

# Change the heartbeat without turning the entire station off.
pulse=material("Repeater status",(.97,.125,.027),glow=1200)
for x,y,h in [(9,-4,7.7),(-28,96,9.4),(20,39,5.2)]:
    p=V((x,y,h-1.19))
    axial(p,p+X*.96,.042,alu)
    p+=X*.96
    axial(p,p+Z*.12,.082,steel)
    axial(p+Z*.12,p+Z*.231,.063,pulse,24)
    axial(p+Z*.23,p+Z*.25,.078,steel)
finish('RF status')
led_gain=pulse.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f in range(1,3601,108):
    for off,value in [(0,33),(5,1250),(12,66),(18,33)]:
        led_gain.default_value=value
        led_gain.keyframe_insert(data_path="default_value",frame=f+off)

