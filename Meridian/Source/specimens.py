"""Apollo return scans as physical samples and partially embedded local clasts."""
from mathutils import Vector, Euler
# Keep the laboratory specimens in metres. Outdoors only the fracture shapes
# are borrowed, with independent burial, orientation and scale.
specimens=bpy.data.collections.new("Sample archive   /   Descartes and Taurus-Littrow")
bpy.context.scene.collection.children.link(specimens)
bpy.context.view_layer.update()
soil=next(ob for ob in collection.objects if ob.name.startswith('Lunar highlands'))
targets=[
    [(-5.65,-22.36,1.4),(-8.68,-19.78,3.39),(-3.82,-16.43,1.42),(-1.79,-8.84,1.62),(31.6,78.4,2.6)],
    [(-6.12,-23.34,1.75),(-8.12,-17.04,1.4),(-5.85,-20.12,.91),(-3.29,-9.21,1.51),(29.8,81.21,1.13)],
    [(-6.51,-21.83,.76),(-8.93,-18.83,1.63),(-3.78,-18.18,.75),(-3.95,-8.45,.82),(31.14,79.66,1.08)],
    [(-6.66,-21.31,1.4),(-5.97,-23.41,1.8),(-6.74,-25.12,1.3),(-4.37,-12.25,1.23),(-1.71,-8.68,.88)],
]
for j,(sample,mean) in enumerate([('60639-0',.122),('67016-2',.155),('70017-8',.083),('78236-0',.112)]):
    data=np.load(Path(__file__).parent/'rocks'/(sample+'.npz'))
    points=data['points']
    triangles=data['triangles']
    shade=data['shade'].astype('f4')/150
    name='A3D   /   '+sample
    mesh=create_mesh(name,points,np.empty((0,4),dtype=np.int32),triangles,mean*shade,stone,True)
    specimen=bpy.data.objects[name]
    collection.objects.unlink(specimen)
    specimens.objects.link(specimen)
    specimen.location=(-1.376,16.735+(j-1.5)*.252,2.497-float(points[:,2].min()))
    specimen['Sample provenance']='NASA Astromaterials 3D, Lunar Sample Laboratory Facility'
    for k,(east,north,scale) in enumerate(targets[j]):
        hit,pt,normal,index=soil.ray_cast((east,north,1.85),(0,0,-1))
        assert hit
        ob=bpy.data.objects.new('Embedded breccia   /   %s.%d'%(sample,k),mesh)
        collection.objects.link(ob)
        orient=Euler((1.11*j+.65*k,.47*j-1.718*k,.123+2.31*j+2.11*k))
        ob.rotation_euler=orient
        ob.scale=(scale,scale*(.914+.117*math.sin(k+j)),scale*.889)
        elevations=points @ (np.array(orient.to_matrix())[2]*np.asarray(ob.scale))
        ob.location=pt-Vector((0,0,float(np.percentile(elevations,17+k*3))))
    print("A3D",sample,len(mesh.polygons),flush=True)

