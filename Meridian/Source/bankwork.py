"""Rammed spoil transitions. Roll loose fill out from the surveyed bank height."""
import math,json
import numpy as np
scene=bpy.context.scene
bpy.context.view_layer.update()
layer=collection('98   /   Graded outwash and broken berm shells')
origin=group('South port   /   Outboard spoil',(0,0,0))
ground=next(o for o in scene.objects if o.name.startswith('Lunar highlands'))
roads=json.loads(scene['Haul roads'])
rng=random.Random(848417)
noise_rng=np.random.default_rng(617443)
# An angle is an individual bulldozer run. Each radial section starts
# partway into the formed bank and continues across the original DEM.
for tag,inner,outer,count in [('S0',96,224,1216),('S1',71,193,1232),('S2',53,158,1056)]:
    bank=next(o for o in scene.objects if o.name.startswith(tag+'   /   Rammed berm'))
    centre=bank.parent.matrix_world.translation
    cx,cy,cz=centre
    angle=np.arange(count,dtype='f')[:,None]*(tau/count)
    r=np.arange(inner,outer,.631,dtype='f')[None,:]
    shape=(count,r.size)
    x=cx+np.cos(angle)*r
    y=cy+np.sin(angle)*r
    base=np.empty(shape,'f')
    soil_face=np.empty(shape,'i')
    fill=np.full(shape,-100,'f')
    for index,(a,b) in enumerate(zip(x.ravel(),y.ravel())):
        eye=(float(a),float(b),88.)
        ok,p,n,tri=ground.ray_cast(eye,-Z)
        assert ok
        base.flat[index]=p.z
        soil_face.flat[index]=tri
        exists,p,n,tri=bank.ray_cast(eye,-Z)
        if exists:
            fill.flat[index]=p.z
    rise=fill-base
    occupied=rise>.14
    # A foot lies on the outside of the crest. A bay or an access slot
    # which was never banked is never a source of additional material.
    crest=rise.argmax(axis=1)
    high=rise.max(axis=1)
    along=np.arange(count)
    foot=(shape[1]-1)-occupied[:,::-1].argmax(axis=1)
    r0=r[0,foot][:,None]
    runout=np.zeros(count)
    lateral=np.zeros(count)
    for i in range(42 if tag=='S2' else 53):
        line=rng.randrange(count)
        step=np.abs(along-line)
        step=np.minimum(step,count-step)
        span=rng.uniform(4.1,26.8)
        profile=np.exp(-np.square(step/span))
        runout+=profile*rng.uniform(.17,1.08)
        lateral+=profile*rng.uniform(-2.5,2.5)
    spread=(.931*np.tanh(runout*1.32)+.069)[:,None]
    cross=field_noise(shape,(79,13))
    stone=field_noise(shape,(286,65))
    shoulder_grain=field_noise(shape,(24,17))
    # Preserve periodicity across the east radial. The last few spokes
    # interpolate smoothly onto the first samples of the same noise field.
    for field in (cross,stone,shoulder_grain):
        frac=np.linspace(0,1,5,dtype='f')[:,None]
        field[-5:]=field[-5:]*(1-frac)+field[0]*frac
    # Use the local repose profile to find where slumped overburden would
    # cover the original face. Start lower on a short, already worn bank.
    summit=r[0,crest][:,None]
    active=(r>summit+.44)&(rise>.17)
    allowance=np.minimum(4.941,np.maximum(high*.491,0))[:,None]
    if tag=='S1':
        # On the northeast slope, the upper apron must catch fragments
        # *above* the old horizontal shelf, where the bank still tapers.
        lee=np.clip((np.cos(angle[:,0])+.17)/.92,0,1)
        allowance+=lee[:,None]*np.minimum(2.56,np.maximum(high[:,None]-.41-allowance,0))
    head=np.where(active,np.minimum(fill,base+allowance),-100.)
    slope=.323-.194*spread
    support=np.maximum.accumulate(head+slope*r,axis=1)-r*slope
    tail=support-base
    distance=r-r0
    distance_to_crest=r-summit
    apron=np.clip((distance_to_crest-1.61)/10.74,0,1)
    if tag=='S1':
        catch=np.clip((distance_to_crest-.67)/7.63,0,1)
        apron+=(catch-apron)*lee[:,None]
    apron*=np.clip((high[:,None]-2.6)/3.13,0,1)
    apron*=np.clip((distance+26.2)/14.46,0,1)
    gate=np.clip((outer-r-2.1)/12.41,0,1)
    apron*=gate*gate*(3-2*gate)
    apron*=np.clip((abs(y-cy)-22)/14,0,1)*(x<cx)+(x>=cx)
    if tag=='S0':
        apron*=np.clip((abs(y-cy-49)-9.1)/13,0,1)*(x>cx+79)+(x<=cx+79)
    if tag=='S2':
        apron*=np.clip((abs(x-cx-1)-15)/9,0,1)*(y<cy-36)+(y>=cy-36)
    # Reserve the haul lanes, including the eased corner arcs.
    for route in roads:
        for (ax,ay),(bx,by) in zip(route,route[1:]):
            if max(ax,bx)<cx-outer-12 or min(ax,bx)>cx+outer+12 or max(ay,by)<cy-outer-12 or min(ay,by)>cy+outer+12:
                continue
            dx,dy=bx-ax,by-ay
            t=np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy),0,1)
            gap=np.hypot(x-ax-t*dx,y-ay-t*dy)
            apron*=np.clip((gap-6.89)/5.6,0,1)
    dry=np.exp(-np.square((distance-1.48+lateral[:,None])/(4.1+3.92*spread)))
    rolling=.053*stone+.083*shoulder_grain+.109*cross
    if tag=='S1':
        # Worn flutes cross the edge of each load. Fragment piles leave
        # smaller scars in the fine material between the larger debris lobes.
        port_rng=noise_rng
        noise_rng=np.random.default_rng(865331)
        seam=field_noise(shape,(67,19))
        chip_bed=field_noise(shape,(481,113))
        noise_rng=port_rng
        rolling+=lee[:,None]*(.134*seam+.068*chip_bed-.192*np.maximum(0,seam-.21)**2)
    # The base of a fan flattens before meeting the adjacent fines.
    h=np.maximum(0,tail+rolling+.93*dry*spread)
    h=h*np.clip(h/(1.13+.193*spread),0,1)
    blend=np.clip(apron*(.29+.71*spread),0,1)
    candidate=blend*h
    # Smooth the boundary between separately deposited loads. The final
    # ring must remain buried, even on a slope falling away from the apron.
    for i in range(5):
        left,right=np.roll(candidate,1,0),np.roll(candidate,-1,0)
        candidate=.55*candidate+.225*(left+right)
    if tag=='S1':
        # Feather the radial edge as well as the azimuthal edge.
        for _ in range(4):
            candidate[:,1:-1]=.57*candidate[:,1:-1]+.215*(candidate[:,:-2]+candidate[:,2:])
        candidate+=np.clip(candidate/1.65,0,1)*lee[:,None]*(.096*stone+.054*chip_bed+.069*seam)
    candidate*=np.clip(apron*3,0,1)
    z=base+candidate-.121
    landing=z-np.maximum(fill,base)
    loose=(landing>-.048)&(candidate>.072)
    adjoining=(loose[:,:-1]|loose[:,1:])
    adjoining|=np.roll(adjoining,-1,axis=0)
    ia,ir=np.nonzero(adjoining)
    j=ia*r.size+ir
    k=((ia+1)%count)*r.size+ir
    quads=np.stack([j,j+1,k+1,k],axis=1)
    keep,remap=np.unique(quads.ravel(),return_inverse=True)
    faces=remap.reshape((-1,4)).astype('i')
    points=np.column_stack((x.ravel()[keep],y.ravel()[keep],z.ravel()[keep]))
    # The terrain triangles are coarser than a fan cell. Lower the skirt
    # vertices so the chord across two support triangles is buried as well.
    points[~loose.ravel()[keep],2]-=.159
    # Exposed ends use the actual ground channels. Interpolate to the
    # darker, compressed layers below the cap rock over a finite distance.
    terrain_index=np.fromiter((ground.data.polygons[int(i)].vertices[0] for i in soil_face.ravel()[keep]),
                              dtype=np.int32,count=len(keep))
    exposed=np.clip(candidate.ravel()[keep]/1.854,0,1)
    silt=.104+.008*cross+.011*stone+.013*shoulder_grain-.008*dry
    if tag=='S1':
        silt+=.009*chip_bed-.011*np.maximum(0,seam)
    wear=.14+.156*dry+.073*cross
    surface=bpy.data.meshes.new(tag+'   /   displaced spoil and regolith skirts')
    surface.from_pydata(points.tolist(),[],faces.tolist(),shade_flat=False)
    surface.materials.append(ground.data.materials[0])
    for channel,source in [('reflectance',np.clip(silt,.059,.173)),('disturbance',np.clip(wear,0,.47))]:
        old=ground.data.attributes[channel].data
        values=np.fromiter((old[int(i)].value for i in terrain_index),dtype='f',count=len(keep))
        data=surface.attributes.new(channel,'FLOAT','POINT')
        data.data.foreach_set('value',(values*(1-exposed)+source.ravel()[keep]*exposed).astype('f'))
    surface.update()
    panel=bpy.data.objects.new(surface.name,surface)
    layer.objects.link(panel)
    bpy.context.view_layer.update()
    print(tag,len(keep),'apron vertices, max runout above original surface',round(float(landing.max()),3),flush=True)
    # A fan of angular fragments under the steeper flanks. Fragments share
    # the bearing surface of the thin layer, including at its ragged margin.
    breccia=Part()
    scatter=np.maximum(0,.018+.086*dry+.134*stone+.071*cross)
    scatter*=(landing>.028)&(apron>.17)&(candidate>.08)
    seeds=np.flatnonzero(noise_rng.random(shape)<scatter)
    for index in seeds:
        eye=(float(x.flat[index]+rng.uniform(-.25,.25)),
             float(y.flat[index]+rng.uniform(-.25,.25)),83.)
        hit,p,n,tri=panel.ray_cast(eye,-Z)
        if not hit:
            continue
        ok,under,n,tri=bank.ray_cast(eye,-Z)
        if ok and p.z<under.z:
            continue
        scale=.079+.643*rng.random()**3
        chip(breccia,p,scale,rng.choice((charcoal,berm,clast,regolith)),scan=tag=='S1')
    breccia.build(tag+'   /   lithic lag on slip fans')
    print(tag,'fragments',len(breccia.vertices)//9,flush=True)
