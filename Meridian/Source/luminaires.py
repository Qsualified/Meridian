"""Consolidate practical light sources. Keep actual luminaires separate from display materials."""
import bpy
s=bpy.context.scene
count=0
for mat in bpy.data.materials:
    graph=mat.node_tree
    if graph is None:
        continue
    for surface in list(graph.nodes):
        if surface.type!='BSDF_PRINCIPLED' or surface.inputs['Emission Strength'].default_value<=0:
            continue
        # Material slots share meshes with non-emitting hulls and equipment.
        # Restrict emission only. The real casing still casts its own shadow.
        mat.cycles.emission_sampling='NONE'
        tint=surface.inputs['Emission Color']
        path=graph.nodes.new('ShaderNodeLightPath')
        path.location=(surface.location.x-670,surface.location.y-660)
        flux=path.outputs["Is Camera Ray"]
        if "LCD" in mat.name or "Instrument" in mat.name:
            # The assay monitor must remain visible through its optical cover.
            view=graph.nodes.new("ShaderNodeMath")
            view.operation="MAXIMUM"
            view.location=(path.location.x+240,path.location.y-50)
            graph.links.new(flux,view.inputs[0])
            graph.links.new(path.outputs["Is Transmission Ray"],view.inputs[1])
            flux=view.outputs[0]
        lamp=graph.nodes.new('ShaderNodeMixRGB')
        lamp.label="Optical appearance • illumination by AREA"
        lamp.location=(surface.location.x-240,surface.location.y-675)
        lamp.inputs[1].default_value=(0,0,0,1)
        if tint.is_linked:
            graph.links.new(tint.links[0].from_socket,lamp.inputs[2])
        else:
            lamp.inputs[2].default_value=tint.default_value
        graph.links.new(flux,lamp.inputs[0])
        graph.links.new(lamp.outputs[0],tint)
        count+=1
    if not mat.name.startswith('M03 |'):
        continue
    for node in graph.nodes:
        if node.type=='BUMP' and abs(node.inputs['Distance'].default_value-.00065)<.00001:
            node.inputs['Distance'].default_value=.00021
        if node.type=='TEX_NOISE' and abs(node.inputs['Scale'].default_value-375)<.01:
            node.inputs['Scale'].default_value=149
            node.inputs['Detail'].default_value=1.
    minimum={'M03 | Satin aluminium':.334,'M03 | 316L stainless':.311,
             'M03 | Ni-plated tool':.222,'M03 | Hard anodized':.323}.get(mat.name)
    if minimum is not None:
        surface=graph.nodes['Principled BSDF']
        rough=surface.inputs['Roughness']
        if rough.is_linked:
            floor=graph.nodes.new('ShaderNodeMath')
            floor.operation='MAXIMUM'
            floor.location=(surface.location.x-197,surface.location.y-333)
            floor.inputs[1].default_value=minimum
            graph.links.new(rough.links[0].from_socket,floor.inputs[0])
            graph.links.new(floor.outputs[0],rough)
        else:
            rough.default_value=minimum

# Higher direct light on diffuse surfaces compensates for the removed mesh emission.
fixtures=0
for light in bpy.data.lights:
    if light.type=='AREA' and light.name.startswith('M03 | Luminaire'):
        light.energy*=1.18
        fixtures+=1
c=s.cycles
c.use_light_tree=True
c.seed=0
c.use_animated_seed=False
c.auto_scrambling_distance=False
c.scrambling_distance=1
c.use_adaptive_sampling=True
c.adaptive_threshold=.027
c.adaptive_min_samples=16
c.denoising_prefilter='ACCURATE'
c.denoising_input_passes='RGB_ALBEDO_NORMAL'
c.denoising_quality='HIGH'
c.max_bounces=11
c.transmission_bounces=9
c.diffuse_bounces=2
c.glossy_bounces=3
c.caustics_reflective=False
c.caustics_refractive=False
# Do not clip exterior sunlit secondary paths to a cabin energy range.
for frame,indirect,blur,minimum in [(1,39,.46,2),(1061,39,.46,2),(1192,7,.91,3),(1589,7,.91,3),
                                    (1643,8,.79,7),(1885,8,.79,7),(2007,27,.55,3),(2068,39,.46,2),(3600,39,.46,2)]:
    c.sample_clamp_indirect=indirect
    c.blur_glossy=blur
    c.min_light_bounces=minimum
    for key in ['sample_clamp_indirect','blur_glossy','min_light_bounces']:
        s.keyframe_insert('cycles.'+key,frame=frame)
# A fixed sensor response, without animating random gain on every pixel.
for node in s.compositing_node_group.nodes:
    if node.type=="MATH" and node.operation=="MULTIPLY_ADD":
        node.inputs[1].default_value=0.
        node.inputs[2].default_value=0.
    if node.type=="GLARE":
        node.inputs["Strength"].default_value=.033
    if node.type=="LENSDIST":
        node.inputs['Dispersion'].default_value=.00115
dof=s.camera.data.dof
for frame,stop in [(1084,8),(1185,9),(1593,9),(1715,8),(2019,8)]:
    dof.aperture_fstop=stop
    dof.keyframe_insert('aperture_fstop',frame=frame)
s.frame_set(1)
s["Metered practicals"]=count
print("Optical emitter materials",count," • physical M03 luminaires",fixtures,flush=True)
