# Bakes the realistic people used by the game from MakeHuman's CC0 assets.
# usage: python3 people.py <makehuman data folder> <out folder> [names]
import sys,json,base64,io,os
import numpy as np,trimesh
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw
D,OUT=sys.argv[1]+'/',sys.argv[2]+'/'
os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(7)
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))

# ---------- source files ----------
V0=[];VT=[];GR={};g=''
for l in open(D+'3dobjs/base.obj'):
    p=l.split()
    if l.startswith('v '):V0.append([float(x) for x in p[1:4]])
    elif l.startswith('vt '):VT.append([float(x) for x in p[1:3]])
    elif l.startswith('g '):g=p[1]
    elif l.startswith('f '):GR.setdefault(g,[]).append([[int(y)-1 for y in x.split('/')[:2]] for x in p[1:]])
V0=np.array(V0);VT=np.array(VT);NV=len(V0)
def grp(*n):
    f=np.array([q if len(q)==4 else q+[q[2]] for k in n for q in GR[k]]);return f[:,:,0],f[:,:,1]
SK=json.load(open(D+'rigs/default.mhskel'));WT=json.load(open(D+'rigs/default_weights.mhw'))['weights']
BN=list(SK['bones']);BI={b:i for i,b in enumerate(BN)}
W0=np.zeros((NV,len(BN)))
for b,ws in WT.items():
    for i,w in ws:W0[int(i),BI[b]]=w
_t={}
def target(n):
    if n not in _t:
        d=np.zeros((NV,3))
        for l in open(D+'targets/'+n+'.target'):
            if l[0]!='#' and l.strip():
                p=l.split();d[int(p[0])]=[float(x) for x in p[1:4]]
        _t[n]=d
    return _t[n]
none=W0.sum(1)<.01
if none.any():
    ok=np.where(~none[:13380])[0];W0[none]=W0[ok[cKDTree(V0[ok]).query(V0[none])[1]]]
W0/=W0.sum(1,keepdims=True)

# ---------- one body ----------
def body(sex,age,eth,muscle=0,weight=0,feat={}):
    V=V0.copy();ages={'young':1} if isinstance(age,str) and age=='young' else age
    for a,w in ages.items():
        for e,q in eth.items():V+=w*q*target(f'macrodetails/{e}-{sex}-{a}')
        U=lambda m,k:target(f'macrodetails/universal-{sex}-{a}-{m}muscle-{k}weight')
        x=U('average','average')*(1-muscle-abs(weight))
        if muscle:x=x+U('max','average')*muscle
        if weight:x=x+U('average','max' if weight>0 else 'min')*abs(weight)
        V+=w*x
    for k,w in feat.items():
        for n in ([k.replace('*','l'),k.replace('*','r')] if '*' in k else [k]):V+=w*target(n)
    return V
joint=lambda V,n:V[SK['joints'][n]].mean(0)
def rot(ax,a):
    x,y,z=nz(np.array(ax,float));c,s=np.cos(a),np.sin(a);t=1-c
    return np.array([[t*x*x+c,t*x*y-s*z,t*x*z+s*y],[t*x*y+s*z,t*y*y+c,t*y*z-s*x],[t*x*z-s*y,t*y*z+s*x,t*z*z+c]])
def arc(a,b):
    a,b=nz(a),nz(b);c=np.cross(a,b);return rot(c if np.linalg.norm(c)>1e-6 else [1,0,0],np.arccos(np.clip(a@b,-1,1)))
GRIP={}
def fist(H,T,W,q,wr,B0,R0=None):
    from scipy.optimize import minimize
    k=GRIP['unit'];rad=.0175*k;kr=[W@(H[f'finger{f}-1.{q}']-wr) for f in(2,3,4,5)];W=arc(kr[0]-kr[3],[0,0,1.])@W;R={'wrist.'+q:W};pt=lambda b,e='h':W@((H if e=='h' else T)[b]-wr)      # hand frame, wrist at 0
    kn=np.mean([pt(f'finger{f}-1.{q}') for f in(2,3,4,5)],0);ks=np.array([pt(f'finger{f}-1.{q}') for f in(2,3,4,5)]);print('knuckles cm',np.round(ks/k*100,1).tolist());c=np.array([ks[:,0].min()-rad-.0105*k,ks[:,1].max()-.016*k]);z=np.array([0,0,1.]);GRIP['c']=(c,kn[2],rad)
    for f in range(2,6):
        t=(.0095,.0095,.009,.008)[f-2]*k;L=[pt(f'finger{f}-{j}.{q}') for j in(1,2,3)]+[pt(f'finger{f}-3.{q}','t')]
        d0=nz(L[3]-L[0]);print(f,'points at',np.round(d0,2));d1=nz(d0*[1,1,.12]+[0,0,(.0,.0,.0,.0)[f-2]]);S=arc(d0,d1);L=[L[0]+S@(x-L[0]) for x in L]
        def chain(a):
            p=[L[0]];M=np.eye(3);A=[]
            for j in range(3):M=rot([0,0,1],-a[j])@M;A.append(M);p.append(p[-1]+M@(L[j+1]-L[j]))
            return p,A
        def cost(a):
            p,_=chain(a);e=0
            for j in range(3):
                for u in(.35,.7,1.):
                    m=p[j]*(1-u)+p[j+1]*u;d=np.hypot(*(m[:2]-c))-rad-t;e+=(d/k)**2*(6 if d<0 else 1)*(1.5 if j==2 else 1)*(.3 if j==0 and u<.5 else 1)*1e4
            return e+.25*(a[1]-1.1)**2+.25*(a[2]-.8)**2+(max(0,-.7-a[0])**2+max(0,-.05-a[1])**2+max(0,-.05-a[2])**2+sum(max(0,x-1.6)**2 for x in a))*60
        g=[(x,y,w) for x in np.arange(-.7,1.2,.15) for y in np.arange(0,1.6,.15) for w in np.arange(0,1.4,.17)];a=minimize(cost,min(g,key=cost),method='Nelder-Mead',options=dict(maxiter=600)).x;_,A=chain(a);print('finger',f,np.round(a,2),'left over',round(cost(a),2))
        for j in(1,2,3):R[f'finger{f}-{j}.{q}']=A[j-1]@S@W
    L=[pt(f'finger1-{j}.{q}') for j in(1,2,3)]+[pt(f'finger1-3.{q}','t')];zi=pt(f'finger2-1.{q}')[2]
    def thumb(a):
        M=rot([1,0,0],a[0])@rot([0,1,0],a[1])@rot([0,0,1],a[2]);p=[L[0]];A=[M];p.append(p[-1]+M@(L[1]-L[0]));ax=nz(M@np.cross(L[1]-L[0],np.array([-1.,-.4,0])))
        for j in(1,2):M=rot(ax,a[2+j])@M;A.append(M);p.append(p[-1]+M@(L[j+1]-L[j]))
        return p,A
    goal=np.array([c[0]-(rad+.0125*k)*.92,c[1]+(rad+.0125*k)*.45,zi+.004*k])
    def cost(a):
        p,_=thumb(a);e=((p[3]-goal)**2).sum()/k**2*2e4
        for j in(1,2):
            for u in(.0,.5,1.):
                m=p[j]*(1-u)+p[j+1]*u;d=np.hypot(*(m[:2]-c))-rad-.0115*k;e+=(d/k)**2*1e4*(20 if d<0 else .7)
        return e+.9*(a[0]**2+a[1]**2+a[2]**2)+.4*((a[3]-.35)**2+(a[4]-.45)**2)+20*sum(max(0,-x-.1)**2+max(0,x-1.2)**2 for x in a[3:])
    from scipy.optimize import differential_evolution
    best=differential_evolution(cost,[(-.9,.9),(-1.6,1.0),(-1.3,.9),(-.1,1.0),(-.05,1.1)],seed=3,maxiter=70,popsize=14,tol=1e-6);p,A=thumb(best.x);print('thumb',np.round(best.x,2),'left over',round(best.fun,2),'tip off by',np.round((p[3]-goal)/k*100,1),'cm')
    for j in(1,2,3):R[f'finger1-{j}.{q}']=A[j-1]@W
    return R
