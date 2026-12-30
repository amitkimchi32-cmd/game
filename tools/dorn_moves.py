# The dwarf's own moves. python3 tools/dorn_moves.py -> people/dorn_moves.json (needs numpy and scipy, no Blender)
# Every move is a few key poses: where the hips are, how the back and head turn, where each foot stands, where the left hand holds the axe and which way the handle
# points. The arms and legs are solved from that. In a strike the axe is turned so that its edge goes ahead of its own path.
# Places are in the metres of the model (the game draws everybody 1.12 times larger): x to his left, y up, z ahead.
import json,os,base64,numpy as np
from scipy.interpolate import PchipInterpolator,Akima1DInterpolator
R0=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/people/'
D=json.load(open(R0+'dorn.json'));J={k:np.array(v,float) for k,v in D['bones'].items()};HERO=json.load(open(R0+'moves.json'))
UP=dict(torso='b',head='torso',L0='b',L1='b',N0='L0',N1='L1',F0='N0',F1='N1',A0='torso',A1='torso',E0='A0',E1='A1',H0='E0',H1='E1');MB=['b','torso','head','L0','L1','N0','N1','F0','F1','A0','A1','E0','E1','H0','H1']
O={k:J[k]-J[UP[k]] if k in UP else J[k] for k in MB};HIP=np.array([0,J['L0'][1],0]);G1=np.array(D['grip'])-J['H1'];GR=[G1*[-1,1,1],G1];ANK=J['F0'][1];HEEL=np.array([0,-ANK,-.085]);BALL=np.array([0,-ANK,.185]);SECOND=-.132;S12=1.12;FPS=30
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9);sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1));T_=lambda m:np.swapaxes(m,-1,-2);mv=lambda m,v:np.einsum('...ij,...j->...i',m,v)
def rot(ax,a):
    a=np.asarray(a,float);ax=np.broadcast_to(ax,a.shape+(3,)) if np.ndim(ax)<a.ndim+1 else ax;c,s=np.cos(a)[...,None,None],np.sin(a)[...,None,None];x,y,z=ax[...,0],ax[...,1],ax[...,2];o=0*x;K=np.stack([np.stack([o,-z,y],-1),np.stack([z,o,-x],-1),np.stack([-y,x,o],-1)],-2);return np.eye(3)*c+s*K+(1-c)*ax[...,:,None]*ax[...,None,:]
X,Y,Z=np.eye(3);eu=lambda p,y,r:rot(Y,y)@rot(X,p)@rot(Z,r)          # lean ahead (+), turn to the left (+), lean to the right (+ lifts the left side)
def quat(m):
    from scipy.spatial.transform import Rotation as Q;return Q.from_matrix(m.reshape(-1,3,3)).as_quat().reshape(m.shape[:-2]+(4,))
def mat(q):
    from scipy.spatial.transform import Rotation as Q;q=np.asarray(q,float);return Q.from_quat(q.reshape(-1,4)).as_matrix().reshape(q.shape[:-1]+(3,3))
def limb(p0,a,b,target,hint,s):
    """two bones a and b from p0 to the target. s=+1 knee (points along +z), -1 elbow (-z). hint: which way the joint points -> turn of the first bone, bend"""
    d=target-p0;l=np.linalg.norm(d,axis=-1);A=a[1]*b[1]+a[2]*b[2];B=b[1]*a[2]-b[2]*a[1];R2=np.hypot(A,B);c=((l*l-a@a-b@b)/2-a[0]*b[0])/R2;far=np.maximum(0,l-np.sqrt(a@a+b@b+2*(a[0]*b[0]+R2*.9985)));k=np.arctan2(B,A)+s*np.arccos(np.clip(c,-.93,.9985))
    K=rot(X,k);f=nz(a+mv(K,b));m=Z*s;m=nz(m-(f@m)[...,None]*f);dn=nz(d);h=hint-(hint*dn).sum(-1,keepdims=True)*dn;h=nz(h);L=np.stack([f,m,np.cross(f,m)],-1);W=np.stack([dn,h,np.cross(dn,h)],-1);return W@T_(L),k,far
