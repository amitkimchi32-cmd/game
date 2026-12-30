# Faces, hair and beards a player can choose. All of it is made on the mage's own head; the game moves it to the head of the body that was chosen.
#   python3 faces.py <makehuman data folder>      -> people/faces.json (numpy, scipy, trimesh, pillow)
# t: face sliders, each as small moves of the points of skin, lashes and eyes (MakeHuman's CC0 shapes). hair, beard: strips of strands. mask: where hair is painted on the skin
import sys,os,json,base64,io
HERE=os.path.dirname(os.path.abspath(__file__));PPL=HERE+'/../../people/';OUTF=PPL+'faces.json'
exec(open(HERE+'/bodies.py').read().split('# under the arms there is no room')[0].replace("json.dump(D0,open(PPL+'hero.json','w'),separators=(',',':'))","0"))
two=lambda d,k=1.:{**d} if k==1. else {a:b*k for a,b in d.items()}
# slider: what it does at -1 and at +1
SL=dict(
 round={'head/head-round':.8,'head/head-fat-incr':.25,'cheek/*-cheek-volume-incr':.45},square={'head/head-square':.9,'chin/chin-bones-incr':.5},oval={'head/head-oval':.9},heart={'head/head-invertedtriangular':.8,'chin/chin-width-decr':.35},long={'head/head-rectangular':.6,'head/head-scale-vert-incr':.3},
 worn={'mouth/mouth-laugh-lines-in':.5,'eyes/*-eye-bag-incr':.6,'cheek/*-cheek-volume-decr':.6,'cheek/*-cheek-inner-decr':.4},
 agef={'older/female':1.,'mouth/mouth-laugh-lines-in':.35,'eyes/*-eye-bag-incr':.5,'cheek/*-cheek-volume-decr':.2},agem={'older/male':1.,'mouth/mouth-laugh-lines-in':.35,'eyes/*-eye-bag-incr':.6,'cheek/*-cheek-volume-decr':.35},
 eyes=({'eyes/*-eye-scale-decr':.7,'eyes/*-eye-height2-decr':.3},{'eyes/*-eye-scale-incr':.7}),
 apart=({'eyes/*-eye-trans-in':.5},{'eyes/*-eye-trans-out':.6}),
 tilt=({'eyes/*-eye-corner2-down':.8,'eyes/*-eye-corner1-up':.2},{'eyes/*-eye-corner2-up':.8,'eyes/*-eye-corner1-down':.25}),
 brow=({'eyebrows/eyebrows-trans-down':.9,'eyebrows/eyebrows-angle-down':.35},{'eyebrows/eyebrows-trans-up':.8,'eyebrows/eyebrows-angle-up':.3}),
 nlen=({'nose/nose-scale-vert-decr':.7,'nose/nose-point-up':.4},{'nose/nose-scale-vert-incr':.7,'nose/nose-scale-depth-incr':.35}),
 nwid=({'nose/nose-scale-horiz-decr':.7,'nose/nose-point-width-decr':.4},{'nose/nose-scale-horiz-incr':.75,'nose/nose-flaring-incr':.4,'nose/nose-point-width-incr':.4}),
 nbridge=({'nose/nose-curve-concave':.7,'nose/nose-hump-decr':.4},{'nose/nose-hump-incr':.8,'nose/nose-curve-convex':.35}),
 mwid=({'mouth/mouth-scale-horiz-decr':.7},{'mouth/mouth-scale-horiz-incr':.8}),
 lips=({'mouth/mouth-upperlip-volume-decr':.7,'mouth/mouth-lowerlip-volume-decr':.7,'mouth/mouth-upperlip-height-decr':.35},{'mouth/mouth-upperlip-volume-incr':.7,'mouth/mouth-lowerlip-volume-incr':.6,'mouth/mouth-upperlip-height-incr':.35}),
 cheek=({'cheek/*-cheek-bones-decr':.8},{'cheek/*-cheek-bones-incr':.9}),
 jaw=({'chin/chin-width-decr':.9,'chin/chin-bones-decr':.4},{'chin/chin-width-incr':.9,'chin/chin-bones-incr':.8}),
 chin=({'chin/chin-height-decr':.6,'chin/chin-prominent-decr':.4},{'chin/chin-height-incr':.6,'chin/chin-prominent-incr':.6}))
