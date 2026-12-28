# Seamless ground detail for the game, one kind in each colour channel: rock, turf, gravel. Writes people/ground.jpg
import os,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G,map_coordinates as mc
N=1024;rng=np.random.default_rng(7);g=lambda a,s:G(a,s,mode='wrap')
def nz(s):a=g(rng.normal(size=(N,N)),s);return a/a.std()
def fb(s,o=6,k=.55):return sum(nz(max(s/2**i,.6))*k**i for i in range(o))
nm=lambda a,p=.5:(lambda l,h:np.clip((a-l)/(h-l),0,1))(*np.percentile(a,(p,100-p)))
y,x=np.mgrid[0:N,0:N].astype(float)
def warp(a,m):u,v=nz(30)*m,nz(30)*m;return mc(a,[(y+u)%N,(x+v)%N],order=1,mode='wrap')
def cells(n):                                     # distance to nearest and second nearest point, wrapping round
    p=rng.random((n,2))*N;p=np.concatenate([p+[a*N,b*N] for a in(-1,0,1) for b in(-1,0,1)])
    from scipy.spatial import cKDTree
    d,i=cKDTree(p).query(np.c_[y.ravel(),x.ravel()],k=2);return d[:,0].reshape(N,N),d[:,1].reshape(N,N),(i[:,0]%n).reshape(N,N)
# rock: broken slabs, bedding lines and cracks
r=0
for n,w in((26,1.),(110,.55),(520,.28)):
    a,b,i=cells(n);t=rng.random((n,3));sl=(t[i,0]-.5)*.9+((x%N)/N-.5)*0;edge=np.clip((b-a)/(N/np.sqrt(n)*.16),0,1);r=r+w*(sl+.75*edge)
r=warp(r,14);bed=np.sin(2*np.pi*(y/N*22)+fb(60,4)*.9);r=nm(g(r,.8)+.16*bed+.33*fb(28,6,.62))
# turf: tufts, thatch and small bare spots
t=nm(.8*fb(14,5,.7)+.5*nz(1.1)+.6*warp(g(rng.normal(size=(N,N)),(5,.8))*6,8))
# gravel: stones of three sizes in sand
v=np.zeros((N,N))
for n,h in((9000,.5),(3200,.75),(700,1.)):
    a,b,i=cells(n);R=N/np.sqrt(n)*(.28+.3*rng.random(n))[i];on=(rng.random(n)<(.9 if n>5000 else .5))[i];v=np.maximum(v,on*np.clip(1-(a/R)**2.2,0,1)**.5*h*(.7+.3*rng.random(n)[i]))
v=nm(v+.12*fb(6,4))
im=(np.dstack([r,t,v])*255).astype('uint8');o=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/people/ground.jpg';Image.fromarray(im).save(o,quality=82,subsampling=0);print(os.path.getsize(o),[round(float(c.mean()),2) for c in(r,t,v)])
Image.fromarray(np.hstack([im[:512,:512,k] for k in range(3)])).save('textures_check.png')
