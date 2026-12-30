# Dorn, step 3: face, hands, hair, beard, colours and shading, then everything into one file.
#   python3 dorn3.py <makehuman data folder> <out file>      in the folder that holds full.npz and parts.pkl (needs bpy, numpy, scipy, trimesh, embreex, pillow)
import sys,os,pickle,json,base64,io,heapq,math
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);_a=sys.argv;OUTF=_a[2];sys.argv=['x',_a[1],'.'];exec(open(HERE+'/dorn1.py').read().split("if __name__=='__main__':")[0]);sys.argv=_a
d=np.load('full.npz');P=d['P'];J=dict(zip(d['names'],d['J']));EY=d['EY'];PARTS,HIGH,QUILT=pickle.load(open('parts.pkl','rb'));ARM=.62;rng=np.random.default_rng(5);k_=float(d['k'])
def rest(p,w):
    T=np.zeros((len(p),4,4))
    for i,b in enumerate(GB):
        m=np.eye(4)
        if b[0] in'AEH':s=1 if b[1]=='1' else -1;q=J['upperarm01.'+('L' if s>0 else 'R')];c,n=np.cos(s*ARM),np.sin(s*ARM);R=np.array([[c,-n,0],[n,c,0],[0,0,1.]]);m[:3,:3]=R;m[:3,3]=q-R@q
        T+=w[:,i,None,None]*m
    T=np.linalg.inv(T);return np.einsum('nij,nj->ni',T[:,:3,:3],p)+T[:,:3,3]
def qn(P_,F):
    n=np.zeros_like(P_);f=np.cross(P_[F[:,2]]-P_[F[:,0]],P_[F[:,3]]-P_[F[:,1]])
    for k in range(4):np.add.at(n,F[:,k],f)
    return nz(n)
CL=[(mt,n,F,rest(p,w),w) for mt,n,F,p,w in PARTS]
cat_=lambda sel:(lambda L_:(np.concatenate([a for a,_ in L_]),np.concatenate([b+o for (a,b),o in zip(L_,np.r_[0,np.cumsum([len(a) for a,_ in L_])[:-1]])])))([(p,tri(F)) for mt,n,F,p,w in CL if sel(mt,n)])

# ---------- fewer triangles: slide a point onto a neighbour where that changes the shape least. Points only disappear, so place, colour map, weights and lids of the others stay exact
def thin(T,Ps,want,lock,imp):
    T=[tuple(t) for t in T.tolist()];nv=len(Ps[0]);nb=[set() for _ in range(nv)]
    for i,t in enumerate(T):
        for v in t:nb[v].add(i)
    Q=np.zeros((len(Ps),nv,4,4));A=np.array(T)
    for h,p in enumerate(Ps):
        n=np.cross(p[A[:,1]]-p[A[:,0]],p[A[:,2]]-p[A[:,0]]);ar=np.linalg.norm(n,axis=1);n=n/np.maximum(ar,1e-12)[:,None];pl=np.c_[n,-(n*p[A[:,0]]).sum(1)];K=pl[:,:,None]*pl[:,None,:]*ar[:,None,None]
        for c in range(3):np.add.at(Q[h],A[:,c],K)
    alive=[True]*len(T);gone=np.zeros(nv,bool);H=[np.c_[p,np.ones(nv)] for p in Ps];left=len(T);ver=[0]*nv
    def best(v):
        b=(1e9,-1);N={x for i in nb[v] for x in T[i]}-{v}
        for u in N:
            sh=[i for i in nb[v] if u in T[i]]
            if len(sh)!=2 or len({x for i in nb[u] for x in T[i]}&(N-{u}))!=2:continue
            c=0
            for h,p in enumerate(Ps):
                e=H[h][u];c+=max(0,e@Q[h][v]@e)+1e-9*((p[u]-p[v])**2).sum()
                for i in nb[v]:
                    if i in sh:continue
                    a,b_=[p[x] for x in T[i]],[p[u if x==v else x] for x in T[i]];n0=np.cross(a[1]-a[0],a[2]-a[0]);n1=np.cross(b_[1]-b_[0],b_[2]-b_[0]);l=np.sqrt((n0@n0)*(n1@n1))
                    if n0@n1<.35*l or n1@n1<1e-20:c=1e9;break
                if c>=1e9:break
            if c*imp[v]<b[0]:b=(c*imp[v],u)
        return b
    hp=[]
    for v in range(nv):
        if not lock[v] and nb[v]:
            c,u=best(v)
            if u>=0:hp.append((c,v,u,0))
    heapq.heapify(hp)
    while left>want and hp:
        c,v,u,r=heapq.heappop(hp)
        if gone[v] or r!=ver[v] or gone[u]:continue
        gone[v]=1;near={x for i in nb[v] for x in T[i]}-{v}
        for i in list(nb[v]):
            if u in T[i]:
                left-=1;alive[i]=False
                for x in T[i]:nb[x].discard(i)
            else:T[i]=tuple(u if x==v else x for x in T[i]);nb[u].add(i)
        nb[v].clear()
        for h in range(len(Ps)):Q[h][u]+=Q[h][v]
        for x in near:
            if not lock[x] and not gone[x]:
                ver[x]+=1;c,y=best(x)
                if y>=0:heapq.heappush(hp,(c,x,y,ver[x]))
    return np.array([t for t,a in zip(T,alive) if a])

