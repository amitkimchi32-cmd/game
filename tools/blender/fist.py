# The closed right hand: the left hand's grip, mirrored. python3 fist.py <makehuman data folder>. Adds "fist" to people/hero.json; the game blends to it when both hands hold the staff
import sys,os,json,base64,numpy as np
from scipy.spatial import cKDTree
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));f=R+'/people/hero.json';d=json.load(open(f));q=d['parts']['skin'];raw=lambda s,t:np.frombuffer(base64.b64decode(s),t)
V=[];F=[];g=''
for l in open(sys.argv[1]+'/3dobjs/base.obj'):
    p=l.split()
    if l.startswith('v '):V.append([float(x) for x in p[1:4]])
    elif l.startswith('g '):g=p[1]
    elif l.startswith('f ') and g=='body':F.append([int(x.split('/')[0])-1 for x in p[1:]])
V=np.array(V);P=raw(q['p'],'<i2').reshape(-1,3)/32767*2.5;N=raw(q['m'],'i1').reshape(-1,3)/127.;j=raw(q['j'],'u1').reshape(-1,4)[:,0];T=raw(q['i'],'<u2').reshape(-1,3)
h0=np.nonzero(j==13)[0];h1=np.nonzero(j==14)[0];n=h1[0]-h0[0];h0=np.arange(h0[0],h0[0]+n);h1=h0+n;assert h1[-1]==len(P)-1
# which body vertices they are: the packed mesh keeps their order, so match by order, then pair left and right by mirrored place in the T pose
W=json.load(open(sys.argv[1]+'/rigs/default_weights.mhw'))['weights'];w=np.zeros((2,len(V)))
for b,ws in W.items():
    if b.split('.')[0].startswith(('wrist','metacarpal','finger')):
        for i,x in ws:w[0 if b.endswith('.R') else 1,int(i)]+=x
F=np.array([x if len(x)==4 else x+[x[2]] for x in F]);full=w.sum(0)>.35;ui=np.unique(F[full[F].all(1)]);print('hand vertices',len(ui),'packed',len(h0)*2)
src=ui if len(ui)==len(h0)*2 else None;assert src is not None
a=src[:n];b=src[n:];dd,k=cKDTree(V[b]).query(V[a]*[-1,1,1]);print('mirror pairs off by at most',dd.max(),'all different',len(set(k))==n)
f3=lambda I:{tuple(sorted(t)) for t in I};t0=T[((T>=h0[0])&(T<h1[0])).all(1)]-h0[0];t1=T[(T>=h1[0]).all(1)]-h1[0];edges=lambda t:{tuple(sorted(e)) for x in t for e in((x[0],x[1]),(x[1],x[2]),(x[2],x[0]))}
e1=edges(t1);e0=edges(t0);print('edges kept',np.mean([tuple(sorted((k[x],k[y]))) in e1 for x,y in e0]))
p=P[h1[k]]*[-1,1,1];m=N[h1[k]]*[-1,1,1];H=np.array(d['bones']['H0']);print('moves',np.linalg.norm(p-P[h0],axis=1).max(),'at the wrist',np.linalg.norm(p-P[h0],axis=1)[P[h0][:,1]>H[1]-.005].max())
b64=lambda x:base64.b64encode(x.tobytes()).decode()
d['fist']=dict(at=int(h0[0]),n=int(n),p=b64((p/2.5*32767).round().astype('<i2')),m=b64((m*127).round().astype('i1')));json.dump(d,open(f,'w'));print('saved',os.path.getsize(f))
