"""South port. Remould existing fill, sintered slabs and ejected lapilli in pad coordinates."""
import numpy as np
import math
rng=random.Random(19471)
noise_rng=np.random.default_rng(29008)
scene=bpy.context.scene
bpy.context.view_layer.update()
layer=collection("87   /   Southern turnarounds and material loss")
bedrock=next(o for o in scene.objects if o.name.startswith('Lunar highlands'))
powder=finish("Sieved regolith at slab joints",(.151,.142,.13),.01,.956,.38)
bond=finish("Crumbled pad fines",(.086,.078,.07),.058,.858,.32)
grit=finish("Glass-rich pad spall",(.116,.113,.108),.182,.681,.36)

def chip(part,p,r,material,scan=False):
    a=rng.uniform(-pi,pi)
    ratio=rng.uniform(.41,.91)
    lift=rng.uniform(.28,.69)
    v=V((cos(a),sin(a),0))
    u=Z.cross(v)
    points=[]
    for k in range(5):
        t=k*tau/5+rng.uniform(-.21,.21)
        points.append(p+r*(cos(t)*v+sin(t)*ratio*u-.277*Z))
    for k in range(4):
        t=k*tau/4+.18
        points.append(p+r*((.127+.741*cos(t))*v+.689*sin(t)*ratio*u+lift*rng.uniform(.51,1.28)*Z))
    if scan and r>.268:
        fractured_capstone(part,tuple(p),1.47*r,1.87*r*lift,ratio,a,material)
        return
    part.add(points,[(0,1,5),(1,6,5),(1,2,6),(2,7,6),(2,3,7),(3,8,7),(3,4,8),(4,0,8),
                     (0,5,8),(5,6,7),(5,7,8),(4,3,2,1,0)],material)