# ---------- skin: head and neck down to the collar, both hands
body=grp('body');F,U=body;BN_=vn(P[:13380],tri(F));top=P[:13380,1].max();wl,wr_=J['wrist.L'],J['wrist.R'];hw=G_('H0','H1');E0_=J['lowerarm01.L']
eyc=EY.mean(0);nose=P[:13380][np.argmax(np.where(np.abs(P[:13380,0])<.01,P[:13380,2]*(WG[:13380,2]>.8),-9))];chin=P[:13380][np.argmin(np.where((np.abs(P[:13380,0])<.01)&(WG[:13380,2]>.9)&(P[:13380,2]>eyc[2]-.02),P[:13380,1],9))];print('eye',eyc.round(3),'nose',nose.round(3),'chin',chin.round(3),'top',round(float(top),3))
nk=J['neck01'][1]-.045;Pf=P[F];kh=((G_('A0','A1','E0','E1')[F]<.2)&(Pf[:,:,1]>nk)&(np.abs(Pf[:,:,0])<.12)&((G_('head')[F]>.05)|(Pf[:,:,1]>nk+.0))).all(1);kn=(hw[F]>.02).all(1)&(G_('H0','H1','E0','E1')[F]>.98).all(1)&(np.abs(Pf[:,:,1]-wl[1])<.3).all(1)&(Pf[:,:,1]<wl[1]+.025).all(1)
def patch(sel,uvmap):
    fh=np.stack([F[sel],U[sel]],-1).reshape(-1,2) if uvmap else np.stack([F[sel]]*2,-1).reshape(-1,2);key,inv=np.unique(fh,axis=0,return_inverse=True);return key,tri(inv.reshape(-1,4))
key,Th=patch(kh,1);uv=VT[key[:,1]];uvh=np.stack([(uv[:,0]-.635)/.365,(uv[:,1]-.14)/.69],1);uvh[uv[:,0]<.6]=[.02,.5];src=key[:,0]
def borders(T,src):
    e=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);u,c=np.unique(e,axis=0,return_counts=True);l=np.zeros(len(src),bool);l[np.unique(u[c==1])]=1;return l
S_dict=dict(src=src,uv=uvh,F=np.c_[Th,Th[:,2]])
# the mouth hole and the insides behind the lips are never seen
print('head',len(Th),'triangles; hands',kn.sum()*2)
SK_=dict(key=src,uv=uvh,T=Th)

