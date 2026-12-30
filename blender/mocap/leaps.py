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
def take(f,a,b,s=3,way=False,top=None):
    """frames a to b of a recording: limb directions, turns of the body, foot pitch and hip height, all facing ahead"""
    n,off,R,P=load(D+'/'+f+'.bvh');leg=L(off['LeftLeg'])+L(off['LeftFoot']);a0,b0=max(0,a-12),min(len(P['Hips']),b+13);w=slice(a0,b0)
    x=(P['LeftUpLeg'][w]-P['RightUpLeg'][w]).mean(0);x[1]=0;x/=L(x)
    if way:z=P['Hips'][b]-P['Hips'][a] if way is True else (P['LeftHand'][way]+P['RightHand'][way])/2-P['Hips'][way];z[1]=0;z/=L(z);x=np.cross([0,1,0],z)          # ahead is where the body travels
    Y=np.array([x,[0,1,0],np.cross(x,[0,1,0])]);cut=slice(a-a0,a-a0+b-a+1);v={}
    for k,S in(('0','Right'),('1','Left')):
        for o,p,q in(('L','UpLeg','Leg'),('N','Leg','Foot'),('A','Arm','ForeArm'),('E','ForeArm','Hand')):
            d=(P[S+q][w]-P[S+p][w])@Y.T;d=soft(d/L(d,axis=1)[:,None],s);v[o+k]=(d/L(d,axis=1)[:,None])[cut]
        d=(P[S+'ToeBase'][w]-P[S+'Foot'][w])@Y.T;r=off[S+'ToeBase'];sh=np.arctan2(-v['N'+k][:,2],-v['N'+k][:,1]);p=np.arctan2(-d[:,1],d[:,2])-np.arctan2(-r[1],r[2]);p=np.unwrap(p)[cut];p=(p-sh+np.pi)%(2*np.pi)-np.pi;v['P'+k]=soft(np.clip(p,-.42,.7)[:,None],s+2)[:,0]+sh
        if top:          # a turned stance: which way the toes point, and how much the foot tips along that way
            e=soft(d,s+1);v['Y'+k]=np.unwrap(np.arctan2(e[:,0],e[:,2]))[cut];p=(np.arctan2(-e[:,1],np.hypot(e[:,0],e[:,2]))-np.arctan2(-r[1],np.hypot(r[0],r[2])))[cut];v['P'+k]=np.sign(p)*np.maximum(0,np.abs(p)-.12)
    for k,j in(('b','Hips'),('t','Spine1'),('h','Head')):v[k]=ortho(soft(Y@R[j][w]@Y.T@Y if False else Y@R[j][w],s))[cut]
    v['y']=soft(P['Hips'][w][:,1:2]/leg*LEG,s)[cut][:,0];q=((P['Hips'][w]-P['Hips'][a])@Y.T)/leg*LEG;v['z']=soft(q[:,2:3],s)[cut][:,0];v['x']=soft(q[:,:1],s)[cut][:,0]
    if top:d=soft((P[top+'Hand'][w]-P[{'Left':'Right','Right':'Left'}[top]+'Hand'][w])@Y.T,s+2);v['S']=(d/L(d,axis=1)[:,None])[cut]          # along the weapon, from the lower hand to the upper one
    return v
def mirror(v):
    o={k:v[k]*(-1 if k=='x' else 1) for k in'yzx' if k in v}
    if 'S' in v:o['S']=v['S']*X
    for k in v:
        if k[-1] in'01' and len(k)==2:j=k[0]+'10'[int(k[1])];o[k]=v[j]*(X if v[j].ndim==2 else -1 if k[0]=='Y' else 1)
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
        if k[0]in'LNAES':o[k]=o[k]/L(o[k],axis=1)[:,None]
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
        h=HIP+hip+E(v['b'],J['L'+k]-HIP);kn=h+v['L'+k]*L(J['N'+k]-J['L'+k]);F['K'+k]=kn;F['F'+k]=kn+v['N'+k]*L(J['F'+k]-J['N'+k]);y=v['Y'+k] if 'Y'+k in v else np.full(len(hip),.13*(1 if k=='1' else -1));F['R'+k]=np.array([np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])@rx(x) for a,x in zip(y,v['P'+k])])
    F['low']=np.minimum.reduce([(F['F'+k]+E(F['R'+k],t))[:,1] for k in'01' for t in(HEEL,TOE)]);return F