for number,tag in enumerate(('S0','S1','S2')):
    plates=next(o for o in scene.objects if o.name.startswith(tag+'  /  Sintered courses'))
    bank=next(o for o in scene.objects if o.name.startswith(tag+'   /   Rammed berm'))
    rubble=next(o for o in scene.objects if o.name.startswith(tag+'  /  Broken capstone'))
    origin=plates.parent
    # Washes, uneven blade loads and outer-side slump are continuous through
    # each reshaped bank and its existing rock population, including the ends.
    for ob in (bank,rubble):
        vertices=ob.data.vertices
        xyz=np.empty(len(vertices)*3,dtype='f')
        vertices.foreach_get('co',xyz)
        xyz=xyz.reshape(-1,3)
        delta=np.asarray(ob.matrix_world.translation-origin.matrix_world.translation,dtype='f')
        x,y,h=(xyz+delta).T
        a=np.arctan2(y,x)
        radius=np.hypot(x,y)
        dome=np.clip((h+.24)/4.51,0,1)
        dome=dome*dome*(3-2*dome)
        lip=(.53+.47*np.sin(.17*x-.11*y+.07*h+number)*np.cos(.132*y+.079*x))
        north=np.sin(.079*y+.05*x+.86*number)+.63*np.cos(.151*x-.037*y+1.58)
        east=np.cos(.12*x+.056*y+number)+.74*np.sin(.085*y-.038*x)
        bench=np.sin(.217*x+.292*y+.23*h)+.41*np.cos(.497*x-.336*y+.81*h)
        toe=np.clip((radius-(67 if tag=='S2' else 92 if tag=='S1' else 118))/20,0,1)
        runout=toe*(1-.61*dome)*np.maximum(0,3.35+1.9*east+1.34*north)
        # Suppress the doubled-back skin on the eastern S1 backslope. The
        # fill and its co-located clasts undergo the same displacement.
        outside=np.clip((x-16)/63,0,1) if tag=='S1' else 0
        nose=runout*(1-.37*outside)
        warp=dome*(1-.47*outside)
        xyz[:,0]+=warp*(1.924*east+.355*bench)+nose*np.cos(a)
        xyz[:,1]+=warp*(2.166*north+.521*bench)+nose*np.sin(a)
        xyz[:,2]+=dome*(.796*north+.481*east+.258*bench-1.28*lip*lip)+.127*nose*np.clip(h/1.18,0,1)
        vertices.foreach_set('co',xyz.ravel())
        ob.data.update()
    # Scarps fray into irregular fans of loose fill instead of ending on a
    # straight grading limit. Cast onto both the actual fill and the DEM.
    bpy.context.view_layer.update()
    loose=Part()
    rims=np.empty((len(bank.data.vertices),3),dtype='f')
    bank.data.vertices.foreach_get('co',rims.ravel())
    rims-=np.asarray(origin.location)
    outer=(np.hypot(rims[:,0],rims[:,1])>(72 if tag=='S2' else 101 if tag=='S1' else 135))
    selected=rims[outer&(rims[:,2]>.28)&(rims[:,2]<1.84)]
    for center in selected[noise_rng.choice(len(selected),112,replace=False)]:
        v=V((center[0],center[1],0)).normalized()
        t=Z.cross(v)
        length=rng.uniform(2.81,12.471)
        width=rng.uniform(1.24,5.71)
        for i in range(rng.randint(12,41)):
            u=rng.random()
            q=V(center)+v*length*(u-.17)+width*t*rng.uniform(-1,1)*(.39+u)
            pos=origin.location+q+Z*32
            ok,hit,n,_=bedrock.ray_cast(pos,-Z)
            assert ok
            in_fill,p,normal,_=bank.ray_cast(pos,-Z)
            if in_fill and p.z>hit.z:
                hit=p
            r=(.042+.657*rng.random()**3)*(.56+1.13*(1-u))
            chip(loose,hit-origin.location,r,rng.choice([charcoal,berm,clast,regolith]),scan=tag=='S1')
    loose.build(tag+'   /   slumped toes and lateral ejecta fans')

    # Preserve the printed corner targets and cart tracks in the packed raster.
    # Warp the central scour in metres. Overlapping, irregular rays change sign
    # across the contact annulus and fade long before reaching the perimeter.
    mat=plates.data.materials[0]
    graph=mat.node_tree
    image_node=next(n for n in graph.nodes if n.type=='TEX_IMAGE')
    previous=image_node.image
    sx,sy=previous.size
    pixels=np.empty((sy,sx,4),dtype='f')
    previous.pixels.foreach_get(pixels.ravel())
    uv=image_node.inputs[0].links[0].from_node
    ux,uy,_=uv.inputs[1].default_value
    tx,ty,_=uv.inputs[2].default_value
    x=((np.arange(sx,dtype='f')+.5)/sx-tx)/ux
    y=(((np.arange(sy,dtype='f')+.5)/sy-ty)/uy)[:,None]
    shape=(sy,sx)
    cloud=field_noise(shape,(13,21))
    grain=field_noise(shape,(167,294))
    scuff=field_noise(shape,(621,881))
    u=x+cloud*1.35+.423*grain
    v=y+field_noise(shape,(11,17))*1.391+.303*scuff
    r=np.hypot(u,v)
    a=np.arctan2(v,u)
    change=np.zeros(shape,dtype='f')
    footprint=9.41 if tag=='S2' else 12.72
    strength=np.exp(-(r/footprint)**2)
    shade=np.clip((.376-pixels[:,:,0])*.815,0,.276)
    change+=shade*np.exp(-np.square(r/(footprint*1.43)))
    ray=.131*np.sin(7*a+.271*cloud)+.077*np.sin(17*a+.33*grain)+.052*np.cos(39*a+.277*cloud)
    ray+=.019*np.sin(82*a+.416*grain)+.009*np.sin(132*a+.131*scuff)
    change+=np.exp(-np.square(r/28))*(.365*ray-.078*strength+.018*grain)
    change+=.051*np.exp(-np.square((r-footprint*1.38-3.19*ray)/3.73))
    change-=.049*np.exp(-np.square((r-footprint*.61-5.49*ray)/3.47))
    change+=.013*cloud+.014*scuff+.008*grain
    for i in range(4):
        dx=x+19.8+.553*i
        dy=y-(-15.17+i*.692)
        radius=np.hypot(dx,dy)
        arc=np.arctan2(dy,dx)
        weight=np.clip(.66+.37*grain+.42*scuff+.22*cloud,0,1)
        weight*=np.exp(-((arc-(1.349-.347*i))/1.17)**4)
        for sign in (-1,1):
            offset=radius-(16.93+sign*1.726+.141*cloud+.11*grain)
            lug=(arc*radius+.81*abs(offset))%.613
            change+=weight*(.062*np.exp(-np.square((abs(offset)-.51)/.14))-
                      (.057+.066*np.exp(-np.square((lug-.295)/.106)))*np.exp(-np.square(offset/.327)))
    # Narrow contact annuli at the bearing pans and alternating radial scrapings.
    count=4 if tag=='S2' else 6 if tag=='S1' else 0
    offset=5.942*1.93 if tag=='S2' else 10.6
    for i in range(count):
        center_x=offset*cos(i*tau/count)
        center_y=offset*sin(i*tau/count)
        delta=np.hypot(x-center_x,y-center_y)-1.978
        change-=.121*np.exp(-np.square((delta+grain*.15)/.48))
        change+=.069*np.exp(-np.square((delta-.713+.21*grain)/.282))
    pixels[:,:,:3]=np.clip(pixels[:,:,:3]+change[:,:,None]*np.array([1,.957,.902],'f'),.071,.94)
    image=bpy.data.images.new(tag+'   /   thermal courses and offset wash',width=sx,height=sy,alpha=False,is_data=True)
    image.pixels.foreach_set(pixels.ravel())
    image.update()
    image.pack()
    image_node.image=image
    del change,shade,strength,weight,pixels,cloud,grain,scuff,dx,dy,ray,u,v,a,r,radius,arc,lug
    # Each original course includes a three-point bevel. Follow the actual
    # upper perimeter, so the fill stays aligned across the sloping entrances.
    joints=Part()
    cuts=Part()
    verts=plates.data.vertices
    for face in plates.data.polygons:
        if len(face.vertices)<6 or face.vertices[0]%3!=2 or face.normal.z<.91:
            continue
        pts=[verts[ix].co.copy() for ix in face.vertices]
        center=sum(pts,V())/len(pts)
        for p,q in zip(pts,pts[1:]+pts[:1]):
            if (p-q).length<.562 or rng.random()<(.517 if tag=='S1' else .39):
                continue
            inward=(center-(p+q)*.5).normalized()
            ridge=[]
            facets=[]
            for j in range(8):
                w=j/7
                v=p.lerp(q,w)
                bead=.55 if tag=='S1' else .89
                spread=rng.uniform(.039,.169)*sin(w*pi)*bead
                rise=.002+rng.uniform(.006,.023)*sin(w*pi)*bead
                ridge.extend((v-.071*inward-.028*Z,v+.004*inward+Z*rise,
                              v+inward*spread-Z*.002))
                if j:
                    k=(j-1)*3
                    facets.extend([(k,k+3,k+4,k+1),(k+1,k+4,k+5,k+2)])
            joints.add(ridge,facets,powder if rng.random()>.298 else bond)
        if rng.random()<.68:
            continue
        p=rng.choice(pts)
        for j in range(2):
            goal=center.lerp(rng.choice(pts),rng.random()*.53)
            toward=(goal-p).normalized()
            if (goal-p).length<.34:
                continue
            normal=toward.cross(Z)
            path=[]
            for k in range(12):
                f=k/11
                v=p.lerp(goal,f)+normal*(rng.uniform(-.067,.067)*sin(f*pi))+.0031*Z
                path.extend([v+normal*.007*(1-f*.76),v-normal*.008*(1-f*.71)])
            cuts.add(path,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(11)],charred)
            p=path[rng.randint(6,14)]
    joints.build(tag+"   /   windless fines lodged against thermal joints")
    cuts.build(tag+"   /   splitting from chipped slab edges")
    if count:
        track=Part()
        for j in range(count):
            q=V((cos(tau*j/count)*offset,sin(tau*j/count)*offset,.18))
            # Asymmetric compressed wedge at each foot and fragments thrown
            # over the rim. The pads bear on sintered tiles, not a deep crater.
            seam=[]
            facets=[]
            for i in range(104):
                a=tau*i/104
                d=X*cos(a)+Y*sin(a)
                streak=.5+.5*cos(3*a+1.91*j+.57*sin(11*a))
                load=.48+.39*streak+.096*cos(8*a+j)+rng.uniform(-.08,.122)
                for r,h in [(1.376,-.041),(1.648,.096),(1.946,.151),(2.246,.053),(2.621,-.037)]:
                    radius=r+.059*sin(5*a+j)+.079*cos(9*a-j)+rng.uniform(-.042,.044)
                    seam.append(q+d*radius+Z*(h*load+rng.uniform(-.012,.012)))
                k=i*5
                e=((i+1)%104)*5
                for h in range(4):
                    facets.append((k+h,k+h+1,e+h+1,e+h))
            track.add(seam,facets,bond,True)
            # A second, interrupted toe is displaced beyond the loaded shoe.
            # Seat the fines on the actual thrust print and bury the fracture roots.
            for k in range(283):
                a=rng.uniform(0,tau)
                r=1.94+1.927*rng.random()**2.3
                p=q+(X*cos(a)+Y*sin(a))*r+Z*(max(0,2.468-r)*.066)
                chip(track,p,rng.uniform(.021,.039)+rng.random()**4*.136,
                     rng.choice([bond,charred,grit,powder]))
            for part_index in range(7):
                a=tau*(part_index+rng.random()*.37)/7
                strip=[]
                length=rng.uniform(.47,1.894)
                for k in range(14):
                    t=k/13
                    d=V((cos(a),sin(a),0))
                    v=q+d*(1.831+length*t)+Z*(.003+t*.0008)
                    w=Z.cross(d)*(.022*(1-t)+.006)
                    strip.extend([v-w,v+w])
                    a+=rng.uniform(-.031,.031)
                track.add(strip,[(i,i+2,i+3,i+1) for i in range(0,26,2)],charred)
        track.build(tag+"   /   pressure collars and bearing-pan chips")
    print('Finished',tag,'loose clasts',len(loose.vertices)//9,'joints',len(joints.faces)//14,flush=True)