# ---------- hair and beard: strips of drawn strands, combed over the skin
cen=np.array([0,eyc[1]+.02,(P[:13380][WG[:13380,2]>.9][:,2].max()+P[:13380][WG[:13380,2]>.9][:,2].min())/2-.01]);S=top-eyc[1]
hd=np.nonzero((WG[:13380,2]>.5)&(P[:13380,1]>nk))[0];hp,hn=P[hd],BN_[hd];CP,CT=cat_(lambda mt,n:n in('coat body','collar','placket','strap','clasp','ring'));CN=vn(CP,CT)
body_=np.concatenate([hp,CP]);bn_=np.concatenate([hn,CN]);tree=cKDTree(body_);sk_tree=cKDTree(hp);q_=hp-cen;fr=np.arctan2(np.abs(q_[:,0]),q_[:,2]);rel=(hp[:,1]-eyc[1])/S;outw=(hn*nz(q_)).sum(1)>.30
line=np.interp(fr,[0,.35,.62,.85,1.05,1.28,1.42,1.62,1.9,2.3,3.15],[.50,.54,.58,.44,.28,.06,-.08,.26,-.30,-.74,-.82]);scalp=(rel>line)&outw          # receding a little at the temples
lipy=P[:13380][np.argmax(np.linalg.norm(target('mouth/mouth-upperlip-volume-incr')[:13380],axis=1))][1];ear=np.abs(hp[:,0]).max()
fz=hp[:,2]-eyc[2];ay=np.abs(hp[:,0])
# the beard starts at the sideburns, runs under the cheekbone and round the mouth
bl=np.interp(ay,[0,.012,.022,.030,.040,.055,.066,.08,.1],np.array([-.0215,-.0215,-.020,-.012,-.005,.004,.022,.055,.06])*1.)+lipy;front=np.interp(ay,[0,.05,.08,.11],[.0,-.02,-.075,-.095])
beard=(hp[:,1]<bl)&(fz>front-.01)&(hp[:,1]>chin[1]-.05)&(hn[:,1]>-1.1);mou=(hp[:,1]>lipy+.004)&(hp[:,1]<nose[1]-.006)&(ay<.034)&(fz>0)&outw
print('roots: hair',scalp.sum(),'beard',beard.sum(),'moustache',mou.sum(),'lips at',round(lipy,3))
cards=[]
def smooth1(p,n):
    for _ in range(n):p=np.concatenate([p[:1],(p[:-2]+2*p[1:-1]+p[2:])/4,p[-1:]])
    return p
SHADE=[None,0,None]
def strip(pts,nr,wid,f,u,lift,keep=None):
    lift=lift if SHADE[0] is None else SHADE[0]
    t=np.gradient(pts,axis=0);b=nz(np.cross(t,nr));w=np.broadcast_to(wid,len(pts))[:,None]/2;cards.append((pts-b*w,pts+b*w,f,u,nz(nr*.7+nz(pts-cen)*.5+np.array([0,.55,.35])*SHADE[1]),lift))
def trace(p,comb,n,step,lift,wid,grav=lambda t:0.,taper=.55,every=2,tip=1.,root=.8,u=None):
    pts=[p];nr=[];v=None
    for i in range(n):
        q=pts[-1];ds,ix=tree.query(q,k=4);w=1/(ds+1e-4);nn=nz((bn_[ix]*w[:,None]).sum(0));nr.append(nn);c=comb(q,i/n);c=c-nn*(c@nn)*(ds[0]<.05);g=grav(i/n);x=nz(nz(c+1e-9)*(1-g)+np.array([0,-1,0])*g);v=x if v is None else nz(v*.5+x*.5);q=q+v*step
        ds,ix=tree.query(q,k=4);w=1/(ds+1e-4);c0=(body_[ix]*w[:,None]).sum(0)/w.sum();nn=nz((bn_[ix]*w[:,None]).sum(0));h=(q-c0)@nn;want=(lift(i/n) if callable(lift) else lift*(.3+.7*sm(0,.3,i/n)))
        if h<want and ds[0]<.12:q=q+nn*(want-h)
        pts.append(q)
    nr.append(nr[-1]);pts=smooth1(np.array(pts),2);nr=np.array(nr)
    if not SHADE[1]:          # short hair: it ends above the collar
        g=(pts[:,1]>J['neck01'][1]+.034)|(pts[:,2]>cen[2]);m=len(pts) if g.all() else max(4,int(np.argmin(g)));pts=pts[:m];nr=nr[:m]
    f=np.linspace(0,1,len(pts));z=np.unique(np.r_[np.arange(0,len(pts),every),len(pts)-1])
    l=lift(.6) if callable(lift) else lift;strip(pts[z],nr[z],(wid*(1-taper*f**2)*(root+(1-root)*sm(0,.22,f)))[z],f[z]*tip,rng.integers(0,4)/4 if u is None else u,l)
def spread(I,r):          # points with even room between them
    o=[];I=rng.permutation(I)
    for i in I:
        if not o or np.linalg.norm(hp[o]-hp[i],axis=1).min()>r:o.append(i)
    return hp[o]
