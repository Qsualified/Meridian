"""Control subpixel highlights in the cabin. Retain the clear panes and physical lamps."""
import bpy
s=bpy.context.scene
c=s.cycles
c.adaptive_threshold=.020
c.adaptive_min_samples=48
s.render.filter_size=1.81
for frame,value in [(1192,1.04),(1589,1.04),(1643,.98),(1885,.98)]:
    c.blur_glossy=value
    s.keyframe_insert('cycles.blur_glossy',frame=frame)
for name,value in [('Satin aluminium',.389),('316L stainless',.369),
                   ('Ni-plated tool',.311),('Hard anodized',.374),('Brass',.352)]:
    mat=bpy.data.materials['M03 | '+name]
    rough=mat.node_tree.nodes['Principled BSDF'].inputs['Roughness']
    if rough.is_linked:
        node=rough.links[0].from_node
        if node.type=='MATH' and node.operation=='MAXIMUM':
            node.inputs[1].default_value=value
        else:
            limit=mat.node_tree.nodes.new('ShaderNodeMath')
            limit.operation='MAXIMUM'
            limit.location=(-223,-411)
            limit.inputs[1].default_value=value
            mat.node_tree.links.new(rough.links[0].from_socket,limit.inputs[0])
            mat.node_tree.links.new(limit.outputs[0],rough)
    else:
        rough.default_value=value
    print('Minimum roughness',name,value)
s.frame_set(1)
s['Release']='V14'
print('Sensor filter',s.render.filter_size,'minimum',c.adaptive_min_samples,'threshold',c.adaptive_threshold,flush=True)

# Direct outliers come from grazing reflections. Keep the full solar range
# outside and the luminous faces themselves below the cabin limit.
for frame,limit in [(1,0),(1060,0),(1061,4800),(1105,182),(1171,44),(1220,16),
                    (1597,16),(1643,13.5),(1844,13.5),(1908,61),(1988,1150),(2045,4800),
                    (2046,0),(3600,0)]:
    c.sample_clamp_direct=limit
    s.keyframe_insert('cycles.sample_clamp_direct',frame=frame)
s.frame_set(1)
# Damp short, secondary specular paths on brushed rails. Restore the exterior
# exposure budget as the door fills the sensor on egress.
for frame,limit in [(1192,4.6),(1589,4.6),(1643,3.8),(1885,3.8)]:
    c.sample_clamp_indirect=limit
    s.keyframe_insert('cycles.sample_clamp_indirect',frame=frame)
s.frame_set(1)