i8=lambda e,s:b64(np.round(e/s*127).clip(-127,127).astype('i1'))
def older(sex):
    # how the face changes from young to old: the shape only, not where the head is or how big it is
    d=.7*(target(f'macrodetails/caucasian-{sex}-old')-target(f'macrodetails/caucasian-{sex}-young'))+.3*(target(f'macrodetails/african-{sex}-old')-target(f'macrodetails/african-{sex}-young'))+target(f'macrodetails/universal-{sex}-old-averagemuscle-averageweight')-target(f'macrodetails/universal-{sex}-young-averagemuscle-averageweight')
    m=np.nonzero((WG[:13380,2]>.95))[0];A=V0[m];c=A.mean(0);t=d[m].mean(0);k=((A-c)*(d[m]-t)).sum()/((A-c)**2).sum();return d-t-k*(V0-c)
def moves(d):
    D_=np.zeros((NV,3))
    for k,q in d.items():
        if k[:6]=='older/':D_+=q*older(k[6:]);continue
        for n in([k.replace('*','l'),k.replace('*','r')] if '*' in k else [k]):D_+=q*target(n)
    D_*=K;o={}
    for q in('skin','lash'):
        ix,ww,hd=NEAR[q];e=(D_[BD][ix]*ww[...,None]).sum(1)*sm(1.50,1.56,Q[q][0][:,1])[:,None];m=np.nonzero(np.abs(e).max(1)>1e-4)[0]
        if len(m):s=float(np.abs(e[m]).max());o[q]=dict(i=b64(m.astype('<u2')),s=round(s,5),d=i8(e[m],s))
    ey=[]
    for v in(np.arange(14598,14670),np.arange(14670,14742)):
        X=Ph[v]+D_[v];c,c2=Ph[v].mean(0),X.mean(0);ey+=[*c,*(c2-c),np.linalg.norm(X-c2,axis=1).mean()/np.linalg.norm(Ph[v]-c,axis=1).mean()]
    if max(abs(x) for x in ey[3:6])>1e-4 or abs(ey[6]-1)>1e-3:o['eye']=[round(float(x),5) for x in ey]
    return o