# hair: short, combed back over the head and behind the ears
def back(q,t):
    s=np.sign(q[0]+1e-5);x=min(1,abs(q[0])/.07);h=(q[1]-eyc[1])/S;return np.array([s*(.10*x),.35*(q[2]>cen[2]+.03)*(h>.45)-.45*x*(q[2]<cen[2]+.02)-.9*(q[2]<cen[2]-.055)-.25*x,-1.])
for r,l,w,n in((.0165,.004,.036,11),(.0185,.0095,.031,12),(.0215,.0155,.025,12)):
    for p in spread(np.nonzero(scalp)[0],r):g=sm(0,.20,(p[1]-eyc[1])/S-np.interp(np.arctan2(abs(p[0]),p[2]-cen[2]),[0,.35,.62,.85,1.05,1.28],[.50,.54,.58,.44,.28,.06]));trace(p,back,n if p[1]>eyc[1]-.45*S else 7,.0100,(lambda t,l=l,p=p:(l*(.35+.65*sm(0,.3,t))+.004*sm(.25,.6,(p[1]-eyc[1])/S)*sm(0,.35,t))),w*(.72+.28*g),taper=.5,every=3,root=.45)
fl=np.nonzero(scalp&(rel-line<.10)&(fr<1.3))[0]          # hairline: thin locks that lie flat
for lf,wd in((.0022,.023),(.0055,.0125)):
    for p in spread(fl,.0070):trace(p+[0,rng.uniform(-.002,.004),-rng.uniform(0,.006)],back,9,.0095,lf*rng.uniform(.8,1.25),wd*rng.uniform(.75,1.2),taper=.4,every=4,root=.4)
for p in spread(fl,.0058):trace(p+[0,0,rng.uniform(-.004,.003)],back,8,.0085,rng.uniform(.002,.009),rng.uniform(.0035,.0065),taper=.7,every=4,root=.15)          # fine loose hairs along the edge
nh=len(cards);SHADE[1]=1
# beard: from cheeks and jaw down and forward to the chin, thicker towards the bottom
BR=[np.array([s*.030,chin[1]-.046,chin[2]+.020]) for s in(-1,1)]          # where the two braids begin
def down(q,t):
    s=1 if q[0]>0 else -1;b=BR[1 if s>0 else 0];k=sm(.045,.0,q[1]-b[1]);return nz(np.array([-.22*s*(abs(q[0])>.05),-1,.22]))*(1-k)+nz(b-q+[0,-.004,0])*k*1.
thick=lambda y:.0045+.021*sm(lipy,chin[1]-.005,y)
for r,k,w,sh in((.0105,.45,.028,.008),(.0122,.8,.025,.012),(.0142,1.08,.022,.016)):
    SHADE[0]=sh
    for p in spread(np.nonzero(beard)[0],r):
        n=int(np.clip((p[1]-(BR[0][1]-.006-.010*rng.uniform()))/.0085*(1-.75*sm(.036,.060,abs(p[0]))),4,15));n=min(n,3) if abs(p[0])>.040 and p[1]<lipy+.012 else n
        if abs(p[0])>.036 and p[1]<lipy-.022:continue          # nothing under the jaw that would stick through the collar
        trace(p,down,n,.0085,lambda t,k=k,p=p:k*(.003+(thick(p[1]-t*n*.0085)-.003)*sm(0,.25,t)),w,taper=.55,every=3,root=.35)
nb_=len(cards)
# moustache: parted under the nose, over the corners of the mouth, into the beard
for r,l,w,sh in((.0055,.0055,.013,.008),(.0065,.0095,.0115,.013)):
    SHADE[0]=sh
    for p in spread(np.nonzero(mou)[0],r):
        s=1 if p[0]>0 else -1;trace(p,lambda q,t,s=s:np.array([s*(1.05-.95*sm(.018,.036,abs(q[0]))),-.42-1.0*sm(.015,.034,abs(q[0])),-.1]),10 if abs(p[0])<.02 else 7,.0062,l,w,taper=.55,every=2)
