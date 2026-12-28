# Step 2: everything that is not cloth-simulated: collar, jacket skirt, scarf, belt, strap, satchel, bracers, boots
import sys;sys.path.insert(0,'.')
from rlib import *
_a=sys.argv;sys.argv=['x','none'];exec(open('wear1.py').read().split("which=sys.argv[1]")[0]);sys.argv=_a
def vnoise(p,s):
    p=p*s;i=np.floor(p).astype(int);f=p-i;f=f*f*(3-2*f);h=lambda q:(lambda x:x-np.floor(x))(np.sin(q@np.array([127.1,311.7,74.7]))*43758.5453);o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):o=o+h(i+[a,b,c])*np.where(a,f[:,0],1-f[:,0])*np.where(b,f[:,1],1-f[:,1])*np.where(c,f[:,2],1-f[:,2])
    return o*2-1
PARTS=[]      # material, name, faces, points with the arms out, weights
SHEET={'scarf end','belt end','placket','collar','skirt','hem'};KEEP={'jacket','trousers','shirt','boots'}
def add(mt,n,F,p,w,rest=False):
    F=np.asarray(F);p=np.asarray(p,float)
    if n not in KEEP:                               # every piece must face outwards
        q=p[F];nr=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]);c=q.mean(1);o=np.stack([0*c[:,0],c[:,1],0*c[:,0]+(nb[2] if n in('collar','placket','scarf end') else 0)],1) if n in SHEET else p.mean(0)
        if (nr*(c-o)).sum()<0:F=F[:,::-1]
    PARTS.append((mt,n,F,apose(p,w) if rest else p,np.asarray(w,float)))
def one(b,n,**k):w=np.zeros((n,15));w[:,I(b)]=1;return w
def mixw(n,**k):
    w=np.zeros((n,15))
    for b,v in k.items():w[:,I(b)]=v
    return w
def loft(rows,closed=True):
    P=np.asarray(rows,float);r,c=P.shape[:2];i,j=np.meshgrid(np.arange(r-1),np.arange(c if closed else c-1),indexing='ij');a=i*c+j;b=i*c+(j+1)%c
    return np.stack([a,b,b+c,a+c],-1).reshape(-1,4),P.reshape(-1,3)
def tree(p,F):return BVHTree.FromPolygons([tuple(x) for x in p],[tuple(map(int,f)) for f in F])
def cast(t,c,dr,far=1.2):
    """how far the surface is from c along each direction, looking from outside"""
    o=[]
    for d_ in dr:
        h=t.ray_cast(V(c+d_*far),V(-d_));o.append(np.nan if h[0] is None else (np.array(h[0])-c)@d_)
    o=np.array(o);k=np.isnan(o);return np.where(k,np.interp(np.arange(len(o)),np.nonzero(~k)[0],o[~k]) if (~k).any() else .1,o)
def blur(a,n):
    for _ in range(n):a=(np.roll(a,1)+2*a+np.roll(a,-1))/4
    return a
def box(c,s,R=np.eye(3),k=5,n=6):
    """a softly rounded box"""
    u=np.linspace(-1,1,n);p=[];F=[]
    for ax in range(3):
        for sg in(-1,1):
            a,b=np.meshgrid(u,u,indexing='ij');q=np.zeros((n*n,3));q[:,ax]=sg;q[:,(ax+1)%3]=a.ravel();q[:,(ax+2)%3]=b.ravel();o=len(p)*n*n;p.append(q)
            for i in range(n-1):
                for j in range(n-1):f=[o+i*n+j,o+(i+1)*n+j,o+(i+1)*n+j+1,o+i*n+j+1];F.append(f if sg>0 else f[::-1])
    q=np.concatenate(p);q=q/(np.abs(q)**k).sum(1)[:,None]**(1/k);return np.array(F),(q*np.array(s)/2)@np.asarray(R).T+c
