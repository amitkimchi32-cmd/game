# What is drawn on the skin of a player's face: wrinkles, freckles, scars and magic markings. All drawn here, on the mage's own head.
#   python3 marks.py <makehuman data folder>      -> people/marks.json (numpy, scipy, trimesh, pillow)
# Places are given on the unrolled face: a = metres round the head from the middle of the face, y = height
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));exec(open(HERE+'/faces.py').read().split("OUTJ=dict(t={})")[0])
exec('rng=np.random'+open(HERE+'/faces.py').read().split('rng=np.random')[1].split('cards=[];XT=[]')[0])
SZ=1280;R_=.085;uv=raw(D0['parts']['skin']['u'],'<u2').reshape(-1,2)/65535.;T=raw(D0['parts']['skin']['i'],'<u2').reshape(-1,3).astype(int);px=uv*SZ;A=np.full((SZ,SZ),9.);Y=np.zeros((SZ,SZ));Z=np.zeros((SZ,SZ));skp=Q['skin'][0]
for t in T:
    if skp[t][:,1].min()<1.50 or np.abs(skp[t][:,0]).max()>.14:continue
    q=px[t];x0,y0=np.maximum(np.floor(q.min(0)).astype(int),0);x1,y1=np.minimum(np.ceil(q.max(0)).astype(int),SZ-1)
    if (x1-x0)*(y1-y0)>60000:continue
    gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));a,b,c=q;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(d)<1e-9:continue
    w1=((gx-a[0])*(c[1]-a[1])-(c[0]-a[0])*(gy-a[1]))/d;w2=((b[0]-a[0])*(gy-a[1])-(gx-a[0])*(b[1]-a[1]))/d;w0=1-w1-w2;m=(w0>-.03)&(w1>-.03)&(w2>-.03);X=np.stack([w0[m],w1[m],w2[m]],1)@skp[t];yy,xx=gy[m],gx[m];A[yy,xx]=np.arctan2(X[:,0],X[:,2]-cen[2])*R_;Y[yy,xx]=X[:,1];Z[yy,xx]=X[:,2]
on=(np.abs(A)<.16)&(Y>1.53)&(Y<ey+.09);ys,xs=np.nonzero(on);X0,X1,Y0,Y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1;print('part of the map',X0,X1,Y0,Y1);A=A[Y0:Y1,X0:X1];Y=Y[Y0:Y1,X0:X1];on=on[Y0:Y1,X0:X1]
EL=Ph[14598:14670].mean(0);ea=np.arctan2(abs(EL[0]),EL[2]-cen[2])*R_;ny=nose[1];cy_=chin[1];print('eye at',round(ea,4),'nose',ny.round(3),'lips',lipy.round(3),'chin',cy_.round(3),'hairline',round(ey+.56*S,3))
def seg(p,w0=.0006,w1=None,soft=.0004):
    """a stroke through the points p (a,y), w0 wide in the middle and w1 at both ends"""
    p=np.array(p,float);L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];best=np.zeros_like(A)
    w1=w0*.25 if w1 is None else w1
    for i in range(len(p)-1):
        d=p[i+1]-p[i];l=(d@d)+1e-12;t=np.clip(((A-p[i,0])*d[0]+(Y-p[i,1])*d[1])/l,0,1);r=np.hypot(A-p[i,0]-t*d[0],Y-p[i,1]-t*d[1]);u=(L_[i]+t*(L_[i+1]-L_[i]))/L_[-1];w=w1+(w0-w1)*np.sin(np.pi*u)**.6;best=np.maximum(best,1-sm(w,w+soft,r))
    return best