out={}
def save(name,v,hip,F,**more):
    A={}
    for k in'01':
        wa=HIP+hip+E(v['b'],WAIST-HIP);sh=wa+E(v['t'],J['A'+k]-WAIST);el=sh+v['A'+k]*L(J['E'+k]-J['A'+k]);A['A'+k]=sh;A['E'+k]=el;A['H'+k]=el+v['E'+k]*L(J['H'+k]-J['E'+k])
    # the head looks ahead, only partly following the recording
    h=np.array([m_of(q[None])[0] for q in q_of(v['h'])]);p=np.arctan2(h[:,2,1],h[:,1,1]);h=v['h'] if more.get('tuck') else np.array([rx(-.65*x) for x in p])@h
    rel=lambda a,b:np.einsum('nji,njk->nik',a,b);z=lambda x:np.round(x,5).tolist();n=len(hip)-(0 if not more.get('loop') else 1)
    out[name]=dict(n=len(hip)-1,**more,hips=z(hip),b=z(q_of(v['b'])),t=z(q_of(rel(v['b'],v['t']))),h=z(q_of(rel(v['t'],h))),bw=z(v['b']),tw=z(v['t']),**{k:z(F[k]) for k in('K0','K1','F0','F1')},**{'R'+k:z(q_of(F['R'+k])) for k in'01'},**{k:z(A[k]) for k in A})
    print(name,'frames',len(hip)-1,'hips %.2f..%.2f'%(hip[:,1].min(),hip[:,1].max()),'soles %.2f %.2f'%(F['low'][0],F['low'][-1]),'lean %.2f'%np.arctan2(v['b'][:,2,1],v['b'][:,1,1]).mean(),'hands',[[round(float(x),2) for x in np.r_[A['H'+k].min(0),A['H'+k].max(0)]] for k in'01'])
# --- in the air. The game throws the body along its own path, so here the hips only keep the height that puts the feet on the ground at both ends
def air(name,f,a,b,N):
    v=yaw_off(pick(take(f,a,b),np.linspace(0,b-a,N+1)));hip=np.zeros((N+1,3));F=legs(v,hip);hip[:,1]=-np.linspace(F['low'][0],F['low'][-1],N+1);save(name,v,hip,legs(v,hip))
    return v,hip
v,hip=air('leap','49_04',160,214,20);m=mirror(v);save('leap_b',m,hip,legs(m,hip))
air('hop','13_41',179,250,20)
# the men's running jump: a man of the action recordings runs and leaps (Run Jump Stop Run)
v,hip=air('leap_m','127_21',77,128,20);m=mirror(v);save('leap_b_m',m,hip,legs(m,hip))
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
# --- the roll: a man runs, dives over his arm and shoulder, comes up on one foot and runs on. Turned to where he travels, not to where he looks
N=38;a,b=60,214;v=pick(take('128_11',a,b,2.5,True),np.linspace(0,b-a,N+1));go=v['z']-v['z'][0]
hip=np.zeros((N+1,3))
def lowest():
    # the lowest part of the body, with the thickness of each part
    F=legs(v,hip);wa=HIP+hip+E(v['b'],WAIST-HIP);pts=[(F['K'+k],.07) for k in'01']+[(F['F'+k]+E(F['R'+k],t),0) for k in'01' for t in(HEEL,TOE)]
    pts+=[(HIP+hip+E(v['b'],np.array(o)),r) for o,r in(((0,.02,-.06),.12),((.1,-.02,-.05),.1),((-.1,-.02,-.05),.1))]+[(wa+E(v['t'],np.array(o)),r) for o,r in(((0,.12,-.06),.12),((0,.3,-.07),.11))]
    ne=wa+E(v['t'],np.array([0,.42,0]));pts.append((ne+E(v['h'],np.array([0,.13,.02])),.13))
    for k in'01':
        sh=wa+E(v['t'],J['A'+k]-WAIST);el=sh+v['A'+k]*L(J['E'+k]-J['A'+k]);ha=el+v['E'+k]*L(J['H'+k]-J['E'+k]);pts+=[(sh,.08),(el,.05),(ha,.05)]
    return np.min([p[:,1]-r for p,r in pts],0)