def buckle(mt,c,R,w,h,t,wt):
    for a,b in(((-w/2,0,0),(t,h,t)),((w/2,0,0),(t,h,t)),((0,h/2,0),(w+t,t,t)),((0,-h/2,0),(w+t,t,t)),((0,0,t*.4),(t*.7,h,t*.6))):
        F,p=box(np.zeros(3),b,k=6,n=2);p=(p+np.array(a))@R.T+c;add(mt,'buckle',F,p,np.tile(wt,(len(p),1)))
frame=lambda n,up=(0,1,0):(lambda z:(lambda x:np.stack([x,np.cross(z,x),z],1))(nz(np.cross(np.array(up,float),z))))(nz(np.asarray(n,float)))
j=np.load('jacket.npz');t=np.load('trousers.npz')
jq,jF,jw=j['q'],j['F'],j['w'];aw=jw[:,9:15].sum(1);JT=tree(jq,jF[(aw[jF]<.35).all(1)]);tq,tF,tw=t['q'],t['F'],t['w'];_n=vn(t['p0'],tF);_k=(1-sm(BT+.012,BT+.075,t['p0'][:,1]))[:,None];tq=tq*(1-_k)+(t['p0']-_n*.001)*_k;PT=tree(tq,tF);BT_=tree(P0[:13380],BF)
cz=TP[(np.abs(Y-wy)<.03)&(arm<.2),2].mean()
def jweights(p,noarm=True):
    from mathutils.kdtree import KDTree
    k=KDTree(len(jq));[k.insert(tuple(x),i) for i,x in enumerate(jq)];k.balance();o=[]
    for x in p:
        r=k.find_n(tuple(x),6);w=np.mean([jw[i] for _,i,_ in r],0);o.append(w)
    o=np.array(o)
    if noarm:o[:,1]+=o[:,9:15].sum(1);o[:,9:15]=0
    return o
ring=lambda th:np.stack([np.sin(th),0*th,np.cos(th)],1)
# ---- jacket: open the neck in a V, then the simulated cloth itself
nbx=nb[1];V0y=nbx-.115
fc=jq[jF].mean(1);nn=vn(jq,jF);front=(nn[jF].mean(1)[:,2]>.2)
keep=~((front&(fc[:,1]>V0y)&(np.abs(fc[:,0])<(fc[:,1]-V0y)*.5))|(fc[:,1]>nbx+.018))
F1,p1,_=cut((Y>wy-.045)&(hand<.5)&(leg<.75)&(Y<nb[1]+.03),1,.01);n1=len(p1);fc1=jq[F1].mean(1);k1=~(((nn[F1].mean(1)[:,2]>.2)&(fc1[:,1]>V0y)&(np.abs(fc1[:,0])<(fc1[:,1]-V0y)*.5))|(fc1[:,1]>nbx+.018))
HIGH=dict(jacket=(jF[keep],jq),trousers=(tF,tq))
a=compact(F1[k1],jq[:n1],jw[:n1]);add('coat','jacket',a[0],a[1],a[2])
F2,p2,_=cut((Y<wy+.02)&(arm<.3)&(hand<.3)&(Y>ank+.12),1,.0075);add('pants','trousers',F2,tq[:len(p2)],tw[:len(p2)])
# ---- linen shirt that shows in the V and at the wrists
m=(Y>V0y-.05)&(Y<nbx+.03)&(X<np.maximum(.035,(Y-V0y)*.55+.03))&(Z>nb[2]-.02)&(arm<.3);F,p,w=cut(m,1,.0035);add('trim','shirt',F,p,w,True)
# ---- standing collar, folded over
th=np.linspace(.42,2*np.pi-.42,41);rows=[]
for y,o in((-.035,.012),(-.005,.013),(.028,.017),(.046,.021),(.052,.027),(.046,.033),(.018,.036),(-.012,.043),(-.014,.039),(.01,.031)):
    r=cast(BT_,np.array([0,nbx+min(y,.02),nb[2]]),ring(th));r=np.convolve(np.pad(r,3,'edge'),np.ones(7)/7,'valid')+o;rows.append(np.stack([np.sin(th)*r,nbx+y-.03*np.cos(th).clip(0)+.012*(-np.cos(th)).clip(0),np.cos(th)*r+nb[2]],1))
