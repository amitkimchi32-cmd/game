# The key poses of the dwarf's moves. tools/dorn_moves.py runs this file
_n=lambda f:np.arange(f+1,dtype=float)
# ---------- moves from key poses
BASE=dict(hip=(0,-.02,0),b=(0,0,0),t=(0,0,0),h=(0,0,0),F0=(-.145,0,.03,-.22,0),F1=(.145,0,-.03,.28,0),a=(.315,.60,.08),u=(.10,-.42,.9),r=(-.30,.68,.06),k=(0,0),two=0,fist=.55,lie=0,sl=0)          # F: x, height, z, toes out, heel up; r: right wrist; k: how far the knees point out
def keys(name,end,ks,loop=0,over=None,**o):
    """ks: (frame, what changes against the key before, a dict). Turns are (lean ahead, turn left, lean) seen from outside"""
    t=[];P=[];c=dict(BASE)
    for f,d in ks:c={**c,**d};t.append(f);P.append(c)
    if loop and t[-1]<end:t.append(end);P.append(P[0])
    x=_n(end);g=lambda k,kind='a':curve(t,[p[k] for p in P],x,loop,kind);F=[];Rf=[];kn=[];con=[];k_=g('k')
    b,h,q=g('b'),g('t'),g('h');Rb=eu(*b.T)
    for i in(0,1):
        w=g('F%d'%i,'p');on=np.zeros(len(x));y=w[:,3];p=w[:,4];R=eu(p,y,0*p);piv=np.where((p>0)[:,None],BALL,HEEL)          # the foot turns over its ball or its heel
        fl=np.stack([w[:,0],w[:,1]+ANK,w[:,2]],1);F.append(fl+mv(rot(Y,y),piv)-mv(R,piv));Rf.append(R);kn.append(mv(rot(Y,y*.8+(1 if i else -1)*k_[:,i]),np.broadcast_to(Z+0*X,(len(x),3)))+[0,.0,0])
        sp=np.linalg.norm(np.gradient(w[:,[0,2]],axis=0),axis=1)*30+np.abs(np.gradient(y))*3;con.append(((sp<.12)&(w[:,1]<.004)).astype(float))
    lie=g('lie','p').reshape(-1);con=np.array(con)*(lie<.3)
    Rt=eu(*h.T);Rh=eu(*q.T);at,u=g('a'),g('u');sl=g('sl','p').reshape(-1,1)
    if over:Rt,Rh,at,u=over(x,g('hip'),Rb,Rt,Rh,at,u,sl)
    two=np.clip(g('two','p').reshape(-1),0,1);r=g('r')
    if name not in('down','lie','up'):at,r,o_=outside(at,nz(u),sl,Rb,Rt,Rh,g('hip'),r,two);print('%-9s moved out of coat and head by up to %.1f cm'%(name,o_*100))
    # lying down, a knee may point anywhere: seen from the hips
    for i in(0,1):kn[i]=kn[i]*(1-lie)[:,None]+mv(Rb,kn[i])*lie[:,None]
    right=(r,np.clip(two,0,1)) if max(p['two'] for p in P)>0 else r
    bake(name,g('hip'),Rb,Rt,Rh,F,Rf,kn,(at,u),right,np.maximum(np.clip(g('fist','p').reshape(-1),0,1),sm(.6,1,two)),con,lie,loop,slide=sl,**o)
K=dict
# standing: he shifts from one leg to the other, breathes deep, looks about. The axe hangs low at his side
br=lambda p:.5-.5*np.cos(p)
ks=[]
for f in range(0,180,15):
    p=f/180*2*np.pi;s=np.sin(p);w=np.tanh(1.8*s);q=np.sin(4*p);ks.append((f,K(hip=(.030*w,-.022-.006*abs(w)+.002*q,.004),b=(0,.05*w,-.030*w),t=(.015+.018*q,-.03*w,.022*w),h=(.02,.28*np.sin(p+2.2)*(.55+.45*np.sin(2*p)),-.02*w),F0=(-.145,0,.035,-.25,0),F1=(.145,0,-.035,.30,0),a=(.320+.018*w,.612+.004*q,.075),u=(.10,-.42+.03*s,.9),r=(-.300+.02*w,.690+.005*q,.065),fist=.45)))
