# Step 3: the staff: a twisted branch with bark ridges and knots, a leather grip, iron bands, and a crook that holds the lantern
import sys;sys.path.insert(0,'.')
from rlib import *
import pickle
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9);sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
from mathutils import geometry
S_=[]
def loft(P,c=True):
    r,n=P.shape[:2];i,j=np.meshgrid(np.arange(r-1),np.arange(n),indexing='ij');a=i*n+j;b=i*n+(j+1)%n;return np.stack([a,b,b+n,a+n],-1).reshape(-1,4)[:,::-1],P.reshape(-1,3)
def tube(m,c,r,n=14,ridge=None):
    c=np.asarray(c,float);t=nz(np.gradient(c,axis=0));u=np.cross(t[0],[0,0,1.]);u=u/np.linalg.norm(u) if np.linalg.norm(u)>.1 else np.array([1.,0,0]);R=[]
    ph=np.linspace(0,2*np.pi,n,endpoint=False)
    for i in range(len(c)):
        u=u-t[i]*(u@t[i]);u=u/np.linalg.norm(u);v=np.cross(t[i],u);k=(r[i] if np.ndim(r) else r)*(1+(ridge(i/(len(c)-1),ph) if ridge else 0*ph));R.append(c[i]+np.outer(np.cos(ph)*k,u)+np.outer(np.sin(ph)*k,v))
    F,P=loft(np.array(R));S_.append((m,F,P));return c
def spline(p,n):
    p=np.array(p,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)**.5)];q=np.linspace(0,d[-1],n);o=[]
    P=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
    for x in q:
        i=min(np.searchsorted(d,x,'right')-1,len(p)-2);u=(x-d[i])/(d[i+1]-d[i]);a,b,c,e=P[i:i+4];o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-e)*u*u+(3*b-a-3*c+e)*u**3))
    return np.array(o)
path=spline([(0,-1.02,0),(.006,-.8,.004),(-.005,-.55,-.004),(.003,-.3,.003),(0,-.12,0),(0,.12,0),(-.006,.36,.004),(.006,.6,-.003),(-.002,.84,-.01),(0,1.03,-.035),(.004,1.18,-.012),(0,1.262,.06),(0,1.262,.15),(0,1.195,.207),(0,1.135,.2),(0,1.125,.168)],150)
y=path[:,1];g=np.linspace(0,1,150);knots=((.17,.35),(.335,.28),(.60,.4),(.70,.32),(.775,.3))
r=.0158+.0045*sm(.55,.72,g)*(1-sm(.8,1,g))-.0085*sm(.80,1,g)+.0016*np.sin(g*61)+sum(.0062*h/.35*np.exp(-((g-k)/.011)**2) for k,h in knots);r=np.where(np.abs(y)<.13,.0165,r)*np.where((g<.03),.86,1)
off=lambda t,ph:(.085*np.sin(ph*3+t*34)+.05*np.sin(ph*5-t*21+1)+.03*np.sin(ph*2+t*90))*(0 if abs(np.interp(t,g,y))<.12 else 1)
tube('wood',path,r,16,off)
vine=[];                                            # a second, thinner stem that winds up the head of the staff
for t in np.linspace(.60,.875,70):i=t*149;c=np.array([np.interp(i,range(150),path[:,k]) for k in range(3)]);T=nz(np.array([np.interp(min(i+1,149),range(150),path[:,k]) for k in range(3)])-c+1e-9);a=(t-.6)*62;u=nz(np.cross(T,[1,0,.01]));v=np.cross(T,u);vine.append(c+(u*np.cos(a)+v*np.sin(a))*(np.interp(i,range(150),r)*1.12))
tube('wood',vine,.0068*(1-.6*sm(.75,1,np.linspace(0,1,70))),8)
for t,a,l in((.665,.6,.055),(.735,3.6,.045),(.60,2.2,.038)):
    c=path[int(t*149)];d=np.array([np.cos(a),.75,np.sin(a)]);tube('wood',[c+d*l*u+np.array([0,.012*u*u,0]) for u in np.linspace(0,1,7)],np.linspace(.0085,.0025,7),7)
# leather grip: one strip wound round and round, with raised ends
n=132;q=np.linspace(-.118,.118,n);tube('leather',np.stack([0*q,q,0*q],1),.0186+.0013*np.abs(np.sin(q*np.pi/.0215))**.5,14,lambda t,ph:.03*np.sin(ph+t*69))
for yy in(-.122,.122):tube('leather',[(0,yy+b,0) for b in(-.006,-.005,0,.005,.006)],np.array([.017,.0213,.0222,.0213,.017]),14)
def band(yy,h,o):
    i=np.argmin(np.abs(y[:100]-yy));c=path[i];tube('iron',[c+[0,b,0] for b in(-h,-h*.9,-h*.6,h*.6,h*.9,h)],r[i]+np.array([0,o,o*.8,o*.8,o,0]),16)
for yy in(-.36,.30,.70):band(yy,.011,.0042)
tube('iron',[(path[0][0],-1.045+b,0) for b in(0,.004,.03,.075,.08)],np.array([.004,.0125,.0165,.0178,.0145]),14)
# lantern: hangs at (0,1.03,.215); the light itself is made by the game
LC=np.array([0,1.03,.215])
def turn(m,prof,n=16,c=LC):
    ph=np.linspace(0,2*np.pi,n,endpoint=False);F,P=loft(np.array([np.stack([np.cos(ph)*a,np.full(n,b),np.sin(ph)*a],1)+c for a,b in prof]));S_.append((m,F[:,::-1],P))
turn('iron',[(.001,.108),(.010,.106),(.013,.098),(.02,.09),(.03,.083),(.062,.066),(.07,.056),(.066,.053),(.05,.055),(.05,.049),(.001,.049)])
turn('iron',[(.001,-.047),(.05,-.047),(.055,-.052),(.056,-.062),(.047,-.07),(.02,-.074),(.012,-.084),(.001,-.09)])
turn('iron',[(.0435,.004),(.0465,.003),(.0465,-.003),(.0435,-.004)])
for i in range(6):a=i*np.pi/3;tube('iron',[LC+[np.cos(a)*x,yy,np.sin(a)*x] for x,yy in((.049,-.05),(.0475,-.02),(.0475,.02),(.049,.052))],.0034,6)
rg=[LC+[np.cos(a)*.0135,.121+np.sin(a)*.0135,0] for a in np.linspace(0,2*np.pi,15)];tube('iron',rg,.0028,6)
hook=spline([(0,1.128,.172),(0,1.16,.19),(0,1.178,.205),(0,1.165,.216),(0,1.146,.215)],10);tube('iron',hook,.0032,6)
pickle.dump(S_,open('staff.pkl','wb'))
if __name__=='__main__':
    print({m:sum(len(F)*2 for a,F,P in S_ if a==m) for m in('wood','leather','iron')});reset();col=dict(wood='5d3f29',leather='3b2a22',iron='6b6058')
    for m,F,P in S_:obj(m,P,F,mat(m,col[m],.4 if m=='iron' else .8,.8 if m=='iron' else 0))
    ph=np.linspace(0,2*np.pi,16,endpoint=False);F,P=loft(np.array([np.stack([np.cos(ph)*.036,np.full(16,b),np.sin(ph)*.036],1)+LC for b in(-.05,.05)]));o=obj('gl',P,F,mat('gl','ffdf9a'));o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.7,.3,1);o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2
    shots('st',[((1.1,1.15,.5),(0,1.0,.07)),((-.6,1.2,1.0),(0,1.02,.1)),((.6,.1,.5),(0,0,0))],(340,480),14,32)