low=lowest();hip[:,1]=-low;hip[:,1]=soft(hip[:,1:2],.8)[:,0];hip[:,1]+=np.maximum(0,-lowest());print('roll rests on the ground within',lowest().round(3).max(),'travels %.2f'%(go[-1]*1.12))
save('roll',v,hip,legs(v,hip),tuck=1);out['roll']['go']=(go*1.12).round(4).tolist()
# --- standing still in a crouch: the same person as in the crouched walk, waiting. Played there and back, slowly
N=96;c=take('136_10',20,180,8);v=yaw_off(pick(c,80-75*np.cos(2*np.pi*np.arange(N+1)/N)));F=legs(v,np.zeros((N+1,3)));hip=np.zeros((N+1,3));hip[:,1]=-F['low'].mean()+(v['y']-v['y'].mean());F=legs(v,hip)
# the person stands with the feet side by side, which looks like sitting. So: left foot ahead, right foot behind on its toes, the back leaning ahead, eyes up, arms hanging loose
def ry(a):return np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
def pitch_to(R,p):
    q=np.arctan2(R[:,2,1],R[:,1,1]);return np.array([rx(p-q.mean())@m for m in R])
v['b']=pitch_to(v['b'],.48);v['t']=pitch_to(v['t'],.86);v['h']=pitch_to(v['h'],.02);b=np.sin(2*np.pi*np.arange(N+1)/N)[:,None]
for k,s,z,y,p in(('0',-1,-.29,.17,.56),('1',1,.2,.1078,0)):
    F['F'+k]=np.array([[s*.15,y,z]]*(N+1));F['R'+k]=np.array([ry(s*.22)@rx(p)]*(N+1));T=[s*.3,0,1];F['K'+k]=(HIP+hip+E(v['b'],J['L'+k]-HIP)+F['F'+k])/2+np.array(T)*.3
    v['A'+k]=np.array([s*.2,-.95,.02])+b*[0,0,.015];v['E'+k]=np.array([s*.2,-.9,.42])+b*[0,0,.02]
    for q in'AE':v[q+k]=v[q+k]/L(v[q+k],axis=1)[:,None]