def posed(V,grip):
    """arms straight down, palms in, fingers relaxed (or closed round a staff on +x)"""
    H={b:joint(V,SK['bones'][b]['head']) for b in BN};T={b:joint(V,SK['bones'][b]['tail']) for b in BN}
    M={};kids={b:[c for c in BN if SK['bones'][c]['parent']==b] for b in BN};R={}
    for q,s in(('L',1),('R',-1)):
        sh,el,wr=H['upperarm01.'+q],H['lowerarm01.'+q],H['wrist.'+q];up=nz(np.array([s*.17,-1,0]));dn=nz(np.array([s*.05,-1,.03]))
        A=arc(el-sh,up);R['clavicle.'+q]=np.eye(3);R['upperarm01.'+q]=A
        B=arc(A@(wr-el),dn)@A
        # twist so the palm looks at the body
        a,b,c=[B@(H['metacarpal%d.%s'%(i,q)]-wr) for i in(1,2,4)] if False else [B@(H['finger2-1.'+q]-wr),B@(H['finger5-1.'+q]-wr),0]
        w=(a-b);w=w-dn*(w@dn);want=np.array([0,0,1.]);want-=dn*(want@dn);ang=np.arctan2(np.cross(w,want)@dn,w@want)
        R['lowerarm01.'+q]=rot(dn,ang*.4)@B;R['lowerarm02.'+q]=rot(dn,ang*.75)@B;W=rot(dn,ang)@B;R['wrist.'+q]=W
        if grip and s>0:R.update(fist(H,T,W,q,wr,B));continue
        cu=(.42,.62,.4)
        ax=np.array([0,0,1.])*s
        for f in range(2,6):
            acc=W
            for j in(1,2,3):
                acc=rot(ax,-cu[j-1]*(1+.05*(f-3)))@acc;R[f'finger{f}-{j}.{q}']=acc
        th=W
        for j,a in((1,.25),(2,.35),(3,.4)):
            th=rot(np.array([0,.35*1,1.])*s,-a*(1.25 if grip and s>0 else .35))@th;R[f'finger1-{j}.{q}']=th
    def go(b,PR,Pt):
        Rb=R.get(b,PR);h=PR@H[b]+Pt;t=h-Rb@H[b];M[b]=(Rb,t)
        for c in kids[b]:go(c,Rb,t)
    go('root',np.eye(3),np.zeros(3))
    out=np.zeros_like(V)
    for b,(r,t) in M.items():
        w=W0[:,BI[b]]
        if w.any():out+=w[:,None]*(V@r.T+t)
    J={b:M[b][0]@H[b]+M[b][1] for b in BN};return out,J

# ---------- game skeleton ----------
GB=['b','torso','head','L0','L1','N0','N1','F0','F1','A0','A1','E0','E1','H0','H1']
def game(b):
    s='1' if b.endswith('.L') else '0';n=b.split('.')[0]
    if n in('root','pelvis','spine05','spine04'):return[('b',1)]
    if n=='spine03':return[('b',.4),('torso',.6)]
    if n in('spine02','spine01','breast','clavicle','shoulder01'):return[('torso',1)]
    if n=='neck01':return[('torso',.75),('head',.25)]
    if n=='neck02':return[('torso',.45),('head',.55)]
    if n=='neck03':return[('torso',.15),('head',.85)]
    if n.startswith('upperarm'):return[('A'+s,1)]
    if n.startswith('lowerarm'):return[('E'+s,1)]
    if n.startswith(('wrist','metacarpal','finger')):return[('H'+s,1)]
    if n.startswith('upperleg'):return[('L'+s,1)]
    if n.startswith('lowerleg'):return[('N'+s,1)]
    if n.startswith(('foot','toe')):return[('F'+s,1)]
    return[('head',1)]
MAP=np.zeros((len(BN),len(GB)))
for b in BN:
    for k,w in game(b):MAP[BI[b],GB.index(k)]+=w
WG=W0@MAP;G_=lambda *n:WG[:,[GB.index(x) for x in n]].sum(1)

# ---------- mesh helpers ----------
def compact(F,*arrs):
    u,i=np.unique(F,return_inverse=True);return(i.reshape(F.shape),u,*[a[u] for a in arrs])
def tri(F):t=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]);return t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
def vn(P,T):
    n=np.zeros_like(P);f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for k in range(3):np.add.at(n,T[:,k],f)
    return nz(n)
