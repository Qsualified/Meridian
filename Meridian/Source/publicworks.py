"""Local cut-and-fill, assembly hardstands and permanent utility equipment."""
section("28   /   Foundry and construction")
weathered=material('vanadium steel, grit-blasted',(.176,.157,.134),.67,.498,71)
woven=material('armoured blanket',(.456,.409,.344),.086,.779,34)
heatshield=material('ceramic fibre face',(.38,.363,.341),.107,.754,78)
ochre_oxide=material('high temperature jacket',(.483,.211,.094),.463,.413,134)
crush=material("Disturbed fill",(.143,.133,.124),.01,.987,5)

import numpy as np

def spoil(p,r,h,width,direction):
    """Non-circular dumped fill in successive passes around a footing."""
    segments=max(19,int(r*6.3))
    pts=[]
    phase=rng.random()*tau
    for i in range(segments):
        a=tau*i/segments
        v=rotate(a)@X
        lobe=.85+.11*cos(3*a+phase)+.16*sin(5*a+.843*phase)+rng.uniform(-.13,.12)
        scale=max(.08,min(1,1.21+1.32*cos(a-direction)))
        for radius,height in [(-.22,.477),(.214,.974),(.399,.783),(.78,.387),(1.26,-.298)]:
            rr=r+width*(radius*lobe*scale+rng.uniform(-.039,.047))
            z=height*h*(.78+.29*lobe+.24*rng.uniform(-1,1))*scale
            pts.append((rr,z))
        if scale>.42 and rng.random()<.6:
            center=p+v*(r+width*lobe*scale*rng.uniform(.55,1.08))
            sz=rng.uniform(.05,.378)*min(1,h*1.83)
            corners=[]
            for k in range(6):
                ray=rotate(tau*k/6)@X
                corners.append(center+ray*sz*rng.uniform(.666,1.218)-Z*sz*.15)
            corners.extend([corner.lerp(center,.44)+Z*sz*rng.uniform(.54,1.33) for corner in corners[:6]])
            solid(corners,[(j,(j+1)%6,(j+1)%6+6,j+6) for j in range(6)]+[(6,7,8,9,10,11)],basalt)
    # Retain the measured runs as control sections. Cubic B-splines blend
    # the passes in both directions without leaving straight triangle edges
    # on the approach to B06. Both lips return below the surrounding grade.
    knots=np.asarray(pts).reshape(segments,5,2)
    knots[:,:,0]=np.maximum.accumulate(knots[:,:,0],axis=1)
    inside=np.empty((segments,1,2))
    inside[:,:,0]=r-width*.473-.27
    inside[:,:,1]=-.18
    knots[:,-1,1]-=.087
    knots=np.concatenate((inside,knots),axis=1)
    close=abs(p.x-42)<.1 and abs(p.y-24)<.1
    slices,passes=(10,8) if close else (4,4)
    a=np.arange(segments*slices)/slices
    t=np.arange(passes*5+1)/passes
    for axis,values in enumerate((a,t)):
        cell=values.astype(int)
        u=values-cell
        weights=np.stack([(1-u)**3,4-6*u*u+3*u**3,
                          1+3*u+3*u*u-3*u**3,u**3],axis=1)/6
        if axis==0:
            knots=sum(knots[(cell+i-1)%segments]*weights[:,i,None,None] for i in range(4))
        else:
            knots=sum(knots[:,np.clip(cell+i-1,0,5)]*weights[None,:,i,None] for i in range(4))
    angle=(a*tau/segments)[:,None]
    radial=knots[:,:,0]
    z=knots[:,:,1]
    xx=p.x+radial*np.cos(angle)
    yy=p.y+radial*np.sin(angle)
    # Break only the exposed grains. Coherent slip lines lose definition
    # below the knee of the slope, preserving the load-bearing height.
    trace=np.sin(3.81*xx+1.56*yy+phase)+.57*np.sin(5.6*yy-3*xx)
    ridge=np.sin(11.72*radial+2.5*trace+np.cos(7*angle))
    grit=np.sin(17.39*xx+2.2*np.sin(7.8*yy))+np.cos(19.65*yy-3.9*xx)
    z+=(.018*trace+.019*ridge+.009*grit)*np.sin(np.pi*t/5)
    z[:,0]=-.142
    z[:,-1]=-.167
    stride=len(t)
    surface=np.stack((xx,yy,z+p.z),axis=-1).reshape(-1,3)
    row=np.arange(len(surface)).reshape(-1,stride)
    i=row[:,:-1].ravel()
    j=np.roll(row,-1,axis=0)[:,:-1].ravel()
    cells=np.stack((i,i+1,j+1,j),axis=-1)
    solid(surface.tolist(),cells.tolist(),crush,len(cells))


