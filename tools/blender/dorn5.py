# Dorn, last step: small repairs on people/dorn.json. python3 dorn5.py <in> <out> (numpy, scipy)
# the shoulder straps go under the collar and move with it, the sleeves stay inside the bracers, and the shade between the fingers is not carried round on an open hand
import sys,json,base64,numpy as np
from scipy.spatial import cKDTree
d=json.load(open(sys.argv[1]));raw=lambda s,t:np.frombuffer(base64.b64decode(s),t).copy();b64=lambda x:base64.b64encode(x.tobytes()).decode();B=d['bones']
g=lambda n:(lambda q:dict(P=raw(q['p'],'<i2').reshape(-1,3)/32767*2.5,N=raw(q['m'],'i1').reshape(-1,3)/127.,a=raw(q['a'],'u1'),i=raw(q['i'],'<u2').reshape(-1,3),j=raw(q['j'],'u1').reshape(-1,4),w=raw(q['w'],'u1').reshape(-1,4)))(d['parts'][n])
def put(n,q):d['parts'][n].update(p=b64((q['P']/2.5*32767).round().astype('<i2')),a=b64(q['a']),j=b64(q['j']),w=b64(q['w']))
L,T,C,S=g('leather'),g('trim'),g('coat'),g('skin')
# straps under the collar
m=np.flatnonzero((L['P'][:,1]>1.06)&(np.abs(L['P'][:,0])>.055));c=np.flatnonzero(T['P'][:,1]>1.08);dd,k=cKDTree(T['P'][c]).query(L['P'][m],k=4);w=1/(dd+1e-4)**2;w/=w.sum(1,keepdims=True)
up=T['P'][c][k];nn=(T['N'][c][k]*w[...,None]).sum(1);nn/=np.linalg.norm(nn,axis=1,keepdims=True);ax=np.stack([L['P'][m][:,0],0*m,L['P'][m][:,2]-.015],1);nn*=np.where((nn*ax).sum(1)<0,-1,1)[:,None]
s=((L['P'][m]-(up*w[...,None]).sum(1))*nn).sum(1);near=dd[:,0]<.032;go=near&(s>-.007);L['P'][m[go]]+=nn[go]*(-.007-s[go])[:,None];o_=T['P'][c]*[1,0,1]-[0,0,.015];o_/=np.linalg.norm(o_,axis=1,keepdims=True);T['P'][c]+=.0055*(o_*.8+np.array([0,.6,0]))          # the collar lies a little higher, there is a strap under it
kc=cKDTree(C['P'][C['P'][:,1]>1.0]);C1=C['P'][C['P'][:,1]>1.0];N1=C['N'][C['P'][:,1]>1.0]
for _ in range(3):          # but outside of the coat, or the strap would end before it gets there
    dc,k2=kc.query(L['P'][m],k=4);wc=1/(dc+1e-4)**2;wc/=wc.sum(1,keepdims=True);nc=(N1[k2]*wc[...,None]).sum(1);nc/=np.linalg.norm(nc,axis=1,keepdims=True);sc=((L['P'][m]-(C1[k2]*wc[...,None]).sum(1))*nc).sum(1);out=(sc<.002)&near&(dd[:,0]<9);L['P'][m[out]]+=nc[out]*(.002-sc[out])[:,None]
print('strap points kept over the coat',out.sum())
L['j'][m[near]]=T['j'][c[k[near,0]]];L['w'][m[near]]=T['w'][c[k[near,0]]];print('strap points under the collar',go.sum(),'moved at most cm',((s+.007)[go].max()*100).round(1))
# sleeves inside the bracers
for i,b in((0,11),(1,12)):
    e,h=np.array(B['E%d'%i]),np.array(B['H%d'%i]);y=lambda P:e+(h-e)*((P[:,1]-e[1])/(h[1]-e[1]))[:,None]
    r=L['j'][:,0]==b;P=L['P'][r];v=P-y(P);A=np.arctan2(v[:,0],v[:,2]);R=np.hypot(v[:,0],v[:,2]);m=np.flatnonzero((C['j'][:,0]==b)&(C['P'][:,1]<P[:,1].max()-.002));Q=C['P'][m];u=Q-y(Q);a=np.arctan2(u[:,0],u[:,2]);q=np.hypot(u[:,0],u[:,2]);lim=np.array([np.min(R[(np.abs((A-x+np.pi)%(2*np.pi)-np.pi)<.35)]) for x in a])-.006
    go=q>lim;Q[go]=(y(Q)+u*(lim/q)[:,None])[go];C['P'][m]=Q;print('sleeve',i,'points moved in',go.sum(),'of',len(m),'at most cm',((q-lim)[go].max()*100).round(1) if go.any() else 0)
