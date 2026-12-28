# Lay the simulated frames out on one 2048 sheet: rows 1-4 explosion (32), rows 5-6 flame that loops (16), rows 7-8 smoke (16).
# red = light and shade of the smoke, green = heat, blue = cover. Colour is added by the game, so every element and mix can use them
import numpy as np,sys
from PIL import Image
from look import frames
from concurrent.futures import ProcessPoolExecutor as PX
C=256
def job(a):
    k,idx=a;return frames(k,idx,dict(boom=330,flame=400,smoke=330)[k])
def fit(a,cx,cy,w,edge=.1):
    """cut a square of width w round (cx,cy) and scale it to one cell, fading at the border"""
    p=np.pad(a,((400,400),(400,400),(0,0)));x=int(cx-w/2)+400;y=int(cy-w/2)+400;w=int(w);q=p[y:y+w,x:x+w];q=q*[1,1,1]
    q=np.stack([np.asarray(Image.fromarray(q[...,i].astype('f4')).resize((C,C),Image.LANCZOS)) for i in range(3)],-1).clip(0,1)
    u=np.abs(np.linspace(-1,1,C));e=np.clip((1-u)/edge,0,1);m=(e[None]*e[:,None])[...,None];q[...,1:]*=m;return q
if __name__=='__main__':
    B=list(range(1,33));F=list(range(22,46));M=list(range(1,32,2));jobs=[(k,l[i:i+8]) for k,l in(('boom',B),('flame',F),('smoke',M)) for i in range(0,len(l),8)]
    with PX(4) as px:R=list(px.map(job,jobs))
    G={k:sum((r for (q,_),r in zip(jobs,R) if q==k),[]) for k in('boom','flame','smoke')};S=np.zeros((2048,2048,3),'f4')
    def cen(a):al=a[...,2]+a[...,1];y,x=np.mgrid[:a.shape[0],:a.shape[1]];s=al.sum()+1e-6;return (x*al).sum()/s,(y*al).sum()/s
    def put(n,q):S[n//8*C:n//8*C+C,n%8*C:n%8*C+C]=q
    for i,a in enumerate(G['boom']):
        x,y=cen(a);h,w=a.shape[:2];put(i,fit(a,x,y,w*.93,.16))
    f=G['flame'];h,w=f[0].shape[:2]
    for i in range(16):
        a=f[i] if i>=8 else f[i]*(i/8)+f[i+16]*(1-i/8);q=fit(a,w/2,h*.70,h*.62,.08);v=np.linspace(0,1,C)[:,None,None];q[...,1:]*=np.clip((.985-v)/.16,0,1);put(32+i,q)
    for i,a in enumerate(G['smoke']):
        x,y=cen(a);h,w=a.shape[:2];put(48+i,fit(a,x,y,w*.86,.16))
    S[...,0]=np.where(S[...,2]>.02,S[...,0],.5);im=Image.fromarray((S.clip(0,1)*255+.5).astype('u1'));im.save('fire.jpg',quality=78,subsampling=0);im.resize((1024,1024)).save('SHEET.jpg')
