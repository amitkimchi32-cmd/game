# Dorn, step 1: his body, hands and face, from MakeHuman's CC0 shapes. python3 dorn1.py <makehuman data folder> -> body.npz (needs numpy, scipy, trimesh, embreex, pillow)
import sys,os,pickle
HERE=os.path.dirname(os.path.abspath(__file__));_a=sys.argv;sys.argv=['x',_a[1],'.'];exec(open(HERE+'/people2.py').read().split('for n in(sys.argv[3:] or CAST):bake(n)')[0].replace("__file__)),'cast.py'","__file__)),'..','cast.py'"));sys.argv=_a
L=DORN
def dwarf():
    """body() of people2 mixes muscle or weight; he needs both at once, and short limbs"""
    V=V0.copy();m,w=L['muscle'],L['weight']
    for a,q in L['age'].items():
        for e,k in L['eth'].items():V+=q*k*target(f'macrodetails/{e}-male-{a}')
        for M,x in(('average',1-m),('max',m)):
            for G,y in(('average',1-w),('max',w)):V+=q*x*y*target(f'macrodetails/universal-male-{a}-{M}muscle-{G}weight')
    for k,q in L['feat'].items():
        for n in([k.replace('*','l'),k.replace('*','r')] if '*' in k else [k]):V+=q*target(n)
    return V
def fist(H,T,W,q,wr,B0,R0=None):
    """a closed fist round the handle: the handle lies in the palm, the fingers go round it and the thumb closes over it from the other side"""
    from scipy.optimize import minimize,differential_evolution
    k=GRIP['unit'];rad=HOLD*k;pt=lambda b,e='h':W@((H if e=='h' else T)[b]-wr);kr=[pt(f'finger{f}-1.{q}') for f in(2,3,4,5)];W=arc(kr[0]-kr[3],[0,0,1.])@W;R={'wrist.'+q:W}
    ks=np.array([W@(H[f'finger{f}-1.{q}']-wr) for f in(2,3,4,5)]);pt=lambda b,e='h':W@((H if e=='h' else T)[b]-wr);c=np.array([ks[:,0].min()-rad-PALM*k,ks[:,1].mean()+UPPER*k]);GRIP['c']=(c,ks[:,2].mean(),rad);cr=lambda m:np.hypot(*(m[:2]-c))
    for f in range(2,6):
        t=(.0088,.0088,.0084,.0074)[f-2]*k;L=[pt(f'finger{f}-{j}.{q}') for j in(1,2,3)]+[pt(f'finger{f}-3.{q}','t')];d0=nz(L[3]-L[0]);S=arc(d0,nz(d0*[1,1,.0]+[0,0,(-.03,.0,.02,.05)[f-2]]));L=[L[0]+S@(x-L[0]) for x in L]
        def chain(a):
            p=[L[0]];M=np.eye(3);A=[]
            for j in range(3):M=rot([0,0,1],-a[j])@M;A.append(M);p.append(p[-1]+M@(L[j+1]-L[j]))
            return p,A
        def cost(a):
            p,_=chain(a);e=0
            for j in range(3):
                for u in(.25,.5,.75,1.):d=(cr(p[j]*(1-u)+p[j+1]*u)-rad-t)/k;e+=d*d*1e4*(12 if d<0 else 1)*(1 if j else .5)
            return e+sum(max(0,x-1.75)**2+max(0,.45-x)**2 for x in a)*60+.05*((a[0]-a[1])**2+(a[1]-a[2])**2)
        g=[(x,y,w) for x in np.arange(0,1.8,.15) for y in np.arange(.2,1.8,.15) for w in np.arange(.1,1.5,.2)];a=minimize(cost,min(g,key=cost),method='Nelder-Mead',options=dict(maxiter=800)).x;p,A=chain(a);e=p[3][:2]-c;print('finger',f,'bends',np.round(np.degrees(a)),'left over',round(cost(a),2),'tip at',round(np.degrees(np.arctan2(e[1],e[0]))),'degrees')
        for j in(1,2,3):R[f'finger{f}-{j}.{q}']=A[j-1]@S@W
        if f==2:tip=p[3]
    L=[pt(f'finger1-{j}.{q}') for j in(1,2,3)]+[pt(f'finger1-3.{q}','t')];tt=.0105*k;an=np.radians(THUMB[0]);goal=np.array([c[0]+(rad+tt)*np.cos(an),c[1]+(rad+tt)*np.sin(an),ks[0,2]+THUMB[1]*k])
    def thumb(a):
        M=rot([1,0,0],a[0])@rot([0,1,0],a[1])@rot([0,0,1],a[2]);p=[L[0]];A=[M];p.append(p[-1]+M@(L[1]-L[0]));ax=nz(M@np.cross(L[1]-L[0],np.array([-1.,-.4,0])))
        for j in(1,2):M=rot(ax,a[2+j])@M;A.append(M);p.append(p[-1]+M@(L[j+1]-L[j]))
        return p,A
    def cost(a):
        p,_=thumb(a);e=((p[3]-goal)**2).sum()/k**2*2e4
        for j in(1,2):
            for u in(.25,.5,.75,1.):d=(cr(p[j]*(1-u)+p[j+1]*u)-rad-tt)/k;e+=d*d*1e4*(12 if d<0 else .7)
        return e+.5*(a[0]**2+a[1]**2+a[2]**2)+30*sum(max(0,-x-.05)**2+max(0,x-1.2)**2 for x in a[3:])
    best=differential_evolution(cost,[(-1.1,1.1),(-1.7,1.1),(-1.4,1.0),(-.05,1.1),(-.05,1.2)],seed=3,maxiter=90,popsize=14,tol=1e-6);p,A=thumb(best.x);print('thumb',np.round(best.x,2),'left over',round(best.fun,2),'tip off by cm',np.round((p[3]-goal)/k*100,1))
    for j in(1,2,3):R[f'finger1-{j}.{q}']=A[j-1]@W
    return R
