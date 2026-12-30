# Swimming, the leap strike and the kneeling staff slam of the mage -> people/moves.json (needs numpy and scipy, no Blender)
#   python3 tools/mage_moves.py [folder with 126_04.bvh and 126_10.bvh]
# breast and crawl are recordings of a real swimmer: CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu, free to use), subject 126, takes 04 and 10.
# Without the folder those two stay as they are. The others are key poses: hips, back, head, feet, where the left hand holds the staff and which way its crystal points.
# Places are in metres of the model: x to the left, y up, z ahead. The surface of the water is at 0.9375.
import json,os,sys,numpy as np
from scipy.interpolate import PchipInterpolator,Akima1DInterpolator
from scipy.spatial.transform import Rotation as Q
R0=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/people/';M=json.load(open(R0+'moves.json'));J={k:np.array(v,float) for k,v in json.load(open(R0+'hero.json'))['bones'].items()}
UP=dict(torso='b',head='torso',L0='b',L1='b',N0='L0',N1='L1',F0='N0',F1='N1',A0='torso',A1='torso',E0='A0',E1='A1',H0='E0',H1='E1');MB=['b','torso','head','L0','L1','N0','N1','F0','F1','A0','A1','E0','E1','H0','H1']
O={k:J[k]-J[UP[k]] if k in UP else J[k] for k in MB};HIP=np.array([0,J['L0'][1],0.]);X,Y,Z=np.eye(3);GRIP=np.array([-.0317,-.1116,.0164]);SURF=.9375
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9);T_=lambda m:np.swapaxes(m,-1,-2);mv=lambda m,v:np.einsum('...ij,...j->...i',m,v);sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
rot=lambda ax,a:Q.from_rotvec(np.broadcast_to(ax,np.shape(a)+(3,))*np.asarray(a,float)[...,None]).as_matrix()
eu=lambda p,y,r:rot(Y,y)@rot(X,p)@rot(Z,r)          # lean ahead (+), turn to the left (+), lean to the right (+)
quat=lambda m:Q.from_matrix(m).as_quat()
perp=lambda v,a:v-(v*a).sum(-1,keepdims=True)*a
frame=lambda y,z:(lambda y,z:np.stack([np.cross(y,z),y,z],-1))(nz(y),nz(perp(z,nz(y))))
def limb(p0,a,b,target,hint,s):
    """two bones a and b from p0 to the target. s=+1 knee (points along +z), -1 elbow"""
    d=target-p0;l=np.linalg.norm(d,axis=-1);A=a[1]*b[1]+a[2]*b[2];B=b[1]*a[2]-b[2]*a[1];R2=np.hypot(A,B);c=((l*l-a@a-b@b)/2-a[0]*b[0])/R2;k=np.arctan2(B,A)+s*np.arccos(np.clip(c,-.93,.9985))
    K=rot(X,k);f=nz(a+mv(K,b));m=nz(perp(np.broadcast_to(Z*s,f.shape),f));dn=nz(d);h=nz(perp(hint,dn));return np.stack([dn,h,np.cross(dn,h)],-1)@T_(np.stack([f,m,np.cross(f,m)],-1)),k
def twist(R,ax):
    q=quat(R);t=2*np.arctan2((q[...,:3]*ax).sum(-1),q[...,3]);return (t+np.pi)%(2*np.pi)-np.pi
def curve(t,v,x,loop,kind='a'):
    t=np.array(t,float);v=np.array(v,float)
    if loop:n=t[-1];t=np.r_[t[:-1]-n,t,t[1:]+n];v=np.r_[v[:-1],v,v[1:]]
    return (PchipInterpolator if kind=='p' else Akima1DInterpolator)(t,v,axis=0)(x)