keys('idle',180,ks,1,fps=30,out_fps=10)
# the same, with the right thumb behind the belt, chest out: pleased with himself
ks=[]
for f in range(0,180,15):
    p=f/180*2*np.pi;s=np.sin(p);w=np.tanh(1.6*s);q=np.sin(4*p);ks.append((f,K(hip=(-.026+.016*w,-.024+.002*q,.012),b=(-.03,-.06+.03*w,.030),t=(-.055+.020*q,-.03+.05*w,-.018),h=(-.02+.03*np.sin(2*p),.22*np.sin(p+.7),.02),F0=(-.140,0,.0,-.30,0),F1=(.165,0,.045,.42,0),a=(.330,.618+.004*q,.07),u=(.12,-.40,.9),r=(-.205,.785+.004*q,.165),fist=.8)))
keys('belt',180,ks,1,fps=30,out_fps=10,hintR=np.tile([-1.,.05,-.45],(181,1)))
# on guard: knees bent, both hands on the axe, the head of the axe up by his left shoulder
ks=[]
for f in range(0,60,10):
    p=f/60*2*np.pi;s=np.sin(p);ks.append((f,K(hip=(.008*s,-.075+.008*np.cos(2*p),.0),b=(.10,.30,0),t=(.16+.012*s,.20,0),h=(.03,.02,0),F0=(-.155,0,.13,-.10,0),F1=(.165,0,-.13,.65,0),a=(.049,.815+.006*s,.411),u=(.40,.70,.59),two=1,sl=.09,k=(.12,.10))))
GUARD=ks[0][1]
keys('guard',60,ks,1,fps=30,out_fps=15)
# ---------- walking, jogging, sprinting. Hips, back, head and the free arm swing like the mage's (recordings of real people), made smaller.
# The feet are laid out anew for his short legs: a foot on the ground travels back exactly as fast as the ground, over the heel first and over the ball at the end
def go(name,src,N,S,duty,wide,strike_,push,lift,sway,carry,low=0.,lean=0.,arm_=.8,tuck=0.,bounce=1.):
    """S: ground covered by one loop (two steps); duty: part of the loop a foot is on the ground"""
    q=HERO[src];fr=np.array(q['f'],float);m=q['n'];x=_n(N)*m/N;i=np.minimum(x.astype(int),m-1);f=(x-i)[:,None];a,b_=fr[i],fr[i+1]
    def Qh(j):
        u,v=a[:,j*4:j*4+4],b_[:,j*4:j*4+4];v=v*np.where((u*v).sum(1,keepdims=True)<0,-1,1);return mat(nz(u+(v-u)*f))
    hj={k:np.array(v,float) for k,v in json.load(open(R0+'hero.json'))['bones'].items()};Rb=Qh(0);Rt=Rb@Qh(1);Rh=Rt@Qh(2);A=Qh(9);E=A@Qh(11);w=mv(A,hj['E0']-hj['A0'])+mv(E,hj['H0']-hj['E0'])          # the right wrist from the shoulder, in the chest's space
    hp=(a+(b_-a)*f)[:,64:67];hp=mv(Rb,np.array([0,hj['L0'][1],0]))+hp-[0,hj['L0'][1],0];hp=hp*.645;hp[:,1]=hp[:,1].mean()*.6-low+(hp[:,1]-hp[:,1].mean())*bounce;hp[:,0]*=sway;hp[:,2]-=hp[:,2].mean()
    ln=rot(X,np.full(N+1,lean));Rt=ln@Rt;Rh=rot(X,np.full(N+1,lean*.3))@Rh;hp[:,2]+=.0
    ph=_n(N)/N;F=[];Rf=[];con=[];kn=[];s_=S/S12
    for k in(0,1):
        p=(ph+(0 if k==0 else .5))%1;yaw=(-1 if k==0 else 1)*.17;x0=(-1 if k==0 else 1)*wide;Ry=rot(Y,np.full(N+1,yaw))
        def ground(u):          # u: time since landing, in loops
            t=u/duty;pit=np.where(t<.18,-strike_*(1-sm(0,.18,t)),push*sm(.55,1.,t)**1.3);R=rot(Y,np.full(len(u),yaw))@rot(X,pit);pv=np.where((pit>0)[:,None],BALL,HEEL);flat=np.stack([0*u+x0,0*u+ANK,s_*duty*(.5-t)+tuck],1);return flat+mv(rot(Y,np.full(len(u),yaw)),pv)-mv(R,pv),pit
        P,pit=ground(p);sw=p>=duty;t=(p-duty)/(1-duty);h=.002
        e0,p0=ground(np.array([duty]));e1,p1=ground(np.array([0.]));v0=(ground(np.array([duty]))[0]-ground(np.array([duty-h]))[0])/h*(1-duty);v1=(ground(np.array([h]))[0]-ground(np.array([0.]))[0])/h*(1-duty)
        t2=t[:,None];H0=2*t2**3-3*t2**2+1;H1=t2**3-2*t2**2+t2;H2=-2*t2**3+3*t2**2;H3=t2**3-t2**2;s=H0*e0+H1*v0+H2*e1+H3*v1;s[:,1]=e0[0,1]*(1-sm(0,.8,t))+e1[0,1]*sm(.2,1,t)*1.+lift*np.sin(np.pi*np.clip(t,0,1)**.85)**1.4+0*t;s[:,1]=np.maximum(s[:,1],ANK*.96)
        ps=p0[0]*(1-sm(.05,.75,t))+p1[0]*sm(.45,1,t)+.5*lift/.2*np.sin(np.pi*np.clip(t/.7,0,1))**2*.6
        P=np.where(sw[:,None],s,P);pit=np.where(sw,ps,pit);F.append(P);Rf.append(Ry@rot(X,pit));con.append((~sw).astype(float));kn.append(np.tile([x0*.9,0,1.],(N+1,1)))
    b0=HIP+hp-mv(Rb,HIP);sh0=b0+mv(Rb,O['torso'])+mv(Rt,O['A0']);r=sh0+mv(Rt,w*[1,1,1]*arm_);r[:,0]=np.minimum(r[:,0],-.262)
    c=2*np.pi*ph;at,u=carry(c,hp);bake(name,hp,Rb,Rt,Rh,F,Rf,kn,(at,u),r,np.full(N+1,.75 if name!='walk' else .5),np.array(con),np.zeros(N+1),1,stride=S,fps=N*1.25,slack=.42)
