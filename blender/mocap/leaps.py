# Jumps, falls, landings and the climb, from recordings of real people (see READMEFIRST.txt), fitted to the mage and saved as leaps.json.
# moves_more.py puts them in mage.blend.  Run: python3 leaps.py
import json,os,sys
import numpy as np
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
from bvh import load,q_of,m_of,rx
J={k:np.array(v) for k,v in json.load(open(D+'/../../people/hero.json'))['bones'].items()}
L=np.linalg.norm;LEG=L(J['N0']-J['L0'])+L(J['F0']-J['N0']);HIP=np.array([0,1.,0]);WAIST=np.array([0,1.114,0]);HEEL,TOE=np.array([0,-.104,-.06]),np.array([0,-.098,.13]);MIR=np.diag([-1.,1,1]);X=np.array([-1.,1,1])
E=lambda R,v:np.einsum('nij,j->ni',R,v)
def soft(x,s):
    h=int(3*s+1);k=np.exp(-.5*(np.arange(-h,h+1)/s)**2);k/=k.sum();y=np.concatenate([np.repeat(x[:1],h,0),x,np.repeat(x[-1:],h,0)]);return np.stack([np.convolve(c,k,'valid') for c in y.reshape(len(y),-1).T],-1).reshape(x.shape)
def ortho(R):
    u,_,v=np.linalg.svd(R);return u@v
def take(f,a,b,s=3):
    """frames a to b of a recording: limb directions, turns of the body, foot pitch and hip height, all facing ahead"""
    n,off,R,P=load(D+'/'+f+'.bvh');leg=L(off['LeftLeg'])+L(off['LeftFoot']);a0,b0=max(0,a-12),min(len(P['Hips']),b+13);w=slice(a0,b0)
    x=(P['LeftUpLeg'][w]-P['RightUpLeg'][w]).mean(0);x[1]=0;x/=L(x);Y=np.array([x,[0,1,0],np.cross(x,[0,1,0])]);cut=slice(a-a0,a-a0+b-a+1);v={}
    for k,S in(('0','Right'),('1','Left')):
        for o,p,q in(('L','UpLeg','Leg'),('N','Leg','Foot'),('A','Arm','ForeArm'),('E','ForeArm','Hand')):
            d=(P[S+q][w]-P[S+p][w])@Y.T;d=soft(d/L(d,axis=1)[:,None],s);v[o+k]=(d/L(d,axis=1)[:,None])[cut]
        d=(P[S+'ToeBase'][w]-P[S+'Foot'][w])@Y.T;r=off[S+'ToeBase'];sh=np.arctan2(-v['N'+k][:,2],-v['N'+k][:,1]);p=np.arctan2(-d[:,1],d[:,2])-np.arctan2(-r[1],r[2]);p=np.unwrap(p)[cut];p=(p-sh+np.pi)%(2*np.pi)-np.pi;v['P'+k]=soft(np.clip(p,-.42,.7)[:,None],s+2)[:,0]+sh
    for k,j in(('b','Hips'),('t','Spine1'),('h','Head')):v[k]=ortho(soft(Y@R[j][w]@Y.T@Y if False else Y@R[j][w],s))[cut]
    v['y']=soft(P['Hips'][w][:,1:2]/leg*LEG,s)[cut][:,0];return v
def mirror(v):
    o={k:v[k] for k in'y'}
    for k in v:
        if k[-1] in'01' and len(k)==2:j=k[0]+'10'[int(k[1])];o[k]=v[j]*(X if v[j].ndim==2 else 1)
    for k in'bth':o[k]=MIR@v[k]@MIR
    return o
def pick(v,i):
    """the clip at any times i (in frames)"""
    i=np.asarray(i,float);a=np.clip(np.floor(i).astype(int),0,len(v['y'])-1);b=np.minimum(a+1,len(v['y'])-1);o={}
    for k,x in v.items():
        w=(i-a).reshape(-1,*[1]*(x.ndim-1));o[k]=x[a]*(1-w)+x[b]*w
    return tidy(o)
def tidy(o):
    for k in'bth':o[k]=ortho(o[k])
    for k in o:
        if k[0]in'LNAE':o[k]=o[k]/L(o[k],axis=1)[:,None]
    return o
def mix(a,b,w):return tidy({k:a[k]*(1-w.reshape(-1,*[1]*(a[k].ndim-1)))+b[k]*w.reshape(-1,*[1]*(a[k].ndim-1)) for k in a})
def yaw_off(v):
    # face straight ahead on average
    m=v['b'].mean(0);y=np.arctan2(m[0,2],m[2,2]);c,s=np.cos(-y),np.sin(-y);Y=np.array([[c,0,s],[0,1,0],[-s,0,c]])
    for k in v:
        if k in'bth':v[k]=Y@v[k]
        elif k[0]in'LNAE':v[k]=v[k]@Y.T
    return v
