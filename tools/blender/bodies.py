# The bodies a player can choose: only the differences to the mage's own body (people/hero.json) are kept, for skin and clothes alike.
#   python3 bodies.py <makehuman data folder> [names]      -> people/bodies.json (numpy, scipy, trimesh, pillow; needs MakeHuman's female and male shapes)
# All bodies share her joints, so every move fits all of them. How tall one is, how long the legs and how big the head, are plain numbers the game applies to the joints (PHYS in src.html).
import sys,os,json,base64
HERE=os.path.dirname(os.path.abspath(__file__));_a=sys.argv;sys.argv=['x',_a[1],'/tmp/bodies_out'];exec(open(HERE+'/people2.py').read().split('for n in(sys.argv[3:] or CAST):bake(n)')[0].replace("__file__)),'cast.py'","__file__)),'..','cast.py'"));sys.argv=_a
PPL=HERE+'/../../people/';L=CAST['hero'];ETH=L['eth'];HF=L['feat']
SMALL={'eyes/*-eye-scale-incr':.9,'ears/*-ear-scale-incr':.9,'ears/*-ear-shape-pointed':.6,'nose/nose-scale-horiz-incr':.3,'cheek/*-cheek-volume-incr':.5,'head/head-round':.4,'chin/chin-width-decr':.4}
ELF={'ears/*-ear-shape-pointed':1.,'ears/*-ear-scale-vert-incr':1.,'ears/*-ear-scale-incr':.5,'cheek/*-cheek-bones-incr':.8,'chin/chin-width-decr':.6,'eyes/*-eye-corner2-up':.6,'head/head-invertedtriangular':.3}
STOUT={'nose/nose-scale-horiz-incr':.5,'nose/nose-volume-incr':.6,'chin/chin-width-incr':.6,'cheek/*-cheek-bones-incr':.5,'head/head-square':.4,'neck/neck-scale-horiz-incr':.7,'neck/neck-scale-depth-incr':.5,'torso/torso-scale-depth-incr':.5}
MAN={'chin/chin-width-incr':.3,'chin/chin-prominent-incr':.4,'chin/chin-height-decr':.25,'chin/chin-bones-incr':.3,'eyebrows/eyebrows-trans-down':.35,'mouth/mouth-lowerlip-volume-decr':.5,'mouth/mouth-upperlip-volume-decr':.6,'neck/neck-scale-horiz-incr':.6,'neck/neck-scale-depth-incr':.4,'torso/torso-vshape-incr':.8,'torso/torso-muscle-pectoral-incr':.4,'eyes/*-eye-scale-decr':.25,'forehead/forehead-nubian-incr':.15}
half=lambda d,k=.5:{a:b*k for a,b in d.items()}
# muscle, weight, face. The human woman is the mage herself
WHO=dict(human_f=None,human_m=dict(sex='male',muscle=.6,weight=.05,feat=MAN),
 elf_f=dict(sex='female',muscle=.05,weight=-.45,feat={**HF,**ELF}),elf_m=dict(sex='male',muscle=.25,weight=-.35,feat={**half(MAN,.6),**ELF,'chin/chin-width-decr':0}),
 half_elf_f=dict(sex='female',muscle=.12,weight=-.2,feat={**HF,**half(ELF)}),half_elf_m=dict(sex='male',muscle=.35,weight=-.1,feat={**half(MAN,.8),**half(ELF),'chin/chin-width-decr':0}),
 dwarf_f=dict(sex='female',muscle=.45,weight=.65,feat={**HF,**half(STOUT,.7)}),dwarf_m=dict(sex='male',muscle=.8,weight=.6,feat={**MAN,**STOUT,'neck/neck-scale-horiz-incr':1.}),
 gnome_f=dict(sex='female',muscle=.0,weight=.15,feat={**HF,**SMALL}),gnome_m=dict(sex='male',muscle=.15,weight=.2,feat={**half(MAN,.6),**SMALL,'eyes/*-eye-scale-decr':0,'chin/chin-width-decr':0}))