F,p=loft(rows,False);add('coat','collar',F[:,::-1],p,mixw(len(p),torso=.9,head=.1))
# ---- front edge with toggles, laid on the cloth
ys=np.linspace(wy+.012,V0y+.004,22)
def lay(xs,ys,off,tr=JT):
    rows=[]
    for y,x in zip(ys,xs):
        h=tr.ray_cast(V((x,y,1.)),V((0,0,-1)));rows.append(h[0][2] if h[0] else .12)
    z=np.array(rows);z=np.maximum(z,np.maximum(np.r_[z[1:],z[-1]],np.r_[z[0],z[:-1]])*.6+z*.4);z=np.convolve(np.pad(z,2,'edge'),np.ones(5)/5,'valid');return np.stack([xs,ys,z+off],1)
e=[lay(np.full(22,x),ys,o) for x,o in((-.024,-.004),(-.023,.007),(-.019,.0095),(0,.0098),(.019,.0095),(.023,.007),(.024,-.004))];F,p=loft(e,False);add('trim','placket',F[:,::-1],p,jweights(p))
for i in range(2,22,4):
    c=e[3][i]+[0,0,.004];w=jweights([c])[0];F,p=box(c,(.034,.009,.008),k=2.4,n=5);add('metal','toggle',F,p,np.tile(w,(len(p),1)))
# edges of the V
for s in(-1,1):
    yy=np.linspace(V0y-.004,nbx-.004,14);xx=s*((yy-V0y)*.5+.004);c=lay(xx,yy,.002);t_=nz(np.gradient(c,axis=0));a=nz(np.cross(t_,[0,0,1.]));b=np.cross(a,t_);ph=np.linspace(0,2*np.pi,8,endpoint=False);F,p=loft([c[i]+np.outer(np.cos(ph),a[i])*.0085+np.outer(np.sin(ph),b[i])*.0045 for i in range(14)]);add('trim','edge',F,p,jweights(p))
# ---- jacket skirt under the belt: pleated, open in front, split behind
n=104;th=np.linspace(.05,2*np.pi-.05,n);R=14;prev=0;rows=[];ln=.205
for i in range(R):
    u=i/(R-1);y=wy-.004-ln*u;c=np.array([0,y,cz]);r=np.maximum(cast(PT,c,ring(th)),cast(JT,np.array([0,max(y,wy-.03),cz]),ring(th)) if y>wy-.03 else 0);r=np.convolve(np.pad(r,4,'edge'),np.ones(9)/9,'valid')+.010;r=np.maximum(r,prev);prev=r
    fold=np.cos(th*13+np.sin(th*2)*1.4)*.62+np.cos(th*23+1)*.3+np.cos(th*41+2)*.12;r=r+.05*u**1.15+fold*.0125*sm(.05,1,u);dy=.03*sm(.35,1,-np.cos(th))*u-.012*np.cos(th*2)*u;rows.append(np.stack([np.sin(th)*r,y-dy,np.cos(th)*r+cz],1))
