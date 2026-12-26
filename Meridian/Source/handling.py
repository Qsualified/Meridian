"""Wear map intensity varies with the use of the surface in M03."""
import bpy
# Follow the existing two RGB mixes back to the soil and abrasion gains.
# Preserve the material's woven or brushed base and its normal chain.
for label,soil,abrasion in [
        ('Epoxy white',.442,.385),('Cool white instrument case',.341,.221),
        ('Enamel - light grey',.575,.421),('Handrail orange',.933,.791),
        ('Airlock - tracked fines',1.476,.869),('Release red',.797,.718)]:
    graph=bpy.data.materials['M03 | '+label].node_tree
    surface=graph.nodes['Principled BSDF']
    scuff=surface.inputs['Base Color'].links[0].from_node
    smudge=scuff.inputs[1].links[0].from_node
    scuff.inputs[0].links[0].from_node.inputs[1].default_value=abrasion
    smudge.inputs[0].links[0].from_node.inputs[1].default_value=soil
    if label=='Handrail orange':
        scuff.inputs[2].default_value=(.538,.503,.421,1)
