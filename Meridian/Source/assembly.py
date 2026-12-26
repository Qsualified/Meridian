"""Local heat rejection on the railway and the northern production line."""
def survey_foot(x,y):
    ok,point,normal,face=soil_face.ray_cast(V((x,y,850)),-Z)
    assert ok
    return point

section("46   /   Radiator gallery")
for x,y,n,angle in [(-43,-401,3,.12),(297,313,3,-.24),(253,511,4,.08)]:
    direction=X*cos(angle)+Y*sin(angle)
    spine=Z.cross(direction)
    width=10.8 if x<0 or y>0 else 22.46
    footings=[survey_foot(x+spine.x*i*6.947,y+spine.y*i*6.947) for i in range(n+1)]
    elevation=max(q.z for q in footings)+5.14
    for i,footing in enumerate(footings):
        q=V((footing.x,footing.y,elevation))
        round_bin(footing,-1.94,.69,1.66,ceramic,12)
        axial(footing,q+Z*.38,.429,steel,12)
        if i==n:
            break
        chord(q,q+spine*6.947,.551,.545,steel)
        for side in (-1,1):
            a=q+direction*.43*side
            vec=direction*side*.812+Z*.584
            normal=vec.cross(spine).normalized()
            frame=Matrix((vec,spine,normal)).transposed()
            b=a+vec*width
            chord(a,b,.294,.27,alu)
            axial(a-Z*.469,b-Z*.469,.146,dark,8)
            chord(q-3.624*Z,a+vec*(width*.46),.221,.226,oxide)
            if i==n-2 and side==-1:
                continue
            for k in range(3):
                panel=a+vec*width*.5+spine*(k+.5)*2.309
                box(panel,(width-.09,2.232,.14),nickel if (x+i+k)%13 else oxide,0,frame)
                for offset in [-.81,-.313,.313,.81]:
                    beam=panel+normal*.106+offset*spine
                    axial(beam-vec*width*.481,beam+vec*width*.481,.051,alu,6)
    finish("Deployable radiator "+str(x))