def twist(R,ax):          # how far R turns about ax
    q=quat(R);t=2*np.arctan2((q[...,:3]*ax).sum(-1),q[...,3]);return (t+np.pi)%(2*np.pi)-np.pi
def spin(axis,ref,n):          # n directions round an axis, the first is ref
    ref=nz(ref-(ref*axis).sum(-1,keepdims=True)*axis);o=np.cross(axis,ref);a=np.linspace(-np.pi,np.pi,n,endpoint=False)[:,None];return ref[...,None,:]*np.cos(a)+o[...,None,:]*np.sin(a)
NS=60;WR=.5
def ease(u,f,m):          # the handle can not run along the forearm: beyond what palm and wrist allow it is turned back towards a right angle with it
    c=(u*f).sum(-1,keepdims=True);p=nz(u-c*f);b=np.arcsin(np.clip(c,-1,1));b2=np.where(np.abs(b)>m*.7,np.sign(b)*(m*.7+m*.3*np.tanh((np.abs(b)-m*.7)/(m*.3))),b);return p*np.cos(b2)+f*np.sin(b2)
def arm(i,Rt,sh,at,u,e,we,off,hint,slack,loop,free=None,stiff=6.,fixed=False):
    """one arm for all frames. at: the place the palm holds, u: handle direction (thumb side), e/we: where the edge must look and how strictly; free: place of the wrist of an empty hand"""
    n=len(sh);a,b=O['E%d'%i],O['H%d'%i];bn=nz(b);tgt=at if free is None else free;d=nz(tgt-sh);H=spin(d,hint,NS);w=np.broadcast_to(tgt[:,None],H.shape).copy();s_=sh[:,None]
    if free is None:w=w-nz(tgt-sh)[:,None]*np.linalg.norm(off)*.8
    U=None if free is not None else np.broadcast_to(u[:,None],H.shape);inn=np.array([1.,0,0]) if i==0 else np.array([-1.,0,0])
    for it in range(7 if free is None else 1):
        dn=nz(w-s_);h=H-(H*dn).sum(-1,keepdims=True)*dn;RA,k,far=limb(s_,a,b,w,h,-1);RE=RA@rot(X,k);f=mv(RE,bn)
        if free is not None:break
        if not fixed:U=ease(np.broadcast_to(u[:,None],H.shape),f,slack+WR)
        g=nz(f-(f*U).sum(-1,keepdims=True)*U)          # fingers across the handle, as nearly in line with the forearm as they can be
        if we is not None:
            ee=e[:,None]-(e[:,None]*U).sum(-1,keepdims=True)*U;ang=np.arctan2((np.cross(g,ee)*U).sum(-1),(g*ee).sum(-1));g=mv(rot(U,ang/(1+(ang/1.7)**6)**(1/6)*we[:,None]),g)
        RH=np.stack([np.cross(-g,U),-g,U],-1);bend=np.arcsin(np.clip((f*U).sum(-1),-1,1));x=RH[...,0];sl=np.clip(bend,-slack,slack);RP=rot(x,-sl)@RH
        t_=mv(T_(RP)@RH,Y);w=w*.35+.65*(at[:,None]-mv(RP,off))
    if free is not None:RP=RE.copy()@rot(bn,np.full(RE.shape[:2],(.35 if i==0 else -.35)));RH=RP
    rel=T_(RE)@RP;tw=twist(rel,bn);wb=np.arccos(np.clip((mv(RP,np.broadcast_to(-Y,f.shape))*f).sum(-1),-1,1));el=s_+mv(RA,a);loc=mv(T_(Rt)[:,None],el-s_)          # elbow seen from the shoulder, in the chest's space
    side=loc[...,0]*(1 if i else -1);c=(np.abs(tw)/1.25)**4*1.2+(wb/.55)**4+far*60+np.maximum(0,-.02-side)**2*900+(1-(nz(H)*nz(hint)[:,None]).sum(-1))*.55+np.maximum(0,loc[...,1])**2*25
    up=twist(np.broadcast_to(T_(Rt)[:,None],RA.shape)@RA,-Y);c=c+(np.abs(up)/1.7)**4*.5
    dphi=np.arange(NS);dphi=np.minimum(dphi,NS-dphi)*2*np.pi/NS;M=stiff*dphi[(np.arange(NS)[:,None]-np.arange(NS))%NS]**2*4;m=c.copy();rep=2 if loop else 1;seq=list(range(n-1 if loop else n))*rep if n>1 else [0];acc=None;bk=[]
    for t in seq:
        if acc is None:acc=c[t].copy();bk.append(None);continue
        q=acc[:,None]+M;j=q.argmin(0);bk.append(j);acc=q[j,np.arange(NS)]+c[t]
    p=[int(acc.argmin())]
    for j in bk[:0:-1]:p.append(int(j[p[-1]]))
    p=np.array(p[::-1]);p=p[len(p)//2:] if loop and n>1 else p
    if loop and n>1:p=np.r_[p,p[0]]
    ph=np.unwrap(p*2*np.pi/NS-np.pi);ker=np.array([1,3,5,3,1.])/13;
    for _ in range(2):
        if n>5:q=np.r_[ph[-6:-1]-(ph[-1]-ph[0]),ph,ph[1:6]+(ph[-1]-ph[0])] if loop else np.pad(ph,5,'edge');ph=np.convolve(q,ker,'same')[5:-5]
    ref=nz(hint-(hint*d).sum(-1,keepdims=True)*d);H1=ref*np.cos(ph)[:,None]+np.cross(d,ref)*np.sin(ph)[:,None];return H1
def arm1(i,Rt,sh,at,u,e,we,off,H,slack,free=None,hand=None,fixed=False):          # the same for one chosen elbow direction, and exact
    a,b=O['E%d'%i],O['H%d'%i];bn=nz(b);u0=u;w=free.copy() if free is not None else at-nz(at-sh)*np.linalg.norm(off)*.8
    for it in range(60 if free is None else 1):
        dn=nz(w-sh);h=H-(H*dn).sum(-1,keepdims=True)*dn;RA,k,far=limb(sh,a,b,w,h,-1);RE=RA@rot(X,k);f=mv(RE,bn)
        if free is not None:RP=RE@rot(bn,np.full(len(sh),.35 if i==0 else -.35));RP=RP@hand if hand is not None else RP;Rx=None;break
        if not fixed:u=ease(u0,f,slack+WR)
        g=nz(f-(f*u).sum(-1,keepdims=True)*u)
        if we is not None:ee=e-(e*u).sum(-1,keepdims=True)*u;ang=np.arctan2((np.cross(g,ee)*u).sum(-1),(g*ee).sum(-1));g=mv(rot(u,ang/(1+(ang/1.7)**6)**(1/6)*we),g)
        RH=np.stack([np.cross(-g,u),-g,u],-1);bend=np.arcsin(np.clip((f*u).sum(-1),-1,1));RP=rot(RH[...,0],-np.clip(bend,-slack,slack))@RH;w=w*.55+.45*(at-mv(RP,off))
    tw=twist(T_(RE)@RP,bn);wb=np.arccos(np.clip((mv(RP,np.broadcast_to(-Y,f.shape))*f).sum(-1),-1,1));E=rot(X,k)@rot(bn,tw*.6);RE2=RA@E;return RA,E,T_(RE2)@RP,RP,(None if free is not None else RH),dict(far=far,twist=tw,wrist=wb,err=None if free is not None else np.linalg.norm(sh+mv(RA,a)+mv(RE,b)+mv(RP,off)-at,axis=-1),u=u)
def curve(t,v,x,loop,kind='a'):          # one smooth line through the keys
    t=np.array(t,float);v=np.array(v,float)
    if len(t)==1:return np.repeat(v,len(x),0)
    if loop:n=t[-1];t=np.r_[t[:-1]-n,t,t[1:]+n];v=np.r_[v[:-1],v,v[1:]]
    return (PchipInterpolator if kind=='p' or len(t)<5 else Akima1DInterpolator)(t,v,axis=0)(x)
OUT={};INFO={}
def feet_to(F,Rf,b,Rb,kn):
    r=[];far=[]
    for i in(0,1):
        hj=b+mv(Rb,O['L%d'%i]);L,k,fr=limb(hj,O['N%d'%i],O['F%d'%i],F[i],kn[i],1);r.append((L,k));far.append(fr)
    return r,far
def bake(name,hip,Rb,Rt,Rh,F,Rf,kn,axe,right,fist,contact,lie,loop=0,strike=None,slack=.42,fps=FPS,out_fps=None,hintL=None,hintR=None,slide=None,stride=None,hit=(),hand0=None,stiff=6.,extra={}):
    """hip: hips from their place at rest; Rb,Rt,Rh: turns of hips, chest, head seen from outside; F,Rf: ankles and feet; axe=(place of the grip, handle direction); right=('two',weight) or place of the empty right wrist"""
    n=len(hip);F=[f.copy() for f in F];step=max(2.,.075*n if stride else 2.5*fps/30)
    # a foot on its way does not brush the ground: 2 cm of air under its lowest point
    for i in(0,1):
        on=contact[i]>.5;j=np.arange(n);at_=np.flatnonzero(on)
        if not len(at_) or on.all():continue
        d=np.abs(j[:,None]-(np.concatenate([at_-(n-1),at_,at_+(n-1)]) if loop else at_)[None]).min(1);lo=F[i][:,1]+np.minimum(mv(Rf[i],HEEL)[:,1],mv(Rf[i],BALL)[:,1]);want=.020*sm(0,step,d)*(lie<.3);g=want-lo;F[i][:,1]+=np.where(on,0,np.maximum(g,0))
    # a leg can not be longer than it is: the hips come down to reach
    LEN=.995*np.linalg.norm(O['N0']+O['F0']);hip=hip.copy()
    for _ in range(4):
        b=HIP+hip-mv(Rb,HIP);need=np.zeros(n)
        for i in(0,1):h=b+mv(Rb,O['L%d'%i]);d=h-F[i];rr=np.hypot(d[:,0],d[:,2]);top=np.sqrt(np.maximum(LEN**2-rr**2,.0));need=np.maximum(need,(h[:,1]-F[i][:,1])-top)
        if loop and n>7:need[:-1]=np.maximum(need[:-1],0)
        q=np.pad(need[:-1],6,'wrap') if loop else np.pad(need,6,'edge');q=np.convolve(np.array([q[max(0,j-1):j+2].max() for j in range(len(q))]),np.array([1,2,3,2,1.])/9,'same')[6:-6];need=np.r_[q,q[0]] if loop else q;hip[:,1]-=np.maximum(need,0)*(1 if need.max()>1e-4 else 0)
    b=HIP+hip-mv(Rb,HIP);legs,lf=feet_to(F,Rf,b,Rb,kn);tj=b+mv(Rb,O['torso']);sh=[tj+mv(Rt,O['A%d'%i]) for i in(0,1)]
    # slide: how far the left hand has moved up the handle, towards the head of the axe. The right hand keeps its place near the end of the handle
    sl=np.zeros((n,1)) if slide is None else np.asarray(slide,float).reshape(n,1);SEC=SECOND-sl
    at,u=axe;u=nz(u);hd=at+u*(.36-sl);v=np.gradient(hd,axis=0)*fps
    if loop:v[0]=v[-1]=(hd[1]-hd[-2])*fps/2
    e=v-(v*u).sum(-1,keepdims=True)*u;we=None
    if strike is not None:we=np.zeros(n);[we.__setitem__(slice(None),np.maximum(we,sm(a,a+3,np.arange(n)*30/fps)*(1-sm(c-4,c,np.arange(n)*30/fps)))) for a,c in strike];e=nz(e)
    def elbow(i,to):          # where an elbow points by itself: behind a hanging arm, below one held out ahead, in front of one held up, and a little outwards
        d=mv(T_(Rt),nz(to-sh[i]));return mv(Rt,-np.cross(d,X)+np.array([.45 if i else -.45,-.30,-.22]))
    fr_=right[0] if isinstance(right,tuple) else right;q=fr_-sh[0];l=np.linalg.norm(q,axis=1,keepdims=True);m=.375;fr_=sh[0]+q*np.where(l>m,(m+.018*np.tanh((l-m)/.018))/l,1);right=(fr_,right[1]) if isinstance(right,tuple) else fr_
    dl=elbow(1,at) if hintL is None else hintL;dr=elbow(0,fr_ if not isinstance(right,tuple) else fr_+(at+u*SEC-fr_)*right[1][:,None]) if hintR is None else hintR
    w0=we
    for rnd in range(4 if we is not None else 1):
        if we is not None:sp=np.linalg.norm(v-(v*u).sum(-1,keepdims=True)*u,axis=-1);we=np.convolve(np.pad(w0*sm(1.5,4.,sp),2,'edge'),np.array([1,2,3,2,1.])/9,'same')[2:-2]
        H1=arm(1,Rt,sh[1],at,u,e,we,GR[1],dl,slack,loop,stiff=stiff);A1,E1,HL,RP1,_,q1=arm1(1,Rt,sh[1],at,u,e,we,GR[1],H1,slack);hd=at+q1['u']*(.36-sl);v=np.gradient(hd,axis=0)*fps;e=nz(v-(v*q1['u']).sum(-1,keepdims=True)*q1['u'])
    at=sh[1]+mv(A1,O['E1'])+mv(A1@E1,O['H1'])+mv(RP1,GR[1])          # where the left hand really is: the other hand follows the axe, not the plan
    u=q1['u'];hd=at+u*(.36-sl)
    # the axe in the fist: handle along u, edge to the knuckles
    ed=None;g_=-RP1[...,1];g_=nz(g_-(g_*u).sum(-1,keepdims=True)*u);RX=np.stack([np.cross(u,g_),u,g_],-1);ax=T_(RP1)@RX
    if isinstance(right,tuple):          # both hands on the handle, or only for a while
        place,w2=right;p2=at+u*SEC;Ha=arm(0,Rt,sh[0],p2,u,e,None,GR[0],dr,slack+.1,loop,stiff=stiff,fixed=True);R2=arm1(0,Rt,sh[0],p2,u,e,None,GR[0],Ha,slack+.1,fixed=True);Hb=arm(0,Rt,sh[0],None,None,None,None,GR[0],dr,slack,loop,free=place,stiff=25.);R1=arm1(0,Rt,sh[0],None,None,None,None,GR[0],Hb,slack,free=place,hand=hand0);mx=[]
        for a_,b_ in zip(R1[:3],R2[:3]):qa,qb=quat(a_ if a_ is not R1[0] else T_(Rt)@a_),quat(b_ if b_ is not R2[0] else T_(Rt)@b_);qb=qb*np.where((qa*qb).sum(-1,keepdims=True)<0,-1,1);mx.append(mat(nz(qa+(qb-qa)*w2[:,None])))
        A0=Rt@mx[0];E0,HR=mx[1:];q0=R2[5];q0['wrist']=np.where(w2>.5,q0['wrist'],R1[5]['wrist'])
    else:Ha=arm(0,Rt,sh[0],None,None,None,None,GR[0],dr,slack,loop,free=right,stiff=25.);A0,E0,HR,RP0,_,q0=arm1(0,Rt,sh[0],None,None,None,None,GR[0],Ha,slack,free=right,hand=hand0)
    L=dict(b=Rb,torso=T_(Rb)@Rt,head=T_(Rt)@Rh,A0=T_(Rt)@A0,A1=T_(Rt)@A1,E0=E0,E1=E1,H0=HR,H1=HL)
    for i in(0,1):RL,k=legs[i];L['L%d'%i]=T_(Rb)@RL;L['N%d'%i]=rot(X,k);L['F%d'%i]=T_(RL@rot(X,k))@Rf[i]
    qs=[quat(L[k]) for k in MB]+[quat(ax)]
    for q in qs:
        for t in range(1,n):
            if q[t]@q[t-1]<0:q[t]*=-1
    fr=np.concatenate(qs+[b,contact.T.reshape(n,2),np.asarray(fist,float).reshape(n,1),np.asarray(lie,float).reshape(n,1),sl],1)
    st=max(1,round(fps/(out_fps or fps)));assert (n-1)%st==0,(name,n,st);fr=fr[::st];sc=np.array([32767]*64+[8192]*8);OUT[name]=dict(n=len(fr)-1,fps=fps/st,**({'loop':1} if loop else {}),**({'stride':stride} if stride else {}),**({'hit':[round(h/fps,3) for h in hit]} if hit else {}),**extra,f=base64.b64encode(np.clip(np.round(fr*sc),-32767,32767).astype('<i2').tobytes()).decode())
    INFO[name]=dict(fr=fr,full=n,fps=fps,L=L,wristL=np.degrees(q1['wrist']),wristR=np.degrees(q0['wrist']),twL=np.degrees(q1['twist']),twR=np.degrees(q0['twist']),farL=q1['far'],farR=q0['far'],errL=q1['err'],errR=q0['err'],leg=np.max(lf,0),head=hd,v=v,edge=g_,u=u,hip=hip,contact=contact,two=right[1] if isinstance(right,tuple) else None)
# ---------- how thick he is: the coat with its belts, measured round his spine at every height, so that hands and handle stay outside of it
def _thick():
    P=[]
    for n in('coat','leather'):
        q=D['parts'][n];p=np.frombuffer(base64.b64decode(q['p']),'<i2').reshape(-1,3)/32767*2.5;j=np.frombuffer(base64.b64decode(q['j']),'u1').reshape(-1,4);w=np.frombuffer(base64.b64decode(q['w']),'u1').reshape(-1,4);P.append(p[np.isin(np.take_along_axis(j,w.argmax(1)[:,None],1)[:,0],(0,1))])
    P=np.concatenate(P);Y_=np.arange(.44,1.22,.02);A_=np.linspace(-np.pi,np.pi,37);T=np.zeros((len(Y_),37));an=np.arctan2(P[:,0],P[:,2]+.015);r=np.hypot(P[:,0],P[:,2]+.015)
    for i,y in enumerate(Y_):
        m=np.abs(P[:,1]-y)<.022
        for k in range(36):
            d=np.abs((an[m]-A_[k]+np.pi)%(2*np.pi)-np.pi)<.14;T[i,k]=r[m][d].max() if d.any() else 0
        T[i,36]=T[i,0]
    return Y_,A_,T
_Y,_A,_T=_thick()
def inside(p,frame,rest,gap):
    """p: points (frames,3); how far each has to move, and which way, to be 'gap' outside of the coat. frame: (turn, place) of the bone for all frames"""
    from scipy.interpolate import RegularGridInterpolator as G_
    R,o=frame;q=mv(T_(R),p-o)+rest;r=np.hypot(q[:,0],q[:,2]+.015);a=np.arctan2(q[:,0],q[:,2]+.015);t=G_((_Y,_A),_T,bounds_error=False,fill_value=0)(np.stack([q[:,1],a],1));d=np.where(t>0,np.maximum(0,t+gap-r),0);out=np.stack([q[:,0],0*r,q[:,2]+.015],1)/np.maximum(r,.02)[:,None];return d,mv(R,out)
FOLD=.31
HEADC=np.array([0,J['head'][1]+.085,.035])
def outside(at,u,sl,Rb,Rt,Rh,hip,right=None,two=None,rounds=14):
    """moves the axe, and an empty right hand, out of coat and head"""
    b=HIP+hip-mv(Rb,HIP);tj=b+mv(Rb,O['torso']);hj=tj+mv(Rt,O['head']);fb=(Rb,b),np.zeros(3);ft=(Rt,tj),J['torso'];fh=hj+mv(Rh,HEADC-J['head']);at=at.copy();n=len(at);ker=np.exp(-.5*(np.arange(-4,5)/1.6)**2);ker/=ker.sum();tot=np.zeros_like(at);tr=np.zeros_like(at);w2=np.ones(n) if two is None else two
    def body(p,g):
        d1,o1=inside(p,*fb,g);d2,o2=inside(p,*ft,g);y=mv(T_(Rt),p-tj)[:,1]+J['torso'][1];k=y>.78;return np.where(k,d2,d1)[:,None]*np.where(k[:,None],o2,o1)
    for _ in range(rounds):
        mvs=np.zeros((0,n,3));P_=at+tot
        for off,g,ww in((0*sl,.050,1),(SECOND-sl,.095,w2),(SECOND-sl-.06,.012,1),(.10-sl,.012,1),(.22-sl,.02,1)):
            e=body(P_+u*off,g)*np.reshape(ww,(-1,1));p=P_+u*off;v=p-fh;l=np.linalg.norm(v,axis=1,keepdims=True);h=np.maximum(0,.135+g-l)*v/np.maximum(l,.01)*np.reshape(ww,(-1,1));mvs=np.concatenate([mvs,e[None],h[None]])
        for off,A_i,ww in((0*sl,'A1',1),(SECOND-sl,'A0',w2)):          # an arm folds only so far: the hand keeps away from its own shoulder, or the forearm sinks into the sleeve
            v=P_+u*off-tj-mv(Rt,O[A_i]);l=np.linalg.norm(v,axis=1,keepdims=True);mvs=np.concatenate([mvs,(np.maximum(0,FOLD-l)*v/np.maximum(l,.01)*np.reshape(ww,(-1,1)))[None]])
        k=np.linalg.norm(mvs,axis=2).argmax(0);st=mvs[k,np.arange(n)]
        if np.linalg.norm(st,axis=1).max()<.002:break
        tot+=st*.8
    if right is not None:
        for _ in range(rounds):tr+=.8*body(right+tr,.045)
    sf=lambda v:np.stack([np.convolve(np.pad(c,4,'edge'),ker,'valid') for c in v.T],1);return at+sf(tot),(right+sf(tr) if right is not None else None),np.linalg.norm(tot,axis=1).max()
exec(open(os.path.dirname(os.path.abspath(__file__))+'/dorn_keys.py').read())
if __name__=='__main__':
    json.dump(OUT,open(R0+'dorn_moves.json','w'),separators=(',',':'));print('KB',os.path.getsize(R0+'dorn_moves.json')//1024)
    for k,q in INFO.items():print('%-9s %3d frames %.2f s  wrist L %2.0f R %2.0f  forearm turn L %3.0f R %3.0f  out of reach cm: L %.1f R %.1f leg %.1f  grip off %.1f %.1f'%(k,q['full']-1,(q['full']-1)/q['fps'],q['wristL'].max(),q['wristR'].max(),abs(q['twL']).max(),abs(q['twR']).max(),q['farL'].max()*100,(q['farR']*(q['two']>.5)).max()*100 if q['two'] is not None else 0,q['leg'].max()*100,q['errL'].max()*100,(q['errR']*(q['two']>.5)).max()*100 if q['two'] is not None else 0))