def put(name,b,Rb,Rt,Rh,F,Rf,kn,hands,loop=0,**o):
    """hands: for each arm (place of the wrist or None, turn of the hand or None, place of the grip, direction of the staff, elbow hint)"""
    n=len(b);L=dict(b=Rb,torso=T_(Rb)@Rt,head=T_(Rt)@Rh);tj=b+mv(Rb,O['torso']);ax=np.broadcast_to(np.eye(3),(n,3,3))
    for i in(0,1):
        hj=b+mv(Rb,O['L%d'%i]);RL,k=limb(hj,O['N%d'%i],O['F%d'%i],F[i],kn[i],1);L['L%d'%i]=T_(Rb)@RL;L['N%d'%i]=rot(X,k);L['F%d'%i]=T_(RL@rot(X,k))@Rf[i]
        w,RH,at,u,hint=hands[i];sh=tj+mv(Rt,O['A%d'%i]);a,c=O['E%d'%i],O['H%d'%i];off=GRIP*[1 if i else -1,1,1]
        if at is not None:
            u=nz(u);w=at-nz(at-sh)*.09
            for _ in range(40):
                RA,k=limb(sh,a,c,w,hint,-1);f=mv(RA@rot(X,k),nz(c));g=nz(perp(f,u));R1=frame(-g,u);bend=np.arcsin(np.clip((f*u).sum(-1),-1,1));RH=rot(X,0*bend)*0+Q.from_rotvec(R1[...,0]*(-np.clip(bend,-.3,.3))[:,None]).as_matrix()@R1;w=w*.5+.5*(at-mv(RH,off))
            if i:ax=T_(RH)@frame(u,g)
        RA,k=limb(sh,a,c,w,hint,-1);RE=RA@rot(X,k)
        if RH is None:RH=RE
        tw=twist(T_(RE)@RH,nz(c));E=rot(X,k)@rot(nz(c),tw*.6);L['A%d'%i]=T_(Rt)@RA;L['E%d'%i]=E;L['H%d'%i]=T_(RA@E)@RH
        far=np.linalg.norm(w-sh,axis=1).max();print('%-10s arm %d stretched to %.2f of %.2f, forearm turns up to %3.0f, wrist %3.0f degrees'%(name,i,far,np.linalg.norm(a)+np.linalg.norm(c),np.degrees(abs(tw).max()),np.degrees(np.arccos(np.clip((mv(RH,nz(c))*mv(RE,nz(c))).sum(-1),-1,1)).max())))
    qs=[quat(L[k]) for k in MB]+[quat(ax)]
    for q in qs:
        for t in range(1,n):
            if q[t]@q[t-1]<0:q[t]*=-1
    fr=np.round(np.concatenate(qs+[b],1),3);M[name]={**({'loop':1} if loop else {}),**o,'n':n-1,'f':fr.tolist()}
