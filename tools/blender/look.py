# python look.py kind... : draws the simulated frames with light and shade, colour kept separate
import numpy as np,sys
from PIL import Image
from scipy.ndimage import zoom,gaussian_filter
def frames(kind,idx,S=192):
    v=np.load('sim_%s.npz'%kind)['v'];o=[]
    kd,kf=dict(boom=(8,9),flame=(5,4.2),smoke=(8,0))[kind]
    for i in idx:
        d,f,t=v[i].astype('f4');n=max(d.shape);q=S/n*.75;d=zoom(d.clip(0),q,order=2).clip(0);f=zoom(f.clip(0),q,order=2).clip(0)   # z,y,x
        cell=dict(boom=3.4,flame=2.8,smoke=3)[kind]/d.shape[0]
        a=1-np.exp(-(d*kd+f*2.)*cell);T=np.cumprod(1-a,1);T=np.concatenate([np.ones_like(T[:,:1]),T[:,:-1]],1)
        sh=np.exp(-gaussian_filter(np.cumsum(d[::-1],0)[::-1]-d,1.)*cell*kd*.42);side=np.exp(-(np.cumsum(d,2)-d)*cell*kd*.35)
        L=.16+.58*sh+.34*side;al=(a*T).sum(1);s=(a*T*L).sum(1)/np.maximum(al,1e-4);h=1-np.exp(-(f**1.7*T*kf*cell).sum(1)*1.35);o.append(np.stack([s,h,al],-1)[::-1])
    return o
if __name__=='__main__':
    R=[]
    for k in sys.argv[1:]:
        n=len(np.load('sim_%s.npz'%k)['v']);fr=frames(k,np.linspace(1,n-1,9).astype(int),150);row=Image.new('RGB',(9*150,160 if k!='flame' else 160),(90,120,160))
        for i,a in enumerate(fr):
            s,h,al=a[...,0:1],a[...,1:2],a[...,2:3];c=s*np.array([.62,.58,.55])*al+np.stack([h[...,0]**.6*1.25,h[...,0]**1.5*1.0,h[...,0]**4*.8],-1);bg=np.array([90,120,160])/255;A=np.maximum(al,0);im=(c+bg*(1-A)).clip(0,1);row.paste(Image.fromarray((im*255).astype('u1')),(i*150+(150-im.shape[1])//2,max(0,150-im.shape[0])))
        R.append(row)
    s=Image.new('RGB',(1350,160*len(R)))
    for i,r in enumerate(R):s.paste(r,(0,160*i))
    s.save('LOOK.jpg')
