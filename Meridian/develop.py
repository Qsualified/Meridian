"""Three native exposures. Correct only temporal outliers on a consistently tracked surface."""
from pathlib import Path
import numpy as np
import sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'Runtime'))
import cv2 as cv
cv.setNumThreads(2)
cv.ocl.setUseOpenCL(False)
grid=np.stack(np.meshgrid(np.arange(1280,dtype='f'),np.arange(720,dtype='f')),axis=2)
flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
flow.setFinestScale(1)
kernel=np.ones((3,3),'u1')
def suppress(frames,paths):
    rgb,y,base=frames[1]
    trust=np.ones(y.shape,'f')
    nearby=[]
    for i,forward,back in ((0,paths[0][1],paths[0][0]),(2,paths[1][0],paths[1][1])):
        coords=grid+forward
        trust*=((coords[:,:,0]>3)&(coords[:,:,0]<1276)&(coords[:,:,1]>3)&(coords[:,:,1]<716))
        reverse=cv.remap(back,coords,None,cv.INTER_LINEAR)
        error=np.sum((forward+reverse)**2,axis=2)
        trust*=np.clip((1.31-error)*.92,0,1)
        old=cv.remap(frames[i][2],coords,None,cv.INTER_LINEAR)
        trust*=np.clip((19-cv.absdiff(old,base))/11,0,1)
        nearby.append(cv.remap(frames[i][0],coords,None,cv.INTER_CUBIC).astype('f'))
    bend=np.sum((paths[0][1]+paths[1][0])**2,axis=2)
    trust*=np.clip((2.62-bend)*.588,0,1)
    a,b=nearby
    ya,yb=cv.cvtColor(a,cv.COLOR_BGR2GRAY),cv.cvtColor(b,cv.COLOR_BGR2GRAY)
    # Reject monotonic transitions such as a moving silhouette or a real
    # change in illumination. The two neighbouring exposures must agree.
    spread=cv.absdiff(ya,yb)
    mean=.5*(a+b)
    residual=.5*(ya+yb)-y
    size=np.abs(residual)
    same_side=np.clip((size-.51*spread-1.14)/(2.7+.144*size),0,1)
    # At the edge of an emissive object reject high-gradient occlusions.
    local=cv.dilate(y,kernel).astype('f')-cv.erode(y,kernel)
    range_fit=np.clip((72+.39*local-size)/35,0,1)
    color_delta=np.abs(mean-rgb)
    chroma=np.clip((24+size-color_delta.max(axis=2))/14,0,1)
    strength=.627*trust*same_side*range_fit*chroma
    correction=strength[:,:,None]*(mean-rgb)
    return np.clip(np.rint(rgb+correction),0,255).astype('u1')

def stabilized_frames(src,lo,hi):
    """One output per native exposure. A range without neighbours remains untouched."""
    frames=[]
    paths=[]
    for f in range(lo,hi+1):
        im=cv.imread(str(src/f'{f:04d}.png'))
        if im is None or im.shape!=(720,1280,3):
            raise ValueError(f'Unreadable or wrong-sized exposure {f}')
        mono=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
        if frames:
            previous=frames[-1][1]
            paths.append((flow.calc(previous,mono,None), flow.calc(mono,previous,None)))
        frames.append((im,mono,cv.GaussianBlur(mono,(11,11),2.17)))
        if f==lo:
            yield im
        if len(frames)==3:
            yield suppress(frames,paths)
            frames.pop(0)
            paths.pop(0)
        if f==hi and hi!=lo:
            yield im