C_,S_=np.cos,np.sin
go('walk','walk',40,.96,.62,.105,.30,.75,.055,1.3,lambda c,h:(np.stack([.325+.008*S_(c),.612+.6*h[:,1]+.02+.008*C_(c),.075+.075*C_(c-.15)],1),np.stack([0*c+.10,-.34-.10*C_(c-.15),0*c+.95],1)),low=.012)
go('jog','jog',40,1.62,.38,.090,.10,.85,.12,1.2,lambda c,h:(np.stack([.335+.008*S_(c),.70+.7*h[:,1]+.014*C_(2*c),.125+.085*C_(c-.1)],1),np.stack([0*c+.06,-.12-.10*C_(c-.1),0*c+1],1)),low=.03,lean=.06,tuck=-.02)
go('sprint','run',40,2.70,.25,.080,.02,.95,.20,1.1,lambda c,h:(np.stack([.335+.01*S_(c),.725+.7*h[:,1]+.02*C_(2*c),.13+.12*C_(c-.1)],1),np.stack([0*c+.05,-.05-.12*C_(c-.1),0*c+1],1)),low=.03,lean=.05,tuck=-.05,bounce=1.2)
# turning on the spot: small steps, one foot after the other. The game turns him; his head and chest lead (dornMove adds that)
ks=[]
for f,(l0,l1,w) in((0,(0,0,-1)),(4,(0,.045,-1.2)),(9,(0,0,-.2)),(12,(0,0,1)),(16,(.045,0,1.2)),(21,(0,0,.2))):
    ks.append((f,K(hip=(.026*-w*-1*-1,-.03-.006*(l0+l1>0),.004),b=(.02,0,.03*w),t=(.04,0,-.02*w),h=(.02,0,0),F0=(-.135,l0,.01,-.20,.25 if l0 else 0),F1=(.135,l1,-.01,.22,.25 if l1 else 0),a=(.325,.618+.01*w,.09),u=(.10,-.36,.93),r=(-.300,.69,.07),fist=.5)))