h=np.isin(S['j'][:,0],(13,14));S['a'][h]=np.maximum(S['a'][h],178)
# a lining across the coat behind the belt: lying on his back, one could look up into an empty coat
q=d['parts']['coat'];U=raw(q['u'],'<u2').reshape(-1,2);y0=.70;an=np.linspace(0,2*np.pi,28,endpoint=False);k=(np.abs(C['P'][:,1]-y0)<.05)&np.isin(C['j'][:,0],(0,1,3,4));H=C['P'][k];A=np.arctan2(H[:,0],H[:,2]-.02);R=np.hypot(H[:,0],H[:,2]-.02)
r=np.array([np.percentile(R[np.abs((A-x+np.pi)%(2*np.pi)-np.pi)<.3],30) for x in an])-.002;V=np.concatenate([[[0,y0,.02]],np.stack([np.sin(an)*r,0*an+y0,np.cos(an)*r+.02],1)]);n0=len(C['P']);m=len(V)
F=np.array([[n0,n0+1+(i+1)%28,n0+1+i] for i in range(28)],'<u2');J4=np.zeros((m,4),'u1');W4=np.zeros((m,4),'u1');W4[:,0]=255
C['P']=np.concatenate([C['P'],V]);C['a']=np.concatenate([C['a'][:n0],np.full(m,70,'u1')]);C['a']=np.concatenate([C['a'],np.zeros(-len(C['a'])%4,'u1')]) if len(raw(q['a'],'u1'))!=n0 else C['a'];C['j']=np.concatenate([C['j'],J4]);C['w']=np.concatenate([C['w'],W4])
q['n']=n0+m;q['i']=b64(np.concatenate([C['i'],F]).astype('<u2'));q['m']=b64(np.concatenate([raw(q['m'],'i1').reshape(-1,3),np.tile(np.array([[0,-127,0]],'i1'),(m,1))]));q['u']=b64(np.concatenate([U,np.tile(U[:1],(m,1))]).astype('<u2'));print('lining',m,'points, radius',r.min().round(3),r.max().round(3))
# and one in each bracer, round the wrist: a bent wrist leaves a gap there
q=d['parts']['leather'];U=raw(q['u'],'<u2').reshape(-1,2);M=raw(q['m'],'i1').reshape(-1,3);I=L['i']
for i,b,top in((0,11,0),(1,12,0),(0,11,1),(1,12,1)):
    e,h=np.array(B['E%d'%i]),np.array(B['H%d'%i]);v=(h-e)/np.linalg.norm(h-e);r=(L['j'][:,0]==b)&(L['w'][:,0]>200);t=(L['P'][r]-e)@v;tc=t.min()+.014 if top else t.max()-.022;o=e+v*tc;x=np.cross(v,[0,0,1]);x/=np.linalg.norm(x);z=np.cross(x,v);Q=L['P'][r][np.abs(t-tc)<.02];Q=Q-o;o=o+x*(((Q@x).max()+(Q@x).min())/2)+z*(((Q@z).max()+(Q@z).min())/2);Q=L['P'][r][np.abs(t-tc)<.02]-o;A=np.arctan2(Q@x,Q@z);R=np.hypot(Q@x,Q@z);an=np.linspace(0,2*np.pi,16,endpoint=False)
    rr=np.array([R[np.abs((A-c+np.pi)%(2*np.pi)-np.pi)<.4].min() for c in an])+.001;V=np.concatenate([[o],o+np.outer(np.sin(an)*rr,x)+np.outer(np.cos(an)*rr,z)]);n0=len(L['P']);m=len(V);T3=np.array([[n0,n0+1+k,n0+1+(k+1)%16] for k in range(16)],'<u2')
    J4=np.zeros((m,4),'u1');J4[:,0]=b;W4=np.zeros((m,4),'u1');W4[:,0]=255;L['P']=np.concatenate([L['P'],V]);L['a']=np.concatenate([L['a'],np.full(m,60,'u1')]);L['j']=np.concatenate([L['j'],J4]);L['w']=np.concatenate([L['w'],W4]);I=np.concatenate([I,T3,T3[:,::-1]]);M=np.concatenate([M,np.tile((v*(-127 if top else 127)).round().astype('i1'),(m,1))]);U=np.concatenate([U,np.tile(U[r][:1],(m,1))]);print('bracer',i,'closed, radius',rr.min().round(3),rr.max().round(3))
q.update(n=len(L['P']),i=b64(I.astype('<u2')),m=b64(M),u=b64(U))
put('trim',T);put('leather',L);put('coat',C);put('skin',S);json.dump(d,open(sys.argv[2],'w'),separators=(',',':'))