def legs(v,hip):
    F={}
    for k in'01':
        h=HIP+hip+E(v['b'],J['L'+k]-HIP);kn=h+v['L'+k]*L(J['N'+k]-J['L'+k]);F['K'+k]=kn;F['F'+k]=kn+v['N'+k]*L(J['F'+k]-J['N'+k]);c,s=np.cos(.13),np.sin(.13)*(1 if k=='1' else -1);F['R'+k]=np.array([[c,0,s],[0,1,0],[-s,0,c]])@np.array([rx(x) for x in v['P'+k]])
    F['low']=np.minimum.reduce([(F['F'+k]+E(F['R'+k],t))[:,1] for k in'01' for t in(HEEL,TOE)]);return F
out={}
def save(name,v,hip,F,**more):
    A={}
    for k in'01':
        wa=HIP+hip+E(v['b'],WAIST-HIP);sh=wa+E(v['t'],J['A'+k]-WAIST);el=sh+v['A'+k]*L(J['E'+k]-J['A'+k]);A['A'+k]=sh;A['E'+k]=el;A['H'+k]=el+v['E'+k]*L(J['H'+k]-J['E'+k])
    # the head looks ahead, only partly following the recording
    h=np.array([m_of(q[None])[0] for q in q_of(v['h'])]);p=np.arctan2(h[:,2,1],h[:,1,1]);h=np.array([rx(-.65*x) for x in p])@h
    rel=lambda a,b:np.einsum('nji,njk->nik',a,b);z=lambda x:np.round(x,5).tolist();n=len(hip)-(0 if not more.get('loop') else 1)
    out[name]=dict(n=len(hip)-1,**more,hips=z(hip),b=z(q_of(v['b'])),t=z(q_of(rel(v['b'],v['t']))),h=z(q_of(rel(v['t'],h))),bw=z(v['b']),tw=z(v['t']),**{k:z(F[k]) for k in('K0','K1','F0','F1')},**{'R'+k:z(q_of(F['R'+k])) for k in'01'},**{k:z(A[k]) for k in A})
    print(name,'frames',len(hip)-1,'hips %.2f..%.2f'%(hip[:,1].min(),hip[:,1].max()),'soles %.2f %.2f'%(F['low'][0],F['low'][-1]),'lean %.2f'%np.arctan2(v['b'][:,2,1],v['b'][:,1,1]).mean(),'hands',[[round(float(x),2) for x in np.r_[A['H'+k].min(0),A['H'+k].max(0)]] for k in'01'])
# --- in the air. The game throws the body along its own path, so here the hips only keep the height that puts the feet on the ground at both ends
def air(name,f,a,b,N):
    v=yaw_off(pick(take(f,a,b),np.linspace(0,b-a,N+1)));hip=np.zeros((N+1,3));F=legs(v,hip);hip[:,1]=-np.linspace(F['low'][0],F['low'][-1],N+1);save(name,v,hip,legs(v,hip))
    return v,hip
v,hip=air('leap','49_04',160,214,20);m=mirror(v);save('leap_b',m,hip,legs(m,hip))
air('hop','13_41',179,250,20)
# --- the long fall: the spread arms and treading legs of a jump from a ledge, then the same mirrored, round and round
v=yaw_off(take('82_03',1406,1466));N=36;u=np.arange(N+1)/N;S=60;half=lambda q:pick(v,np.clip(q,0,1)*S)
A_,B_=half(((u+.1)%1)/.6),mirror(half(((u-.4)%1)/.6));k=lambda q:np.clip(q,0,1)
ph=(u+.1)%1;w=k(ph/.1);w=np.where(ph<.5,1-k(ph/.1),k((ph-.5)/.1));w=w*w*(3-2*w);v2=mix(A_,B_,w)
for q in v2:                                   # soften round the loop
    x=v2[q][:-1];x=np.concatenate([x,x,x]);v2[q]=soft(x,1.6)[N:2*N+1]