rows=np.array(rows);bk=np.abs(th-np.pi)<.022;F,p=loft(rows,False);u=np.repeat(np.linspace(0,1,R),n);s=sm(-.07,.07,p[:,0]);k=.62*sm(.05,.9,u);w=np.zeros((len(p),15));w[:,0]=1-k;w[:,I('L1')]=k*s;w[:,I('L0')]=k*(1-s)
F=F[:,::-1];col=np.arange(len(F))%(n-1);row=np.arange(len(F))//(n-1);split=(col==(n-1)//2)&(row>3);hem=(row>=R-2)|((col<1)|(col>=n-2));add('coat','skirt',F[~split&~hem],p,w);add('trim','hem',F[~split&hem],p+0,w)
# ---- belt, buckle, loose end
th=np.linspace(0,2*np.pi,72,endpoint=False);base=blur(np.maximum(cast(JT,np.array([0,wy,cz]),ring(th)),cast(PT,np.array([0,wy-.02,cz]),ring(th))),5)+.004;wb=mixw(1,b=.75,torso=.25)[0]
prof=((-.026,-.004),(-.027,.006),(-.0235,.0085),(-.021,.0075),(.021,.0075),(.0235,.0085),(.027,.006),(.026,-.004));F,p=loft([np.stack([np.sin(th)*(base+o),np.full(72,wy+y),np.cos(th)*(base+o)+cz],1) for y,o in prof]);add('leather','belt',F,p,np.tile(wb,(len(p),1)))
fz=cz+base[0]+.0115;buckle('metal',np.array([0,wy,fz]),np.eye(3),.052,.058,.0075,wb)
q=[(.03+.004*np.sin(i*.6),wy-.012-i*.0125,cz+base[2]+.017+.0035*i**.8) for i in range(11)];rows=[[np.array(c)+[x,0,o] for x,o in((-.014,0),(-.012,.004),(.012,.004),(.014,0))] for c in q];F,p=loft(rows,False);add('leather','belt end',F[:,::-1],p,np.tile(mixw(1,b=.8,L1=.2)[0],(len(p),1)))
def on_belt(i,y,out):a=th[i%72];d_=np.array([np.sin(a),0,np.cos(a)]);return np.array([0,wy+y,cz])+d_*(base[i%72]+out),frame(d_)
W1=lambda p,w:np.tile(w,(len(p),1));wb1=mixw(1,b=1.)[0]
# pouch (her left), rolled map (behind)
c,R3=on_belt(14,-.062,.036)
for dc,sz in(((0,0,0),(.092,.1,.046)),((0,.026,.004),(.1,.056,.05)),((.0,.055,-.012),(.03,.03,.02))):F,p=box(c+R3@np.array(dc),sz,R3,k=4.5,n=7);add('leather','pouch',F,p,W1(p,wb1))
F,p=box(c+R3@np.array([0,.0,.0285]),(.016,.016,.007),R3,k=2.2,n=4);add('metal','stud',F,p,W1(p,wb1))
c,R3=on_belt(33,-.018,.036);ph=np.linspace(0,2*np.pi,14,endpoint=False)
def tube(mt,nm,pts,rad,wt,ax=None):
    pts=np.asarray(pts,float);t_=nz(np.gradient(pts,axis=0));a=nz(np.cross(t_,[0.13,1,.21]));b=np.cross(a,t_);F,p=loft([pts[i]+(np.outer(np.cos(ph),a[i])+np.outer(np.sin(ph),b[i]))*rad[i] for i in range(len(pts))]);add(mt,nm,F,p,W1(p,wt) if wt.ndim==1 else np.repeat(wt,14,0))