# brows
SHADE[0]=.0075
for s in(-1,1):
    for i in range(20):
        t=(i+.5)/20;kb=S/.115;x=s*EY[0][0]*(.44+1.14*t);y=eyc[1]+(.0200+.007*np.sin(min(t*1.35,1)*np.pi*.62)-.0085*sm(.62,1,t))*kb-.0012+rng.uniform(-.0018,.0014);j=np.argmin(np.hypot(hp[:,0]-x,hp[:,1]-y)+(fz<-.02)*9);p=hp[j]*.4+np.array([x,y,hp[j][2]])*.6;a=1.0*(1-sm(0,.35,t))-.05-.5*sm(.5,1,t);trace(p,lambda q,t,a=a,s=s:np.array([s*np.cos(a),np.sin(a),0]),4,.0040,.0040*(.7+.5*rng.uniform()),.0068,taper=.5,every=2,tip=.85)
nm=len(cards);SHADE[:2]=[None,0]
# the two braids: three round strands crossing over, tied with leather, a short tuft below
from scipy.interpolate import CubicSpline
CS=trimesh.Trimesh(CP,CT,process=False);TIE=[]
def chestz(x,y):
    h=CS.ray.intersects_location(np.array([[x,y,1.]]),np.array([[0,0,-1.]]))[0];return h[:,2].max() if len(h) else .1
for s,b in zip((-1,1),BR):
    L_=.092;ys=b[1]+.012-np.array([0,.022,.045,.070,L_]);xs=b[0]*np.array([.86,1.06,1.18,1.24,1.26]);zs=np.array([max(b[2]-.004+.012*sm(0,1,i),chestz(x,y)+.021) if i else b[2]-.006 for i,(x,y) in enumerate(zip(xs,ys))]);zs=np.maximum.accumulate(zs[::1]);ctl=np.stack([xs,ys,zs],1);m_=19;tt=np.linspace(0,1,m_);cv=CubicSpline(np.linspace(0,1,5),ctl)(tt)
    tg=nz(np.gradient(cv,axis=0));sd=nz(np.cross(tg,[0,0,1.]));bk=nz(np.cross(sd,tg));fat=1.36-.42*tt
    for a3 in range(3):
        ph=tt*2*np.pi*2.35+a3*2*np.pi/3;ce=cv+sd*(np.sin(ph)*.0096*fat)[:,None]+bk*(np.sin(2*ph)*.0062*fat)[:,None];tn=nz(np.gradient(ce,axis=0));u1=nz(np.cross(tn,bk));u2=np.cross(tn,u1)
        for q3 in range(5):
            e_=[ce+(u1*np.cos(w3)+u2*np.sin(w3)*.85)*(.0100*fat)[:,None] for w3 in((q3-.10)*np.pi/2.5,(q3+1.10)*np.pi/2.5)];wm=(q3+.5)*np.pi/2.5;cards.append((e_[0][::1],e_[1][::1],.12+.36*tt,(q3%4)/4,nz(u1*np.cos(wm)+u2*np.sin(wm)),.0092))
    e=cv[-1];TIE.append((cv[-3],cv[-1],tg[-1],sd[-1],bk[-1]))
    for i in range(9):
        a=i*2*np.pi/9;o_=np.array([np.cos(a),0,np.sin(a)]);pts=np.array([e+o_*.0065*(1+.55*np.sin(x*np.pi*.75))*(1-.45*x)+[s*.003*x,.004-.034*x,.002*x] for x in np.linspace(0,1,4)]);strip(pts,np.tile(o_,(4,1)),.0115*np.array([.9,1.1,1.,.5]),np.array([.1,.4,.7,1.]),(i%4)/4,.012)
Pq=[];Fq=[];Uq=[];Nq=[];Aq=[];o=0
for i,(a,c,f,u,nn,l) in enumerate(cards):
    m=len(a);Pq+=[a,c];Uq+=[np.stack([np.full(m,u+.005),1-f],1),np.stack([np.full(m,u+.245),1-f],1)];Nq+=[nn,nn];lo_=.38+.62*sm(.002,.013,l);ao=lo_*(.70+.30*sm(0,.25,f));Aq+=[ao,ao];j=np.arange(m-1);Fq.append(np.stack([j,j+m,j+m+1,j+1],1)+o);o+=2*m