# the men's heads are their own: another mix of people, older, a heavy brow, a strong nose and jaw. Only the head, so every move still fits
HEAD={'chin/chin-width-incr':.55,'chin/chin-bones-incr':.7,'chin/chin-prominent-incr':.6,'chin/chin-height-incr':.35,'eyebrows/eyebrows-trans-down':.6,'eyebrows/eyebrows-trans-forward':.6,'eyebrows/eyebrows-angle-down':.3,'eyes/*-eye-scale-decr':.05,'eyes/*-eye-height2-decr':.12,'eyes/*-eye-push1-in':.3,'nose/nose-scale-vert-incr':.35,'nose/nose-volume-incr':.4,'nose/nose-hump-incr':.35,'nose/nose-scale-depth-incr':.3,'nose/nose-width1-incr':.3,
 'mouth/mouth-lowerlip-volume-decr':.5,'mouth/mouth-upperlip-volume-decr':.7,'mouth/mouth-upperlip-height-decr':.4,'mouth/mouth-scale-horiz-incr':.4,'cheek/*-cheek-volume-decr':.55,'cheek/*-cheek-bones-incr':.35,'head/head-rectangular':.35,'head/head-fat-decr':.25,'forehead/forehead-temple-decr':.3}
OWN=dict(human_m=(dict(caucasian=.8,african=.2),.28,HEAD),
 elf_m=(dict(caucasian=.75,asian=.25),.10,{**half(HEAD,.65),**ELF,'chin/chin-width-decr':0,'cheek/*-cheek-bones-incr':1.,'head/head-rectangular':.6,'nose/nose-scale-vert-incr':.5}),
 half_elf_m=(dict(caucasian=.7,african=.3),.18,{**half(HEAD,.85),**half(ELF),'chin/chin-width-decr':0}),
 dwarf_m=(dict(caucasian=1.),.45,{**HEAD,**STOUT,'cheek/*-cheek-volume-decr':0,'head/head-rectangular':0,'head/head-square':.7,'nose/nose-volume-incr':.9,'nose/nose-scale-horiz-incr':.8,'eyebrows/eyebrows-trans-forward':.9}),
 gnome_m=(dict(caucasian=.8,asian=.2),.40,{**half(HEAD,.6),**SMALL,'eyes/*-eye-scale-decr':0,'eyes/*-eye-scale-incr':.35,'chin/chin-width-decr':0,'nose/nose-volume-incr':.9,'nose/nose-scale-vert-incr':.5,'nose/nose-hump-incr':.5}))
def make(sex,muscle,weight,feat,eth=ETH,old=0):
    V=V0.copy();g=abs(weight);G='max' if weight>0 else 'min'
    for e,k in eth.items():V+=k*((1-old)*target(f'macrodetails/{e}-{sex}-young')+(old*target(f'macrodetails/{e}-{sex}-old') if old else 0))
    for M,x in(('average',1-muscle),('max',muscle)):
        for W_,y in(('average',1-g),(G,g)):
            if x*y:V+=x*y*target(f'macrodetails/universal-{sex}-young-{M}muscle-{W_}weight')
    for k,q in feat.items():
        for n in([k.replace('*','l'),k.replace('*','r')] if '*' in k else [k]):V+=q*target(n)
    return V
BO=['root','spine03','neck02','upperleg01.R','upperleg01.L','lowerleg01.R','lowerleg01.L','foot.R','foot.L','upperarm01.R','upperarm01.L','lowerarm01.R','lowerarm01.L','wrist.R','wrist.L'];NX={1:2,3:5,4:6,5:7,6:8,9:11,10:12,11:13,12:14}
def placed(V):P,J=posed(V,0);return P,{b:J[b] for b in BO}
Vh=body(L['sex'],L['age'],ETH,L.get('muscle',0),0,HF);Ph,Jh=placed(Vh);ft=Ph[15328:18002,1].min();K=L['h']/(Ph[:13380,1].max()-ft);tr=lambda q:(q-[0,ft,0])*K+[0,.025,0];Ph=tr(Ph);Jh={b:tr(q) for b,q in Jh.items()}
D0=json.load(open(PPL+'hero.json'));raw=lambda s,t:np.frombuffer(base64.b64decode(s),t);b64=lambda a:base64.b64encode(a.tobytes()).decode()
for i,b in enumerate(BO[1:],1):print(b,'off by',np.round(np.linalg.norm(Jh[b]-D0['bones'][GB[i]])*100,2),'cm',end='; ')
def fitted(P,J):
    """the body P put on her joints: every bone's part is moved, and stretched along the bone, to where hers is"""
    out=np.zeros_like(P)
    for i,b in enumerate(BO):
        w=WG[:,i]
        if not w.any():continue
        a,A=J[b],Jh[b];q=P-a
        if i in NX:
            d,D=J[BO[NX[i]]]-a,Jh[BO[NX[i]]]-A;l,Lh=np.linalg.norm(d),np.linalg.norm(D);t=q@(d/l);R_=arc(d,D);q=(q+np.outer(t,d/l)*(Lh/l/K-1))@R_.T
        out+=w[:,None]*(q*K+A)
    return out