hip[:,1]-=.07;hip[:,2]=-.02;save('crouch',v,hip,F,loop=1);out['crouch'].update({'T'+k:[[s*.3,0,.95]]*(N+1) for k,s in(('0',-1),('1',1))})
# --- the staff attacks: real swings with a long two-handed weapon. The mage's left hand is the upper one, like the swordsman's; the batter and the
# wood chopper hold it the other way, so they are mirrored. name: recording, first frame, hit, last frame, frames in the game, hit in the game, upper hand, how much lower and how far the feet are set apart, front and back, than recorded
for name,(f,a,h_,b,N,g_,top,deep,step) in dict(attack1=('02_07',1704,1750,1790,17,7,'Left',.05,.16),attack2=('02_07',1790,1856,1898,18,8,'Left',.02,.07),attack3=('124_07',304,343,384,22,9,'Right',.03,0),attack4=('79_01',296,347,374,27,13,'Right',.1,.21)).items():
    t=np.arange(N+1.);i=np.interp(t,[0,g_,N],[0,h_-a,b-a]);i=soft(i[:,None],1.1)[:,0];i=np.clip(i+(1-t/N)*(0-i[0])+t/N*((b-a)-i[-1]),0,b-a)
    v=take(f,a,b,3,h_,top);v=mirror(v) if top=='Right' else v;v=pick(v,i);hip=np.zeros((N+1,3))
    for c,k in((0,'x'),(2,'z')):hip[:,c]=np.clip(v[k]-v[k][g_],-.3,.3)
    F=legs(v,hip);hip[:,1]=soft(-F['low'][:,None],1.2)[:,0];F=legs(v,hip)
    for k in'01':F['F'+k][:,1]+=np.maximum(0,-np.min([(F['F'+k]+E(F['R'+k],q))[:,1] for q in(HEEL,TOE)],0))
    F['F1'][:,2]+=step;F['F0'][:,2]-=step;F['K1'][:,2]+=step/2;F['K0'][:,2]-=step/2
    e=np.interp(t,[0,g_-3,g_+1,N-4,N],[.5,.6,1,1,.6]);hip[:,1]-=deep*e
    # the line through two hands is only roughly the weapon, and a staff is longer. So the cuts are made flatter and carried on past the target, and the
    # chop, where the hands sit side by side on the axe, gets its own arc: back over the head, down, and onto the ground
    az=np.unwrap(np.arctan2(v['S'][:,0],v['S'][:,2]));el=np.arcsin(np.clip(v['S'][:,1],-1,1));q=np.clip((t-g_+4)/7,0,1);q=q*q*(3-2*q)
    if name=='attack1':az=az-.95*q;el=el-.42*q
    if name=='attack3':el=el*(.35+.3*q);az=az-2*np.pi*(az[g_]>np.pi)-.55*q
    if name=='attack4':az=0*t-.06;el=soft(np.radians(np.interp(t,[0,3,6,9,11,13,14.5,21,27],[55,85,118,132,92,5,-33,-31,-8]))[:,None],.7)[:,0]
    v['S']=np.stack([np.cos(el)*np.sin(az),np.sin(el),np.cos(el)*np.cos(az)],1)
    print('   ahead',np.degrees(az).round().astype(int).tolist(),'up',np.degrees(el).round().astype(int).tolist())
    I=np.eye(3);v['h']=ortho(v['h']*.45+I*.55)          # the eyes stay on the target
    save(name,v,hip,F,tuck=1);H1,E1=(np.array(out[name][k]) for k in('H1','E1'))
    if name=='attack4':          # the hands end further from the body, so that the staff does not run into it
        q=np.clip((t-10.5)/3.5,0,1);q=q*q*(3-2*q);H1=H1+np.outer(q,[.02,.07,.13]);out[name]['H1']=H1.round(5).tolist();out[name]['k']=(-.36+.12*q).round(3).tolist()
    # a wrist cannot lay a staff in line with the forearm: keep at least 40 degrees between them (a chop comes close to it for real)
    f=H1-E1;f/=L(f,axis=1)[:,None];d=v['S'];c=(d*f).sum(1);lim=np.cos(np.radians(40));sd=d-f*c[:,None];sd/=L(sd,axis=1)[:,None]+1e-9;w=(c>lim)&(name!='attack4');d[w]=(f*lim+sd*np.sqrt(1-lim*lim))[w];d=soft(d,.6);v['S']=d/L(d,axis=1)[:,None]
    out[name]['S']=v['S'].round(4).tolist();out[name]['hit']=[g_]
    for k in'01':out[name]['T'+k]=np.stack([np.sin(v['Y'+k]),0*t,np.cos(v['Y'+k])],1).round(4).tolist()
    print('   feet',[np.array(out[name]['F'+k])[g_].round(2).tolist() for k in'01'],'toes',[np.degrees(v['Y'+k]).round().astype(int)[::4].tolist() for k in'01'])
    print('   weapon at the hit',v['S'][g_].round(2),'hand',np.array(out[name]['H1'])[g_].round(2),'turn of the chest',np.degrees(np.arctan2(v['t'][:,0,2],v['t'][:,2,2])).round()[::4])
json.dump(out,open(D+'/leaps.json','w'),separators=(',',':'))