HP=np.concatenate(Pq);HF=np.concatenate(Fq);HU=np.concatenate(Uq);HN=np.concatenate(Nq);HA=np.concatenate(Aq);wt=np.zeros((len(HP),15));lowp=.45*sm(chin[1]-.03,chin[1]-.11,HP[:,1])*(HP[:,2]>chin[2]-.04);wt[:,2]=1-lowp;wt[:,1]=lowp
print('strips: hair',nh,'beard',nb_-nh,'moustache and brows',nm-nb_,'braids',len(cards)-nm,[2*sum(len(c[0])-1 for c in cards[a:b]) for a,b in((0,nh),(nh,nb_),(nb_,nm),(nm,len(cards)))],'=',len(HF)*2,'triangles; braids end at',round(float(HP[:,1].min()),3))
LE=[]          # leather ties round the ends of the braids
for a,b,t_,sd,bk in TIE:
    ph=np.linspace(0,2*np.pi,9)[:-1];c=b*.75+a*.25;rows=[[c+t_*z+(sd*np.cos(q)*1.15+bk*np.sin(q))*r for q in ph] for z,r in((-.0085,.0100),(-.0075,.0135),(.0045,.0125),(.0060,.0095))];g=np.array(rows);f=grid(g,1);p=g.reshape(-1,3);n_=qn(p,f);f=f if ((p-c)*n_).sum()>0 else f[:,::-1];w=np.zeros((len(p),15));lw=.45*sm(chin[1]-.03,chin[1]-.11,p[:,1]);w[:,2]=1-lw;w[:,1]=lw;LE.append(('leather','braid tie',f,p,w))

# ---------- paint the face
sv={'uv':uvh,'src':src,'F':np.c_[Th,Th[:,2]],'scalp':hd[scalp|(beard&(hp[:,1]<bl-.006))]}
meta=paint(dict(L),sv,P,BN_,EY,top,J,SZ=1024)
im=np.asarray(Image.open(io.BytesIO(base64.b64decode(meta))),float)[::-1]/255;SZ=len(im)
# lines and sun of many years outdoors, painted on: where each point of the picture lies on the face
XM=np.full((SZ,SZ,3),9.)
for t in Th:
    if (uvh[t,0]<.03).any() or P[src[t],1].min()<chin[1]-.02 or P[src[t],2].min()<eyc[2]-.09:continue
    a,b,c=uvh[t]*SZ;x0,y0=np.floor(np.min([a,b,c],0)).astype(int).clip(0);x1,y1=np.ceil(np.max([a,b,c],0)).astype(int).clip(0,SZ-1);gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));dd=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(dd)<1e-9:continue
    w1=((gx-a[0])*(c[1]-a[1])-(c[0]-a[0])*(gy-a[1]))/dd;w2=((b[0]-a[0])*(gy-a[1])-(gx-a[0])*(b[1]-a[1]))/dd;m=(w1>-.02)&(w2>-.02)&(w1+w2<1.02);XM[gy[m],gx[m]]=np.stack([1-w1-w2,w1,w2],-1)[m]@P[src[t]]
hit_=XM[...,0]<8;X_=XM[hit_];C_=im[hit_].copy();axx=np.abs(X_[:,0]);ln=np.zeros(len(X_))
def ridge(d,w,k):
    global ln;ln=np.maximum(ln,k*np.exp(-(d/w)**2)*(.55+.45*vnoise(X_,140)))
