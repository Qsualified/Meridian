"""Tileable wear map. R is grime, G is stripped finish, B is the roughness multiplier."""
from math import sin, cos, pi, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

rng = Random(2874)
noise = np.random.default_rng(250)
N = 2048

# Repeat the center crop at the edges before interpolating each band.
def field(n):
    a = noise.integers(0,256,(n,n),dtype=np.uint8)
    f = Image.fromarray(np.tile(a,(3,3))).resize((3*N,3*N),Image.Resampling.BICUBIC,box=(0,0,3*n,3*n))
    return np.asarray(f.crop((N,N,N*2,N*2)),np.float32)/255-.5

def stroke(layer, points, width, tone):
    dx = [0]
    dy = [0]
    x,y = zip(*points)
    if min(x)<width: dx.append(N)
    if min(y)<width: dy.append(N)
    if max(x)>N-width: dx.append(-N)
    if max(y)>N-width: dy.append(-N)
    for a in dx:
        for b in dy:
            layer.line([(u+a,v+b) for u,v in points],tone,width=width,joint='curve')

dust = Image.new('L',(N,N))
polish = dust.copy()
scars = dust.copy()
rub = ImageDraw.Draw(dust)
oil = ImageDraw.Draw(polish)
chip = ImageDraw.Draw(scars)
for i in range(190):
    # Scrapes from moving cargo. Trailing edge breaks up into a few diagonal striations.
    x,y = rng.randrange(N),rng.randrange(N)
    a = rng.gauss(1.63,.31) if i%2 else rng.uniform(0,tau)
    length = rng.uniform(19,265)
    dx,dy = cos(a),sin(a)
    bow = rng.uniform(-.12,.12)*length
    for j in range(rng.randrange(3,16)):
        off = rng.gauss(0,7.5)
        t0 = rng.uniform(-.34,.29)
        span = rng.uniform(.2,.85)
        points = []
        for k in range(12):
            t = t0+k*span/12
            q = off+bow*t*t+rng.gauss(0,.37)
            points.append((x+length*t*dx-q*dy,y+length*t*dy+q*dx))
        stroke(chip if i%5 else rub,points,1 if i%4 else 2,rng.randrange(43,253))
        if i%3==1:
            stroke(oil,points,3,rng.randrange(42,177))

# Fragments of ring stains, seam transfers and the halos of cleaned-off labels.
for i in range(16):
    x,y = rng.randrange(N),rng.randrange(N)
    r = rng.uniform(14,61)
    for j in range(rng.randint(2,5)):
        a = rng.uniform(0,tau)
        span = rng.uniform(.11,2.23)
        arc = [(x+(r+j*.49)*cos(a+t*span/50),y+(r+j*.49)*sin(a+t*span/50)) for t in range(51)]
        stroke(rub,arc,2,rng.randrange(41,165))
        stroke(oil,arc,6,rng.randrange(74,220))

# Four fingers drag through the film, with partially resolved papillary ridges.
for i in range(15):
    x,y = rng.randrange(N),rng.randrange(N)
    a = rng.uniform(0,tau)
    dx,dy = cos(a),sin(a)
    for j in range(rng.randint(1,4)):
        u,v = 21*j+rng.gauss(0,2),rng.gauss(0,7)
        length = rng.uniform(5,52)
        trace = [(x+u*dx-(v+t*length)*dy,y+u*dy+(v+t*length)*dx) for t in [0,.4,1]]
        stroke(oil,trace,17,rng.randrange(101,218))
        for k in range(9):
            points = []
            for t in range(-10,11):
                yy = v+k*1.7+t*t*.086-8+sin(.51*t)
                points.append((x+(u+t)*dx-yy*dy,y+(u+t)*dy+yy*dx))
            stroke(rub,points,1,rng.randrange(75,172))

for i in range(330):
    x,y = rng.randrange(N),rng.randrange(N)
    for j in range(rng.randrange(5,48)):
        u,v = rng.gauss(x,23),rng.gauss(y,13)
        stroke(rub if i%4 else chip,[(u,v),(u+rng.uniform(-2,2),v+rng.uniform(0,5))],
               rng.choice([1,1,1,2,3]),rng.randrange(60,238))

a = field(6)+.71*field(17)+.55*field(43)+.33*field(110)+.21*field(275)
b = field(39)+.58*field(138)+.41*field(461)
grain = noise.normal(0,1,(N,N)).astype(np.float32)
wipe = np.asarray(polish.filter(ImageFilter.GaussianBlur(2.1)),np.float32)
dirt = np.asarray(dust,np.float32)
wear = np.asarray(scars,np.float32)
red = 19+85*a+23*b+7*grain+dirt*(1+.42*b)+.18*wipe
green = wear*(1+.24*a+.14*grain)+np.maximum(b-.31,0)*101
blue = 134+68*a-37*b+6*grain+.37*dirt-.64*wipe-.34*green
rgb = np.stack([red,green,blue],axis=-1).clip(0,255).astype(np.uint8)
Image.fromarray(rgb).save(Path(__file__).with_name('handling.png'))