HOLD,PALM,UPPER,THUMB=.0145,.0105,.010,(128,-.012)          # metres: half the handle's thickness, bones to palm, handle above the knuckles; the thumb's tip: degrees round the handle, how far beside the first finger
V=dwarf()
if __name__=='__main__':
    LEG,ARM_,SPLAY,RAD=L['leg'],L['arm'],.80,.0185
    def short(p,w,J):
        """shorter thighs, shins and arms, without thinning them; feet and hands keep their shape"""
        q=p.copy();w=w@np.eye(15);g=lambda*n:w[:,[GB.index(x) for x in n]].sum(1);hy,ay=J['upperleg01.L'][1],J['foot.L'][1]
        up=(hy-ay)*(1-LEG);y=p[:,1];t=np.clip((y-ay)/(hy-ay),0,1);lg=g('L0','L1','N0','N1','F0','F1')
        # above the hips everything drops by the same amount, below it the leg closes up
        q[:,1]-=np.where(y>hy,up,up*t);q[:,0]-=np.sign(p[:,0])*sm(.03,.09,np.abs(p[:,0]))*(1-t)*lg*(np.abs(J['foot.L'][0]-J['upperleg01.L'][0])*(1-LEG*SPLAY))
        sy,wy_=J['upperarm01.L'][1],J['wrist.L'][1];u=np.clip((sy-y)/(sy-wy_),0,1);q[:,1]+=g('A0','A1','E0','E1','H0','H1')*u*(sy-wy_)*(1-ARM_)
        for i,n in(('0','R'),('1','L')):          # hands keep their shape: they go where the wrist goes (his legs shorten below the hips, and the hands hang lower than that)
            wj=J['wrist.'+n];d=np.zeros(3);d[1]=-(up if wj[1]>hy else up*np.clip((wj[1]-ay)/(hy-ay),0,1))+np.clip((sy-wj[1])/(sy-wy_),0,1)*(sy-wy_)*(1-ARM_);q+=g('H'+i)[:,None]*(p+d-q)
        c=J['neck02'];q+=g('head')[:,None]*(p-c)*L['head']          # a slightly large head
        return q
    tall=lambda V:V[:13380,1].max()-V[15328:18002,1].min()
    # the arm keeps its place but the legs shorten: find the size that gives the wanted height at the end
    GRIP['unit']=1.
    J0={b:joint(V,SK['bones'][b]['head']) for b in BN};drop=(J0['upperleg01.L'][1]-J0['foot.L'][1])*(1-LEG);k=k0=L['h']/(tall(V)-drop+.06*2.2);GRIP['unit']=RAD/.0175/k
    P,J=posed(V,1);foot=P[15328:18002,1].min();off=np.array([0,foot,0]);sole=.025
    P=(P-off);J={b:q-off for b,q in J.items()};JW=np.zeros((len(BN),15));JW[:]=MAP
    names=list(J);jp=np.array([J[b] for b in names]);jw=np.array([MAP[BI[b]] for b in names]);gr=J['wrist.L']+np.array([GRIP['c'][0][0],GRIP['c'][0][1],GRIP['c'][1]])
    P2=short(P,WG,J);jp2=short(jp,jw,J);gr=gr+(jp2-jp)[names.index('wrist.L')];k=L['h']/P2[:13380,1].max();rs=k/k0;m=lambda q:q*k+[0,sole,0]
    P=m(P2);J=dict(zip(names,m(jp2)));grip=m(gr);rad=GRIP['c'][2]*k
    assert .97<rs<1.03,rs
    np.savez(sys.argv[2],P=P,WG=WG,tights=grp('helper-tights')[0],body=grp('body')[0],names=np.array(list(J)),J=np.array([J[b] for b in J]),grip=grip,rad=rad,EY=np.array((P[14598:14670].mean(0),P[14670:14742].mean(0))),k=k)
    for b in('neck01','neck02','upperarm01.L','lowerarm01.L','wrist.L','upperleg01.L','lowerleg01.L','foot.L','spine04'):print(b,J[b].round(3).tolist())
    print('grip',grip.round(3),'radius',rad,'shoulder width',np.ptp(P[:13380][G_('A0','A1')[:13380]>.5][:,0]).round(3))