def plant_box(anchor,d,w,height):
    orient=axis_frame(d)
    u=orient@Y
    box(anchor+Z*.13,(2.62,w+.26,.33),ceramic,0,orient)
    box(anchor+.5*height*Z,(1.55,w,height),steel,.074,orient)
    for side in [-1,1]:
        q=anchor+d*.814+u*side*w*.244+Z*height*.536
        box(q,(.167,w*.467,height*.848),woven,0,orient)
        for k in range(4):
            a=q-d*.12+u*w*.177*side+Z*(k-1.5)*height*.236
            box(a,(.41,.081,.063),weathered,0,orient)
        for k in range(7):
            a=q+d*.119+Z*(height*(.163+.029*k))
            box(a,(.113,w*.314,.042),oxide,0,orient)
        box(q+d*.132-u*side*w*.178,(.13,.068,.467),alu,0,orient)
        box(q+d*.097-Z*.148*height,(.029,.46,.192),coating,0,orient)
        box(q+d*.116-Z*.116*height,(.016,.429,.037),orange,0,orient)
    q=anchor+Z*height
    box(q,(1.873,w+.1,.144),wrap,0,orient)
    for k in [-1,1]:
        t=q+u*k*w*.521
        axial(t,t-Z*height*.89,.117,alu,8)
        axial(t-Z*height*.86,t-Z*height*.86-d*1.73,.11,steel,8)
        for j in (.15,.243,.64):
            round_bin(t,-height*j,-height*j+.128,.148,ochre if j==.15 else dark,8)
        chord(t-d*.374,t+d*.771,.089,.108,oxide)

# The overburden is broken up by anchors, cable races and removable thermal panels.
for idx, (x,y,r,h,code,style) in enumerate(nodes):
    p=V((x,y,0))
    spoil(p,r+.59,rng.uniform(.67,1.03),rng.uniform(2.38,3.74),idx*1.716)
    for k in range(12):
        a=(k+.296)*tau/12
        orient=rotate(a)
        d=orient@X
        u=orient@Y
        if any((d-t).length*r<3.74 for t in ports[idx]):
            continue
        q=p+d*(r+.287)
        # Individual load shoes and inclined braces.
        box(q+d*.612+Z*.622,(2.143,1.218,.924),ceramic,0,orient)
        box(q+d*.647+Z*1.156,(1.818,.974,.194),steel,0,orient)
        for sign in [-1,1]:
            a0=q+u*.368*sign+d*1.219+Z*1.174
            chord(a0,q+Z*(2.7+.258*style)+u*.368*sign-d*.274,.284,.231,alu)
            axial(a0+d*.27,a0+d*.27+Z*.23,.082,oxide,6)
        for j in [1,2,3]:
            z=h*(.361+j*.103)
            box(q+Z*z,(.397,r*.443,.101),weathered,0,orient)
        if (k+idx)%3==1:
            plant_box(q+d*1.931,d,min(3.222,r*.281),rng.uniform(2.726,3.694))
        elif (k+idx)%5==1:
            v=q+d*1.26+Z*1.31
            for t in (-1,1):
                b=v+u*t*.597
                round_bin(b,-.124,2.965,.411,nickel)
                round_bin(b,2.964,3.2,.302,steel)
                for z in (.17,2.53):
                    round_bin(b,z,z+.142,.448,ochre_oxide,16)
                line([b+Z*3.177,b+Z*3.784+d*.047,q+u*t*1.172+d*.387+Z*5.69,q-d*.544+Z*5.853],.081,steel)
        if style==1 or (k+idx)%2==1:
            v=q+Z*(h*.52)
            for j in [-1,1]:
                v2=v+u*j*r*.119
                box(v2,(.484,r*.211,h*.293),heatshield if (j+k)%3 else nickel,0,orient)
                for t in [-1,1]:
                    box(v2+d*.275+u*t*r*.098,(.072,.071,h*.306),alu,0,orient)
                if (k+j+idx)%4==0:
                    box(v2+d*.251+Z*h*.085,(.063,r*.186,.174),ochre_oxide,0,orient)
        bottom=h-.261
        v=q+Z*bottom
        if k%2==0:
            for sign in [-1,1]:
                a0=v+d*.426+u*r*sign*.164
                chord(a0,a0-d*.881,.19,.16,alu)
                chord(a0,a0-d*.77-Z*.71,.134,.101,steel)
                axial(a0,a0+Z*.876,.035,steel,7)
            box(v+d*.311,(.936,r*.411,.138),weathered,0,orient)
            for dh in (.51,.864):
                axial(v+d*.46+u*r*.17+Z*dh,v+d*.46-u*r*.17+Z*dh,.043,ochre if dh>.8 else steel,7)
        if style==1:
            # Retaining ribs with independent radial fasteners.
            last=p+d*r*1.132+Z*(h-.157)
            for j in range(1,9):
                t=j/8
                point=p+d*r*(1.129-.988*t)+Z*(h-.19+r*.57*sin(t*pi*.5))
                chord(last,point,.156,.257,steel if idx%3 else alu)
                round_bin(point,-.109,.191,.138,oxide,8)
                last=point
        if k%3==0 and style!=1:
            v=p+Z*(h+r*.367+.37)+d*(r*.373)
            for shift in [-1,1]:
                box(v+u*.64*shift,(1.251,1.158,.95),woven,.062,orient)
                for l in range(4):
                    box(v+u*.64*shift+d*.251*(l-1.5)+Z*.496,(.096,1.116,.131),steel,0,orient)
    finish(code+' / ground plant')