def curve(p,n=14):
    from scipy.interpolate import make_interp_spline
    p=np.array(p,float)
    if len(p)<3:return p
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return make_interp_spline(t,p,k=min(3,len(p)-1))(np.linspace(0,t[-1],n))
both=lambda f:np.maximum(f(1),f(-1));mx=lambda *q:np.maximum.reduce(q);dot=lambda a,y,r,soft=.0004:1-sm(r,r+soft,np.hypot(A-a,Y-y));ringd=lambda a,y,r,w:1-sm(w,w+.0004,np.abs(np.hypot(A-a,Y-y)-r))
lids=both(lambda s:np.exp(-(((A-s*ea)/.019)**2+((Y-ey+.001)/.0085)**2)**2));safe=1-lids
from numpy.random import default_rng;rg=default_rng(5)
def noise(f,seed):
    g=default_rng(seed).random((64,64));u=(A/f)%64;v=(Y/f)%64;i,j=u.astype(int)%64,v.astype(int)%64;a=u-np.floor(u);b=v-np.floor(v);a=a*a*(3-2*a);b=b*b*(3-2*b);return (g[i,j]*(1-a)+g[(i+1)%64,j]*a)*(1-b)+(g[i,(j+1)%64]*(1-a)+g[(i+1)%64,(j+1)%64]*a)*b
# ---------- wrinkles: (points, width, strength)
W_=[]
for k,(h,e) in enumerate(((.034,.030),(.0425,.035),(.051,.030),(.0585,.022))):
    a=np.linspace(-e,e,9);W_.append((np.stack([a+.003*(k%2),ey+h+.0022*np.cos(a/e*3)+.0008*np.sin(a*300+k*2)],1),.0007,.62 if k<3 else .4))
for s in(1,-1):
    W_+=[(curve([(s*.0062,ey+.007),(s*.0058,ey+.016),(s*.0075,ey+.026)]),.0007,.7)]
    o=s*(ea+.0215)
    for an,l,w in((34,.013,.5),(14,.017,.7),(-8,.016,.7),(-30,.014,.5)):
        r=np.radians(an);W_.append((curve([(o,ey-.001+np.sin(r)*.004),(o+s*np.cos(r)*l*.5,ey-.001+np.sin(r)*l*.6),(o+s*np.cos(r)*l,ey-.002+np.sin(r)*l*1.15)],8),.0005,w))
    for d,q,w in((.0125,.013,.62),(.0175,.017,.5),(.0225,.013,.3)):W_.append((curve([(s*(ea-q),ey-d*.72),(s*(ea-.003),ey-d),(s*(ea+q),ey-d*.62)]),.0006,w))
    W_.append((curve([(s*.0165,ny+.006),(s*.0225,ny-.006),(s*.0285,lipy+.006),(s*.0315,lipy-.006)]),.0010,.95))
    W_.append((curve([(s*.0275,lipy-.007),(s*.0285,lipy-.017),(s*.0265,cy_+.010)]),.0008,.65))
    for q,w in((.044,.4),(.051,.32)):W_.append((curve([(s*q,ny-.004),(s*(q+.0025),lipy+.004),(s*(q-.001),lipy-.016)]),.0006,w))
    for a in(.004,.0095,.0145):W_.append(([(s*a,lipy+.0085),(s*a*1.08,lipy+.0125)],.0004,.4))
for y,w in((1.572,.5),(1.556,.55)):a=np.linspace(-.075,.075,11);W_.append((np.stack([a,y+.004*(a/.07)**2],1),.0008,w))
wr=np.zeros_like(A);hi=np.zeros_like(A)
for p,w,k in W_:
    p=np.array(p);wr=np.maximum(wr,k*seg(p,w,w*.2,.0011));hi=np.maximum(hi,k*.8*seg(p+[0,-.0019],w,w*.2,.0014))
