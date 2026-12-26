"""Northern ridge radio interferometer. Shared metric hardware from ridge.py."""
import bpy
from mathutils import Matrix,Vector
from math import cos,sin,tau
array=bpy.data.collections.new("GEO / N12 ridge observatory")
bpy.context.scene.collection.children.link(array)
ground=next(ob for ob in bpy.data.objects if ob.name.startswith("Lunar highlands"))
def rock_anchor(q):
    ok,point,normal,face=ground.ray_cast((q.x,q.y,180),-Z)
    assert ok
    return point

# Cylindrical reflector, segmented back truss and suspended focus line.
# The axis changes at the saddle. Short reflector runs cover the return spur.
ends=[]
for index,(x,y,az,length,width) in enumerate([(176,746,-.31,79,14.1),
        (78,818,.21,51,9.4),(-4,755,-.58,46,8.21)]):
    along=Vector((cos(az),sin(az),0))
    across=Z.cross(along)
    center=Vector((x,y,0))
    count=round(length/6.4)
    rows=[center+along*length*(i/count-.5) for i in range(count+1)]
    foundations=[[rock_anchor(q+across*width*.82*j) for j in (-1,1)] for q in rows]
    level=max(q.z for pair in foundations for q in pair)+6.4
    spine=[]
    for i,row in enumerate(rows):
        mid=row+Z*level
        focus=mid+Z*width*.754
        spine.append(focus)
        for j,foot in zip((-1,1),foundations[i]):
            top=mid+across*width*.82*j+Z*width*.177
            tube(foot-2.3*Z,foot+.683*Z,1.271,oxidized,14)
            tube(foot+.684*Z,top,.237,alloy,10)
            tube(foot+Z,mid-Z*1.273,.169,carbon,8)
            if i:
                tube(foundations[i-1][int(j>0)]+.63*Z,top,.128,alloy,8)
            if i%3==0 or i==count:
                tube(top,focus,.092,matte,8)
                tube(foot+Z*.8,focus,.116,carbon,8)
                tube(top-.48*Z,top+.62*Z,.234,amber)
        rib=[]
        for k in range(29):
            u=(k/14-1)*width
            point=mid+across*u+Z*u*u/(4*width*.754)
            rib.append(point)
            if k:
                tube(rib[k-1]-.08*Z,point-.08*Z,.105,alloy,8)
                tube(rib[k-1]-1.31*Z,point-1.31*Z,.098,carbon,6)
                tube(rib[k-1]-.078*Z,point-1.31*Z,.065,alloy,6)
                if i and not (i==count-1 and k in (2,3) and index==0):
                    shift=along*.029
                    add(matte if (k+i)%19 else alloy,[last[k-1]+shift,rib[k-1]-shift,
                         point-shift,last[k]+shift],[(0,1,2,3)])
            if i:
                tube(last[k]+.011*Z,point+.011*Z,.035,alloy,6)
                if k%7==0:
                    tube(last[k]-1.31*Z,point-1.31*Z,.143,alloy,8)
        last=rib
        if i:
            tube(spine[i-1],focus,.183,carbon,10)
            for k in range(5):
                feed=spine[i-1].lerp(focus,(k+.5)/5)
                tube(feed-.158*Z,feed-.38*Z,.165,alloy,8)
                tube(feed-.38*Z,feed-.54*Z,.247,matte,10)
    ends.append(rows[0]+Z*level)
    # Receiver electronics under the platform and a small sheltered access bay.
    q=rock_anchor(rows[0]-along*7.12)
    rot=Matrix((along,across,Z)).transposed()
    case(q+1.16*Z,10.26,12.1,5.89,oxidized,rot)
    case(q+5.32*Z,9.48,11.24,3.35,matte,rot)
    case(q+7.04*Z,9.88,11.64,.372,alloy,rot)
    for k in range(7):
        m=q+across*(k-3)*1.47-along*4.77
        case(m+Z*5.291,.237,1.32,2.81,alloy if k!=3 else carbon,rot)
        case(m+Z*6.484,.309,1.11,.134,amber if k==3 else carbon,rot)
    tube(q+7*Z,spine[0],.331,alloy,10)
    for j in range(3):
        case(q+7.69*Z+across*(j-1)*3.1,5.89,2.137,1.144,carbon,rot)
        for k in range(8):
            case(q+8.32*Z+across*(j-1)*3.1+along*(k-3.5)*.697,.432,2.16,.095,alloy,rot)
    # A double supported waveguide follows the actual slope.
    if index==0:
        target=Vector((256,692,0))
    else:
        target=ends[index-1]
    length=(target-q).length
    sections=round(length/8.5)
    for k in range(sections+1):
        foot=rock_anchor(q.lerp(target,k/sections))
        top=foot+Z*(5.3 if k==sections else 3.81)
        tube(foot-Z,foot+Z*.61,.751,oxidized,10)
        tube(foot,top,.181,alloy,8)
        if k:
            tube(previous,top,.303,alloy,10)
            tube(previous-Z*.601,top-Z*.601,.166,carbon,8)
        previous=top
    if index==0:
        tube(previous,Vector((255,650,8.4)),.204,alloy,10)

# Asymmetric three-legged calibration tower at the outer end.
q=rock_anchor(Vector((236,789,0)))
for j in range(3):
    d=Vector((cos(tau*j/3),sin(tau*j/3),0))
    next_leg=Vector((cos(tau*(j+1)/3),sin(tau*(j+1)/3),0))
    foot=rock_anchor(q+7.5*d)
    tube(foot-1.78*Z,foot+1.282*Z,1.623,oxidized,16)
    for k in range(12):
        a,b=k/12,(k+1)/12
        m=q+Z*(4+42*a)+d*(7.5-6.75*a)
        n=q+Z*(4+42*b)+d*(7.5-6.75*b)
        adjacent=q+Z*(4+42*a)+next_leg*(7.5-6.75*a)
        if k==0:
            tube(foot,m,.31,alloy,10)
        tube(m,n,.219,matte if k%4!=2 else amber,10)
        tube(adjacent,n,.121,alloy,8)
        tube(adjacent,m,.108,carbon,8)
        if k in (5,8,11):
            tube(q+Z*(4+42*a),m,.161,alloy,8)
            tube(m-.348*Z,m+.417*Z,.347,matte,10)
tube(q+Z*45,q+Z*53,.137,alloy,10)
for material,(vertices,faces) in pieces.items():
    mesh=bpy.data.meshes.new("N12 interferometer / "+material.name)
    mesh.from_pydata(vertices,[],faces)
    mesh.materials.append(material)
    array.objects.link(bpy.data.objects.new(mesh.name,mesh))
pieces.clear()

