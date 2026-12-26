"""S10 rolled laminates and the south freight approaches."""
import numpy as np
rng=random.Random(318140)
scene=bpy.context.scene
bpy.context.view_layer.update()
layer=collection('88   /   S10 collector head and freight roads')
origin=group("S10   /   serviceable panel fittings",(0,0,0))
sheets=[o for o in scene.objects if o.name.startswith("S10  /  Outpost roll-out / rolled cell strings")]
# Individual coverglass batches and two bus routes per laminate. Use the
# existing metre-space PV die pattern on the folded mesh.
pv=sheets[0].data.materials[0]
tandem=next(o for o in bpy.data.materials if o.name=="EV / thin film laminate")
for panel in (pv,tandem):
    tree=panel.node_tree
    link=tree.links.new
    bs=tree.nodes['Principled BSDF']
    geom=tree.nodes.new('ShaderNodeNewGeometry')
    geom.location=(-1281,-312)
    island=geom.outputs['Random Per Island']
    roughness=tree.nodes.new('ShaderNodeMapRange')
    roughness.location=(-542,-278)
    roughness.inputs['To Min'].default_value=.251
    roughness.inputs['To Max'].default_value=.401
    link(island,roughness.inputs[0])
    link(roughness.outputs[0],bs.inputs['Roughness'])
    bs.inputs['Coat Weight'].default_value=.153
    bs.inputs['Coat Roughness'].default_value=.277
    colour=tree.nodes.new('ShaderNodeMixRGB')
    colour.location=(-267,514)
    colour.blend_type='MULTIPLY'
    link(island,colour.inputs[0])
    link(bs.inputs['Base Color'].links[0].from_socket,colour.inputs[1])
    colour.inputs[2].default_value=(.427,.556,.679,1)
    link(colour.outputs[0],bs.inputs['Base Color'])
    wave=tree.nodes.new('ShaderNodeTexNoise')
    wave.location=(-906,-632)
    wave.inputs['Scale'].default_value=1.32
    wave.inputs['Detail'].default_value=2.4
    uv=next(n for n in tree.nodes if n.type=='TEX_COORD')
    link(uv.outputs['Object'],wave.inputs[0])
    bow=tree.nodes.new('ShaderNodeBump')
    bow.location=(-331,-632)
    bow.inputs['Distance'].default_value=.006
    bow.inputs['Strength'].default_value=.411
    link(wave.outputs[0],bow.inputs['Height'])
    link(bow.outputs[0],bs.inputs['Normal'])
collector=finish("S10   /   silver over copper",(.472,.437,.363),.793,.387,.167)
for j,sheet in enumerate(sheets):
    part=Part()
    transform=sheet.matrix_world
    root=transform.translation
    span,lift,normal=[transform.to_3x3().col[i].copy() for i in range(3)]
    corners=sheet.data.vertices
    half=max(abs(v.co.x) for v in corners)+.012
    travel=max(v.co.y for v in corners)+.121
    # Thin foil traces conform to the actual bowed corners. Each dark interval
    # is a bypass diode, and each outer foil enters a clamped collector.
    for tile in sheet.data.polygons:
        a,b,c,d=[transform@corners[k].co for k in tile.vertices]
        for t in (.324,.672):
            q=a.lerp(b,t)+.0028*normal
            v=d.lerp(c,t)+.0028*normal
            part.add([q-.008*span,q+.008*span,v+.008*span,v-.008*span],[(0,1,2,3)],collector)
        if tile.index%3==1:
            q=a+.009*normal
            v=b+.009*normal
            part.add([q,v,v+.027*lift,q+.027*lift],[(0,1,2,3)],brushed)
        if tile.index%6==0:
            q=a+.133*span+.026*normal+.055*lift
            part.bar(q,q+.206*span,.039,.097,navy,.007,lift)
    for sign in (-1,1):
        outward=span*sign
        track=root+outward*(half+.101)-.184*normal
        head=track+lift*travel
        part.bar(track-.049*normal,head-.049*normal,.207,.213,graphite,.021,normal)
        part.bar(track+.064*normal,head+.064*normal,.214,.031,alu,.007,normal)
        part.tube(track-.117*outward+.132*normal,head-.117*outward+.132*normal,.034,collector,8)
        for k in range(1,round(travel/1.711)):
            q=track+lift*k*1.711
            part.tube(q+.076*normal,q+.156*normal,.05,graphite,6)
            part.tube(q+.156*normal,q+.184*normal,.032,brushed,6)
            if k%4==0:
                part.tube(q-.127*lift,q+.127*lift,.179,titanium,16)
                part.tube(q-.106*lift,q-.035*lift,.185,sulphur,16)
                part.tube(q+.027*outward,q+.17*outward,.097,graphite,12)
                part.bar(q-.177*normal,q-1.33*outward-1.156*lift-.314*normal,.09,.147,alu,.013,normal)
        for q in (head,track):
            part.tube(q-.247*outward,q+.236*outward,.289,titanium,18)
            part.tube(q+.231*outward,q+.287*outward,.205,graphite,18)
            part.bolts(q+.29*outward,outward,.149,8,.035,alu)
            part.bar(q-.027*lift,q-1.79*normal,.215,.163,steel_blue,.021,lift)
        part.cable([head-.371*lift+.171*outward,head+.133*outward,head-.311*normal+.24*outward+.173*lift,
                    head-.856*normal+.233*outward+.202*lift,head-1.571*normal+.161*outward,
                    head-1.732*normal-.327*lift],.049,gasket,9)
        part.bar(head-.233*lift,head-1.724*normal-1.268*outward,.154,.134,brushed,.017,lift)
        part.bar(head-1.727*normal,head-.163*normal-1.89*lift,.139,.133,titanium,.018,outward)
    q=root+lift*travel
    part.tube(q-normal*1.736-span*(half+.031),q-normal*1.736+span*(half+.031),.116,titanium,12)
    for k in range(10):
        t=q+span*half*(k*.2-1)
        part.bar(t-normal*(1.714 if k%2 else .136),t+.2*span*half-normal*(.136 if k%2 else 1.714),
                 .081,.107,aged,.009,lift)
    part.build("S10   /   arrester, shunt collectors and tape-spring clevises")

