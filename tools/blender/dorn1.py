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