Q={n:(raw(q['p'],'<i2').reshape(-1,3)/32767*2.5,raw(q['j'],'u1').reshape(-1,4),raw(q['w'],'u1').reshape(-1,4)/255.) for n,q in D0['parts'].items()}
# the collar is a piece of its own in the coat: its corners lie on the shoulders, so they rise with the arm as the cloth below them does (kept in hero.json, doing it twice changes nothing)
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
def mesh(n,p):
    _,k=np.unique(np.round(p*2e4).astype(int),axis=0,return_inverse=True);k=k.ravel();t=k[raw(D0['parts'][n]['i'],'<u2').reshape(-1,3).astype(int)];r=np.r_[t[:,0],t[:,1],t[:,2]];c=np.r_[t[:,1],t[:,2],t[:,0]];return k,sp.coo_matrix((np.ones(len(r)),(r,c)),(k.max()+1,)*2).tocsr()
def full(j,w):W=np.zeros((len(j),15));np.add.at(W,(np.repeat(np.arange(len(j)),4),j.ravel()),w.ravel());return W
p,j,w=Q['coat'];k,A_=mesh('coat',p);lab=connected_components(A_,False)[1][k];big=np.argmax(np.bincount(lab));col=np.array([lab[i]!=big and p[lab==lab[i],1].min()>1.4 for i in range(len(p))]);cl=lab==big;S_=full(j,w)
di,ci=cKDTree(p[cl]).query(p[col],k=6);wk=1/(di+.004)**2;wk/=wk.sum(1,keepdims=True);A2=(S_[cl][ci]*wk[...,None]).sum(1);C_=S_[col];C_[:,9:]=0;C_/=C_.sum(1,keepdims=True);C_*=(1-A2[:,9:].sum(1))[:,None];C_[:,9:]=A2[:,9:]
jj=np.argsort(-C_,1)[:,:4];ww=np.take_along_axis(C_,jj,1);ww/=ww.sum(1,keepdims=True);wi=np.floor(ww*255+1e-6).astype(int);wi[:,0]+=255-wi.sum(1);j=j.copy();wb=np.round(w*255).astype(int);j[col]=jj;wb[col]=wi;print('\ncollar points',col.sum(),'most arm',A2[:,9:].sum(1).max().round(2))
D0['parts']['coat']['j']=b64(j.astype('u1'));D0['parts']['coat']['w']=b64(wb.astype('u1'));Q['coat']=(p,j,wb/255.);json.dump(D0,open(PPL+'hero.json','w'),separators=(',',':'))
# which place of the body every point of skin and clothes follows
BD=np.arange(13380);hand=WG[BD][:,13:].sum(1);tree=cKDTree(Ph[BD]);NEAR={}
for n,(p,j,w) in Q.items():
    k=1 if n=='skin' else 24;d,ix=tree.query(p,k=k);W_=np.zeros((len(p),15))
    for c in range(4):np.add.at(W_,(np.arange(len(p)),j[:,c]),w[:,c])
    if k==1:ix=ix[:,None];ww=np.ones((len(p),1));print('\nskin match worst cm (without hands)',np.round(d[W_[:,13:].sum(1)<.3].max()*100,2))
    else:same=np.einsum('ni,nki->nk',W_,WG[BD][ix]);ww=(same+.02)/(d+.012)**2;ww/=ww.sum(1,keepdims=True)
    NEAR[n]=(ix,ww,np.clip(1-W_[:,13:].sum(1)*1.6,0,1))