v2=tidy(v2);save('fall',v2,np.zeros((N+1,3)),legs(v2,np.zeros((N+1,3))),loop=1)
# --- landings: both feet planted, knees and hips fold as recorded, then stand up
def land(name,f,a,b,N,deep,wide):
    v=yaw_off(pick(take(f,a,b),(b-a)*np.linspace(0,1,N+1)));F=legs(v,np.zeros((N+1,3)));y=v['y']-v['y'].max();hip=np.zeros((N+1,3));t=np.linspace(0,1,N+1)
    hip[:,1]=y*deep;mid=(F['F0']+F['F1'])/2;hip[:,2]=-soft(mid[:,2:3],1.5)[:,0]*np.clip(-hip[:,1]/.12,0,1)*.8
    for k,s in(('0',-1),('1',1)):
        z=(F['F'+k]-mid)[:,2][:max(3,N//3)].mean();F['F'+k][:]=J['F'+k]+[s*wide,0,np.clip(z,-.16,.16)];F['R'+k]=np.array([rx(0)]*(N+1))
        kn=HIP+hip+E(v['b'],J['L'+k]-HIP);F['K'+k]=(kn+F['F'+k])/2+[s*.12,0,.35]
    if deep<1:
        I=np.eye(3)
        for q in'bt':v[q]=ortho(v[q]*(.35+.65*deep)+I*(1-(.35+.65*deep)))
    save(name,v,hip,F)
land('hop_land','13_41',250,336,16,.55,.0)
land('land','82_04',303,440,24,.8,.03)
land('land_hard','82_04',303,474,42,1.05,.05)
# --- the climb. A real climber goes right hand, left foot, left hand, right foot, and lets the hips swing from side to side. The body comes from
# the recording, evened out left and right. The reach is made longer for a cliff, and in the game each hand and foot finds its own hold on the rock
a,b,ha=287,522,425;N=40;c=take('13_34',a,b,6);u=np.arange(N+1)/N;w=np.where(u<.5,u*2*(ha-a),(ha-a)+(u-.5)*2*(b-ha));v=yaw_off(pick(c,w))
rise=np.interp(w,[0,b-a],[c['y'][0],c['y'][-1]]);bob=v['y']-rise;M=N
def ev(x,mir):
    y=x[:-1]-np.linspace(0,1,M+1)[:-1].reshape(-1,*[1]*(x.ndim-1))*(x[-1]-x[0]);h=np.roll(y,-M//2,0);y=(y+mir(h))/2;y=soft(np.concatenate([y,y,y]),1.8)[M:2*M+1];return y
for q in'bt':v[q]=ortho(ev(v[q],lambda m:MIR@m@MIR))
bob=ev(bob,lambda x:x);bob-=bob.mean()
# hips and chest swing a little wider than on a ladder, and lean in to the wall
def wider(R,g,pit):
    q=q_of(R);m=m_of(q);ax=np.stack([np.arctan2(m[:,2,1],m[:,1,1]),np.arctan2(m[:,0,2],m[:,2,2]),np.arctan2(m[:,1,0],m[:,1,1])],1);ax[:,0]=(ax[:,0]-ax[:,0].mean())+pit;ax[:,1]=(ax[:,1]-ax[:,1].mean())*g;ax[:,2]=(ax[:,2]-ax[:,2].mean())*g
    print('   sway',np.ptp(ax,axis=0).round(2));o=[]
    for x,y,z_ in ax:
        cy,sy,cz,sz=np.cos(y),np.sin(y),np.cos(z_),np.sin(z_);o.append(np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@rx(x)@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]))
    return np.array(o)
v['b']=wider(v['b'],1.5,.10);v['t']=wider(v['t'],1.5,.04);v['h']=np.array([rx(-.3)]*(N+1))@v['t']
ph=u[:,None];hip=np.zeros((N+1,3));hip[:,1]=bob*1.2;hip[:,0]=.045*np.sin(2*np.pi*(u-.62))
STRIDE=.98;ST=dict(H0=(.76,.24),F1=(.01,.30),H1=(.26,.24),F0=(.51,.30));MID=dict(H0=(-.25,1.56),H1=(.25,1.56),F0=(-.21,.39),F1=(.21,.39));WALL=.33;F={}
F['low']=np.zeros(N+1)
for k,(s0,d) in ST.items():
    q=(u-s0)%1;tr=(1-d)*STRIDE/1.12;m=np.array(MID[k]);e=np.clip(q/d,0,1);e=e*e*(3-2*e);yy=np.where(q<d,m[1]-tr/2+tr*e,m[1]+tr/2-tr*np.clip((q-d)/(1-d),0,1));zz=WALL-(.05 if k[0]=='H' else .17)-.09*np.where(q<d,np.sin(np.pi*np.clip(q/d,0,1)),0);F[k]=np.stack([np.full(N+1,m[0]),yy,zz],1)
for k,s in(('0',-1),('1',1)):
    h=HIP+hip+E(v['b'],J['L'+k]-HIP);F['K'+k]=(h+F['F'+k])/2+[s*.4,.1,.2];F['R'+k]=np.array([rx(-.25)]*(N+1));
save('climb',v,hip,F,loop=1)
for k,s in(('0',-1),('1',1)):
    A=np.array(out['climb']['A'+k]);out['climb']['H'+k]=F['H'+k].round(5).tolist();out['climb']['E'+k]=((A+F['H'+k])/2+[s*.25,-.15,-.05]).round(5).tolist()
out['climb']['stride']=STRIDE;out['climb']['limbs']={k:[*ST[k],*MID[k]] for k in('H0','H1','F0','F1')}
json.dump(out,open(D+'/leaps.json','w'),separators=(',',':'))