for h,wdt,k in((.043,.034,.8),(.0535,.040,1.),(.064,.034,.7)):ridge(X_[:,1]-(eyc[1]+h+.0035*np.cos(X_[:,0]*75+h*300)-.05*axx),.0011,k*(1-sm(wdt*.6,wdt,axx)))
ec=np.array([EY[0][0]+.0195,eyc[1]-.001]);dx=axx-ec[0];dy=X_[:,1]-ec[1]
for a,l in((.55,.016),(.12,.020),(-.32,.018),(-.75,.014)):ridge(dy-np.tan(a)*dx-.18*a*dx*dx*60,.0010,1.1*sm(0,.004,dx)*(1-sm(l*.5,l,dx)))
for h,s0 in((-.0150,.017),(-.0195,.013)):ridge(X_[:,1]-(eyc[1]+h-.0045*np.cos((axx-EY[0][0])*90)),.0010,.6*(1-sm(s0*.6,s0,np.abs(axx-EY[0][0]))))
for q in(-1,1):ridge(X_[:,0]-q*.0065-q*.10*(X_[:,1]-eyc[1]-.012),.0010,.7*sm(.006,.012,X_[:,1]-eyc[1])*(1-sm(.024,.032,X_[:,1]-eyc[1])))
C_*=1-ln[:,None]*np.array([.20,.30,.34]);rd=np.exp(-((axx-.042)/.020)**2-((X_[:,1]-nose[1]-.012)/.017)**2)*.5+np.exp(-(np.linalg.norm(X_-nose,axis=1)/.019)**2)*.6+.25*np.clip(vnoise(X_,60),0,1);C_*=1-rd[:,None]*np.array([.02,.17,.19])
sp_=sm(.50,.72,vnoise(X_,310))*np.exp(-((X_[:,1]-nose[1]-.02)/.03)**2);C_*=1-sp_[:,None]*np.array([.16,.24,.27]);im[hit_]=C_;bio=io.BytesIO();Image.fromarray((np.clip(im[::-1],0,1)*255).astype('u1')).save(bio,'JPEG',quality=86,subsampling=0);meta=base64.b64encode(bio.getvalue()).decode()
# thinner skin mesh. The eyes, the mouth and the nose keep their points
hx=P[src];near=lambda c,r:np.exp(-(np.linalg.norm(hx-c,axis=1)/r)**2);imp=1+25*(near(EY[0],.022)+near(EY[1],.022))+7*near([0,lipy,nose[2]-.01],.028)+5*near(nose,.02);covered=sm(.0,.006,cKDTree(hp[scalp]).query(hx)[0]*-1+.006);imp=imp*(1-.93*covered)*np.where((hx[:,1]<chin[1]-.03),.25,1)
lk=borders(Th,src);T1=thin(Th,[hx],int(os.environ.get('HEAD',3200)),lk,imp)
# hands: right and left as two runs of points, and the closed right hand as the mirrored left one
Fh=F[kn];uh=np.unique(Fh);pa=[uh[P[uh,0]<0],uh[P[uh,0]>0]];Vm=V[:13380];mir=pa[1][cKDTree(Vm[pa[1]]).query(Vm[pa[0]]*[-1,1,1])[1]];assert len(set(mir))==len(pa[0])==len(pa[1])
HANDS=[]
for i in(0,1):
    a=pa[i];ix=-np.ones(NV,int);ix[a]=np.arange(len(a));f=Fh[(ix[Fh]>=0).all(1)];T=tri(ix[f]);p=P[a];ps=[p] if i else [p,P[mir]*[-1,1,1]];lk=borders(T,a);T2=thin(T,ps,int(os.environ.get('HAND',1050)),lk,np.ones(len(a)));HANDS.append((a,T2))
def piece(vid,T,uv,extra=None):
    u,i=np.unique(T,return_inverse=True);return u,i.reshape(-1,3)
u,T=piece(None,T1,None);SP=[P[src[u]]];SN=[BN_[src[u]]];SW=[WG[src[u]]];SU=[uvh[u]];SI=[T];SS=[src[u]];o=len(u)
for i,(a,T2) in enumerate(HANDS):
    u,T=piece(None,T2,None);v=a[u]
    if not i:FI=dict(at=o,n=len(u),v=mir[u])
    SP.append(P[v]);SN.append(BN_[v]);SW.append(WG[v]);SU.append(np.tile([.02,.5],(len(u),1)));SI.append(T+o);SS.append(v);o+=len(u)
SP,SN,SW,SU,SI,SS=map(np.concatenate,(SP,SN,SW,SU,SI,SS))
bl_=np.zeros_like(SP)
for q,c in(('L',EY[0]),('R',EY[1])):
    for bn__,an in(('orbicularis03.'+q,.52),('orbicularis04.'+q,-.12)):Rm=rot([1,0,0],an);ww=np.clip(W0[SS,BI[bn__]]*1.25,0,1);bl_+=ww[:,None]*((SP-c)@Rm.T+c-SP)
# ---------- eyes and lashes, as for the others
ev=[];et=[];ef=[]
for l in open(D+'eyes/high-poly/high-poly.obj'):
    a=l.split()
    if l.startswith('v '):ev.append(a[1:4])
    elif l.startswith('vt '):et.append([float(x) for x in a[1:3]])
    elif l.startswith('f '):ef.append([[int(y)-1 for y in x.split('/')[:2]] for x in a[1:]])