wr=wr*(.75+.25*noise(.004,3));hi=hi*(1-wr)*safe
# ---------- freckles: across the nose and the cheeks, a few on the forehead
ar=np.exp(-((Y-ny-.010)/.017)**2)*np.exp(-(A/.052)**4)+.35*np.exp(-((Y-ey-.036)/.012)**2)*np.exp(-(A/.04)**4);fr=np.zeros_like(A)
for _ in range(520):
    a=rg.normal(0,.030);y=ny+.010+rg.normal(0,.014)
    if rg.random()<.18:a,y=rg.normal(0,.022),ey+.036+rg.normal(0,.009)
    r=rg.uniform(.0004,.0011);m=(np.abs(A-a)<.003)&(np.abs(Y-y)<.003);fr[m]=np.maximum(fr[m],(rg.uniform(.45,1)*(1-sm(r*.5,r*1.5,np.hypot(A-a,Y-y))))[m])
fr*=np.clip(ar*1.6,0,1)*safe
# ---------- scars: 1 in the middle of the line, less at its edge
def scar(p,w,rough=.0007,seed=1):
    p=np.array(p,float);n=default_rng(seed).normal(0,rough,p.shape);n[0]=n[-1]=0;return seg(p+n,w,w*.25,w*1.3)
SC=[mx(scar(curve([(ea+.004,ey+.036),(ea+.001,ey+.022),(ea-.001,ey+.010)],9),.0013,seed=2),scar(curve([(ea-.002,ey-.012),(ea-.004,ey-.024),(ea-.003,ey-.034)],9),.0012,seed=3)),
 mx(scar(curve([(-.058,ny+.010),(-.044,ny+.001),(-.027,lipy+.013)],12),.0014,seed=4),*[scar([(a-.0022,y-.003),(a+.0018,y+.0032)],.0005,0) for a,y in((-.052,ny+.0065),(-.0445,ny+.0015),(-.036,ny-.006))]),
 scar(curve([(.008,ny-.004),(.0105,lipy+.006),(.0095,lipy-.004),(.012,lipy-.014)],10),.0011,seed=6),
 scar(curve([(-.021,ny+.017),(-.008,ny+.020),(.006,ny+.0185),(.021,ny+.013)],12),.0013,seed=7),
 mx(*[scar(curve([(.030+k*.0085,ny+.012-k*.001),(.036+k*.0085,ny-.006),(.036+k*.0075,lipy-.012+k*.004)],10),.0012,seed=9+k) for k in range(3)]),
 (.55+.45*noise(.0028,8))*(1-sm(.70,1.02,np.hypot((A+.054)/.023,(Y-ny+.002)/.033)+.45*(noise(.008,10)-.5)))]
SC=[x*safe for x in SC]
# ---------- magic markings
fl=ey+.040;L1=.0008
def rune(a,y,g,s=1,h=.0062):return mx(*[seg([(a+s*p[0]*h,y+p[1]*h) for p in st],.00062,.00055) for st in g])
G1=[[(0,-1),(0,1)],[(0,1),(.6,.4),(0,-.1)]];G2=[[(-.5,-1),(0,1),(.5,-1)],[(-.28,-.1),(.28,-.1)]];G3=[[(0,-1),(0,1)],[(-.5,.45),(0,-.05),(.5,.45)]];G4=[[(-.45,1),(.45,.2),(-.45,-.3),(.45,-1)]]
def swirl(a,y,r,s,t0,n=1.35):
    t=np.linspace(0,n*2*np.pi,26);q=r*(1-t/(n*2*np.pi)*.86);return seg(np.stack([a+s*q*np.cos(t+t0),y+q*np.sin(t+t0)],1),L1,.0005)