# Collectors terminate at isolated cryopump skids. The more recently serviced
# tanks have warm-coloured temporary caps in place of the pale jackets.
section("29   /   Purification and transfer")
for idx,(x,y,r,h) in enumerate(tank_sites):
    p=V((x,y,0))
    spoil(p,r+.64,.34,1.57,.41+idx)
    for k in range(3):
        d=rotate(.79*k+.366*idx+2.146)@X
        u=Z.cross(d)
        rot=axis_frame(d)
        q=p+d*(r+.13)
        for j in range(3):
            pos=q+u*(j-1)*.498+Z*(h*.327+.671*j)
            axial(pos-d*.271,pos+d*.64,.178,steel,12)
            axial(pos+d*.42,pos+d*.56,.241,alu,12)
            end=pos+d*.663
            box(end,(.41,.357,.345),oxide,0,rot)
            axial(end+d*.145,end+d*.611,.076,steel,10)
            axial(end+d*.575,end+d*.624,.239,ochre_oxide,18,.201)
            for m in [u,Z]:
                axial(end+d*.589-m*.213,end+d*.589+m*.213,.026,alu,7)
            box(pos-Z*.238+d*.121,(.185,.417,.138),dark,0,rot)
            box(pos-Z*.238+d*.218,(.052,.311,.057),coating,0,rot)
    offset=idx*.97+1.844
    for band in range(1+(idx%3==2)):
        height=h*(.28+band*.42)
        start=offset-.23*band
        length=2.4+idx%4*.8
        count=ceil(length*r/1.683)
        arc_panel(p,r-.026,r+1.299,start,start+length,height-.167,height,weathered)
        for k in range(count+1):
            d=rotate(start+length*k/count)@X
            v=p+d*(r+1.248)+Z*height
            axial(v,v+1.112*Z,.036,steel,6)
            chord(v-Z*.13,v-.971*Z-d*1.46,.121,.094,alu)
            if k==count:
                break
            nxt=rotate(start+length*(k+1)/count)@X
            w=p+nxt*(r+1.248)+Z*height
            for dh,m in [(.16,steel),(.66,alu),(1.111,ochre if idx%2 else alu)]:
                axial(v+Z*dh,w+Z*dh,.037,m,7)
    d=rotate(offset-1.242)@X
    u=Z.cross(d)
    q=p+d*(r+.47)
    for k in range(3):
        v=q+u*.426*(k-1)
        round_bin(v,.91,h+.193,.158 if k==2 else .131,[steel,tube,nickel][k],10)
        for j in range(8):
            a=h*(j+1)*.116
            round_bin(v,a,a+.088,.186,ochre if j==5 else steel,10)
        line([v+Z*h,v+Z*(h+.391),v+Z*(h+.812)-d*.536,p+Z*(h+r*.39+.239)+d*1.33+u*.426*(k-1)],.119,[steel,tube,nickel][k])
    plant_box(p+d*(r+1.881),d,3.312,2.86)
    # Thin colored tape and weld seams break up the broad cylinder without paint bands.
    for j in range(5):
        height=2.47+(h-2.85)*(j+.41)/5
        axial(p+Z*height,p+Z*(height+.024),r+.019,alu,64,r-.021)
    for a in [offset+.66,offset+1.31,offset+3.86]:
        q=p+rotate(a)@X*(r+.057)
        for j in range(5):
            box(q+Z*(h-.759-j*h*.038),(.146,.453,.182),ochre_oxide if j%2 else steel,0,rotate(a))
    finish('Vessels / '+str(idx))