fit=[];on=0
for l in open(D+'eyes/high-poly/high-poly.mhclo'):
    if l.startswith('verts'):on=1;continue
    if on:
        a=l.split()
        if len(a)<6:
            if fit and len(a)!=1:break
            continue
        fit.append([float(x) for x in a[:9]]+[0]*(9-len(a[:9])))
# the head was made a little larger, so its own size counts
sc=[abs(V[a,i]-V[b,i])/q*k_*(1+L['head']) for a,b,q,i in((5399,11998,1.6482,0),(791,881,2.7213,1),(962,5320,2.2795,2))];q=np.array(fit);ii=q[:,:3].astype(int);ep=(P[ii]*q[:,3:6,None]).sum(1)+q[:,6:9]*np.array(sc)
f=np.array([x if len(x)==4 else x+[x[2]] for x in ef]);tv=np.array(et);f=f[~((tv[f[:,:,1]][:,:,0]>.85)&(tv[f[:,:,1]][:,:,1]<.16)).all(1)];ky,inv=np.unique(f.reshape(-1,2),axis=0,return_inverse=True);eT=tri(inv.reshape(-1,4));eP=ep[ky[:,0]];eU=tv[ky[:,1]];eN=vn(eP,eT);eT=eT[(eP[eT][:,:,2].min(1)>np.where(eP[eT][:,:,0].mean(1)>0,EY[0][2],EY[1][2])-.003)]          # the back of the eyeball is never seen
_u,_i=np.unique(eT,return_inverse=True);_i=_i.reshape(-1,3);eT=_u[thin(_i,[eP[_u]],600,borders(_i,_u),1+6*(np.linalg.norm(eP[_u][:,:2]-np.where(eP[_u][:,:1]>0,EY[0][:2],EY[1][:2]),axis=1)<.007))]
# a man: the upper lashes only, and short
lash=dict(P=[],T=[],U=[]);o=0
for gN in('helper-l-eyelashes-1','helper-l-eyelashes-2','helper-r-eyelashes-1','helper-r-eyelashes-2'):
    if gN[-1]=='1':continue
    a,b=grp(gN);kq,inv=np.unique(np.stack([a,b],-1).reshape(-1,2),axis=0,return_inverse=True);p=P[kq[:,0]];q=cKDTree(P[:13380]).query(p)[0];x=(p[:,0]-p[:,0].min())/np.ptp(p[:,0]);p=p-0;j_=cKDTree(P[:13380]).query(p)[1];p=P[j_]+(p-P[j_])*.22;lash['P'].append(p);lash['T'].append(tri(inv.reshape(-1,4))+o);lash['U'].append(np.stack([x,np.clip(q/max(q.max(),1e-6),0,1)],1));o+=len(p)
lash={k:np.concatenate(v) for k,v in lash.items()};lb=bl_[cKDTree(SP).query(lash['P'])[1]]
# ---------- soft shadow on the skin
CPa,CTa=cat_(lambda mt,n:1);occ=trimesh.Trimesh(np.concatenate([CPa,HP,P[:13380]]),np.concatenate([CTa,tri(HF)+len(CPa),tri(F)+len(CPa)+len(HP)]),process=False);dirs=nz(rng.normal(size=(56,3)));o_=SP+SN*.004;hit=np.zeros(len(SP));tot=0
for dd in dirs:
    dd=dd*np.sign((SN*dd).sum(1))[:,None];loc,ri,_=occ.ray.intersects_location(o_,dd,multiple_hits=False);x=np.zeros(len(SP));x[ri]=np.clip(1-np.linalg.norm(loc-o_[ri],axis=1)/.12,0,1);cw=(dd*SN).sum(1);hit+=x*cw;tot=tot+cw
SA=np.clip(1-hit/tot*.72,.22,1);SA=np.where(SU[:,0]<.03,SA,np.maximum(SA,.30))
CL+=LE;PARTS+=[(a,b,F_,(lambda p,w:p)(p,w),w) for a,b,F_,p,w in LE];NLE=len(LE)
pickle.dump(dict(CL=CL),open('cl.pkl','wb'))
exec(open(HERE+'/dorn4.py').read())