def edges(F):return np.unique(np.sort(np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0)
def smooth(P,F,n,k=.5,fix=None):
    E=edges(F);c=np.zeros(len(P));np.add.at(c,E[:,0],1);np.add.at(c,E[:,1],1)
    for _ in range(n):
        s=np.zeros_like(P);np.add.at(s,E[:,0],P[E[:,1]]);np.add.at(s,E[:,1],P[E[:,0]]);q=P+k*(s/np.maximum(c,1)[:,None]-P)
        P=q if fix is None else np.where(fix[:,None],P,q)
    return P
def rim(F):
    E=np.sort(np.concatenate([F[:,[i,(i+1)%4]] for i in range(4)]),1);u,c=np.unique(E,axis=0,return_counts=True);return np.unique(u[c==1])
def subdiv(F,*A):
    E=edges(F);k={tuple(e):i for i,e in enumerate(E)};n=len(A[0]);A=[np.concatenate([a,(a[E[:,0]]+a[E[:,1]])/2,a[F].mean(1)]) for a in A]
    e=np.array([[k[tuple(sorted((q[i],q[(i+1)%4])))] for i in range(4)] for q in F.tolist()])+n;c=np.arange(len(F))+n+len(E)
    return(np.concatenate([np.stack([F[:,i],e[:,i],c,e[:,(i+3)%4]],1) for i in range(4)]),*A)
def grid(P,closed):
    r,c=P.shape[:2];i,j=np.meshgrid(np.arange(r-1),np.arange(c if closed else c-1),indexing='ij');a=i*c+j;b=i*c+(j+1)%c
    return np.stack([a,b,b+c,a+c],-1).reshape(-1,4)
def vnoise(p,s):
    p=p*s;i=np.floor(p).astype(int);f=p-i;f=f*f*(3-2*f);h=lambda q:(lambda x:x-np.floor(x))(np.sin(q@np.array([127.1,311.7,74.7]))*43758.5453);o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):o=o+h(i+[a,b,c])*np.where(a,f[:,0],1-f[:,0])*np.where(b,f[:,1],1-f[:,1])*np.where(c,f[:,2],1-f[:,2])
    return o*2-1
def shell(P,T,y,th,cy,off):
    """outer radius of a body slice, seen from the vertical axis at z=cy"""
    d=np.stack([np.sin(th),np.zeros_like(th),np.cos(th)],1);o=np.tile([0,y,cy],(len(th),1))+d*3.;m=trimesh.Trimesh(P,T,process=False)
    loc,ri,_=m.ray.intersects_location(o,-d,multiple_hits=False);r=np.full(len(th),np.nan);r[ri]=np.hypot(loc[:,0],loc[:,2]-cy)
    ok=~np.isnan(r)
    if not ok.any():return np.full(len(th),.1)+off
    return np.interp(np.arange(len(th)),np.where(ok)[0],r[ok])+off