# under the arms there is no room to grow: ribs and inner sleeve keep the gap they had, and the change is spread smoothly over the cloth
import scipy.sparse as sp
sm_=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));ROOM={}
for n,(p,j,w) in Q.items():
    if n in('hair','lash','eye','pants','boot'):continue
    _,key=np.unique(np.round(p*2e4).astype(int),axis=0,return_inverse=True);key=key.ravel();t=key[raw(D0['parts'][n]['i'],'<u2' if len(p)<65536 else '<u4').reshape(-1,3).astype(int)];m=key.max()+1
    r=np.r_[t[:,0],t[:,1],t[:,2]];c=np.r_[t[:,1],t[:,2],t[:,0]];A_=sp.coo_matrix((np.ones(len(r)),(r,c)),(m,m)).tocsr();A_=((A_+A_.T)>0).astype(float);A_=sp.diags(1/np.maximum(np.asarray(A_.sum(1)).ravel(),1))@A_
    arm=np.where(j>8,w,0).sum(1);x=np.abs(p[:,0]);y=p[:,1];reg=sm_(1.02,1.14,y)*(1-sm_(1.42,1.5,y))*sm_(.05,.1,x)*(1-np.where(j>10,w,0).sum(1));ROOM[n]=(key,A_,arm,reg)
ctree=cKDTree(Q['coat'][0]);ON={n:ctree.query(Q[n][0],k=6) for n in ROOM}
def roomy(e,p,key,A_,arm,reg):
    e=e.copy();sd=np.sign(p[:,0]);out=e[:,0]*sd;cut=np.where(out>0,1-arm,arm)*reg*.8;e[:,0]-=e[:,0]*cut
    m=A_.shape[0];c=np.bincount(key,minlength=m);E=np.stack([np.bincount(key,e[:,k],m)/c for k in range(3)],1);r=(np.bincount(key,reg,m)/c)[:,None]*.9
    for _ in range(30):E=E*(1-r)+(A_@E)*r
    return e*(1-np.minimum(1,reg*3))[:,None]+E[key]*np.minimum(1,reg*3)[:,None]
# a man's trunk under the same coat: no bust but a flat, high chest, no narrow waist, straight hips, and a coat skirt that falls down instead of standing out.
# The wider shoulders are numbers in the game (PHYS in src.html). chest: how far it stands out (cm), waist: how much wider (cm), skirt: how much narrower
MANLY=dict(human_m=(.4,2.9,.19),elf_m=(.2,2.0,.17),half_elf_m=(.3,2.5,.18),dwarf_m=(.3,3.4,.16),gnome_m=(.5,2.7,.15))
from scipy.ndimage import gaussian_filter,gaussian_filter1d
GX=np.arange(-.2,.2001,.01);GY=np.arange(1.04,1.56,.01)
def trunkOf(j,w):return np.where(j<=8,w,0).sum(1)
def chest(q,j,w,k):
    """how far the front of the coat has to move at every place (x,y)"""
    m=(trunkOf(j,w)>.7)&(q[:,1]>1.0)&(q[:,1]<1.6)&(q[:,2]>.03);f=q[m];X_,Y_=np.meshgrid(GX,GY);d,i=cKDTree(f[:,:2]).query(np.c_[X_.ravel(),Y_.ravel()],k=8)
    c=1/(d+.004)**2;z=((f[i][...,2]*c).sum(1)/c.sum(1)).reshape(X_.shape);z=gaussian_filter(z,1.3);z=(z+z[:,::-1])/2
    mid=gaussian_filter1d(z[:,abs(GX)<.025].mean(1),3)+k*.01*sm_(1.20,1.33,GY)*(1-sm_(1.40,1.50,GY))
    # flat across the breastbone, then round to the side
    side=np.abs(GX)/.15;t=mid[:,None]-.052*side[None]**2.6
    return (t-z)*(1-sm_(.105,.15,np.abs(GX)))[None]*(sm_(1.05,1.16,GY)*(1-sm_(1.43,1.53,GY)))[:,None]
def manly(e,p,j,w,F,k):
    from scipy.ndimage import map_coordinates
    q=p+e;T=trunkOf(j,w);dz=map_coordinates(F,[(q[:,1]-GY[0])/.01,(q[:,0]-GX[0])/.01],order=1,mode='nearest');o=e.copy();y=q[:,1];x=q[:,0]
    o[:,2]+=dz*T*sm_(.02,.08,q[:,2]);o[:,0]+=np.sign(x)*sm_(.05,.13,np.abs(x))*k[1]*.01*sm_(1.0,1.12,y)*(1-sm_(1.18,1.36,y))*T
    s=k[2]*(1-sm_(.90,1.07,y))*sm_(.5,.78,y);o[:,0]-=x*s*T;o[:,2]-=(q[:,2]-.03)*s*.8*T;return o