keys('turn',24,ks,1,fps=30)
# ---------- the axe
# The three strikes are a recording of a real man chopping wood with all his strength (Carnegie Mellon University, mocap.cs.cmu.edu, 80_71): he cuts from over his left shoulder, then from over his right.
# Chest, head and the way of both hands are his. Hips, steps and the depth of the knees are laid out here: he stood still, a fighter steps into every blow and drops his weight.
# As with a real axe the upper hand slides: up towards the head while he lifts, down to the other hand while it falls.
import sys;sys.path.insert(0,R0+'../blender/mocap')
from bvh import load as _load
def _clip():
    n,off,R,P=_load(R0+'../blender/mocap/80_71.bvh');c=lambda q:q@Yq.T;x=P['LeftUpLeg'][500:980]-P['RightUpLeg'][500:980];x=x.mean(0);x[1]=0;x=x/np.linalg.norm(x);Yq=np.array([x,[0,1,0],np.cross(x,[0,1,0])])
    k=np.exp(-.5*(np.arange(-9,10)/3.)**2);k/=k.sum();soft=lambda v:np.stack([np.convolve(np.pad(q,9,'edge'),k,'valid') for q in np.asarray(v,float).reshape(len(v),-1).T],-1).reshape(np.shape(v))
    def ang(R):R=Yq@soft(R);return np.stack([np.arcsin(np.clip(-R[:,1,2],-1,1)),np.arctan2(R[:,0,2],R[:,2,2]),np.arctan2(R[:,1,0],R[:,1,1])],1)
    arm_=sum(np.linalg.norm(off[q]) for q in('LeftForeArm','LeftHand'));hands=soft(c((P['LeftHand']+P['RightHand'])/2-(P['LeftArm']+P['RightArm'])/2))/arm_
    return ang(R['Spine1']),ang(R['Head']),hands
CT,CH,CC=_clip();REACH=np.linalg.norm(O['E1'])+np.linalg.norm(O['H1'])
def cut(warp,w,us,more=1.,side=0.,ahead=.05,push=(),arm_=1.):
    """warp: (frame here, frame of the recording); w: how much of the recording counts, (frame, 0 to 1); us: which way the handle points, (frame, x, y, z);
    more: how much further the chest goes; side: tips the plane of the cut over (a cut across instead of down); push: the hands go somewhere else than his (frame, x, y, z)"""
    def over(x,hip,Rb,Rt,Rh,at,u,sl):
        t=PchipInterpolator(*np.array(warp,float).T)(np.clip(x,warp[0][0],warp[-1][0]));k=PchipInterpolator(*np.array(w,float).T)(np.clip(x,w[0][0],w[-1][0]))[:,None]
        ip=lambda v:np.stack([np.interp(t,np.arange(len(v)),q) for q in v.T],1);a=ip(CT)-CT[500:980].mean(0)*[.35,1,1];h=ip(CH)-CH[500:980].mean(0)*[.6,1,1];c=ip(CC)
        base=mat(quat(Rb));mix=lambda A,B:mat(nz((lambda p,q:p+(q*np.where((p*q).sum(-1,keepdims=True)<0,-1,1)-p)*k)(quat(A),quat(B))))
        ya=np.arctan2(base[:,0,2],base[:,2,2]);Rt2=eu(a[:,0]*more,a[:,1]*more+ya*.6,a[:,2]*more);Rh2=eu(h[:,0]*.5+.05,h[:,1]*.4,h[:,2]*.4);Rt=mix(Rt,Rt2);Rh=mix(Rh,Rh2)
        uk=np.array(us,float);v=nz(Akima1DInterpolator(uk[:,0],nz(uk[:,1:]),axis=0)(np.clip(x,uk[0,0],uk[-1,0])));uu=nz(u*(1-k)+v*k)
        if side:Z_=rot(Z,np.full(len(x),side)*k[:,0]);c=mv(Z_,c)
        b=HIP+hip-mv(Rb,HIP);m=b+mv(Rb,O['torso'])+mv(Rt,(O['A0']+O['A1'])/2);p=m+c*REACH*arm_+[0,0,ahead]+(PchipInterpolator(np.array(push)[:,0],np.array(push)[:,1:],axis=0)(np.clip(x,push[0][0],push[-1][0])) if len(push) else 0)
        return Rt,Rh,at*(1-k)+(p+uu*(.066+sl/2))*k,uu
    return over