OUTJ=dict(t={})
for n,d in SL.items():OUTJ['t'][n]=[moves(x) for x in(d if isinstance(d,tuple) else (d,))]
print('sliders',len(json.dumps(OUTJ))//1024,'KB')
# ---------- hair and beards
rng=np.random.default_rng(11);P=Ph;BT=tri(grp('body')[0]);N_=vn(P,BT) if len(P)==13380 else vn(P[:13380],BT);NB=N_[:13380]
sk=Q['skin'][0];top=P[:13380,1].max();EYc=(P[14598:14670].mean(0)+P[14670:14742].mean(0))/2;ey=EYc[1];WH=WG[:13380,2]
nk=1.50;hd=np.nonzero((WH>.5)&(P[:13380,1]>nk))[0];hp,hn=P[hd],NB[hd];cen=np.array([0,ey+.02,(P[:13380][WH>.9][:,2].max()+P[:13380][WH>.9][:,2].min())/2-.01]);S=top-ey;sc=S/.115
cp=Q['coat'][0];cm=cp[:,1]>1.15;ct=raw(D0['parts']['coat']['i'],'<u2').reshape(-1,3).astype(int);cn=vn(cp,ct)
neck=np.nonzero((WH<=.5)&(P[:13380,1]>1.40)&(np.abs(P[:13380,0])<.12))[0]
body_=np.concatenate([hp,P[neck],cp[cm]+cn[cm]*.004]);bn_=np.concatenate([hn,NB[neck],cn[cm]]);tree=cKDTree(body_)
q_=hp-cen;fr=np.arctan2(np.abs(q_[:,0]),q_[:,2]);rel=(hp[:,1]-ey)/S;outw=(hn*nz(q_)).sum(1)>.30
LINE=([0,.35,.62,.85,1.05,1.28,1.42,1.62,1.9,2.3,3.15],[.56,.58,.56,.44,.26,.05,-.06,.26,-.32,-.72,-.80]);line=np.interp(fr,*LINE);scalp=(rel>line)&outw&(np.linalg.norm(q_/[1,1.25,1],axis=1)>.045)
SI=np.nonzero(scalp)[0];nose=P[:13380][np.argmax(np.where(np.abs(P[:13380,0])<.01,P[:13380,2]*(WH>.8),-9))]
lipy=P[:13380][np.argmax(np.linalg.norm(target('mouth/mouth-upperlip-volume-incr')[:13380],axis=1))][1];mid=(np.abs(hp[:,0])<.006)&(hp[:,1]<lipy-.02)&(hp[:,2]>EYc[2]-.03);chin=hp[mid][np.argmax(hp[mid][:,2]-hp[mid][:,1]*.6)]
print('chin',chin.round(3),'nose',nose.round(3),'lips',round(lipy,3),'eyes',EYc.round(3),'top',round(top,3))
cards=[];XT=[]
def smooth1(p,n):
    for _ in range(n):p=np.concatenate([p[:1],(p[:-2]+2*p[1:-1]+p[2:])/4,p[-1:]])
    return p
def strip(pts,nr,wid,f,u,lift,ce=None):
    t=np.gradient(pts,axis=0);b=nz(np.cross(t,nr));w=np.broadcast_to(wid,len(pts))[:,None]/2;cards.append((pts-b*w,pts+b*w,f,u,nz(nr*.7+nz(pts-(cen if ce is None else ce))*.5),lift))
def trace(p,comb,n,step,lift,wid,grav=lambda t:0.,taper=.55,every=2,tip=1.,root=.6,curl=0,stop=None,floor=None):
    pts=[p];nr=[];v=None;ph=rng.uniform(0,6.28);lf=lift if callable(lift) else (lambda t:lift*(.3+.7*sm(0,.3,t)))
    for i in range(n):
        q=pts[-1];ds,ix=tree.query(q,k=4);w=1/(ds+1e-4);nn=nz((bn_[ix]*w[:,None]).sum(0));nr.append(nn);c=comb(q,i/n);c=c-nn*(c@nn)*(ds[0]<.05);g=grav(i/n);x=nz(nz(c+1e-9)*(1-g)+np.array([0,-1,0])*g);v=x if v is None else nz(v*.5+x*.5);q=q+v*step
        if curl:q=q+np.array([np.sin(i*1.25+ph),.3*np.cos(i*1.1+ph),np.cos(i*1.25+ph)])*curl*(.3+.7*i/n)
        ds,ix=tree.query(q,k=4);w=1/(ds+1e-4);c0=(body_[ix]*w[:,None]).sum(0)/w.sum();nn=nz((bn_[ix]*w[:,None]).sum(0));h=(q-c0)@nn;want=lf(i/n)
        if h<want and ds[0]<.12:q=q+nn*(want-h)
        pts.append(q)
        if stop is not None and np.linalg.norm(q-stop)<.02:break
        if floor is not None and q[1]<floor:break
    if len(pts)<4:return
    nr.append(nr[-1]);pts=smooth1(np.array(pts),2);nr=np.array(nr);f=np.linspace(0,1,len(pts));z=np.unique(np.r_[np.arange(0,len(pts),every),len(pts)-1])
    strip(pts[z],nr[z],(wid*(1-taper*f**2)*(root+(1-root)*sm(0,.22,f)))[z],f[z]*tip,rng.integers(0,4)/4,lf(.6))
def spread(I,r):
    o=[]
    for i in rng.permutation(I):
        if not o or np.linalg.norm(hp[o]-hp[i],axis=1).min()>r:o.append(i)
    return hp[o]
edge=lambda a,m=1.3:np.nonzero(scalp&(rel-line<a)&(fr<m))[0]
def back(q,t):
    s=np.sign(q[0]+1e-5);x=min(1,abs(q[0])/.07);h=(q[1]-ey)/S;return np.array([s*(.10*x),.35*(q[2]>cen[2]+.03)*(h>.45)-.45*x*(q[2]<cen[2]+.02)-.9*(q[2]<cen[2]-.055)-.25*x,-1.])
def swept():
    for r,l,w,n in((.0165,.004,.036,11),(.0190,.0095,.031,12),(.0220,.0160,.025,12)):
        for p in spread(SI,r):trace(p,back,n if p[1]>ey-.45*S else 7,.0100,(lambda t,l=l,p=p:(l*(.35+.65*sm(0,.3,t))+.005*sm(.25,.6,(p[1]-ey)/S)*sm(0,.35,t))),w,every=3,root=.45,floor=nk+.055)
    for p in spread(edge(.10),.0070):trace(p,back,9,.0095,.0035*rng.uniform(.8,1.3),.016*rng.uniform(.75,1.2),taper=.4,every=4,root=.4)
def short():
    def comb(q,t):
        x,z=q[0],q[2]-cen[2];f=sm(.02,.07,z);return np.array([x*2.2+.35*f+.1,-.14-.7*sm(.02,.08,abs(x))-.4*(z<-.04),z*4*(1-f*.4)+.22])
    for r,l,w,n in((.0125,.0045,.026,6),(.0145,.0105,.023,6),(.018,.0170,.019,6)):
        for p in spread(SI,r):u=sm(ey-.02,top,p[1]);trace(p,comb,n,.0085*sc*(.5+.75*u),l*(.35+.75*u),w,lambda t:.15,curl=.0012,every=1,root=.6)
def fringe():
    # a full, rough head of hair: forward over the forehead, out at the sides
    def comb(q,t):
        x,z=q[0],q[2]-cen[2];return np.array([x*5+.15*np.sin(q[1]*90),-.2-.5*sm(.0,.08,abs(x)),z*5+.45*(z>-.02)])
    for r,l,w,n in((.0145,.006,.03,9),(.0165,.015,.027,10),(.021,.024,.021,10)):
        for p in spread(SI,r):
            fw=p[2]>cen[2]+.035;trace(p,comb,n,.0095*sc,l*(.55+.5*sm(ey-.04,top,p[1])),w,lambda t:.12+.45*t,curl=.0022,every=2,root=.6,floor=(ey+.026 if fw and abs(p[0])<.055 else ey-.045 if fw else nk+.03)+rng.uniform(-.004,.010))
def tied(tie,every=2):
    to=lambda q,t:tie-q
    for r,l,w in((.0150,.004,.031),(.0172,.0085,.027),(.024,.0120,.019)):
        for p in spread(SI,r):trace(p,to,30,.0110*sc,l,w,taper=.45,every=4,stop=tie,root=.5)
    for p in spread(edge(.10),.0072):trace(p,to,30,.0110*sc,.006*rng.uniform(.6,1.4),.014,taper=.4,every=4,stop=tie,root=.35)
def band(c,ax,r):          # the cord round a tail
    ax=nz(ax);u=nz(np.cross(ax,[1.,0,0]));w=np.cross(ax,u);a=np.linspace(0,2*np.pi,9);pts=np.array([c+(u*np.cos(x)+w*np.sin(x))*r for x in a]);nr=np.array([u*np.cos(x)+w*np.sin(x) for x in a]);strip(pts,nr,.012,np.linspace(.2,.4,9),0,.012,c)
def bun():
    tie=np.array([0,ey+.075*sc,hp[:,2].min()+.004]);tied(tie);ax=nz(np.array([0,.55,-1.]));c=tie+ax*.030;R0=.040
    for i in range(64):          # strands wound round a ball
        a=rng.uniform(0,6.28);tl=nz(ax+nz(rng.normal(size=3))*.55);u=nz(np.cross(tl,[0,1,.2]));w=np.cross(tl,u);h=rng.uniform(-.75,.95);rr=np.sqrt(1-h*h);R_=R0*rng.uniform(.93,1.06);an=a+np.linspace(0,2.4,9);nr=np.array([nz(tl*h+(u*np.cos(x)+w*np.sin(x))*rr) for x in an]);strip(c+nr*R_*[1,.95,.85],nr,.021,np.linspace(.08,.7,9),(i%4)/4,.005+.008*(R_/R0>1),c)
def tail():
    tie=np.array([0,ey+.055*sc,hp[:,2].min()-.006]);tied(tie);band(tie+[0,.002,-.008],np.array([0,.3,-1.]),.017)
    for i in range(70):
        a=rng.uniform(0,6.28);r=.013*np.sqrt(rng.uniform(.1,1));o=np.array([np.cos(a),np.sin(a),0]);L_=rng.uniform(.19,.27);m=9;tt=np.linspace(0,1,m);wv=.006*np.sin(tt*5+a);x=o[0]*(r+.020*np.sin(tt*2.6))+wv*.6;y=tie[1]+.012*np.sin(tt*np.pi*.5)*1.4+o[1]*r*(1-tt)-L_*tt**1.5;z=tie[2]-.012-.052*np.sin(np.minimum(1,tt*1.9)*np.pi/2)+.022*tt+o[1]*.012*(1-tt)-.006*np.sin(a*3)
        pts=np.stack([x,y,z],1);d,ix=tree.query(pts);pts+=bn_[ix]*np.maximum(0,.014-((pts-body_[ix])*bn_[ix]).sum(1))[:,None]*(d<.08)[:,None]*(tt>.3)[:,None];nr=np.tile(nz(np.array([o[0],.15,-.6+o[1]*.5])),(m,1));strip(pts,nr,.024*(1-.55*tt**2),.06+.94*tt,(i%4)/4,.006+.008*(r>.008),tie+[0,-.1,.0])
def loose(n,step,wave,lo,part=.018):
    P0=part*sc
    def comb(q,t):
        s=np.sign(q[0]-P0+1e-5)
        if q[1]<1.60:          # below the jaw: behind the shoulders, or straight down in front of them
            if q[2]<cen[2]-.075:return np.array([-q[0]*2.5,-3,-.5])
            return np.array([-q[0]*(9 if q[2]<cen[2] else 0),-.6 if q[2]<cen[2]+.03 else -.25,-2.4])
        bk=1-sm(-.045,.0,q[2]-cen[2]);return np.array([s*(1-bk)+.8*q[0]*bk,-.55-.45*bk,-.62 if q[2]>cen[2]-.02 else -.25])
    for r,l,w in((.0152,.005,.034),(.0170,.012,.031),(.0225,.019,.024)):
        for p in spread(SI,r):trace(p,comb,n+rng.integers(-2,3),step*sc,l,w,lambda t:.15+(.55 if n>20 else .75)*sm(.12,.45,t),curl=wave,every=2 if n<20 else 3,root=.5,floor=lo+rng.uniform(-.012,.012))
def curls():
    # locks that wind like a spring; they hang down at the sides and the back
    for r,l,w,L_ in((.0120,.008,.017,.045),(.0135,.016,.016,.060),(.0155,.026,.015,.070)):
        for p in spread(SI,r):
            d,ix=tree.query(p);n0=bn_[ix];u=sm(ey-.03,top,p[1]);fw=p[2]>cen[2]+.04;m=13;tt=np.linspace(0,1,m);ln=L_*rng.uniform(.8,1.15)*(.55 if fw and p[1]>ey+.05*sc else 1);ph=rng.uniform(0,6.28);tw=rng.choice([-1,1])*rng.uniform(1.6,2.2)*6.28
            dr=nz(np.array([p[0]*6,-.35-.8*(1-u),(p[2]-cen[2])*5]));q=p+n0*l;c=[q]
            for k in range(m-1):
                q=q+nz(dr+np.array([0,-1.5*tt[k],0]))*ln/(m-1);d,ix=tree.query(q);h=(q-body_[ix])@bn_[ix];q=q+bn_[ix]*max(0,l+.004-h)*(d<.08);c.append(q)
            c=smooth1(np.array(c),1);t=nz(np.gradient(c,axis=0));a=nz(np.cross(t,[.3,1,.2]));b=np.cross(t,a);R_=.0068*(.35+.65*sm(0,.3,tt))[:,None];o=(a*np.cos(tt*tw+ph)[:,None]+b*np.sin(tt*tw+ph)[:,None]);strip(c+o*R_,nz(o+nz(c-cen)*.6),w*(1-.45*tt**2),tt*.8,rng.integers(0,4)/4,l*.8)
def crest():
    # shaved sides, a strip of long hair on top, combed back
    T_=np.nonzero(scalp&(np.abs(hp[:,0])<.034)&((rel>.35)|(q_[:,2]<-.05)))[0]
    for r,l,w,n in((.0095,.007,.024,13),(.0105,.017,.022,14),(.0125,.027,.019,14)):
        for p in spread(T_,r):trace(p,lambda q,t:np.array([-q[0]*3,.10*(q[2]>cen[2]+.03)-.9*(q[2]<cen[2]-.05),-1.]),n,.0105,lambda t,l=l:l*(.35+.65*sm(0,.35,t))*(1-.4*t),w,every=2,root=.6,floor=nk+.085)
def pack(name,lowtors=True):
    Pq=[];Fq=[];Uq=[];Nq=[];Aq=[];o=0
    for a,c,f,u,nn,l in cards:
        m=len(a);Pq+=[a,c];Uq+=[np.stack([np.full(m,u+.005),1-f],1),np.stack([np.full(m,u+.245),1-f],1)];Nq+=[nn,nn];ao=((.45 if lowtors else .9)+(.55 if lowtors else .1)*sm(.002,.014,l))*(.72+.28*sm(0,.2,f));Aq+=[ao,ao];j=np.arange(m-1);Fq.append(np.stack([j,j+m,j+m+1,j+1],1)+o);o+=2*m
    p=np.concatenate(Pq);F=np.concatenate(Fq);t=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]);n=np.concatenate(Nq) if lowtors else nz(np.concatenate(Nq)+[0,.45,.25]);u=np.concatenate(Uq);w1=(1-sm(1.44,1.56,p[:,1]))*(.62 if lowtors else .3)
    q=dict(n=len(p),p=b64((p/2.5*32767).astype('<i2')),m=b64(np.round(n*127).astype('i1')),a=b64(np.round(np.concatenate(Aq)*255).clip(0,255).astype('u1')),i=b64(t.astype('<u2')),k=b64(np.round(w1*255).astype('u1')),u=b64((np.clip(u,0,1)*65535).astype('<u2')))
    print(name,len(cards),'strips',len(p),'points',len(t),'triangles, lowest',p[:,1].min().round(2),len(json.dumps(q))//1024,'KB');cards.clear();return q
H={}
for n,f in dict(short=short,swept=swept,rough=fringe,curls=curls,crest=crest,bob=lambda:loose(17,.0125,.0012,1.545),long=lambda:loose(30,.0135,.0018,1.36),bun=bun,tail=tail).items():
    if len(sys.argv)>1 and os.environ.get('ONLY') and n not in os.environ['ONLY'].split(','):continue
    f();H[n]=pack(n)
OUTJ['hair']=H
# ---------- beards
# Where a beard grows, seen from the side: a narrow sideburn in front of the ear (which ends at z = eye - .062), a clean line down the cheek to the corner of the mouth, along the jaw, and never on the ear or behind it
fz=hp[:,2]-EYc[2];ay=np.abs(hp[:,0]);LZ=EYc[2]-.124;LY=lipy-1.643
def grows(p):
    # how far inside the beard a point is, in metres; below 0 is bare skin
    x,y,z=np.abs(p[:,0]),p[:,1]-LY,p[:,2]-LZ;cheek=np.interp(z,[.070,.0835,.0875,.095,.107,.121,.132,.141],[1.703,1.701,1.683,1.664,1.650,1.641,1.6355,1.631]);lip=np.where(z>.12,np.interp(x,[0,.012,.022,.030,.040,.050],[1.6285,1.6275,1.6275,1.632,1.640,1.70]),9);behind=np.interp(y,[1.59,1.60,1.612,1.625,1.645,1.660,1.70],[.104,.094,.084,.076,.0705,.0695,.0705])
    return np.minimum.reduce([cheek-y,lip-y,(z-behind),y-(1.592)])
beard=grows(hp)>0;mou=(hp[:,1]>lipy+.004)&(hp[:,1]<nose[1]-.006)&(ay<.030)&(fz>0)&outw
_t=BT[(np.isin(BT,hd)).all(1)];_a=np.linalg.norm(np.cross(P[_t[:,1]]-P[_t[:,0]],P[_t[:,2]]-P[_t[:,0]]),axis=1);_k=rng.choice(len(_t),60000,p=_a/_a.sum());_u=rng.random((60000,2));_f=_u.sum(1)>1;_u[_f]=1-_u[_f];bp=P[_t[_k,0]]+(P[_t[_k,1]]-P[_t[_k,0]])*_u[:,:1]+(P[_t[_k,2]]-P[_t[_k,0]])*_u[:,1:];_n=NB[_t[_k]].mean(1);bm=grows(bp);_g=(bm>0)&((_n*nz(bp-cen)).sum(1)>.05);bp,bm=bp[_g],bm[_g]
def dots(q,r,m=None):
    o=[];l=np.empty((0,3))
    for i,p in enumerate(q):
        if len(o)==0 or np.linalg.norm(l-p,axis=1).min()>r:o.append(i);l=q[o]
    return l
print('beard',beard.sum(),'moustache',mou.sum())
def mous(l1=.0045,l2=.008,n=10):
    for r,l,w in((.0050,l1,.0125),(.0060,l2,.011)):
        for p in spread(np.nonzero(mou)[0],r):
            s=1 if p[0]>0 else -1;trace(p,lambda q,t,s=s:np.array([s*(1.05-.95*sm(.018,.034,abs(q[0]))),-.42-1.0*sm(.015,.032,abs(q[0])),-.1]),n if abs(p[0])<.02 else max(4,n-3),.0058,l,w,every=2)
def full(len_,chinonly=False,thick=.020,pt=.5):
    I=(np.abs(bp[:,0])<.026)|(not chinonly);Bp,Bm=bp[I],bm[I]
    def down(q,t):s=1 if q[0]>0 else -1;return np.array([-(.22*(abs(q[0])>.045)+pt*sm(chin[1]+.01,chin[1]-.04,q[1])*min(1,abs(q[0])/.02))*s,-1,.20*(q[1]>chin[1]-.02)])
    th=lambda y:.0035+thick*sm(lipy,chin[1]-.005,y)
    for r,k,w,sh in((.0104,.45,.026,.006),(.0120,.8,.023,.010),(.0140,1.08,.020,.016)):
        for p in dots(Bp[Bm>.0015],r):
            m0=float(grows(p[None])[0]);burn=p[1]>lipy+.008 and p[2]<EYc[2]-.026
            side=sm(.030,.062,abs(p[0]));n=int(np.clip((p[1]-(chin[1]-len_*(1-.85*side)*rng.uniform(.85,1.08)))/.0085,3,24))
            if p[1]<lipy and side>.2 and p[1]<chin[1]+.012 and len_<.03:n=min(n,4)
            if side>.4:n=min(n,6)
            if burn:n=min(n,4)
            trace(p,down,n,.0085,lambda t,k=k,p=p,n=n:k*(.003+(th(p[1]-t*n*.0085)-.003)*sm(0,.25,t)),min(w*(1.25 if len_>.03 else 1),.009+m0*1.6 if side>.15 else 1),every=1 if burn else 2 if n<10 else 3,root=.4)
    if not chinonly:
        for p in dots(Bp[(Bm<.0032)&(Bp[:,1]>lipy-.012)&(np.abs(Bp[:,0])>.028)],.0052):trace(p,down,4,.0062,.0022,.0075,every=1,root=.5)
B_={}
mous();B_['moustache']=pack('moustache',0)
full(.012,True,.010);mous();B_['goatee']=pack('goatee',0)
full(.010,thick=.011);mous();B_['short']=pack('short beard',0)
full(.060,thick=.022,pt=.45);mous(.0055,.0095);B_['full']=pack('full beard',0)
full(.150,thick=.026,pt=.55);mous(.006,.0105,12);B_['long']=pack('long beard',0)
OUTJ['beard']=B_
# ---------- where hair colour goes on the face map: scalp (red), stubble (green) and brows (blue)
uv=raw(D0['parts']['skin']['u'],'<u2').reshape(-1,2)/65535.;T=raw(D0['parts']['skin']['i'],'<u2').reshape(-1,3).astype(int);SZ=512;im=np.zeros((SZ,SZ,3));full_=np.zeros((13380,3));full_[hd,0]=np.where(outw,sm(-.10,.10,rel-line),0);bw=(np.abs(P[:13380,0])>.008)&(np.abs(P[:13380,0])<.054)&(P[:13380,1]>ey+.008)&(P[:13380,1]<ey+.045)&(P[:13380,2]>EYc[2]-.03);full_[bw,2]=1;st=np.zeros(len(hp));st[mou]=1;full_[hd,1]=st*(outw|True)
val=full_[NEAR['skin'][0][:,0]];px=uv*SZ;fist0=len(uv)
for t in T:
    q=px[t];x0,y0=np.floor(q.min(0)).astype(int);x1,y1=np.ceil(q.max(0)).astype(int)
    if not (val[t].any() or (grows(Ph[NEAR['skin'][0][t,0]])>-.02).any()) or (x1-x0)*(y1-y0)>20000:continue
    gx,gy=np.meshgrid(np.arange(max(x0,0),min(x1,SZ-1)+1),np.arange(max(y0,0),min(y1,SZ-1)+1));a,b,c=q;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(d)<1e-9:continue
    w1=((gx-a[0])*(c[1]-a[1])-(c[0]-a[0])*(gy-a[1]))/d;w2=((b[0]-a[0])*(gy-a[1])-(gx-a[0])*(b[1]-a[1]))/d;w0=1-w1-w2;m=(w0>-.05)&(w1>-.05)&(w2>-.05);v=np.stack([w0[m],w1[m],w2[m]],1)@val[t];v=v.copy()
    if px[t][:,0].min()>.03*SZ and WH[NEAR['skin'][0][t,0]].min()>.5:v[:,1]=np.maximum(v[:,1],sm(-.001,.005,grows(np.stack([w0[m],w1[m],w2[m]],1)@Ph[NEAR['skin'][0][t,0]])))
    im[gy[m],gx[m]]=np.maximum(im[gy[m],gx[m]],v)
im=np.stack([gaussian_filter(im[...,k],1.6) for k in range(3)],-1);bio=io.BytesIO();Image.fromarray((np.clip(im[::-1],0,1)*255).astype('u1')).save(bio,'JPEG',quality=82);OUTJ['mask']=b64(np.frombuffer(bio.getvalue(),'u1'))
json.dump(OUTJ,open(OUTF,'w'),separators=(',',':'));print('faces.json',os.path.getsize(OUTF)//1024,'KB, mask',len(OUTJ['mask'])//1024,'KB')