# pouches and the scroll are stiff: each moves as one piece, by what its inner side moves, and takes its straps and buckles along
def stiff(o,n,p,T):
    global BAGS
    k,A_=mesh(n,p);lab=connected_components(A_,False)[1][k];m=o.copy();r=np.hypot(p[:,0],p[:,2]-.03);low=lambda v:np.ptp(p[v],0).max()<.24 and p[v,1].min()>.75 and p[v,1].max()<1.12 and T[v].mean()>.5
    L_=[l for l in np.unique(lab) if low(lab==l)]
    if n=='leather':
        BAGS=[]
        for l in L_:
            v=lab==l
            if np.sort(np.ptp(p[v],0))[1]>.05:BAGS.append((cKDTree(p[v]),m[v][r[v]<=np.quantile(r[v],.25)].mean(0)))
    for l in L_:
        v=lab==l;d=[np.median(t.query(p[v])[0]) for t,_ in BAGS];b=int(np.argmin(d))
        m[v]=BAGS[b][1] if d[b]<.02 else m[v].mean(0) if n=='leather' else m[v]
    return m
names=_a[2:] or [n for n in WHO if WHO[n]];f=PPL+'bodies.json';OUTJ=json.load(open(f)) if os.path.exists(f) and _a[2:] else {}
eyes=(np.arange(14598,14670),np.arange(14670,14742))
for n in names:
    P,J=placed(make(**WHO[n]));P=P*1.;X=fitted(P,J)
    if n in OWN:
        e_,o_,f_=OWN[n];P2,J2=placed(make(WHO[n]['sex'],WHO[n]['muscle'],WHO[n]['weight'],{**f_,**{k:v for k,v in WHO[n]['feat'].items() if k[:5]in('neck/','torso')}},e_,o_));X2=fitted(P2*1.,J2);h=sm_(.35,.95,WG[:,2])[:,None];h[14598:14742]=1;X=X*(1-h)+X2*h
    dl=X-Ph;dl[BD]*=(1-np.clip(hand*1.6,0,1))[:,None];o={}
    for q,(p,j,w) in sorted(Q.items(),key=lambda a:a[0]=='metal'):
        ix,ww,hd=NEAR[q]
        if q=='eye':
            e=np.zeros_like(p)
            for s,v in enumerate(eyes):
                m=(p[:,0]>0)==(Ph[v].mean(0)[0]>0);c,c2=Ph[v].mean(0),X[v].mean(0);sc=np.linalg.norm(X[v]-c2,axis=1).mean()/np.linalg.norm(Ph[v]-c,axis=1).mean();e[m]=(c2-c)+(p[m]-c)*(sc-1)
        else:e=(dl[BD][ix]*ww[...,None]).sum(1)*hd[:,None]
        if q in('coat','skin'):e=roomy(e,p,*ROOM[q])
        elif q in ROOM: # what lies on the coat goes with the coat
            di,ci=ON[q];wc=1/(di+.004)**2;wc/=wc.sum(1,keepdims=True);r=np.minimum(1,ROOM[q][3]*3)[:,None]*(1-sm_(.02,.05,di[:,0]))[:,None];e=e*(1-r)+(ecoat[ci]*wc[...,None]).sum(1)*r
        if q=='coat':ecoat=e
        if n in MANLY and q in('coat','pants','trim','metal','leather','scarf'):
            if q=='coat':FLD=chest(p+e,j,w,MANLY[n][0])
            kk=MANLY[n]if q!='pants' else(0,0,MANLY[n][2]*.45);o_=manly(e,p,j,w,FLD,kk);e=stiff(o_,q,p,trunkOf(j,w))if q in('leather','metal')else o_
        s=max(.001,np.abs(e).max());o[q]=dict(s=round(float(s),5),d=b64(np.round(e/s*127).astype('i1')))
    OUTJ[n]=o;print(n,'biggest change cm',{q:round(v['s']*100,1) for q,v in o.items()})
json.dump(OUTJ,open(f,'w'),separators=(',',':'));print(os.path.getsize(f)//1024,'KB')