# ---------- people ----------
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cast.py')).read())
def bake(name):
    L=CAST[name];V=body(L['sex'],L['age'],L['eth'],L.get('muscle',0),L.get('weight',0),L.get('feat',{}));GRIP['unit']=(V[:13380,1].max()-V[15328:18002,1].min())/L['h'];P,J=posed(V,L.get('staff'))
    foot=P[15328:18002,1].min();k=L['h']/(P[:13380,1].max()-foot);off=np.array([0,foot,0]);sole=.025
    m=lambda q:(q-off)*k+[0,sole,0]
    P=m(P);J={b:m(q) for b,q in J.items()};parts={}
    def add(n,F,p,w,uv=None,ao=1,**o):
        parts[n]=dict(F=F,P=p,W=w,uv=uv,ao=np.broadcast_to(ao,len(p)).astype(float),**o) if n not in parts else dict(parts[n],F=np.concatenate([parts[n]['F'],F+len(parts[n]['P'])]),P=np.concatenate([parts[n]['P'],p]),W=np.concatenate([parts[n]['W'],w]),uv=None if uv is None else np.concatenate([parts[n]['uv'],uv]),ao=np.concatenate([parts[n]['ao'],np.broadcast_to(ao,len(p))]))
    allT=tri(grp('body')[0]);BNn=vn(P[:13380],allT)
    # --- skin: head, neck, hands
    F,U=grp('body');hd=G_('head')>.12;hn=G_('H0','H1')>.35;nk=J['neck01'][1]-.03*L['h']/1.8
    kh=(hd[F]&(P[F][:,:,1]>nk)).all(1)|(((WG[F][:,:,1]+WG[F][:,:,2]>.9)&(P[F][:,:,1]>nk-.05)).all(1));kn=hn[F].all(1)
    fh=np.stack([F[kh],U[kh]],-1).reshape(-1,2);key,inv=np.unique(fh,axis=0,return_inverse=True);inv=inv.reshape(-1,4)
    uv=VT[key[:,1]];uvh=np.stack([(uv[:,0]-.635)/.365,(uv[:,1]-.14)/.69],1);body_neck=uv[:,0]<.6;uvh[body_neck]=[.02,.5]
    eye=nz(np.zeros(3));EY=(P[14598:14670].mean(0),P[14670:14742].mean(0));ey=EY[0][1];top=P[:13380,1].max()
    if not L.get('heron'):
        add('skin',inv,P[key[:,0]],WG[key[:,0]],uvh,src=key[:,0]) if False else parts.__setitem__('skin',dict(F=inv,P=P[key[:,0]],W=WG[key[:,0]],uv=uvh,ao=np.ones(len(key)),src=key[:,0],N=BNn[key[:,0]]))
    Fh,ui=compact(F[kn]);hp=dict(F=Fh,P=P[ui],W=WG[ui],uv=np.tile([.02,.5],(len(ui),1)),ao=np.ones(len(ui)),src=ui,N=BNn[ui])
    if L.get('heron'):add('leather',Fh,P[ui]+BNn[ui]*.002,WG[ui])
    else:
        s=parts['skin'];n=len(s['P']);parts['skin']={q:np.concatenate([s[q],hp[q]+(n if q=='F' else 0)]) for q in s}
    # --- cloth from the tights shell
    F,_=grp('helper-tights');T,ti,TP,TW=compact(F,P,WG);TN=vn(TP,tri(T));gi=lambda *n:TW[:,[GB.index(x) for x in n]].sum(1)
    arm=gi('A0','A1','E0','E1');leg=gi('L0','L1','N0','N1','F0','F1');hand=gi('H0','H1');hipy=J['upperleg01.L'][1];wy=J['spine04'][1]+.01;kny=J['lowerleg01.L'][1];any_=J['foot.L'][1]
    solid=np.concatenate([TP,P[:13380]]);solidT=np.concatenate([tri(T),allT+len(TP)])
    torso_only=tri(T[(arm[T]<.3).all(1)&(TP[T][:,:,1]>kny).all(1)])
    # coat body and sleeves
    c=(TP[T][:,:,1]>hipy-.02).all(1)&((hand[T]<.5).all(1))&((leg[T]<.75).all(1));Fc,ui=compact(T[c]);p=TP[ui];w=TW[ui];n=TN[ui];Fc,p,w,n=subdiv(Fc,p,w,n);r=rim(Fc);fx=np.zeros(len(p),bool);fx[r]=1
    a=w[:,[GB.index(x) for x in('A0','A1','E0','E1')]].sum(1);e=w[:,[GB.index(x) for x in('E0','E1')]].sum(1)
    p=p+nz(n)*(.010+.007*a+.008*e*sm(J['lowerarm01.L'][1],J['wrist.L'][1],p[:,1]))[:,None];p=smooth(p,Fc,5,.5,fx);n=vn(p,tri(Fc))
    ely=J['lowerarm01.L'][1];fold=(np.exp(-((p[:,1]-ely)/.07)**2)*a*.9+np.exp(-((p[:,1]-wy-.05)/.06)**2)*(1-a)*.8+.3)
    q=p.copy();q[:,1]*=2.6;q[:,1]+=np.abs(p[:,0])*1.2;p=p+n*((vnoise(q,17)*.6+vnoise(q+5,34)*.4)*.0065*fold)[:,None]
    cuff=(np.abs(p[:,1]-J['wrist.L'][1])<.055)&(a>.5);cf=cuff[Fc].all(1)
    add('coat',*[x for x in compact(Fc[~cf],p,w) if x.ndim==2][:1],*compact(Fc[~cf],p,w)[2:])
    x=compact(Fc[cf],p+n*.006,w);add('trim',x[0],x[2],x[3])
    # trousers
    c=(TP[T][:,:,1]<wy+.03).all(1)&(arm[T]<.3).all(1)&(hand[T]<.3).all(1)&(TP[T][:,:,1]>any_-.02).all(1);Fc,ui=compact(T[c]);p,w,n=TP[ui],TW[ui],TN[ui];p=p+nz(n)*.006;p=smooth(p,Fc,1)
    n=vn(p,tri(Fc));q=p.copy();q[:,1]*=2.4;p=p+n*(vnoise(q,20)*.006*(.35+np.exp(-((p[:,1]-kny)/.09)**2)))[:,None];add('pants',Fc,p,w)
    # boots: shaft, cuff, sole
    bt=kny-.075*L['h']/1.8;c=(TP[T][:,:,1]<bt).all(1);Fc,ui=compact(T[c]);Fc,p,w,n=subdiv(Fc,TP[ui],TW[ui],TN[ui]);n=nz(n);p=smooth(p+n*.013,Fc,4,.5,None)
    p=p+vn(p,tri(Fc))*(vnoise(p*[1,2.5,1],26)*.003*sm(.05,.16,p[:,1])*(1-sm(any_+.1,any_+.16,p[:,1])))[:,None]
    lo=1-sm(.018,.05,p[:,1]);p[:,1]=np.where(p[:,1]<.035,np.minimum(p[:,1],.012),p[:,1]);add('boot',Fc,p,w,ao=1-.35*lo)
    for s,q in((0,'R'),(1,'L')):
        cx,cz=J['lowerleg01.'+q][0]*.6+J['foot.'+q][0]*.4,(J['lowerleg01.'+q][2]+J['foot.'+q][2])/2;th=np.linspace(0,2*np.pi,28,endpoint=False);sh=TP-[cx,0,cz];one=tri(T[(TP[T][:,:,0]*(1 if s else -1)>0).all(1)]);rr=[]
        for y,o in((bt-.05,.016),(bt-.055,.026),(bt+.012,.03),(bt+.018,.024),(bt+.008,.016)):
            r_=shell(sh,one,min(y,bt),th,0,o);rr.append(np.stack([np.sin(th)*r_+cx,np.full(28,y),np.cos(th)*r_+cz],1))
        rr=np.array(rr);w=np.zeros((28*5,15));w[:,GB.index('N%d'%s)]=1;add('leather',grid(rr,1),rr.reshape(-1,3),w)
    # belt with buckle, hanging tail
    th=np.linspace(0,2*np.pi,48,endpoint=False);cz=TP[(np.abs(TP[:,1]-wy)<.03)&(arm<.2),2].mean();cp=parts['coat'];ct=tri(cp['F'][(cp['W'][cp['F']][:,:,[9,10,11,12]].sum(2)<.3).all(1)])
    wb=np.zeros(15);wb[0]=1;wbm=wb.copy();wbm[[0,1]]=[.75,.25]
    base=shell(cp['P'],ct,wy,th,cz,0);base=gaussian_filter(base,1.5,mode='wrap')
    rr=np.array([np.stack([np.sin(th)*(base+o),np.full(48,wy+y),np.cos(th)*(base+o)+cz],1) for y,o in((-.03,.0),(-.028,.013),(.022,.012),(.025,0))]);add('leather',grid(rr,1),rr.reshape(-1,3),np.tile(wbm,(192,1)))
    def box(n,c,s,w,R=np.eye(3)):
        b=trimesh.creation.box(s);b=b.subdivide() if max(s)>.2 else b;f=np.concatenate([b.faces,b.faces[:,2:]],1)
        u=f[:,[0,1,2]].reshape(-1);add(n,np.stack([np.arange(len(u))[i::3] for i in(0,1,2,2)],1),(b.vertices[u]@R.T)+c,np.tile(w,(len(u),1)))
    fz=cz+base[0]+.014
    for a_ in((-.026,0,.007,.056),(.026,0,.007,.056),(0,.026,.056,.007),(0,-.026,.056,.007),(0,0,.005,.05)):box('metal',np.array([a_[0],wy+a_[1]-.003,fz]),[a_[2],a_[3],.009],wbm)
    # pouch on the hip
    i=11;pp=np.array([np.sin(th[i])*(base[i]+.035),wy-.075,np.cos(th[i])*(base[i]+.035)+cz]);R=rot([0,1,0],th[i]);box('leather',pp,[.1,.11,.045],wb,R);box('leather',pp+R@[0,.03,.006],[.108,.055,.047],wb,R);box('metal',pp+R@[0,.008,.031],[.014,.014,.006],wb,R)
    # coat skirt (draped live in the game): rows down from the belt, open at the front
    n=72;th=np.linspace(.035,2*np.pi-.035,n);rows=16;ln=L.get('skirt',.52)*L['h']/1.8;R_=[];prev=0
    for i in range(rows):
        t=i/(rows-1);y=wy-.012-ln*t;r_=shell(cp['P'] if y>hipy else TP,ct if y>hipy else torso_only,max(y,hipy-.05),th,cz,.012);r_=gaussian_filter(r_,3,mode='nearest');r_=np.maximum(r_,prev);prev=r_
        R_.append(r_+.105*t**1.2*L['h']/1.8+(np.cos(th*11+np.sin(th*3)*1.3)*.6+np.cos(th*19+1)*.3)*.017*sm(.12,1,t))
    R_=np.array(R_);bk=sm(.3,1,-np.cos(th));Y=np.array([[wy-.012-ln*i/(rows-1)*(1+.16*bk[j]) for j in range(n)] for i in range(rows)])
    sk=np.stack([np.sin(th)*R_,Y,np.cos(th)*R_+cz],-1);skirt=dict(rows=rows,cols=n,cz=float(cz),y=float(wy))
    # mantle over the shoulders and standing collar
    nb=J['neck01'];sy=J['upperarm01.L'][1]
    al=np.concatenate([cp['P']]);at=tri(cp['F'])
    if L.get('mantle'):
        n2=64;th2=np.linspace(.16,2*np.pi-.16,n2);mz=nb[2];rr=[];pr=0;H0=nb[1]+.012;H1=sy-L['mantle']
        for i in range(12):
            t=i/11;y=H0+(H1-H0)*t**1.25;r_=shell(al,at,y,th2,mz,.012+.012*t);r_=gaussian_filter(r_,1.2,mode='nearest');r_=np.maximum(r_,pr+.004);pr=r_;rr.append(np.stack([np.sin(th2)*(r_+np.cos(th2*9)*.007*t),np.full(n2,y)-.03*t*np.cos(th2)**8,np.cos(th2)*(r_+np.cos(th2*9)*.007*t)+mz],1))
        rr=np.array(rr);p=rr.reshape(-1,3);tr=cKDTree(cp['P']);_,ix=tr.query(p,k=8);w=cp['W'][ix].mean(1);z=w[:,9:13].sum(1)*.25;w[:,9:13]*=.75;w[:,1]+=z;f=grid(rr,0)[:,::-1];add('trim',f,p,w)
    n3=40;th3=np.linspace(.3,2*np.pi-.3,n3);rr=[]
    for y,o in((-.03,.010),(.0,.012),(.03,.016),(.058,.026),(.056,.034),(.02,.030),(-.01,.03)):
        r_=gaussian_filter(shell(solid,solidT,nb[1]+min(y,.02)+.0,th3,nb[2],o),2.,mode='nearest');rr.append(np.stack([np.sin(th3)*r_,nb[1]+y-.02*np.cos(th3).clip(0),np.cos(th3)*r_+nb[2]],1))
    rr=np.array(rr);w=np.zeros((len(rr)*n3,15));w[:,1]=1;add('coat',grid(rr,0)[:,::-1],rr.reshape(-1,3),w)
    # front placket and buttons follow the chest
    ys=np.linspace(wy+.03,nb[1]-.035,16);fz_=np.array([shell(cp['P'],ct,y,np.array([-.12,0,.12]),0,.004)[1] for y in ys]);fz_=gaussian_filter(fz_,1,mode='nearest');rr=np.array([np.stack([np.full(16,x),ys,fz_-abs(x)*.12+o],1) for x,o in((-.022,-.004),(-.02,.004),(.02,.004),(.022,-.004))]);w=np.zeros((64,15));w[:,1]=sm(wy,wy+.12,rr[:,:,1].reshape(-1));w[:,0]=1-w[:,1];add('trim',grid(rr,0)[:,::-1],rr.reshape(-1,3),w)
    for y,z in list(zip(ys,fz_))[2::4]:
        b=trimesh.creation.icosphere(1,.0085);f=np.concatenate([b.faces,b.faces[:,2:]],1);ww=np.zeros(15);ww[1]=1;add('metal',f,b.vertices*[1,1,.6]+[0,y,z+.006],np.tile(ww,(len(b.vertices),1)))
    # --- eyes and lashes
    meta={}
    if not L.get('heron'):
        ev=[];et=[];ef=[]
        for l in open(D+'eyes/high-poly/high-poly.obj'):
            a=l.split()
            if l.startswith('v '):ev.append(a[1:4])
            elif l.startswith('vt '):et.append([float(x) for x in a[1:3]])
            elif l.startswith('f '):ef.append([[int(y)-1 for y in x.split('/')[:2]] for x in a[1:]])
        on=0;fit=[]
        for l in open(D+'eyes/high-poly/high-poly.mhclo'):
            if l.startswith('verts'):on=1;continue
            if on:
                a=l.split()
                if len(a)<6:
                    if len(a)==1 and fit:fit.append(None)
                    elif fit:break
                    continue
                fit.append([float(x) for x in a[:9]]+[0]*(9-len(a[:9])))
        sc=[abs(V[a,i]-V[b,i])/d for a,b,d,i in((5399,11998,1.6482,0),(791,881,2.7213,1),(962,5320,2.2795,2))]
        q=np.array([f for f in fit if f]);ii=q[:,:3].astype(int);ep=(P[ii]*q[:,3:6,None]).sum(1)+q[:,6:9]*np.array(sc)*k
        f=np.array([x if len(x)==4 else x+[x[2]] for x in ef]);tv=np.array(et);f=f[~((tv[f[:,:,1]][:,:,0]>.85)&(tv[f[:,:,1]][:,:,1]<.16)).all(1)];ky,inv=np.unique(f.reshape(-1,2),axis=0,return_inverse=True);w=np.zeros((len(ky),15));w[:,2]=1
        add('eye',inv.reshape(-1,4),ep[ky[:,0]],w,np.array(et)[ky[:,1]])
        for gN in('helper-l-eyelashes-1','helper-l-eyelashes-2','helper-r-eyelashes-1','helper-r-eyelashes-2'):
            F,U=grp(gN);ky,inv=np.unique(np.stack([F,U],-1).reshape(-1,2),axis=0,return_inverse=True);u=VT[ky[:,1]];p=P[ky[:,0]];d=cKDTree(P[:13380]).query(p)[0];o=np.argsort(p[:,0]);x=(p[:,0]-p[:,0].min())/np.ptp(p[:,0]);add('lash',inv.reshape(-1,4),p,np.tile(np.eye(15)[2],(len(p),1)),np.stack([x,np.clip(d/max(d.max(),1e-6),0,1)],1))
        # blink: turn the lids round the eyeball
        s=parts['skin'];src=s['src'];bl=np.zeros_like(s['P']);lb=np.zeros_like(parts['lash']['P'])
        for q,c in(('L',EY[0]),('R',EY[1])):
            for bn,an in(('orbicularis03.'+q,.52),('orbicularis04.'+q,-.12)):
                Rm=rot([1,0,0],an);ww=np.clip(W0[src,BI[bn]]*1.25,0,1);bl+=ww[:,None]*((s['P']-c)@Rm.T+c-s['P'])
        near=cKDTree(s['P']).query(parts['lash']['P'])[1];parts['skin']['M']=bl;parts['lash']['M']=bl[near]
    # --- hair
    if L.get('hair'):hair(L,P,BNn,J,EY,top,cp,add,parts)
    # --- shading baked from nearby geometry
    TT=[];PP=[];o=0
    for nme,s in parts.items():
        if nme in('lash','hair','eye'):continue
        PP.append(s['P']);TT.append(tri(s['F'])+o);o+=len(s['P'])
    if 'hair' in parts and L.get('hair')!='short':h=parts['hair'];TT.append(tri(h['F'])+o);PP.append(h['P'])
    occ=trimesh.Trimesh(np.concatenate(PP),np.concatenate(TT),process=False)
    dirs=nz(rng.normal(size=(40,3)));out={'bones':{},'parts':{},'skirt':skirt}
    for nme,s in parts.items():
        N=s.get('N');N=vn(s['P'],tri(s['F'])) if N is None else N
        if nme=='hair':N=s['HN']
        elif nme not in('lash','eye','metal'):
            o=(s['P']+N*.004);d=dirs[None]*np.sign((dirs[None]*N[:,None]).sum(2))[...,None];hit=np.zeros(len(o));tot=0;R=occ.ray
            for j in range(40):
                dd=d[:,j];_,ri,tix=(lambda l,r,t:(l,r,t))(*R.intersects_location(o,dd,multiple_hits=False));dist=np.linalg.norm(_-o[ri],axis=1);cw=(dd*N).sum(1);x=np.zeros(len(o));x[ri]=np.clip(1-dist/.14,0,1);hit+=x*cw;tot=tot+cw
            s['ao']=s['ao']*np.clip(1-hit/tot*(1.0 if nme!='skin' else .8),.12,1)
        s['N']=N
    if 'skin' in parts:meta['skin']=paint(L,parts['skin'],P,BNn,EY,top,J)
    b64=lambda a:base64.b64encode(a.tobytes()).decode()
    for nme,s in parts.items():
        t=tri(s['F']);p=s['P'];w=s['W'];ix=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,ix,1);ww=ww/ww.sum(1,keepdims=True);ww=np.round(ww*255).astype(int);ww[:,0]+=255-ww.sum(1)
        q=dict(n=len(p),p=b64((p/2.5*32767).astype('<i2')),m=b64(np.round(s['N']*127).astype('i1')),a=b64(np.round(s['ao']*255).clip(0,255).astype('u1')),i=b64(t.astype('<u2')),j=b64(ix.astype('u1')),w=b64(ww.astype('u1')))
        assert len(p)<65535
        if s['uv'] is not None:q['u']=b64((np.clip(s['uv'],0,1)*65535).astype('<u2'))
        if 'M' in s:q['b']=b64(np.round(s['M']/.05*32767).clip(-32767,32767).astype('<i2'))
        out['parts'][nme]=q
    out['skirt']['p']=b64((sk.reshape(-1,3)/2.5*32767).astype('<i2'))
    B=lambda n:[round(float(x),4) for x in n];sd={'0':'R','1':'L'};out['bones']={'b':[0,0,0],'torso':B(J['spine03']),'head':B(J['neck02'])}
    for s,q in sd.items():
        for a,b in(('L','upperleg01'),('N','lowerleg01'),('F','foot'),('A','upperarm01'),('E','lowerarm01'),('H','wrist')):out['bones'][a+s]=B(J[b+'.'+q])
    out['grip']=B(np.mean([J['finger3-1.L'],J['finger4-1.L'],J['finger3-3.L']],0))
    if L.get('staff'):
        c,cz_,rad=GRIP['c'];out['grip']=B(J['wrist.L']+np.array([c[0],c[1],cz_])*k)
        if os.environ.get('DUMP'):np.savez(os.environ['DUMP'],P=P,WG=WG,tights=grp('helper-tights')[0],body=grp('body')[0],names=np.array(list(J)),J=np.array([J[b] for b in J]),grip=np.array(out['grip']),EY=np.array(EY))
    out['top']=float(top);out['eye']=B((EY[0]+EY[1])/2);out['neck']=B(nb);out['waist']=float(wy)
    if 'skin' in meta:out['skin']=meta['skin']
    json.dump(out,open(OUT+name+'.json','w'));print(name,{n:len(tri(s['F'])) for n,s in parts.items()},os.path.getsize(OUT+name+'.json')//1024,'KB')

# ---------- hair: textured strips combed over the skull ----------
def hair(L,P,N,J,EY,top,cp,add,parts):
    hd=np.where(WG[:13380,2]>.6)[0];hp,hn=P[hd],N[hd];ey=EY[0][1];cen=np.array([0,ey+.02,(hp[:,2].max()+hp[:,2].min())/2-.01]);S=(top-ey)
    body_=np.concatenate([hp,cp['P'][::2]]);bn=np.concatenate([hn,vn(cp['P'],tri(cp['F']))[::2]]);tree=cKDTree(body_)
    d=hp-cen;fr=np.arctan2(np.abs(d[:,0]),d[:,2]);rel=(hp[:,1]-ey)/S
    # hairline: high on the forehead, down past the ears, to the nape
    line=np.interp(fr,[0,.45,.8,1.05,1.3,1.6,1.9,2.3,3.15],[.60,.62,.5,.2,.02,.25,-.35,-.75,-.8]);mask=(rel>line)&(np.linalg.norm(d/[1,1.25,1],axis=1)>.045)
    out=(hn*nz(d)).sum(1)>.35;roots=np.where(mask&out)[0];parts['skin']['scalp']=hd[mask&out]
    parts['skin']['line']=(cen,S,ey)
    style=L['hair'];cards=[]
    def trace(p,comb,n,step,lift,grav,wid,curl=0,stop=None,taper=1):
        pts=[p];nr=[];v=None;ph=rng.uniform(0,6)
        for i in range(n):
            q=pts[-1];ds,ix=tree.query(q,k=4);w=1/(ds+1e-4);nn=nz((bn[ix]*w[:,None]).sum(0)/w.sum());nr.append(nn);c=comb(q,i/n);c=c-nn*(c@nn)*(ds[0]<.05);g=grav(i/n);v_=nz(nz(c+1e-9)*(1-g)+np.array([0,-1,0])*g);v=v_ if v is None else nz(v*.55+v_*.45);q=q+v*step
            if curl:q=q+np.array([np.sin(i*1.3+ph),0,np.cos(i*1.1+ph)])*curl*(i/n)
            ds,ix=tree.query(q,k=4);w=1/(ds+1e-4);c0=(body_[ix]*w[:,None]).sum(0)/w.sum();nn=nz((bn[ix]*w[:,None]).sum(0));h=(q-c0)@nn;want=lift*(.35+.65*sm(0,.25,i/n)) if ds[0]<.12 else -1
            if h<want:q=q+nn*(want-h)
            pts.append(q)
            if stop is not None and np.linalg.norm(q-stop)<.022:break
        nr.append(nr[-1]);pts=np.array(pts);m=len(pts)
        if m<4:return
        pts=smooth1(pts,2);t=np.gradient(pts,axis=0);nr=np.array(nr);b=nz(np.cross(t,nr));u=rng.integers(0,4)/4;f=np.linspace(0,1,m);wd=wid*(1-.45*taper*f**2)*(.75+.25*sm(0,.1,f));a=pts-b*wd[:,None]/2;c=pts+b*wd[:,None]/2
        cards.append((a,c,f,u,nz(nr*.7+nz(pts-cen)*.5),lift))
    def smooth1(p,n):
        for _ in range(n):p=np.concatenate([p[:1],(p[:-2]+2*p[1:-1]+p[2:])/4,p[-1:]])
        return p
    pick=lambda n:hp[rng.choice(roots,n,p=prob)]
    prob=np.ones(len(roots));tr=cKDTree(hp[roots]);prob=np.array([1/len(x) for x in tr.query_ball_point(hp[roots],.018)]);prob/=prob.sum()
    zero=lambda t:0.;sc=S/.115
    if style=='tied':
        tie=np.array([0,ey+.015*sc,hp[:,2].min()-.018]);to=lambda q,t:tie-q
        for lay,(n,l,w) in enumerate(((230,.004,.03),(200,.009,.026),(120,.013,.018))):
            for p in pick(n):trace(p,to,26,.0115*sc,l*sc,zero,w*sc,0,tie,.5)
        fr_=roots[(fr[roots]<1.15)&(rel[roots]-line[roots]<.16)]
        for p in hp[rng.choice(fr_,90)]:trace(p,lambda q,t:np.array([np.sign(q[0]+1e-4)*.25,.35,-1]) if t<.25 else tie-q,28,.0115*sc,.012*sc,zero,.02*sc,0,tie,.5)
        # a braid down the back: three round strands crossing over, each made of six strips
        zt=tie[2];ctl=np.array([[0,tie[1],zt+.012],[-.004,tie[1]+.012,zt-.028],[-.012,tie[1]-.03,zt-.062],[-.022,tie[1]-.10,zt-.082],[-.032,tie[1]-.18,zt-.092],[-.040,tie[1]-.27,zt-.094],[-.046,tie[1]-.36,zt-.088],[-.05,tie[1]-.42,zt-.08]]);from scipy.interpolate import CubicSpline
        m=64;tt=np.linspace(0,1,m);cv=CubicSpline(np.linspace(0,1,len(ctl)),ctl)(tt);tg_=nz(np.gradient(cv,axis=0));sd_=nz(np.cross(tg_,np.array([0,0,1.]))*[1,1,1]);sd_=np.where(np.linalg.norm(sd_,axis=1,keepdims=True)<.5,[1.,0,0],sd_);bk_=nz(np.cross(sd_,tg_));fat=.6+.4*sm(0,.12,tt)-.42*sm(.55,1,tt)
        for s3 in range(3):
            ph=tt*2*np.pi*4.6+s3*2*np.pi/3;ce_=cv+sd_*(np.sin(ph)*.0155*fat)[:,None]+bk_*(np.sin(2*ph)*.0095*fat)[:,None];tn=nz(np.gradient(ce_,axis=0));u1=nz(np.cross(tn,bk_));u2=np.cross(tn,u1)
            for q3 in range(6):
                e_=[];[e_.append(ce_+(u1*np.cos(w3)+u2*np.sin(w3)*.82)*(.0165*fat)[:,None]) for w3 in((q3-.12)*np.pi/3,(q3+1.12)*np.pi/3)];wm=(q3+.5)*np.pi/3;cards.append((e_[0],e_[1],.10+.42*tt,(q3%4)/4,nz(u1*np.cos(wm)+u2*np.sin(wm)),.012))
        for i in range(26):
            a=rng.uniform(0,6.28);r=rng.uniform(0,.009);trace(cv[-1]+[np.cos(a)*r,.012,np.sin(a)*r],lambda q,t,a=a:np.array([np.cos(a)*.16,-1,np.sin(a)*.16+.05]),9,.011*sc,.004,lambda t:.4,.02*sc,.0012)
        for s in(-1,1):
            f_=roots[(np.abs(fr[roots]-.75)<.2)&(np.sign(hp[roots][:,0])==s)&(rel[roots]-line[roots]<.14)]
            for p in hp[rng.choice(f_,6)]:trace(p,lambda q,t,s=s:np.array([s*.6,-.35,.30]),12,.0125*sc,.009*sc,lambda t:.5+.4*t,.015*sc,.0016)
    if style in('long','bob'):
        n=dict(long=(24,.0165),bob=(17,.0145))[style];part=.02*sc
        def comb(q,t):
            s=np.sign(q[0]-part+1e-5);f=cen[2]-q[2];return np.array([s*1.,-.55,-.55 if q[2]>cen[2]-.02 else -.15])
        for lay,(m,l,w) in enumerate(((210,.005,.034),(230,.011,.03),(150,.017,.022))):
            for p in pick(m):trace(p,comb,n[0]+rng.integers(-2,3),n[1]*sc,l*sc,lambda t:.15+.75*sm(.12,.45,t),w*sc,L.get('wave',.0012))
    if style=='short':
        def comb(q,t):
            x,z=q[0],q[2]-cen[2];return np.array([x*2.5+.25,-.12-.6*sm(.0,.08,abs(x)),z*4+.25])
        for lay,(m,l,w,st) in enumerate(((330,.006,.024,6),(330,.013,.022,6),(200,.02,.018,6))):
            for p in pick(m):
                u=sm(ey,top,p[1]);trace(p,comb,st,.0085*sc*(.55+.75*u),l*sc*(.45+.65*u),lambda t:.2,w*sc,.003)
    if L.get('beard'):
        pass
    Pq=[];Fq=[];Uq=[];Nq=[];Aq=[];o=0
    for a,c,f,u,nn,l in cards:
        z=np.unique(np.r_[np.arange(0,len(a),2 if len(a)>9 else 1),len(a)-1]);a,c,f,nn=a[z],c[z],f[z],nn[z];m=len(a);Pq+=[a,c];Uq+=[np.stack([np.full(m,u+.005),1-f],1),np.stack([np.full(m,u+.245),1-f],1)];Nq+=[nn,nn];ao=(.45+.55*sm(.002,.014,l))*(.72+.28*sm(0,.2,f));Aq+=[ao,ao];i=np.arange(m-1);Fq.append(np.stack([i,i+m,i+m+1,i+1],1)+o);o+=2*m
    p=np.concatenate(Pq);w=np.zeros((len(p),15));lowp=1-sm(J['neck01'][1]-.05,J['neck03'][1]+.04,p[:,1]);w[:,2]=1-lowp*.55;w[:,1]=lowp*.55
    add('hair',np.concatenate(Fq),p,w,np.concatenate(Uq),np.concatenate(Aq));parts['hair']['HN']=np.concatenate(Nq)

# ---------- skin painting ----------
LIPS=None
def paint(L,s,P,N,EY,top,J,SZ=1280):
    uv,F,src=s['uv'],tri(s['F']),s['src'];nh=(uv[:,0]>.03);X=np.zeros((SZ,SZ,3));Nn=np.zeros((SZ,SZ,3));A=np.zeros((SZ,SZ));LP=np.zeros((SZ,SZ));SC=np.zeros((SZ,SZ));hit=np.zeros((SZ,SZ),bool)
    lip=np.zeros(13380);u=np.linalg.norm(target('mouth/mouth-upperlip-volume-incr')[:13380],axis=1);l=np.linalg.norm(target('mouth/mouth-lowerlip-volume-incr')[:13380],axis=1);lip=np.clip(np.maximum(u/u.max(),l/l.max())*1.6,0,1)
    sc=np.zeros(NV);sc[s.get('scalp',[])]=1;px=uv*[SZ,SZ]
    for t in F:
        if not nh[t].all():continue
        q=px[t];x0,y0=np.floor(q.min(0)).astype(int);x1,y1=np.ceil(q.max(0)).astype(int);x0=max(x0,0);y0=max(y0,0);x1=min(x1,SZ-1);y1=min(y1,SZ-1)
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));a,b,c=q;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9:continue
        w1=((gx-a[0])*(c[1]-a[1])-(c[0]-a[0])*(gy-a[1]))/d;w2=((b[0]-a[0])*(gy-a[1])-(gx-a[0])*(b[1]-a[1]))/d;w0=1-w1-w2;m=(w0>-.02)&(w1>-.02)&(w2>-.02);yy,xx=gy[m],gx[m];B=np.stack([w0[m],w1[m],w2[m]],1);i=src[t];X[yy,xx]=B@P[i];Nn[yy,xx]=B@N[i];LP[yy,xx]=B@lip[i];SC[yy,xx]=B@sc[i];hit[yy,xx]=1
    base=np.array([int(L['skin'][i:i+2],16) for i in(1,3,5)])/255.;lum=base.mean();img=np.tile(base,(SZ,SZ,1));p=X[hit];o=np.tile(base,(len(p),1));k=(top-EY[0][1])/.115
    def tone(m,mul):o[:]=o*(1-m[:,None])+o*np.array(mul)*m[:,None]
    gau=lambda c,r:np.exp(-(((p-c)/np.array(r)/k)**2).sum(1))
    tone(np.clip(.5+vnoise(p,45)*.35+vnoise(p,110)*.3,0,1)*.5,[.95,.90,.88]);tone(np.clip(vnoise(p,480)*.5+vnoise(p,900)*.5,0,1),[.93,.89,.87])
    ce=(EY[0]+EY[1])/2;nose=P[:13380][np.argmax(np.where(np.abs(P[:13380,0])<.01,P[:13380,2]*(WG[:13380,2]>.8),-9))];red=[1.04,.80,.76] if lum>.5 else [1.03,.85,.80]
    for sd,e in((1,EY[0]),(-1,EY[1])):
        tone(gau([e[0]*1.35,nose[1]-.0,e[2]+.0],[.026,.02,.05])*.62,red);tone(gau([e[0],e[1]-.013*k,e[2]+.012],[.02,.007,.03])*(.45+.4*L.get('old',0)),[.86,.74,.74]);tone(gau([e[0],e[1]+.012*k,e[2]+.012],[.02,.007,.03])*.4,[.90,.80,.76])
        a=e;d=np.linalg.norm((p-e)/[1,1,1],axis=1)
    tone(gau(nose,[.015,.012,.02])*.6,red);lp=LP[hit];mth=sm(.35,.75,lp);lc=np.array(L.get('lip',[.98,.68,.66]));o[:]=o*(1-mth[:,None]*.85)+o*lc*mth[:,None]*.85
    if L.get('freckle'):
        fk=sm(.42,.62,vnoise(p,260))*np.exp(-((p[:,1]-nose[1]-.012)/.022/k)**2)*(p[:,2]>ce[2]-.03);tone(fk*.6,[.72,.58,.50])
    if L.get('stubble'):tone(((p[:,1]<nose[1]-.008)&(p[:,2]>ce[2]-.07))*sm(.0,.5,vnoise(p,700))*.4,[.6,.6,.66])
    hc=np.array([int(L['hc'][i:i+2],16) for i in(1,3,5)])/255.*.62;h=sm(.25,.8,SC[hit]+vnoise(p,320)*.18);o[:]=o*(1-h[:,None]*.93)+hc*h[:,None]*.93
    img[hit]=o
    # eyebrows, drawn hair by hair on the face map
    tree=cKDTree(X[hit]);pxl=np.argwhere(hit);bc=np.array([int(L.get('brow',L['hc'])[i:i+2],16) for i in(1,3,5)])/255.*(.55 if not L.get('old') else .8);S=3;lay=Image.new('L',(SZ,SZ),0);dr=ImageDraw.Draw(lay);w=(EY[0][0]-EY[1][0])/2
    for sd in(-1,1):
        for i in range(330):
            t=rng.uniform(0,1);x=w*(.42+1.18*t);y=ce[1]+(.0195+.007*np.sin(min(t*1.35,1)*np.pi*.62)-.0085*sm(.62,1,t))*k;th=(.0046*(1-t**2.2*.8)+.0008)*k*L.get('browT',1);y+=rng.uniform(-th,th);a=np.array([x,y,0]);ang=1.25*(1-sm(0,.35,t))-.12-.45*sm(.55,1,t);ln_=.0075*k;b=a+np.array([np.cos(ang),np.sin(ang),0])*ln_
            q=[]
            for c in(a,b):
                r=np.abs(X[hit][:,:2]-[c[0]*sd,c[1]]).sum(1)+(X[hit][:,2]<ce[2]-.03)*9 if False else None;q.append([c[0]*sd,c[1],nose[2]])
            z=FZ(P,q);j=tree.query(z)[1];(y0,x0),(y1,x1)=pxl[j[0]],pxl[j[1]]
            if abs(x0-x1)+abs(y0-y1)<60:dr.line([(int(x0),int(y0)),(int(x1),int(y1))],fill=int(rng.uniform(110,215)),width=2)
    al=gaussian_filter(np.asarray(lay,float)/255,.8)[...,None];img=img*(1-al)+bc*al
    # spread colour past the seams
    from scipy.ndimage import distance_transform_edt
    ix=distance_transform_edt(~hit,return_indices=True)[1];fill=img[ix[0],ix[1]];fill[:, :int(SZ*.035)]=base*[1,.95,.93];im=Image.fromarray((np.clip(fill[::-1],0,1)*255).astype('u1'));bio=io.BytesIO();im.save(bio,'JPEG',quality=86,subsampling=0);return base64.b64encode(bio.getvalue()).decode()
_f={}
def FZ(P,q):
    m=_f.get(id(P))
    if m is None:m=_f[id(P)]=trimesh.Trimesh(P[:13380],tri(grp('body')[0]),process=False)
    o=np.array(q);o[:,2]+=.1;loc,ri,_=m.ray.intersects_location(o,np.tile([0,0,-1.],(len(o),1)),multiple_hits=False);r=np.array(q);r[ri]=loc;return r

for n in(sys.argv[3:] or CAST):bake(n)
