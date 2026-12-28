# Step 5: write people/hero.json: python3 pack.py <out file>
import numpy as np,json,base64,io,pickle,sys
from PIL import Image
d=np.load('full.npz');J=dict(zip(d['names'],d['J']));GB=['b','torso','head','L0','L1','N0','N1','F0','F1','A0','A1','E0','E1','H0','H1'];ARM=.62
def rest(p,w):
    T=np.zeros((len(p),4,4))
    for i,b in enumerate(GB):
        m=np.eye(4)
        if b[0] in'AEH':s=1 if b[1]=='1' else -1;q=J['upperarm01.'+('L' if s>0 else 'R')];c,n=np.cos(s*ARM),np.sin(s*ARM);R=np.array([[c,-n,0],[n,c,0],[0,0,1.]]);m[:3,:3]=R;m[:3,3]=q-R@q
        T+=w[:,i,None,None]*m
    T=np.linalg.inv(T);return np.einsum('nij,nj->ni',T[:,:3,:3],p)+T[:,:3,3]
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9);b64=lambda a:base64.b64encode(a.tobytes()).decode()
def vn(P,F):
    n=np.zeros_like(P);f=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]])
    for k in range(4):np.add.at(n,F[:,k],f)
    return nz(n)
PARTS,_=pickle.load(open('parts.pkl','rb'));uv,own=pickle.load(open('uv.pkl','rb'));t=np.load('tex.npz');old=json.load(open('out/hero.json'))
TONE={'sole':.62,'belt':1.05,'belt end':1.05,'strap':1.12,'satchel':.95,'pouch':.9,'map case':1.25,'bracer':.88,'bracer strap':1.2,'boot strap':1.1,'buckle':1,'boot cuff':1.12,'shirt':1.12,'cuff':1.12,'collar':.95}
acc={};AO=pickle.load(open('ao.pkl','rb'))
for i,(mt,n,F,P,w) in enumerate(PARTS):
    p=rest(P,w);N=vn(p,F);sh=TONE.get(n,1.)*(.34+.66*np.clip(AO[i],0,1)**1.1);a=acc.setdefault(mt,dict(p=[],n=[],w=[],u=[],a=[],i=[],o=0))
    if mt=='metal':q=(p,N,w,None,sh);I=F
    else:
        U=uv[own==i];c=np.stack([F.ravel()],1);k=np.concatenate([F.reshape(-1,1),np.round(U.reshape(-1,2)*65535).astype(int)],1);kk,inv=np.unique(k,axis=0,return_inverse=True);v=kk[:,0];q=(p[v],N[v],w[v],kk[:,1:],sh[v]);I=inv.reshape(-1,4)
    a['p'].append(q[0]);a['n'].append(q[1]);a['w'].append(q[2]);a['a'].append(q[4])
    if q[3] is not None:a['u'].append(q[3])
    T=np.concatenate([I[:,[0,1,2]],I[:,[0,2,3]]])+a['o'];T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])];a['i'].append(T);a['o']+=len(q[0])
out={k:v for k,v in old.items() if k!='parts'};out['parts']={k:old['parts'][k] for k in('skin','eye','lash','hair')};cnt={}
for mt,a in acc.items():
    p,n,w=(np.concatenate(a[k]) for k in'pnw');ix=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,ix,1);ww=ww/ww.sum(1,keepdims=True);ww=np.round(ww*255).astype(int);ww[:,0]+=255-ww.sum(1);T=np.concatenate(a['i']);assert len(p)<65535
    q=dict(n=len(p),p=b64((p/2.5*32767).astype('<i2')),m=b64(np.round(n*127).astype('i1')),a=b64(np.round(np.concatenate(a['a'])/1.25*255).clip(0,255).astype('u1')),i=b64(T.astype('<u2')),j=b64(ix.astype('u1')),w=b64(ww.astype('u1')))
    if a['u']:q['u']=b64(np.concatenate(a['u']).astype('<u2'))
    out['parts'][mt]=q;cnt[mt]=(len(p),len(T))
def jpg(a,q,s=None):
    im=Image.fromarray((np.clip(a.astype('f4'),0,1)*255+.5).astype('u1'));im=im.resize((s,s),Image.LANCZOS) if s else im;b=io.BytesIO();im.save(b,'JPEG',quality=q,subsampling=0);return base64.b64encode(b.getvalue()).decode()
from scipy.ndimage import median_filter;ao=median_filter(t['ao'].astype('f4'),5);ao=.30+.70*np.clip(ao,0,1)**1.15;n_=t['nor'].astype('f4');from scipy.ndimage import gaussian_filter;n_[n_[...,2]<.62]=(.5,.5,1);n_=np.stack([gaussian_filter(n_[...,k],1.) for k in range(3)],-1)
out['nor']=jpg(n_,80,1536);0
S_=pickle.load(open('staff.pkl','rb'));st={}
for m in('wood','leather','iron'):
    P=[];N=[];T=[];o=0
    for a,F,p in S_:
        if a==m:N.append(vn(p,F));P.append(p);T.append(np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])+o);o+=len(p)
    st[m]=dict(p=b64((np.concatenate(P)/2.5*32767).astype('<i2')),m=b64(np.round(np.concatenate(N)*127).astype('i1')),i=b64(np.concatenate(T).astype('<u2')))
out['staffM']=st;json.dump(out,open(sys.argv[1],'w'));s=json.dumps(out);print(cnt,'nor',len(out['nor'])//1024,'staff',len(json.dumps(st))//1024,'hair',len(json.dumps(out['parts']['hair']))//1024,'all',len(s)//1024,'KB; was 1455')
Image.fromarray((np.clip(n_,0,1)*255).astype('u1')).resize((900,900)).save('nor.jpg');Image.fromarray((ao*255).astype('u1')).resize((900,900)).save('ao.jpg')