L_=np.array([-1,-1,-.96,-.9,-.9,-.82,-.82,.82,.82,.9,.9,.96,1,1]);tube('leather','map case',[c+R3@np.array([x*.115,0,0]) for x in L_],[.001,.022,.026,.026,.0225,.0225,.021,.021,.0225,.0225,.026,.026,.022,.001],wb1)
# ---- strap from the left shoulder to the right hip, and the satchel it carries
A_=np.array([.105,nbx-.055,0]);B_=np.array([-.17,wy-.005,0]);C=(A_+B_)/2+[0,0,cz-.005];e1=nz(A_-B_);nrm=nz(np.cross(e1,[0,0,1.]));f=np.linspace(0,2*np.pi,84,endpoint=False);dr=np.outer(np.cos(f),e1)+np.outer(np.sin(f),[0,0,1.]);UT=tree(np.concatenate([jq,p*0+9]) if 0 else jq,jF[(aw[jF]<.75).all(1)])
r=blur(np.maximum(cast(UT,C,dr),0),4);rows=[]
for x,o in((-.019,-.003),(-.0195,.006),(-.0165,.0085),(-.014,.0075),(.014,.0075),(.0165,.0085),(.0195,.006),(.019,-.003)):rows.append(C+dr*(r+o+.002)[:,None]+nrm*x)
F,p=loft(rows);add('leather','strap',F[:,::-1],p,jweights(p))
k=31;c=C+dr[k]*(r[k]+.013);z=dr[k];buckle('metal',c,np.stack([nrm,nz(np.cross(z,nrm)),z],1),.05,.036,.006,jweights([c])[0])
c,R3=on_belt(50,-.085,.05)
for dc,sz,kk in(((0,0,0),(.2,.165,.068),5),((0,.035,.006),(.21,.1,.07),4.5),((-.05,-.012,.038),(.02,.1,.008),5),((.05,-.012,.038),(.02,.1,.008),5)):F,p=box(c+R3@np.array(dc),sz,R3,k=kk,n=8);add('leather','satchel',F,p,W1(p,mixw(1,b=.88,L0=.12)[0]))
for s in(-.05,.05):buckle('metal',c+R3@np.array([s,-.03,.044]),R3,.024,.022,.004,mixw(1,b=.88,L0=.12)[0])
# ---- bracers over the sleeves, with a linen cuff at the wrist
AT=tree(TP,TT[(arm[TT]>.6).all(1)|(hand[TT]>.3).all(1)])
for s,q in((1,'L'),(0,'R')):
    e0,h0=J['lowerarm01.'+q],J['wrist.'+q];th=np.linspace(0,2*np.pi,36,endpoint=False);E,H_='E%d'%s,'H%d'%s
    def rg(y,o,bl=2):u=(y-h0[1])/(e0[1]-h0[1]);c=np.array([h0[0]+(e0[0]-h0[0])*u,y,h0[2]+(e0[2]-h0[2])*u]);r=np.minimum(cast(AT,c,ring(th),.09),.06);r=blur(r,bl)+o;return np.stack([c[0]+np.sin(th)*r,np.full(36,y),c[2]+np.cos(th)*r],1)
    y0=h0[1]+.014;y1=h0[1]+.142;rows=[rg(y0+.004,.004)]+[rg(y0+(y1-y0)*u,.0125+.009*u+.003*np.cos(u*9)*0) for u in np.linspace(0,1,9)]+[rg(y1+.002,.0155),rg(y1-.012,.013)];F,p=loft(rows);u=sm(h0[1]+.03,h0[1]-.01,p[:,1]);w=np.zeros((len(p),15));w[:,I(E)]=1-.15*u;w[:,I(H_)]=.15*u;add('leather','bracer',F,p,w,True)
    for yy in(.035,.078,.12):
        o=.0125+.009*yy/.128;F,p=loft([rg(h0[1]+yy+a,o+b) for a,b in((-.0085,-.001),(-.008,.0042),(.008,.0042),(.0085,-.001))]);add('leather','bracer strap',F,p,one(E,len(p)),True)
        c=rg(h0[1]+yy,o+.007)[int(36*(.25 if s else .75))+3];n0=nz(c-np.array([h0[0],h0[1]+yy,h0[2]]));sv=len(PARTS);buckle('metal',c,frame(n0),.02,.018,.0038,one(E,1)[0]);PARTS[sv:]=[(a,b,F_,apose(p_,w_),w_) for a,b,F_,p_,w_ in PARTS[sv:]]
    F,p=loft([rg(h0[1]+a,b) for a,b in((.03,.006),(.012,.0075),(-.004,.0095),(-.012,.0115),(-.0125,.0085),(.0,.005))]);p=p+vnoise(p,70)[:,None]*ring(np.tile(th,6))*.0016;w=np.zeros((len(p),15));w[:,I(E)]=.7;w[:,I(H_)]=.3;add('trim','cuff',F,p,w,True)