G0=dict(GUARD)
# 1: from over his left shoulder, slanting down to his right. The left foot steps into it
keys('attack1',38,[(0,G0),
 (6,K(hip=(.02,-.10,-.06),b=(.02,.40,.03),F0=(-.155,0,.13,-.10,0),F1=(.175,0,-.13,.65,0),sl=.15)),
 (10,K(hip=(.01,-.085,-.05),b=(-.02,.45,.04),F1=(.175,.03,-.08,.55,.25),sl=.16)),
 (13,K(hip=(.0,-.09,.02),b=(.06,.22,.02),F1=(.165,.03,.10,.35,-.1),sl=.09)),
 (16,K(hip=(.0,-.135,.07),b=(.16,.0,.0),F1=(.165,0,.21,.25,0),sl=.0)),
 (20,K(hip=(-.01,-.16,.08),b=(.20,-.14,-.02),sl=.0)),
 (26,K(hip=(-.01,-.125,.05),b=(.15,-.05,0),F0=(-.155,0,.13,-.10,0),F1=(.165,0,.21,.25,0),sl=.03)),
 (32,{**G0,'F1':(.165,.03,.0,.5,.2)}),(38,G0)],strike=[(11,20)],hit=(15.5,),slack=.6,stiff=4.,
 over=cut([(0,672),(6,690),(10,704),(13,721),(15.5,735),(18,746),(22,760),(38,770)],[(0,0),(6,.85),(9,1),(22,1),(33,0)],[(0,.40,.70,.59),(6,.30,.70,-.55),(10,.35,.25,-.90),(13,.22,.90,-.20),(15.5,-.05,.45,.88),(18,-.30,-.15,.92),(22,-.40,-.28,.85),(30,.1,.6,.7),(38,.40,.70,.59)],more=1.25))
# 2: the axe swings on round his back and comes from over his right shoulder, flat, across to his left: felling a tree. The right foot steps
keys('attack2',38,[(0,G0),
 (6,K(hip=(-.02,-.10,-.03),b=(.04,-.30,-.02),F0=(-.165,0,.13,-.20,0),F1=(.175,0,-.13,.65,0),sl=.12)),
 (11,K(hip=(-.02,-.10,-.04),b=(.03,-.50,-.03),F0=(-.165,.03,.13,-.2,.1),sl=.12)),
 (14,K(hip=(.0,-.12,.02),b=(.08,-.15,-.01),F0=(-.165,.02,.22,-.12,-.1),sl=.07)),
 (16.5,K(hip=(.02,-.15,.06),b=(.11,.20,.02),F0=(-.165,0,.27,-.10,0),sl=.0)),
 (20,K(hip=(.04,-.155,.07),b=(.11,.50,.04),sl=.0)),
 (27,K(hip=(.02,-.125,.05),b=(.10,.45,0),F0=(-.165,0,.27,-.10,0),sl=.05)),
 (33,{**G0,'F0':(-.155,.02,.17,-.1,.1)}),(38,G0)],strike=[(10,19)],hit=(16.5,),slack=.6,stiff=4.,
 over=cut([(0,775),(6,797),(11,822),(14,838),(16.5,848),(19,853),(23,858),(38,872)],[(0,0),(6,.85),(9,1),(23,1),(34,0)],[(0,.40,.70,.59),(6,-.30,.90,-.10),(11,-.60,.50,-.62),(14,-.88,.40,.25),(16.5,-.30,.15,.93),(19,.10,.05,.98),(23,.28,.25,.90),(30,.38,.60,.68),(38,.40,.70,.59)],more=1.2,side=.25,
  push=[(9,0,-.02,0),(14,-.02,-.04,.02),(16.5,.05,.08,.03),(19,.11,.13,.01),(23,.16,.14,.0),(29,.10,.10,0),(36,0,0,0)]))
