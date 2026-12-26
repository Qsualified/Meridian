"""Oxygen depot. Separate vacuum vessels, detachable sun screens and buried cold header."""
section("76   /   C04 • cryogenic storage")
jacket=material("Cold annulus / orbital welds",(.527,.529,.481),.68,.389,29)
radiator_tile=material("Optical solar reflector",(.448,.492,.481),.276,.337,152)
polished=material("Anodized aluminium second surface",(.534,.476,.361),.903,.321,34)
overshield=material("Fluoropolymer blanket",(.668,.655,.566),.37,.467,87)
bracket=material("CF axial spacer",(.085,.092,.09),.731,.49,124)
heatpaint=material("Oxygen service / cobalt enamel",(.047,.121,.155),.44,.363,186)
sunward=V((-.602,-.799,.36)).normalized()
span_axis=Z.cross(sunward).normalized()
elevation=sunward.cross(span_axis).normalized()

# A cryostat is not one huge propellant tank. The outer screen is assembled
# over a bank of reusable storage bottles and the vacuum pump manifold.
for module,(cx,cy,radius,deck,panels) in enumerate([
        (214,-169,11.54,15.74,24),(293,-191,8.1,11.58,18),(310,-162,5.34,8.73,16)]):
    c=V((cx,cy,deck))
    foot=V((cx,cy,0))
    axial(foot-.92*Z,foot+.72*Z,radius*1.124,course,40)
    axial(foot+.722*Z,foot+1.25*Z,radius*.851,light_course,40)
    # Stub skirts carry the shroud at its insulated equatorial support.
    for j in range(8):
        u=X*cos(j*tau/8)+Y*sin(j*tau/8)
        a=foot+radius*.762*u+Z*.76
        b=c+radius*(.781*u-.635*Z)
        axial(a,b,.462,steel,12)
        axial(a,a+.85*Z,.803,alu,12)
        axial(b-.38*Z,b+.18*Z,.724,bracket,12)
        chord(a+.59*Z,b+Z.cross(u)*1.54,.189,.251,alu)
    collar=V((cx,cy,deck-radius*.606))
    axial(collar-.387*Z,collar+.058*Z,radius*.83,steel,48,radius*.74)
    # Thin cylindrical transfer flasks inside the service bay under the jacket.
    for j in range(6):
        p=foot+radius*.45*(X*cos(j*tau/6)+Y*sin(j*tau/6))
        axial(p+Z*1.115,p+Z*(deck-.69*radius),radius*.142,neutral,16)
        axial(p+Z*1.149,p+Z*1.531,radius*.154,heatpaint,16)
    for meridian in range(panels):
        # Form the individual pressed gores with a recessed edge bead.
        vs,fs=[],[]
        for j in range(25):
            polar=(.064+j*(pi-.128)/24)
            for k in range(7):
                h=(meridian+k/6)*tau/panels
                ray=Z*cos(polar)+(X*cos(h)+Y*sin(h))*sin(polar)
                curl=.013*sin(j*8.32+meridian+k*1.387)+.015*cos(j*.573+meridian*6)
                r=radius+.021*sin(meridian*4.27)+curl-(.061 if k in (0,6) else 0)
                v=c+ray*r
                idx=len(vs)
                vs.append(v)
                if k*j:
                    fs.append((idx-8,idx-1,idx,idx-7))
        skin=(jacket if module==0 else overshield if module==1 else tank_seal)
        if meridian in (1,panels//2+2):
            skin=tank_seal
        solid(vs,fs,skin,len(fs))
        if not meridian%3:
            edge=vs[::7]
            for a,b in zip(edge[2:22],edge[3:23]):
                axial(a,b,.049 if not module else .037,alu,6)
    for z in (-.818,-.35,.019,.527,.808):
        p=c+Z*radius*z
        r=radius*sqrt(1-z*z)
        thick=.311 if z==.019 else .089
        axial(p-Z*thick,p+Z*thick,r+.077,heatpaint if z==.019 else alu,72,r-.211)
    for s in (-1,1):
        apex=c+s*Z*radius
        axial(apex-s*.254*Z,apex+s*.29*Z,radius*.191,steel,32)
        axial(apex+s*.29*Z,apex+s*.776*Z,radius*.139,overshield,32)
        axial(apex+s*.73*Z,apex+s*.952*Z,radius*.165,alu,32)
    # A raised access collar and purged lines to the reliquefaction skid.
    top=c+Z*(radius+.886)
    axial(top,top+Z*.35,radius*.085,heatpaint,24)
    for u in (-1,1):
        a=top+u*X*.48
        b=a+Y*(radius+2.01)
        d=b-Z*(b.z-5.794)-u*Z*.57
        axial(a,b,.178 if u==1 else .266,alu,12)
        axial(b,d,.178 if u==1 else .266,alu,12)
        axial(b-.22*Z,b+.21*Z,.32,burnt,12)
        for j in range(4):
            v=d.lerp(b,.194+j*.229)
            axial(v-.044*Z,v+.044*Z,.317,steel,12)
        e=V((d.x,-137.45,d.z))
        axial(d,e,.224,alu,12)
        for j in range(1,int((e-d).length/13)+1):
            q=d.lerp(e,j/(1+int((e-d).length/13)))
            if u==1:
                pier(q,q.z-.51,.29)
                box(q-.239*Z-.496*X,(2.24,.549,.251),bracket)
    shaft=c+(radius+2.04)*Y
    for v in (-1,1):
        q=shaft+v*1.41*X
        pier(q,1.47,.77)
        p=V((q.x,q.y,1.29))
        chord(p,q+(radius+2.17)*Z,.366,.355,neutral)
        levels=round((deck+radius)/3.41)
        for j in range(levels):
            a=p+Z*j*3.41
            chord(a,a-v*2.82*X+3.41*Z,.114,.14,steel)
            if v==1:
                chord(a,a-v*2.82*X,.214,.176,bracket)
    q=V((shaft.x,shaft.y,top.z-.433))
    box(q,(4.763,3.154,.316),alu)
    for v in (-1,1):
        a=q+v*2.276*X
        for j in (-1,0,1):
            b=a+j*1.469*Y
            axial(b,b+1.187*Z,.063,steel,8)
        axial(a-1.469*Y+1.187*Z,a+1.469*Y+1.187*Z,.059,cadmium,8)
    finish("C%02d  /  secondary oxygen jacket"%(module+4))

# Two staggered sail banks, with the low edge anchored inside the berm.
# The aperture normal faces the finite solar disk. Do not use camera-facing geometry.
for cx,cy,cz,halfspan,halfheight,distance,leaves in [
        (214,-169,15.74,17.78,15.48,22.3,7),(293,-191,11.58,12.8,10.14,16.5,4)]:
    o=V((cx,cy,cz))+distance*sunward
    across=span_axis
    up=elevation
    edges=[]
    for j in range(leaves+1):
        skew=2*j/leaves-1
        mid=o+halfspan*skew*across+sunward*(2.2*abs(skew)**1.75)
        mast_top=mid+up*(halfheight*(1-.262*skew**2)+.133)
        mast_toe=mid-up*halfheight*(1-.206*skew**2)
        edges.append((mast_toe,mast_top))
        chord(mast_toe,mast_top,.196,.372,steel)
        if j in (0,leaves) or j%2==0:
            toe=V((mast_toe.x,mast_toe.y,0))
            pier(toe,1.629,.626)
            a=toe+1.3*Z
            b=mast_toe+.66*up
            abut=a-4.06*V((sunward.x,sunward.y,0))
            pier(abut,1.672,.593)
            chord(a,b,.451,.356,structure)
            chord(abut,b+.553*up,.338,.285,alu)
            chord(b,mast_top,.229,.253,alu)
            axial(abut,mast_top,.072,bracket,8)
            axial(mast_top-Z*.17,mast_top+.39*Z,.13,orange,10)
    for j,((a,b),(d,c)) in enumerate(zip(edges,edges[1:])):
        for u,v in ((a,d),(b,c),(a,c) if j%2 else (b,d)):
            chord(u,v,.227,.239,bracket)
        # Each radial sail cuts off independently, with drooped horizontal
        # tapes and an offset second layer beneath the luminous sun face.
        for layer in range(2):
            verts,quads_screen=[],[]
            for k in range(25):
                t=k/24
                left=a.lerp(b,t)
                right=d.lerp(c,t)
                if k%6==0 and not layer:
                    axial(left+.124*sunward,right+.124*sunward,.037,alu,6)
                for n in range(13):
                    f=.009+.982*n/12
                    swell=sin(f*pi)*sin(t*pi)
                    ripple=.099*sin(14*f+sin(t*15+j))+.074*cos(11*t-16*f)+.036*sin(t*48+f*3)
                    forward=(.541 if layer else -.176)+swell*(ripple-.348)
                    p=left.lerp(right,f)+sunward*forward-up*.084*sin(f*pi)
                    k0=len(verts)
                    verts.append(p)
                    if n*k:
                        quads_screen.append((k0-14,k0-13,k0,k0-1))
            mat=bracket if not layer else (overshield if j!=2 else polished)
            solid(verts,quads_screen,mat,len(quads_screen))
            for tape in (verts[::13],verts[12::13]):
                for p,q in zip(tape,tape[1:]):
                    axial(p,q,.0465,polished if layer else steel,5)
        for a0,b0 in ((a,b),(d,c)):
            for level in (.041,.499,.956):
                p=a0.lerp(b0,level)
                axial(p-.224*sunward,p+.572*sunward,.115,steel,8)
    finish("Cold-side multi-layer solar awning  /  "+str(cx))

section("77   /   C07 • vacuum and transfer")
# Header from the electrolysis column across the low saddle. The last
# insulated span enters a shielded conduit under the bank and road.
for a,b,columns in [(V((67,-178.42,12.55)),V((159,-178.42,8.91)),6),
                     (V((198,-137.45,5.794)),V((316,-137.45,5.794)),9)]:
    for i in range(columns+1):
        q=a.lerp(b,i/columns)
        if abs(q.x-250)>4:
            for side in (-1,1):
                p=q+Y*(side*1.86)
                pier(p,p.z-1.49,.518)
                box(p-Z*1.077,(.419,.472,1.06),steel)
                chord(p-Z*1.993,p-Y*side*1.1-Z*.524,.181,.177,alu)
            box(q-Z*.718,(1.529,4.791,.393),steel)
        if i==columns:
            continue
        t=a.lerp(b,(i+1)/columns)
        for j,(dy,dz,r,mat) in enumerate([(-1.246,0,.461,alu),(0,-.57,.246,heatpaint),
                                           (.161,.57,.369,jacket),(1.294,0,.504,overshield)]):
            u=q+Y*dy+Z*dz
            v=t+Y*dy+Z*dz
            axial(u,v,r,mat,12)
            for f in (.104,.892):
                p=u.lerp(v,f)
                axial(p-.096*X,p+.096*X,r+.119,bracket,12)
        for yside in (-1,1):
            chord(q-Z*.757+Y*yside*1.906,t-Z*.757+Y*yside*1.906,.295,.361,structure)
    cold_end=a if a.x>160 else b
    box(cold_end*.5+V((cold_end.x,cold_end.y,0))*.5,(6.42,6.1,cold_end.z+1.22),light_course)
    box(cold_end+.781*Z,(7.15,6.88,.53),neutral)
    for j in (-1,0,1):
        p=cold_end-3.23*Y+j*1.976*X
        box(p-1.97*Z,(1.782,.376,4.24),heatpaint if j==1 else jacket)
        box(p-2.339*Z-.218*Y,(.139,.189,1.264),steel)
    finish("C07  /  framed oxygen header")
# Cryocooler heads sit on vibration-isolated blocks either side of the
# service entrance. Radiators are edge-on to the sun, facing free sky.
for i,(cx,cy,width,run,banks,height) in enumerate([
        (216,-98,24.,16.1,6,23.94),(302,-96,35.,19.44,9,15.167)]):
    plinth=V((cx,cy,0))
    box(plinth,(width+3.3,run+3.76,1.635),course)
    box(plinth+4.016*Z,(width,run,6.78),structure)
    for side in (-1,1):
        for j in range(banks):
            p=plinth+X*width*((j+.5)/banks-.5)+Y*side*(run*.5+.28)
            box(p+Z*4.041,(width/banks-.122,.581,6.409),
                heatpaint if j in (1,3,4) and i else neutral)
            bay=p+.42*side*Y+3.06*Z
            box(bay,(2.311,.671,4.815),alu)
            for k in range(4):
                box(bay+.35*side*Y+Z*(k*.265-1.5),(1.913,.083,.114),bracket)
            if j%3==0:
                for off in (-1,1):
                    q=bay+X*off*1.338
                    axial(q-Z*1.731,q+Z*4.706,.17,steel,10)
    top=plinth+7.89*Z
    box(top,(width+1.021,run+.484,.95),alu)
    for j in range(3+i):
        p=top-Y*(run*.37)+X*(j-(2+i)*.5)*8.32
        axial(p,p+Z*2.14,2.03,heatpaint,22)
        axial(p+Z*2.037,p+Z*2.561,1.69,alu,22)
        axial(p+Z*2.51,p+Z*2.688,1.251,structure,22)
        q=p+.356*X
        axial(q+1.546*Z,q-Y*4.41+1.546*Z,.231,polished,12)
        axial(q-Y*4.41+1.546*Z,q-Y*4.41-7.23*Z,.231,polished,12)
    # Use a right-handed frame. The long dimension is the deployed height.
    orient=Matrix((sunward,span_axis,elevation)).transposed()
    span=(width-1.484)/banks
    for j in range(banks):
        p=top+Y*2.6+X*span*(j-.5*(banks-1))
        h=height-(1.38 if j in (0,banks-1) else 0)
        base=p+Z*1.58
        chord(p,base,.517,.782,steel)
        tip=base+elevation*h
        for side in (-1,1):
            edge=sunward*side*span*.383
            chord(base+edge,tip+edge,.117,.151,alu)
        axial(base-.829*span_axis,base+.829*span_axis,.323,alu,12)
        for k in range(5):
            q=base.lerp(tip,(k+.5)/5)
            box(q,(span*.718,.129,h/5-.107),radiator_tile,0,orient)
            box(q+.112*span_axis,(.184,.181,h/5+.012),polished,0,orient)
        chord(p+Y*2.169,base+elevation*3.422,.129,.146,structure)
    finish("C07  /  power conversion and pre-cooling")
# Tanker under a telescoping spout, with its transfer cart still coupled.
for j,x0 in enumerate([267.39,329.53]):
    p=V((x0,-104.68,0))
    box(p,(8.249,16.213,1.31),light_course)
    for side in (-1,1):
        a=p+3.18*X*side
        box(a+4.16*Z,(.648,2.71,7.744),steel)
        chord(a+3.49*Y+.441*Z,a+6.066*Z,.356,.463,alu)
    box(p+8.012*Z,(7.241,2.409,.866),neutral)
    for k in (-1,1):
        u=p+k*.511*X
        axial(u+Z*(4.98 if j==0 else 3.728),u+Z*8.545,.196,overshield,12)
    if j==0:
        a=p-.319*Y
        box(a+Z*1.793,(3.84,10.38,.73),bracket)
        axial(a-4.741*Y+3.584*Z,a+3.192*Y+3.584*Z,1.578,overshield,28)
        for t in (-4.477,-2.611,1.562,2.964):
            q=a+t*Y+3.584*Z
            axial(q-.106*Y,q+.132*Y,1.615,heatpaint,28)
        box(a+4.092*Y+2.636*Z,(3.42,1.864,1.29),cadmium)
        for s in (-1,1):
            for t in (-4.07,-2.381,2.114,3.879):
                q=a+X*1.809*s+t*Y+1.359*Z
                axial(q-.34*X,q+.34*X,.724,structure,18)
                axial(q+.321*s*X,q+.391*s*X,.487,steel,18)
    finish("C09  /  transfer cradle")