# ---- boots
c_=(TP[TT][:,:,1]<BT).all(1);F,p,w,nn_=compact(TT[c_],TP,TW,TN);F,p,w,nn_=subdiv(F,p,w,nn_);n0=len(p);p=smooth(p+nz(nn_)*.0125,F,4);HF,hp,hw=subdiv(F,p,w);fl=lambda p:np.where(p[:,1]<.04,np.maximum(np.minimum(p[:,1],.026),.022),p[:,1])
an=lambda p:np.exp(-((p[:,1]-ank-.045)/.045)**2);q=hp.copy();q[:,1]*=3;hp=smooth(hp,HF,2);hp=hp+vn(hp,HF)*(vnoise(q,21)*.0075*an(hp)+vnoise(q+3,34)*.0022*sm(.1,.2,hp[:,1])+np.sin(hp[:,1]*150+hp[:,0]*30)*.0016*an(hp))[:,None];hp[:,1]=fl(hp);HIGH['boots']=(HF,hp);add('boot','boots',F,hp[:n0],w)
for s,q in((1,'L'),(0,'R')):
    kn_,fo=J['lowerleg01.'+q],J['foot.'+q];LT=tree(TP,TT[((TP[TT][:,:,0]>0).all(1)) if s else ((TP[TT][:,:,0]<0).all(1))]);BO=tree(hp,HF[(hp[HF][:,:,0]>0).all(1)] if s else HF[(hp[HF][:,:,0]<0).all(1)]);N_,F_='N%d'%s,'F%d'%s;th=np.linspace(0,2*np.pi,40,endpoint=False)
    def lg(y,o,tr=None):u=(y-fo[1])/(kn_[1]-fo[1]);c=np.array([fo[0]+(kn_[0]-fo[0])*u,y,fo[2]+(kn_[2]-fo[2])*u]);r=blur(np.minimum(cast(tr or BO,c,ring(th),.16),.14),2)+o;return np.stack([c[0]+np.sin(th)*r,y+0*th,c[2]+np.cos(th)*r],1)
    dip=lambda rows,k:[r_-np.outer(np.exp(-((np.abs(th-np.pi))/.5)**2)*k,[0,1,0]) for r_ in rows]
    b0=lg(BT-.045,0);cb=b0.mean(0);cu=lambda y,o,k=1.:(lambda d_:np.stack([cb[0]+d_[:,0]*k+np.sin(th)*o,y+0*th,cb[2]+d_[:,2]*k+np.cos(th)*o],1))(b0-cb)
    fs=tq[tF][:,:,0];PS=tree(tq,tF[(fs>0).all(1) if s else (fs<0).all(1)]);mx=lambda y,o:(lambda A,B,C:np.where((np.linalg.norm((A-C)[:,[0,2]],axis=1)>np.linalg.norm((B-C)[:,[0,2]],axis=1))[:,None],A,B)+np.stack([np.sin(th)*o,0*th,np.cos(th)*o],1))(lg(y,.001,PS),cu(y,.0125),lg(y,0,PS).mean(0))
    F,p=loft(dip([cu(BT-.062,.002),cu(BT-.064,.0135),mx(BT-.045,.004),mx(BT-.018,.006),mx(BT+.006,.0075),mx(BT+.012,.005),mx(BT+.009,.001),cu(BT-.02,.004)],.012));p=p+vnoise(p,30)[:,None]*np.array([.001,.002,.001]);add('boot','boot cuff',F,p,one(N_,len(p)))
    for yy,tl in((.175,.0),(.262,.0),(BT-.085,.0)):
        F,p=loft([lg(yy+a,b) for a,b in((-.0125,-.002),(-.012,.0055),(.012,.0055),(.0125,-.002))]);add('leather','boot strap',F,p,one(N_,len(p)));c=lg(yy,.0085)[int(40*(.25 if s else .75))];cc=np.array([fo[0],yy,fo[2]]);buckle('metal',c,frame(nz(c-cc)*[1,0,1]),.026,.03,.0045,one(N_,1)[0])
    # sole and heel
    fp=hp[(hp[:,1]<.05)&((hp[:,0]>0) if s else (hp[:,0]<0))];c=np.array([(fp[:,0].min()+fp[:,0].max())/2,.036,(fp[:,2].min()+fp[:,2].max())/2]);th2=np.linspace(0,2*np.pi,48,endpoint=False);r=blur(cast(BO,c,ring(th2),.3),2)
    sole=lambda y,o,k=1:np.stack([c[0]+np.sin(th2)*(r+o)*k,np.full(48,y),c[2]+np.cos(th2)*(r+o)*k],1);rows=[sole(.036,-.002),sole(.034,.006),sole(.026,.0075),sole(.012,.0065),sole(.008,.003),sole(.008,0,.02)];F,p=loft(rows);z=p[:,2]-c[2];heel=(z<-.03)&(p[:,1]<.02);p[:,1]=np.where(heel,p[:,1]-.008,p[:,1]);p[:,1]=np.where((z>.07)&(p[:,1]<.02),p[:,1]+.006*sm(.07,.13,z),p[:,1]);add('leather','sole',F[:,::-1],p,one(F_,len(p)))