# 3: both feet dug in, the axe high behind his head, then straight down with everything he has. The slowest and the hardest
keys('attack3',48,[(0,G0),
 (8,K(hip=(.01,-.13,-.05),b=(.06,.20,.02),F0=(-.165,0,.13,-.15,0),F1=(.175,0,-.13,.65,0),sl=.13)),
 (15,K(hip=(.0,-.045,-.05),b=(-.06,.18,.02),F1=(.175,0,-.13,.6,.30),sl=.15)),
 (19,K(hip=(.0,-.015,-.02),b=(-.10,.12,.01),F1=(.175,.0,-.13,.6,.40),sl=.13)),
 (22,K(hip=(.0,-.05,.05),b=(.04,.06,.0),F1=(.175,.03,.06,.45,.1),sl=.07)),
 (24.5,K(hip=(.0,-.15,.09),b=(.18,.02,.0),F1=(.175,0,.19,.35,0),sl=.0)),
 (28,K(hip=(.0,-.215,.09),b=(.27,.0,.0),sl=.0)),
 (35,K(hip=(.0,-.19,.08),b=(.24,.02,0),F1=(.175,0,.19,.35,0),sl=.02)),
 (42,K(hip=(.0,-.10,.04),b=(.14,.18,0),F1=(.165,.03,.0,.5,.2),sl=.06)),
 (48,G0)],strike=[(18,29)],hit=(24.5,),slack=.6,stiff=4.,
 over=cut([(0,562),(8,585),(15,602),(19,609),(22,619),(24.5,630),(28,646),(35,652),(48,662)],[(0,0),(7,.8),(11,1),(35,1),(45,0)],[(0,.40,.70,.59),(8,.30,.80,-.30),(15,.10,.25,-.95),(19,.05,.10,-1),(22,.0,.85,-.45),(24.5,-.03,.70,.70),(28,-.04,-.10,1),(35,-.03,.0,1),(43,.3,.7,.5),(48,.40,.70,.59)],more=1.35))
# ---------- the taunt: axe up, chest out, two thumps on the chest with the fist
up_=K(hip=(.0,-.01,.02),b=(-.08,.05,0),t=(-.20,.02,-.02),h=(-.16,.05,0),F0=(-.175,0,.05,-.35,0),F1=(.175,0,-.02,.40,0),a=(.37,1.41,.05),u=(.12,.90,-.35),two=0,fist=1)
keys('taunt',84,[(0,G0),(8,K(hip=(0,-.09,0),b=(.08,.1,0),t=(.16,.05,0),h=(.1,0,0),F0=(-.165,0,.09,-.2,0),F1=(.17,0,-.08,.5,0),a=(.30,.86,.30),u=(.30,.80,.35),two=0,r=(-.28,.72,.18),fist=.8)),
 (13,{**up_,'hip':(0,-.05,0),'b':(0,.08,0),'t':(-.04,.03,0),'h':(-.02,0,0),'a':(.36,1.10,.27),'u':(.25,.95,-.05),'r':(-.30,.76,.15)}),(18,{**up_,'r':(-.33,.80,.12)}),(24,{**up_,'r':(-.34,.95,.22),'a':(.37,1.42,.05)}),(28,{**up_,'r':(-.135,.985,.165),'t':(-.15,.0,-.02)}),(33,{**up_,'r':(-.30,.98,.29)}),(37,{**up_,'r':(-.135,.985,.165),'t':(-.15,.0,-.02)}),(43,{**up_,'r':(-.34,.98,.20),'t':(-.24,.02,-.02),'h':(-.22,.0,0),'a':(.36,1.43,.04)}),
 (52,{**up_,'r':(-.42,1.02,.10),'t':(-.25,.04,-.02),'h':(-.20,.12,.03),'a':(.38,1.42,.07),'u':(.24,.90,-.30)}),(60,{**up_,'r':(-.42,1.0,.10),'t':(-.24,.0,.0),'h':(-.20,-.12,-.03),'a':(.36,1.42,.04),'u':(.02,.90,-.38)}),
 (67,{**up_,'hip':(0,-.05,0),'b':(0,.08,0),'t':(-.02,.03,0),'h':(-.02,0,0),'a':(.35,1.10,.28),'u':(.28,.95,-.05),'r':(-.28,.86,.22)}),(75,K(hip=(0,-.07,0),b=(.04,.15,0),t=(.06,.1,0),h=(.02,0,0),F0=(-.165,0,.09,-.2,0),F1=(.17,0,-.08,.5,0),a=(.24,.92,.34),u=(.42,.88,.10),r=(-.14,.80,.28),two=0)),(84,G0)],slack=.5)
# ---------- struck: thrown back and round, then he shakes it off
keys('hit',18,[(0,G0),(3,K(hip=(-.03,-.09,-.09),b=(-.12,.10,.05),t=(-.22,.08,.10),h=(-.16,-.40,.16),F0=(-.155,0,.13,-.10,0),F1=(.165,0,-.13,.65,0),a=(.00,.84,.26),u=(.42,.80,.40),two=1,sl=.05)),
 (6,K(hip=(-.02,-.11,-.08),b=(-.02,.12,.05),t=(-.02,.0,.08),h=(.12,-.22,.06),a=(.02,.80,.31),u=(.45,.82,.35),sl=.07)),(11,K(hip=(0,-.095,-.03),b=(.08,.22,.02),t=(.18,.06,.02),h=(.12,-.05,0),a=(.05,.81,.38),u=(.42,.75,.50),two=1,sl=.09)),(18,G0)],slack=.5)
