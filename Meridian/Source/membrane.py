"""Relax a periodically compressed membrane for detail below the sewn gore mesh.
Local CPU asset preparation only. No external images or Blender add-ons."""
from pathlib import Path
import numpy as np
from PIL import Image

def sample(a,x,y):
    n=len(a)
    i=np.floor(x).astype(np.int32)
    j=np.floor(y).astype(np.int32)
    sx=(x-i)[...,None]
    sy=(y-j)[...,None]
    return ((1-sy)*(a[j%n,i%n]*(1-sx)+a[j%n,(i+1)%n]*sx)
           +sy*(a[(j+1)%n,i%n]*(1-sx)+a[(j+1)%n,(i+1)%n]*sx)).astype(np.float32)

rng=np.random.default_rng(4971)
shape=np.array((.902,.954,1),dtype=np.float32)
sheet=rng.normal(0,.012,(5,5,3)).astype(np.float32)
sheet[:,:,2]*=7
for steps in [0,0,57,173,108,72]:
    n=len(sheet)*2
    y,x=np.mgrid[:n,:n].astype(np.float32)
    sheet=2*sample(sheet,x*.5,y*.5)
    sheet[:,:,2]+=rng.normal(0,.114,(n,n)).astype(np.float32)
    momentum=np.zeros_like(sheet)
    springs=[((j,i),np.array((i,j,0),np.float32)*shape,np.hypot(i,j),strength)
             for j,i,strength in [(0,1,1),(1,0,1),(1,1,.63),(1,-1,.63)]]
    for time in range(steps):
        force=np.zeros_like(sheet)
        for step,offset,rest,stiffness in springs:
            delta=sheet-np.roll(sheet,step,axis=(0,1))+offset
            length=np.sqrt(np.einsum('ijk,ijk->ij',delta,delta))
            tension=delta*((rest/length-1)*stiffness)[...,None]
            force+=tension-np.roll(tension,(-step[0],-step[1]),axis=(0,1))
        # Small bending stiffness arrests high frequency folds, while the
        # neighbouring layers confine the sheet without fixing it to a plane.
        bending=sheet[:,:,2]
        for j in range(2):
            bending=4*bending-np.roll(bending,1,0)-np.roll(bending,-1,0)-np.roll(bending,1,1)-np.roll(bending,-1,1)
        force[:,:,2]-=bending*.00263+sheet[:,:,2]*(1.33/n**2)
        momentum*=.925 if time<.82*steps else .704
        momentum+=force*.177
        sheet+=momentum
# Evaluate the height in the deformed coordinates, across periodic boundaries.
u,v=x.copy(),y.copy()
for i in range(5):
    motion=sample(sheet,u,v)
    u=x-motion[:,:,0]/shape[0]
    v=y-motion[:,:,1]/shape[1]
z=motion[:,:,2]
height=(z-z.min())/(z.max()-z.min())
slope=np.hypot(*np.gradient(z))
print("pitch, p/v in cells, rms gradient",n,np.ptp(z),np.mean(slope**2)**.5,flush=True)
folder=Path(__file__).parent/'maps'
Image.fromarray(np.rint(height*65535).astype(np.uint16)).save(folder/"Membrane.png")