# ---------- the swimmer
def swimmer(path,a,b,n,name,pitch,depth,look,up,kick=1.):
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from bvh import load
    P,R,dt,N=load(path);h=(P['LeftUpLeg']+P['RightUpLeg'])/2;nk=P['Neck1'];ax=np.stack([np.convolve(np.pad((nk-h)[:,i],150,'edge'),np.ones(301)/301,'valid') for i in range(3)],1)
    fw=nz(ax*[1,0,1]);lf=np.cross([0,1.,0],fw);W=np.stack([lf,np.broadcast_to([0,1.,0],lf.shape),fw],1)
    B={k:mv(W,v-h) for k,v in P.items()};LEN=b-a;m=max(10,LEN//5)
    def loop(v):          # one stroke that joins up: its end fades into what came before its start
        s=v[a:b+1].copy();w=sm(0,1,np.arange(m+1)/m).reshape((-1,)+(1,)*(v.ndim-1));s[LEN-m:]=s[LEN-m:]*(1-w)+v[a-m:a+1]*w;s=s[:-1];k=np.hanning(13)[1:-1];k/=k.sum();p=np.concatenate([s[-6:],s,s[:6]]);s=np.stack([np.convolve(p[:,c],k,'same')[6:-6] for c in range(v.shape[1])],1);s=np.concatenate([s,s[:1]]);x=np.linspace(0,LEN,n+1);return np.stack([np.interp(x,np.arange(LEN+1),s[:,c]) for c in range(3)],1)
    B={k:loop(B[k]) for k in B};S=['Right','Left'];tip=rot(X,np.full(n+1,-pitch));G=lambda v:mv(tip,v)
    spine=nz(B['Spine1']-B['Hips']);chest=nz(B['Neck1']-B['Spine1']);Rb=tip@frame(spine,-np.cross(B['LeftUpLeg']-B['RightUpLeg'],spine)*-1);Rt=tip@frame(chest*.75+spine*.25,np.cross(B['LeftArm']-B['RightArm'],chest))
    hd=G(nz(B['Head_end']-B['Neck1']));face=np.array([0,look,1.]);Rh=frame(nz(hd*.18+nz(np.array([0,up,np.sqrt(1-up*up)]))*.82),np.broadcast_to(face,hd.shape))          # he looks where he goes
    # his own length of arms and legs, our joints
    al=sum(np.linalg.norm(B['Left'+x]-B['Left'+y],axis=1).mean() for x,y in(('ForeArm','Arm'),('Hand','ForeArm')));ll=sum(np.linalg.norm(B['Left'+x]-B['Left'+y],axis=1).mean() for x,y in(('Leg','UpLeg'),('Foot','Leg')))
    Al=np.linalg.norm(O['E1'])+np.linalg.norm(O['H1']);Ll=np.linalg.norm(O['N1'])+np.linalg.norm(O['F1']);tj=mv(Rb,O['torso']);sh=(tj+mv(Rt,(O['A0']+O['A1'])/2));hipc=mv(Rb,HIP)
    b_=np.zeros((n+1,3));b_[:,1]=SURF-depth-sh[:,1].mean()+(sh[:,1].mean()-sh[:,1])*.6;b_[:,2]=-(sh[:,2]+hipc[:,2]).mean()/2
    F=[];Rf=[];kn=[];hands=[]
    for i in(0,1):
        s=S[i];hj=b_+mv(Rb,O['L%d'%i]);d=G(B[s+'Foot']-B[s+'UpLeg'])*Ll/ll*.985;rest=np.array([0,-.18,-1.])*Ll*.93;d=rest+(d-rest)*kick;F.append(hj+d);k=G(B[s+'Leg']-(B[s+'UpLeg']+B[s+'Foot'])/2)+nz(-hj*0+mv(Rb,Z)+mv(Rb,X)*(.35 if i else -.35))*.05;kn.append(k)
        toe=nz(G(B[s+'ToeBase_end']-B[s+'Foot']));shin=nz(G(B[s+'Foot']-B[s+'Leg']));toe=nz(toe+shin*.35);Rf.append(frame(nz(-shin+.0*toe)+0*toe,toe)@np.eye(3))
        # toes no further up than square to the shin, no further down than a pointed foot
        an=np.arccos(np.clip((toe*shin).sum(-1),-1,1));an2=np.clip(an,.62,1.75);sd=nz(perp(toe,shin));t2=shin*np.cos(an2)[:,None]+sd*np.sin(an2)[:,None];Rf[i]=frame(perp(-shin,t2),t2);Rf[i]=np.stack([np.cross(Rf[i][...,1],t2),Rf[i][...,1],t2],-1)
        sj=b_+tj+mv(Rt,O['A%d'%i]);w=sj+G(B[s+'Hand']-B[s+'Arm'])*Al/al*.99;el=G(B[s+'ForeArm']-(B[s+'Arm']+B[s+'Hand'])/2)+mv(Rt,X)*(.012 if i else -.012)
        f=nz(G(B[s+'HandIndex1_end']-B[s+'Hand']));fa=nz(G(B[s+'Hand']-B[s+'ForeArm']));f=nz(f*.6+fa*.4);th=G(B['%sThumb_end'%s[0]]-B[s+'Hand']);hands.append((w,frame(-f,th),None,None,el))
    put(name,b_,Rb,Rt,Rh,F,Rf,kn,hands,1)
# ---------- key poses
BASE=dict(hip=(0,-.02,0),b=(0,0,0),t=(0,0,0),h=(0,0,0),F0=(-.17,0,.02,-.2,0),F1=(.17,0,-.02,.2,0),a=(.2,1.05,.3),u=(0,1,0),k=(0,0),e0=(-.5,-.6,-.4),e1=(.5,-.6,-.4),g=(-.27,1),r=(-.3,.95,.1))
def keys(name,end,ks,loop=0,free=0,**o):
    """F: x, height, z, toes out, heel up. g: how far below the left hand the right one holds, and how much"""
    t=[];P=[];c=dict(BASE)
    for f,d in ks:c={**c,**d};t.append(f);P.append(c)
    if loop and t[-1]<end:t.append(end);P.append(P[0])
    x=np.arange(end+1.);g=lambda k,kind='a':curve(t,[p[k] for p in P],x,loop,kind);F=[];Rf=[];kn=[];K_=g('k');Rb=eu(*g('b').T);Rt=eu(*g('t').T);Rh=eu(*g('h').T);hip=g('hip','p');b=HIP+hip-mv(Rb,HIP);HEEL=np.array([0,-J['F0'][1],-.085]);BALL=np.array([0,-J['F0'][1],.14])
    for i in(0,1):
        w=g('F%d'%i,'p');y,p=w[:,3],w[:,4];R=eu(p,y,0*p);piv=np.where((p>0)[:,None],BALL,HEEL);F.append(np.stack([w[:,0],w[:,1]+J['F0'][1],w[:,2]],1)+mv(rot(Y,y),piv)-mv(R,piv));Rf.append(R);kn.append(mv(rot(Y,y*.8+(1 if i else -1)*K_[:,i]),np.broadcast_to(Z,(len(x),3)))+(mv(Rb,Z)*.5 if loop else 0))
    at=g('a');u=nz(g('u'));G=g('g','p');e0,e1=mv(Rt,g('e0')),mv(Rt,g('e1'))
    if free:l=g('r');hands=[(l,None,None,None,e0),(g('a'),None,None,None,e1)]
    else:hands=[(None,None,at+u*G[:,:1],u,e0),(None,None,at,u,e1)];o['g']=[0 if q[1]<.005 else [round(q[0],3),round(q[1],3)] for q in G.tolist()]
    put(name,b,Rb,Rt,Rh,F,Rf,kn,hands,loop,**o)
exec(open(os.path.dirname(os.path.abspath(__file__))+'/mage_keys.py').read())
if len(sys.argv)>1:
    swimmer(sys.argv[1]+'/126_04.bvh',800,992,48,'breast',.20,-.01,.05,1.)
    swimmer(sys.argv[1]+'/126_10.bvh',600,840,48,'crawl',.08,.0,-.05,.72,kick=.75)
json.dump(M,open(R0+'moves.json','w'),separators=(',',':'))