# ---------- going down: the knees give way, he sits down hard and rolls onto his back
LY=K(hip=(0,-.455,-.30),b=(-1.50,.0,.0),t=(-1.42,0,0),h=(-1.12,.25,0),F0=(-.17,.0,.06,-.25,0),F1=(.20,.0,.235,.45,-1.15),a=(.50,.075,-.42),u=(.70,.02,-.70),two=0,r=(-.13,.265,-.42),fist=.6,lie=1)
SIT=K(hip=(0,-.44,-.22),b=(-.45,0,0),t=(-.20,0,0),h=(.1,0,0),F0=(-.17,0,.12,-.25,0),F1=(.19,0,.16,.40,0),a=(.44,.44,-.06),u=(.50,.65,.55),two=0,r=(-.33,.24,-.42),fist=.2,lie=.35)
keys('down',40,[(0,G0),(5,K(hip=(-.02,-.13,-.05),b=(-.06,.1,.05),t=(-.18,-.12,.08),h=(-.05,-.2,.08),F0=(-.155,0,.13,-.10,0),F1=(.165,0,-.13,.65,0),a=(.27,.76,.26),u=(.55,.8,.2),two=0,r=(-.30,.76,.22),lie=0)),
 (12,K(hip=(-.01,-.27,-.12),b=(.10,.04,.02),t=(.30,-.05,.04),h=(.35,-.05,.05),F1=(.18,0,.02,.5,.1),a=(.36,.54,.18),u=(.45,.6,.65),r=(-.14,.62,.24))),(20,{**SIT}),
 (27,{**LY,'hip':(0,-.445,-.28),'b':(-1.15,0,0),'t':(-1.10,0,0),'h':(-.70,.0,0),'a':(.51,.17,-.32),'u':(.85,.30,-.40),'r':(-.38,.22,-.50),'F1':(.19,0,.20,.42,-.4),'lie':.8}),
 (31,{**LY,'t':(-1.47,0,0),'h':(-1.35,.1,0),'r':(-.30,.22,-.50)}),(34,{**LY,'t':(-1.40,0,0),'h':(-1.05,.2,0),'r':(-.22,.26,-.46)}),(40,LY)],slack=.5)
# lying badly hurt: a hand on his belly, the chest rises, the head rolls, a knee sways
ks=[]
for f in range(0,150,10):
    p=f/150*2*np.pi;q=np.sin(3*p-1.);s=np.sin(p);g_=max(0,np.sin(p+.6))**6;ks.append((f,{**LY,'t':(-1.42+.030*q-.05*g_,.03*s,.02*s),'b':(-1.50,.02*s,.0),'h':(-1.12-.12*g_,.25*np.cos(p),.06*s),'k':(.16*s,.0),'r':(-.13+.01*s,.265+.012*q+.01*g_,-.42),'fist':.6+.3*g_}))
ks[0]=(0,ks[0][1]);LIE0=ks[0][1]
keys('lie',150,ks,1,fps=30,out_fps=10,slack=.5)
# getting up: he pushes himself up on the right hand, gathers his feet, and stands with the axe as a counterweight
keys('up',58,[(0,LIE0),(8,{**LY,'t':(-1.25,.1,0),'b':(-1.42,.05,0),'h':(-.75,.0,0),'r':(-.36,.16,-.42),'a':(.50,.12,-.40),'fist':.1}),(18,{**SIT,'b':(-.60,.0,0),'t':(-.36,-.12,0),'F1':(.19,0,.14,.4,0)}),
 (22,{**SIT,'b':(-.40,.0,0),'t':(-.10,-.12,0),'F1':(.19,0,.10,.4,.05),'a':(.46,.42,.02)}),(28,K(hip=(-.03,-.38,-.12),b=(.15,-.1,.0),t=(.42,-.18,.05),h=(.30,.05,0),F0=(-.17,0,.12,-.25,0),F1=(.18,.03,.02,.4,.3),a=(.42,.44,.16),u=(.35,.55,.75),two=0,r=(-.27,.36,.0),fist=.1,lie=0)),
 (36,K(hip=(-.02,-.25,.0),b=(.42,-.05,.0),t=(.75,-.08,.03),h=(.35,.02,0),F1=(.17,0,-.08,.45,.0),a=(.36,.47,.30),u=(.30,.35,.9),r=(-.24,.48,.22),fist=.6)),
 (46,K(hip=(0,-.10,.0),b=(.16,.12,0),t=(.28,.05,0),h=(.05,.0,0),F0=(-.17,0,.12,-.2,0),F1=(.165,0,-.12,.6,0),a=(.24,.70,.34),u=(.40,.55,.65),r=(-.16,.70,.30))),(58,G0)],slack=.5)
