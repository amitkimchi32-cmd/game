# new hands into dorn.json: only the hand's places and normals change. python3 dorn_hands.py old.npz new.npz in.json out.json
import sys,json,base64,numpy as np
from scipy.spatial import cKDTree
o,n=np.load(sys.argv[1]),np.load(sys.argv[2]);d=json.load(open(sys.argv[3]));q=d['parts']['skin'];raw=lambda s,t:np.frombuffer(base64.b64decode(s),t);b64=lambda x:base64.b64encode(x.tobytes()).decode()
P=raw(q['p'],'<i2').reshape(-1,3)/32767*2.5;j=raw(q['j'],'u1').reshape(-1,4)[:,0];w=raw(q['w'],'u1').reshape(-1,4) if 'w' in q else None;T=raw(q['i'],'<u2').reshape(-1,3);N=raw(q['m'],'i1').reshape(-1,3)/127.
PO,PN=o['P'],n['P'];mv=np.flatnonzero(np.linalg.norm(PO-PN,axis=1)>1e-6);hw=o['WG'][:,13:].sum(1);ids=np.flatnonzero(hw>.01);ids=ids[ids<13380]
near=np.flatnonzero((np.abs(P[:,0])>.15)&(P[:,1]<.80)&(P[:,1]>.45));dd,k=cKDTree(PO[ids]).query(P[near]);ok=dd<2e-4;print('skin near hands',len(near),'found',ok.sum(),'worst',dd[ok].max(),'hand-boned',np.isin(j,(13,14)).sum())
v=near[ok];src=ids[k[ok]];miss=np.setdiff1d(np.flatnonzero(np.isin(j,(13,14))),v);print('hand vertices not found',len(miss))
P2=P.copy();P2[v]=PN[src]
def normals(P):
    m=np.zeros_like(P);t=P[T];f=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    # vertices at one place (texture seams) share a normal
    key=np.unique(P.round(5),axis=0,return_inverse=True)[1].ravel();g=np.zeros((key.max()+1,3))
    for c in range(3):np.add.at(g,key[T[:,c]],f)
    g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-12;return g[key]
n0,n1=normals(P),normals(P2);print('normals as before',np.median((n0[v]*N[v]).sum(1)));N2=N.copy();N2[v]=n1[v]*np.sign(np.median((n0[v]*N[v]).sum(1)))
q['p']=b64((P2/2.5*32767).round().astype('<i2'));q['m']=b64((N2*127).round().clip(-127,127).astype('i1'))
d['grip']=[round(float(x),4) for x in n['grip']]
F=d['fist'];at,m=F['at'],F['n'];r=np.arange(at,at+m)
# the right hand closed = the left one mirrored: same body vertices, paired in the T pose
fo=raw(F['p'],'<i2').reshape(-1,3)/32767*2.5;L=v[P[v,0]>0];dd,k=cKDTree(P[L]*[-1,1,1]).query(fo);print('mirror pairs worst cm',dd.max()*100,'at joint',set(j[r]),m,len(L));F['p']=b64((P2[L[k]]*[-1,1,1]/2.5*32767).round().astype('<i2'));F['m']=b64((N2[L[k]]*[-1,1,1]*127).round().clip(-127,127).astype('i1'))
json.dump(d,open(sys.argv[4],'w'),separators=(',',':'));
