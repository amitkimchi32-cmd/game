# Step 1: cut the clothes from the body shape and let Blender's cloth solver drape them, arms held away from the body
import sys;sys.path.insert(0,'.')
from rlib import *
from mathutils.bvhtree import BVHTree
import pickle,time
d=np.load('full.npz');P0,WG,TF,BF=d['P'],d['WG'],d['tights'],d['body'];J=dict(zip(d['names'],d['J']))
GB=['b','torso','head','L0','L1','N0','N1','F0','F1','A0','A1','E0','E1','H0','H1'];I=GB.index
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1));nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def rz(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
ARM=.62
def apose(p,w,inv=False):
    """raise both arms sideways (or put them back) with the game's own skinning"""
    p=np.asarray(p,float);T=np.zeros((len(p),4,4))
    for i,b in enumerate(GB):
        m=np.eye(4)
        if b[0] in'AEH':s=1 if b[1]=='1' else -1;c=J['upperarm01.'+('L' if s>0 else 'R')];R=rz(s*ARM);m[:3,:3]=R;m[:3,3]=c-R@c
        T+=w[:,i,None,None]*m
    if inv:T=np.linalg.inv(T)
    return np.einsum('nij,nj->ni',T[:,:3,:3],p)+T[:,:3,3]
def edges(F):return np.unique(np.sort(np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0)
def subdiv(F,*A):
    E=edges(F);k={tuple(e):i for i,e in enumerate(E)};n=len(A[0]);A=[np.concatenate([a,(a[E[:,0]]+a[E[:,1]])/2,a[F].mean(1)]) for a in A]
    e=np.array([[k[tuple(sorted((q[i],q[(i+1)%4])))] for i in range(4)] for q in F.tolist()])+n;c=np.arange(len(F))+n+len(E)
    return(np.concatenate([np.stack([F[:,i],e[:,i],c,e[:,(i+3)%4]],1) for i in range(4)]),*A)
def compact(F,*a):u,i=np.unique(F,return_inverse=True);return(i.reshape(F.shape),*[x[u] for x in a])
def vn(P,F):
    n=np.zeros_like(P);f=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]])
    for k in range(4):np.add.at(n,F[:,k],f)
    return nz(n)
def rim(F):E=np.sort(np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]),1);u,c=np.unique(E,axis=0,return_counts=True);return np.unique(u[c==1])
def smooth(P,F,n,k=.5,fix=None):
    E=edges(F);c=np.zeros(len(P));np.add.at(c,E[:,0],1);np.add.at(c,E[:,1],1)
    for _ in range(n):
        s=np.zeros_like(P);np.add.at(s,E[:,0],P[E[:,1]]);np.add.at(s,E[:,1],P[E[:,0]]);q=P+k*(s/np.maximum(c,1)[:,None]-P);P=q if fix is None else np.where(fix[:,None],P,q)
    return P
wy=J['spine04'][1]+.01;hipy=J['upperleg01.L'][1];kny=J['lowerleg01.L'][1];wr=J['wrist.L'][1];nb=J['neck01'];BT=kny-.075;ank=J['foot.L'][1]
W=WG;g=lambda F,*n:W[F][:,:,[I(x) for x in n]].sum(2)
N=vn(P0[:13380],BF);TT,TP,TW=compact(TF,P0,WG);TN=vn(TP,TT)
tg=lambda *n:TW[:,[I(x) for x in n]].sum(1)
arm,leg,hand=tg('A0','A1','E0','E1'),tg('L0','L1','N0','N1','F0','F1'),tg('H0','H1')
Y=TP[:,1];X=np.abs(TP[:,0]);Z=TP[:,2]
def cut(m,sub,off):
    F,p,w,n=compact(TT[m[TT].all(1)],TP,TW,TN);keep=[]
    for _ in range(sub):F,p,w,n=subdiv(F,p,w,n);keep.append(len(p))
    return F,p+nz(n)*(off(p,w) if callable(off) else off)[...,None] if callable(off) else p+nz(n)*off,w
def drape(name,F,p,w,pin,frames,grow,stiff=8,seed=0):
    """cloth solver: the cloth is a little larger than the body it hangs on, so it folds"""
    reset();S=bpy.context.scene;t0=time.time()
    b=obj('body',apose(P0,WG)[:13380],BF);b.modifiers.new('c','COLLISION');b.collision.thickness_outer=.003;b.collision.cloth_friction=12
    q=apose(p,w);rng=np.random.default_rng(seed);q=q+vn(q,F)*rng.normal(size=(len(q),1))*.0006;o=obj(name,q,F);vg=o.vertex_groups.new(name='pin')
    for i in np.nonzero(pin>0)[0]:vg.add([int(i)],float(pin[i]),'REPLACE')
    m=o.modifiers.new('cl','CLOTH');s=m.settings;s.quality=7;s.mass=.25;s.tension_stiffness=stiff*2.5;s.compression_stiffness=stiff*2.5;s.shear_stiffness=stiff*.8;s.bending_stiffness=.12;s.air_damping=3;s.vertex_group_mass='pin';s.pin_stiffness=1;s.shrink_min=-grow
    m.collision_settings.distance_min=.003;m.collision_settings.collision_quality=3;m.collision_settings.use_self_collision=False;m.point_cache.frame_end=frames
    for f in range(1,frames+1):S.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();me=o.evaluated_get(dg).to_mesh();c=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',c);q2=b2g(c.reshape(-1,3));print(name,len(q2),'verts, moved',np.round(np.linalg.norm(q2-q,axis=1).mean()*1000,1),'mm avg,',np.round(np.linalg.norm(q2-q,axis=1).max()*1000),'mm most,',round(time.time()-t0),'s',flush=True)
    return q2
which=sys.argv[1]
if which=='jacket':
    m=(Y>wy-.045)&(hand<.5)&(leg<.75)&(Y<nb[1]+.03)
    F,p,w=cut(m,2,lambda p,w:.009+.006*w[:,[I(x) for x in('A0','A1','E0','E1')]].sum(1));r=np.zeros(len(p),bool);r[rim(F)]=1
    p=smooth(p,F,6,.5,r);aw=w[:,[I(x) for x in('A0','A1','E0','E1')]].sum(1)
    # room in the sleeves above the elbow, snug at the belt
    pin=np.maximum.reduce([r*1.,(1-sm(wy+.0,wy+.03,p[:,1]))*(aw<.3),(1-sm(wr+.09,wr+.13,p[:,1]))*(aw>.5),sm(nb[1]-.05,nb[1]-.02,p[:,1])*.8])
    q=drape('jacket',F,p,w,pin,45,.075)
else:
    m=(Y<wy+.02)&(arm<.3)&(hand<.3)&(Y>ank+.12)
    F,p,w=cut(m,2,.0075);r=np.zeros(len(p),bool);r[rim(F)]=1;p=smooth(p,F,4,.5,r)
    pin=np.maximum(r*1.,np.maximum(sm(wy-.05,wy-.02,p[:,1]),1-sm(BT-.06,BT,p[:,1])))
    q=drape('trousers',F,p,w,pin,45,.07)
np.savez(which+'.npz',F=F,p0=p,q=q,w=w,pin=pin)