# ---------- practice at home: the same two cuts, slow and careful, then a look at the edge and a roll of the shoulders
def slow(over,f0,k):          # a cut played k times slower, beginning at frame f0
    return lambda x,*a:over((x-f0)/k,*a)
c1=slow(cut([(0,672),(6,690),(10,704),(13,721),(15.5,735),(18,746),(22,760),(38,770)],[(0,0),(6,.85),(9,1),(22,1),(33,0)],[(0,.40,.70,.59),(6,.30,.70,-.55),(10,.35,.25,-.90),(13,.22,.90,-.20),(15.5,-.05,.45,.88),(18,-.30,-.15,.92),(22,-.40,-.28,.85),(30,.1,.6,.7),(38,.40,.70,.59)]),4,2)
c2=slow(cut([(0,775),(6,797),(11,822),(14,838),(16.5,848),(19,853),(23,858),(38,872)],[(0,0),(6,.85),(9,1),(23,1),(34,0)],[(0,.40,.70,.59),(6,-.30,.90,-.10),(11,-.60,.50,-.62),(14,-.88,.40,.25),(16.5,-.30,.15,.93),(19,.10,.05,.98),(23,.28,.25,.90),(30,.38,.60,.68),(38,.40,.70,.59)],side=.25,push=[(9,0,-.02,0),(14,-.02,-.04,.02),(16.5,.05,.08,.03),(19,.11,.13,.01),(23,.16,.14,.0),(29,.10,.10,0),(36,0,0,0)]),76,2)
def practice(x,hip,Rb,Rt,Rh,at,u,sl):
    Rt,Rh,at,u=c1(x,hip,Rb,Rt,Rh,at,u,sl);return c2(x,hip,Rb,Rt,Rh,at,u,sl)
keys('practice',210,[(0,G0),(16,{**G0,'hip':(.02,-.09,-.04),'b':(.02,.35,.03),'sl':.15}),(26,{**G0,'hip':(.01,-.08,-.04),'b':(-.01,.40,.03),'sl':.15}),(35,{**G0,'hip':(.0,-.11,.05),'b':(.14,.0,0),'sl':.0}),(46,{**G0,'hip':(-.01,-.12,.05),'b':(.16,-.12,0),'sl':.0}),(60,{**G0,'sl':.05}),(74,G0),
 (88,{**G0,'hip':(-.02,-.09,-.03),'b':(.04,-.28,-.02),'sl':.12}),(98,{**G0,'hip':(-.02,-.09,-.03),'b':(.03,-.42,-.03),'sl':.12}),(109,{**G0,'hip':(.02,-.12,.04),'b':(.10,.18,.02),'sl':.0}),(118,{**G0,'hip':(.03,-.12,.05),'b':(.10,.42,.03),'sl':.0}),(134,{**G0,'b':(.08,.36,0),'sl':.06}),(148,G0),
 (160,{**G0,'hip':(0,-.05,0),'b':(.02,.12,0),'t':(.06,.05,0),'h':(.24,.12,.04),'a':(.10,.93,.37),'u':(-.25,.80,.55)}),(176,{**G0,'hip':(.01,-.045,0),'b':(.02,.12,0),'t':(.05,.05,.02),'h':(.22,.05,-.05),'a':(.11,.95,.37),'u':(-.30,.80,.52)}),
 (190,{**G0,'hip':(0,-.05,0),'t':(-.04,.08,.04),'h':(-.04,-.15,.06)}),(200,{**G0,'t':(.10,.18,-.03),'h':(.02,.12,-.03)})],1,fps=30,out_fps=15,slack=.6,over=practice)