# ---- scarf: loose rolls round the neck, a knot, and one end down the chest
nt=88;ns=26;th=np.linspace(0,2*np.pi,nt,endpoint=False);ph2=np.linspace(0,2*np.pi,ns,endpoint=False);rows=[]
for a in th:
    fr=.5+.5*np.cos(a);c=np.array([np.sin(a)*(.083+.004*np.cos(2*a)),nbx+.03-.045*fr+.006*np.sin(3*a),nb[2]+.008+np.cos(a)*(.082+.014*fr)]);o=np.array([np.sin(a),0,np.cos(a)]);r=1+.17*np.sin(ph2*4+a*2+np.sin(a*3)*.7)+.09*np.sin(ph2*7-a*3)+.05*np.sin(ph2*2+a*5);rows.append(c+np.outer(np.cos(ph2)*.0235*r,o)+np.outer(np.sin(ph2)*(.032+.006*fr)*r,[0,1,0]))
rows.append(rows[0]);F,p=loft(rows);p=p+vnoise(p,45)[:,None]*np.array([.0025,.0035,.0025]);add('scarf','scarf',F,p,mixw(len(p),torso=.82,head=.18))
kc=np.array([.045,nbx-.045,nb[2]+.112]);F,p=box(kc,(.05,.045,.04),k=2.3,n=8);p=p+vnoise(p,60)[:,None]*.004;add('scarf','knot',F,p,mixw(len(p),torso=1.))
m=20;xs=np.linspace(-1,1,13);yy=np.linspace(kc[1]-.004,kc[1]-.25,m);rows=[]
for i,y in enumerate(yy):
    u=i/(m-1);wd=.017+.026*sm(0,.4,u);cx=kc[0]+.012*u;x=cx+xs*wd;z=lay(x,np.full(13,y),0,JT)[:,2].max()+.0105+.010*(1-u);rows.append(np.stack([x,y+0*xs-.012*np.abs(xs)*u,z+np.cos(xs*7+u*2)*.0045*(1-.4*u)],1))
F,p=loft(rows,False);add('scarf','scarf end',F[:,::-1],p,jweights(p))
for i in range(12):
    b=np.array(rows[-1][min(i,12)]);q=[b+[np.sin(i*2.1+k)*.0015*k,-.0065*k,0] for k in range(6)];tube('scarf','fringe',q,[.0026,.0026,.0024,.0022,.002,.0004],jweights([b])[0]) if i<0 else None
if __name__=='__main__':
    pickle.dump((PARTS,HIGH),open('parts.pkl','wb'));tot={}
    for a,b,F,p,w in PARTS:tot[a]=tot.get(a,0)+len(F)*2;assert np.isfinite(p).all(),b
    print('triangles',tot,sum(tot.values()))
    reset();col=dict(coat='a8452f',trim='cdb48a',pants='3a3540',boot='4a3022',leather='5a3a22',metal='c9a25a',scarf='2f7d78');obj('b',apose(P0,WG)[:13380],BF,mat('s','c08a68',.6))
    for a,b,F,p,w in PARTS:
        if b in HIGH:F,p=HIGH[b]
        o=obj(b,p,F,mat(a,col[a],.35 if a=='metal' else .85,.8 if a=='metal' else 0))
    shots('w2',[((0,1.2,3.6),(0,.95,0)),((2.6,1.2,2.4),(0,.95,0)),((-2.4,1.2,-2.6),(0,.95,0)),((.35,1.45,1.35),(0,1.3,0)),((-.7,.9,1.3),(-.05,.95,0)),((.9,.5,.9),(.1,.25,0))],(420,560),12,32)
