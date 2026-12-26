"""Realign the southern conveyor trestle clear of the L41 transfer tube."""
import bpy
# Move the two pile caps and their diagonals. Keep the upper lattice fixed.
for ob in bpy.context.scene.objects:
    if ob.type!='MESH' or not ob.name.startswith('Enclosed conveyor |'):
        continue
    for v in ob.data.vertices:
        x,y,z=v.co
        if -137<x<-128 and -688.4<y<-685.5 and z<18.44:
            v.co.y-=8.5*max(0,min(1,(17.85-z)/16.9))
    ob.data.update()