TT=[mx(ringd(0,fl,.0068,.0007),dot(0,fl,.0019),seg([(0,fl-.0095),(0,ey+.012)],.0011,.0002),seg([(0,fl+.0095),(0,fl+.018)],.0009,.0002),both(lambda s:seg(curve([(s*.0095,fl+.008),(s*.0135,fl),(s*.0095,fl-.008)]),.0012,.0002)),both(lambda s:dot(s*.0195,fl,.0012)),both(lambda s:dot(s*.0245,fl,.0008))),
 both(lambda s:mx(seg([(s*ea,ey-.0125),(s*ea,ny-.012)],.0013,.0003),seg([(s*(ea-.0065),ey-.0125),(s*(ea-.0065),ey-.026)],.0010,.0002),seg([(s*(ea+.0065),ey-.0120),(s*(ea+.0065),ey-.026)],.0010,.0002),dot(s*ea,ny-.017,.0011),dot(s*(ea-.0065),ey-.0305,.0009),dot(s*(ea+.0065),ey-.0305,.0009))),
 mx(seg(np.stack([(a:=np.linspace(-.062,.062,25)),ey+.0335-.006*(a/.06)**2],1),.0008,.0004),seg(np.stack([a,ey+.0365-.006*(a/.06)**2],1),.0005,.0004),*[seg([(q-.0036,(b:=ey+.0385-.006*(q/.06)**2)),(q,b+.0085-abs(q)*.05),(q+.0036,b)],.0007,.0006) for q in np.arange(-5,6)*.0092],*[dot(q,ey+.0515-.006*(q/.06)**2-abs(q)*.05,.0009) for q in np.arange(-5,6)*.0092]),
 mx(seg(curve([(ea+.001,ey+.055),(ea+.003,ey+.030),(ea+.001,ey+.012)]),.0012,.0004),seg(curve([(ea+.001,ey-.012),(ea+.004,ny-.004),(ea-.002,lipy-.004),(ea+.002,cy_+.004)]),.0012,.0004),swirl(ea+.0175,ny+.004,.0085,1,np.pi),swirl(ea+.0150,lipy-.005,.0068,1,np.pi),swirl(ea+.0140,ey+.039,.0072,1,np.pi),swirl(ea-.0115,ey+.045,.0058,-1,np.pi),seg(curve([(ea+.030,ny+.012),(ea+.036,ny-.004),(ea+.031,lipy-.004)]),.0009,.0002),*[dot(ea+.027-k*.001,ny-.010-k*.005,.0009) for k in range(3)]),
 both(lambda s:mx(rune(s*.0375,ny+.006,G1,s),rune(s*.0455,ny-.004,G2,s),rune(s*.0525,ny+.007,G3,s),rune(s*.0395,ny-.0135,G4,s))),
 mx(seg([(0,lipy-.0125),(0,cy_-.006)],.0013,.0006),both(lambda s:mx(seg([(s*.0055,lipy-.0125),(s*.0050,cy_-.002)],.0010,.0004),seg([(s*.0110,lipy-.0115),(s*.0098,cy_+.006)],.0009,.0003),dot(s*.0165,lipy-.012,.0010),dot(s*.0205,lipy-.0085,.0008),seg(curve([(s*.026,lipy-.001),(s*.036,lipy+.004),(s*.046,lipy+.014)]),.0010,.0002))))]
TT=[x*safe for x in TT]
def png(*c):
    c=list(c)+[np.zeros_like(A)]*(3-len(c));im=np.stack([np.clip(x*on,0,1) for x in c],-1);im=(np.round(im[::-1]*31)*255/31).astype('u1');f=io.BytesIO();Image.fromarray(im).save(f,'PNG',optimize=True);return b64(np.frombuffer(f.getvalue(),'u1'))
OUT_=dict(size=SZ,x=int(X0),y=int(SZ-Y1),w=int(X1-X0),h=int(Y1-Y0),im=[png(wr,fr,hi),png(*SC[:3]),png(*SC[3:]),png(*TT[:3]),png(*TT[3:])]);json.dump(OUT_,open(PPL+'marks.json','w'),separators=(',',':'));print('marks.json',[len(x)//1024 for x in OUT_['im']],'KB')
if os.environ.get('SHOW'):
    v=np.concatenate([np.concatenate([np.stack([x]*3,-1) for x in q],1) for q in((wr,fr,hi),SC[:3],SC[3:],TT[:3],TT[3:])]);Image.fromarray((255-v[::2,::2]*255).clip(0,255).astype('u1')).save(os.environ['SHOW'])