# Broaden overlapping crawler marks on the graded roads and fold up a broken
# windrow of pushed material. Both edge and pass depth drift along the route.
ground=next(o for o in scene.objects if o.name.startswith('Lunar highlands'))
mesh=ground.data
xyz=np.empty((len(mesh.vertices),3),'f')
mesh.vertices.foreach_get('co',xyz.ravel())
albedo=np.empty(len(xyz),'f')
worn=np.empty(len(xyz),'f')
mesh.attributes['reflectance'].data.foreach_get('value',albedo)
mesh.attributes['disturbance'].data.foreach_get('value',worn)
for road,lo,hi in [(-84,-1128,-335),(-174,-1107,-375),(224,340,607)]:
    mask=(abs(xyz[:,0]-road)<12.5)&(xyz[:,1]>lo)&(xyz[:,1]<hi)
    across=xyz[mask,0]-road
    north=xyz[mask,1]
    crossings=np.array([-1010,-929,-745,-598,-376,-321,330,504,617],'f')
    free=np.clip((np.min(abs(north[:,None]-crossings),axis=1)-6.4)/5.7,0,1)
    sweep=np.sin(.051*north+.58*road)+.47*np.cos(.129*north+.09*across)+.24*np.sin(.77*north)
    noise=.37*np.sin(north*3.31-across*.882)+.21*np.cos(north*1.37+across*2.417)+.211*np.sin(north*11.31+2.36*across)
    ridge=abs(across)-5.624-.811*sweep-.48*noise
    blade=free*np.exp(-(ridge/(1.23+.41*(ridge>0)))**2)*np.clip(.61+.52*sweep+.44*noise,0,1)
    xyz[mask,2]+=blade*(.291+.163*noise+.083*np.sin(.83*north))
    albedo[mask]*=1+blade*(.178+.41*noise)
    # Converging pairs intermittently cut the shoulder where the driver
    # pulled out of line. Avoid parallel paint-like lines in the distance.
    for j,(shift,depth) in enumerate([(-1.26,.152),(.168,.194),(1.37,.131)]):
        drift=shift+.483*np.sin(north*.036+road+1.348*j)+.283*np.sin(.124*north+j*4.13)
        for side in (-1,1):
            d=across-drift-side*1.184-.146*noise
            pressure=np.clip(.52+.392*np.cos(.21*north+.91*j)+.288*noise+.282*sweep,.14,1.22)
            tire=pressure*np.exp(-(d/.386)**2)
            shoulder_rise=pressure*np.exp(-((abs(d)-.486)/.168)**2)
            bite=(np.cos((north+.491*abs(d)+.113*noise)*12.641)+1)*.5
            xyz[mask,2]+=.04*shoulder_rise-(.021+.019*bite)*tire
            albedo[mask]*=1+.151*shoulder_rise-depth*tire*(.71+.53*bite)
            worn[mask]=np.maximum(worn[mask],np.minimum(tire*.803,.933))
    albedo[mask]*=1+np.exp(-np.square((abs(across)-4.3)/2.89))*(.07*noise+.055*sweep)
mesh.vertices.foreach_set('co',xyz.ravel())
mesh.attributes['reflectance'].data.foreach_set('value',albedo)
mesh.attributes['disturbance'].data.foreach_set('value',worn)
mesh.update()
del xyz,albedo,worn
bpy.context.view_layer.update()
# Ground the gravel on the edited terrain after the additional roller passes.
for name in ('Grader tailings','Shoulder breakouts'):
    ob=bpy.data.objects[name]
    verts=np.empty((len(ob.data.vertices),3),'f')
    ob.data.vertices.foreach_get('co',verts.ravel())
    blocks=verts.reshape(-1,12 if name=='Grader tailings' else 42,3)
    for rock in blocks:
        x,y,z=rock.mean(0)
        ok,q,n,_=ground.ray_cast((x,y,119),-Z)
        assert ok
        rock[:,2]+=q.z-z
    ob.data.vertices.foreach_set('co',verts.ravel())
    ob.data.update()
tailings=Part()
for line in (-174,-84,224):
    for i in range(86):
        y=rng.uniform(-1070,-388) if line<0 else rng.uniform(352,588)
        side=rng.choice((-1,1))
        for j in range(rng.randint(11,42)):
            py=y+rng.uniform(-6,6)
            if min(abs(crossings-py))<6.4:
                continue
            x=line+side*(rng.uniform(4.92,9.38)+1.132*sin(.051*py+.58*line))
            ok,p,n,_=ground.ray_cast((x,py,119),-Z)
            assert ok
            chip(tailings,p,.069+.469*rng.random()**3.1,rng.choice([clast,berm,regolith,charcoal]))
tailings.build('Haul routes   /   folded shoulder and grader spalls')
print('Collector assemblies',len(sheets),'windrow clasts',len(tailings.vertices)//9,flush=True)
