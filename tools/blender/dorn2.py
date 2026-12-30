# Dorn, step 2: his clothes. python3 dorn2.py [picture] in the folder that holds full.npz (needs bpy, numpy). Coat and trousers are draped by Blender's cloth solver -> parts.pkl
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.path.insert(0,'.')
from rlib import *
_a=sys.argv;sys.argv=['x','none'];exec(open(HERE+'/wear1.py').read().split("which=sys.argv[1]")[0])
exec(open(HERE+'/wear2.py').read().split("exec(open('wear1.py')")[1].split('\n',1)[1].split("j=np.load('jacket.npz')")[0]);sys.argv=_a
KEEP|={'coat body','collar'};SHEET|={'lame','strap'};QUILT={}          # QUILT[name]: place in the diamond pattern for every corner of every face
cz=TP[(np.abs(Y-wy)<.03)&(arm<.2),2].mean();aW=lambda w:w[:,9:15].sum(1);BT=kny-.085;NQ=17;HQ=.088
g_=np.load('full.npz');A1_,E1_,H1_=J['upperarm01.L'],J['lowerarm01.L'],J['wrist.L']
def fallen(name,make):
    if not os.path.exists(name+'.npz'):np.savez(name+'.npz',**make())
    return np.load(name+'.npz')
CC=(Y>wy-.05)&(hand<.5)&(leg<.75)&(Y<nb[1]+.035)&((arm<.5)|(Y>wr+.030))
def coat_():
    F,p,w=cut(CC,2,lambda p,w:.0125+.005*aW(w));r=np.zeros(len(p),bool);r[rim(F)]=1;p=smooth(p,F,8,.5,r);aw=aW(w)
    pin=np.maximum.reduce([r*1.,(1-sm(wy,wy+.03,p[:,1]))*(aw<.3),(1-sm(wr+.07,wr+.10,p[:,1]))*(aw>.5),sm(nb[1]-.05,nb[1]-.02,p[:,1])*.8]);return dict(F=F,p0=p,w=w,q=drape('coat',F,p,w,pin,40,.045,stiff=14))
def trousers_():
    F,p,w=cut((Y<wy+.02)&(arm<.3)&(hand<.3)&(Y>BT-.09),2,.0085);r=np.zeros(len(p),bool);r[rim(F)]=1;p=smooth(p,F,4,.5,r);pin=np.maximum(r*1.,np.maximum(sm(wy-.05,wy-.02,p[:,1]),1-sm(BT-.05,BT-.01,p[:,1])));return dict(F=F,p0=p,w=w,q=drape('trousers',F,p,w,pin,40,.07))
j=fallen('coat',coat_);t=fallen('trousers',trousers_)
jq,jF,jw,j0=j['q'],j['F'],j['w'],j['p0'];aw=aW(jw);jq=smooth(jq,jF,2);tF,tw=t['F'],t['w'];tq=smooth(t['q'],tF,4)
JT=tree(jq,jF[(aw[jF]<.35).all(1)]);UT=tree(jq,jF[(aw[jF]<.8).all(1)]);AL=tree(jq,jF);PT=tree(tq,tF);BT_=tree(P0[:13380],BF);ring=lambda th:np.stack([np.sin(th),0*th,np.cos(th)],1)
def near_w(p,noarm=True):
    from mathutils.kdtree import KDTree
    k=KDTree(len(jq));[k.insert(tuple(x),i) for i,x in enumerate(jq)];k.balance();o=np.array([np.mean([jw[i] for _,i,_ in k.find_n(tuple(x),8)],0) for x in p])
    if noarm:o[:,1]+=o[:,9:15].sum(1);o[:,9:15]=0
    return o
one=lambda b,n:np.tile(np.eye(15)[I(b)],(n,1))
def quilt(name,F,rest,w):
    """where every corner lies in the diamond pattern: round the body, or round the arm for the sleeves"""
    P_=rest[F];sl=aW(w)[F].mean(1)>.5;c=np.where(P_[...,:1].mean(1)>0,1.,-1.);u=(E1_[1]-P_[...,1])/(E1_[1]-H1_[1]);k=np.where(u>0,u,(P_[...,1]-E1_[1])/(A1_[1]-E1_[1])*-1)
    ax=np.where(u>0,E1_[0]+(H1_[0]-E1_[0])*u,E1_[0]+(A1_[0]-E1_[0])*-k)*c;az=np.where(u>0,E1_[2]+(H1_[2]-E1_[2])*u,E1_[2])
    a=np.arctan2(P_[...,0],P_[...,2]-cz);b=np.arctan2(P_[...,0]-ax,P_[...,2]-az)
    for q in(a,b):q[:]=q[:,:1]+(q-q[:,:1]+np.pi)%(2*np.pi)-np.pi
    QUILT[name]=np.stack([np.where(sl[:,None],b*7/(2*np.pi),a*NQ/(2*np.pi)),np.where(sl[:,None],P_[...,1]/.078,P_[...,1]/HQ)],-1)
HIGH={}
# ---- coat body and sleeves: the simulated cloth. The coarse mesh is the first part of the fine one
F1,p1,_=cut(CC,0,.01);n1=len(p1);off=vn(jq,jF);jl=jq[:n1]+off[:n1]*.0015
add('coat','coat body',F1,jl,jw[:n1]);HIGH['coat body']=(jF,jq);quilt('coat body',jF,j0,jw)
F2,p2,_=cut((Y<wy+.02)&(arm<.3)&(hand<.3)&(Y>BT-.09),0,.0085);low=(tq[F2][:,:,1]<wy-.09).any(1);a=compact(F2[low],tq[:len(p2)]+vn(tq,tF)[:len(p2)]*.0015,tw[:len(p2)]);add('pants','trousers',*a);HIGH['trousers']=(tF,tq)
# ---- standing collar, open at the throat
nbx=nb[1];th=np.linspace(.40,2*np.pi-.40,27);rows=[];ker=np.ones(7)/7;pad=lambda r:np.convolve(np.pad(r,3,'edge'),ker,'valid')
def out_(y,tr,mx):          # first wall seen from the middle of the neck
    o=[]
    for d_ in ring(th):h=tr.ray_cast(V((0,y,nb[2])),V(d_),mx);o.append(mx if h[0] is None else h[3])
    return np.array(o)
nk=pad(out_(nbx+.012,BT_,.11));lo=pad(out_(nbx-.022,AL,.17))
for y,o,k in((-.020,.004,.55),(-.010,.010,.38),(.012,.013,.1),(.028,.016,0),(.032,.021,0),(.028,.026,0),(.008,.026,.15),(-.014,.020,.5)):
    r=nk*(1-k)+np.maximum(lo,nk)*k+o;rows.append(np.stack([np.sin(th)*r,nbx+y-.024*np.cos(th).clip(0)+.012*(-np.cos(th)).clip(0),np.cos(th)*r+nb[2]],1))
F,p=loft(rows,False);w=np.tile(np.eye(15)[1]*.92+np.eye(15)[2]*.08,(len(p),1));m=len(th)
for i in range(len(p)-2*m,len(p)):          # the turned-down flap lies on the coat and moves with it
    h=AL.find_nearest(V(p[i]));q=np.array(h[0]);n=np.array(h[1]);n=n if n@(q-np.array([0,q[1]-.05,nb[2]]))>0 else -n;g=.0075-(p[i]-q)@n;k=1. if i>=len(p)-m else .5
    if g>0 and h[3]<.06:p[i]+=n*g
    j_=np.argmin(((jq-p[i])**2).sum(1));w[i]=w[i]*(1-k)+jw[j_]*k
q=p[F];nr=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]);o_=(q.mean(1)-[0,0,nb[2]])*[1,0,1];k=F.min(1)>=len(p)-3*m;add('trim','collar',F if (nr*o_)[k].sum()>0 else F[:,::-1],p,w)          # judged by the outer side of the fold
# ---- front edge, laid on the cloth, with iron clasps
ny=12;ys=np.linspace(wy+.012,nbx-.055,ny)
def lay(xs,ys,off,tr=JT):
    z=np.array([(lambda h:h[0][2] if h[0] else .12)(tr.ray_cast(V((x,y,1.)),V((0,0,-1)))) for y,x in zip(ys,xs)]);z=np.convolve(np.pad(z,2,'edge'),np.ones(5)/5,'valid');return np.stack([xs,ys,z+off],1)
e=[lay(np.full(ny,x),ys,o) for x,o in((-.030,-.004),(-.029,.006),(-.025,.0095),(.025,.0095),(.029,.006),(.030,-.004))];F,p=loft(e,False);add('trim','placket',F[:,::-1],p,near_w(p))
for i in(1,4,7,10):
    c=(e[2][i]+e[3][i])/2+[0,0,.004];w=near_w([c])[0]
    for x,s in((-.021,(.020,.018,.007)),(.021,(.020,.018,.007)),(0,(.034,.0085,.009))):F,p=box(c+[x,0,0],s,k=7,n=2);add('metal','clasp',F,p,np.tile(w,(len(p),1)))
# ---- coat skirt to the middle of the thigh, open in front, split behind
def skirt(n,R,o=0):
    global SKF
    th=np.linspace(.055,2*np.pi-.055,n);prev=0;rows=[];ln=wy-(J['upperleg01.L'][1]*.55+kny*.45)+.012
    for i in range(R):
        u=i/(R-1);y=wy-.004-ln*u;c=np.array([0,y,cz]);r=cast(PT,c,ring(th));r=np.maximum(r,cast(JT,np.array([0,max(y,wy-.03),cz]),ring(th))) if y>wy-.03 else r
        k=max(3,n//10)|1;r=np.convolve(np.pad(r,k//2,'edge'),np.ones(k)/k,'valid')+.004+.010*sm(0,.25,u)+o;r=np.maximum(r,prev);prev=r;fold=np.cos(th*9+np.sin(th*2)*1.1)*.7+np.cos(th*17+1)*.3
        r=r+.032*u**1.2+fold*.0075*sm(.1,1,u);dy=.022*sm(.35,1,-np.cos(th))*u;rows.append(np.stack([np.sin(th)*r,y-dy,np.cos(th)*r+cz],1))
    F,p=loft(np.array(rows),False);u=np.repeat(np.linspace(0,1,R),n);s=sm(-.075,.075,p[:,0]);k=.86*sm(.02,.75,u);w=np.zeros((len(p),15));w[:,0]=1-k;w[:,I('L1')]=k*s;w[:,I('L0')]=k*(1-s)
    F=F[:,::-1];col=np.arange(len(F))%(n-1);split=(col==(n-1)//2)&(np.arange(len(F))//(n-1)>=R//3);ang=np.tile(th,R);SKF=(th,ln);return F,p,w,split,ang,np.arange(len(F))//(n-1),col
F,p,w,sp,_,row,col=skirt(52,8);keep=~sp;a=compact(F[keep],p,w);add('coat','skirt',a[0],a[1],a[2]);HF,hp,hw,sp,ang,_,_=skirt(205,33);HIGH['skirt']=(HF,hp);QUILT['skirt']=np.stack([ang[HF]*NQ/(2*np.pi),hp[HF][:,:,1]/HQ],-1)
# bound edge along the hem, up the front and up the split behind
rw=p.reshape(8,52,3);ww=w.reshape(8,52,15);m_=25
def edge(path,wt,out,nm='hem'):
    path=np.array(path);t_=nz(np.gradient(path,axis=0));o_=nz(path*[1,0,1]-[0,0,cz]);b=nz(np.cross(t_,o_));P_=[path+b*x*.0075+o_*z for x,z in((-1,-.003),(-1,.0035),(1,.0035),(1,-.003))];F,p=loft(P_);add('trim',nm,F,p,np.tile(wt,(4,1)))
edge(np.concatenate([rw[2:,0][:-1],rw[7,:m_+1],rw[3:7,m_][::-1]]),np.concatenate([ww[2:,0][:-1],ww[7,:m_+1],ww[3:7,m_][::-1]]),1);edge(np.concatenate([rw[3:7,m_+1],rw[7,m_+1:],rw[2:7,51][::-1]]),np.concatenate([ww[3:7,m_+1],ww[7,m_+1:],ww[2:7,51][::-1]]),1)
# ---- harness: a strap over each shoulder, one round the chest
def band(C,e1,e2,f,x,wd,o=0,tr=None,closed=False,nm='strap',bl=3,wt=None):
    dr=np.outer(np.cos(f),e1)+np.outer(np.sin(f),e2)
    r=np.array([(lambda h:h[3] if h[0] else 9.)(AL.ray_cast(V(C),V(d_))) for d_ in dr])          # the wall, seen from inside the body
    if not closed:k=(r<9)&((C+dr*r[:,None])[:,1]>wy-.004);f,dr,r=f[k],dr[k],r[k];q=np.convolve(np.pad(r,7,'edge'),np.ones(15)/15,'valid');r=np.maximum(q,r-.002);k=np.linspace(0,len(f)-1,32).round().astype(int);f,dr,r=f[k],dr[k],r[k]
    r=np.maximum(blur(r,bl),r-.002) if closed else r;n_=nz(np.cross(e1,e2))
    rows=[C+dr*(r+q+o+.002)[:,None]+n_*x_*wd for x_,q in((-1,-.005),(-.93,.0080),(.93,.0080),(1,-.005))];F,p=loft([[rw_[i] for rw_ in rows] for i in range(len(f))]+([[rw_[0] for rw_ in rows]] if closed else []),False);add('leather',nm,F,p,near_w(p,closed) if wt is None else np.tile(wt,(len(p),1)));return dr,r,f
yc=A1_[1]-.163;SH={}
for s in(-1,1):
    C=np.array([s*.082,(wy+A1_[1])/2+.02,cz]);e1=nz(np.array([s*.10,1,0]));f=np.linspace(-2.95,2.95,300);q_=band(C,e1,np.array([0,0,1.]),f,0,.0205);SH[s]=(C,e1,q_[:2],q_[2])
f=np.linspace(0,2*np.pi,45)[:-1];C=np.array([0,yc,cz]);dr,r,_=band(C,np.array([0,0,1.]),np.array([1.,0,0]),f,0,.0165,.0065,JT,True)
for k_ in(0,):          # iron ring where the straps meet on the chest
    c=C+dr[k_]*(r[k_]+.019);ph=np.linspace(0,2*np.pi,15)[:-1];rows=[[c+np.array([np.sin(a)*(.024+.0042*np.cos(q)),np.cos(a)*(.024+.0042*np.cos(q)),.0042*np.sin(q)]) for q in np.linspace(0,2*np.pi,7)[:-1]] for a in np.r_[ph,0]];F,p=loft(rows);add('metal','ring',F,p,np.tile(near_w([c])[0],(len(p),1)))
def stud(c,n_,wt,r=.0062,nm='rivet'):
    R=frame(n_);a=np.linspace(0,2*np.pi,7)[:-1];F,p=loft([[c+R@np.array([np.cos(q)*r*k,np.sin(q)*r*k,z]) for q in a] for k,z in((1.,-.002),(.86,.0026),(.02,.0046))]);add('metal',nm,F,p,np.tile(wt,(len(p),1)))
for s in(-1,1):          # a buckle on each shoulder strap, and rivets where they cross the chest strap
    C,e1,(d_,r_),f=SH[s];i=int(np.argmin(np.abs((C+d_*r_[:,None])[:,1]-(yc+.075))-np.where(d_[:,2]>0,9,0)));c=C+d_[i]*(r_[i]+.0135);z=nz(d_[i]);n_=nz(np.cross(e1,[0,0,1.]));buckle('metal',c,np.stack([nz(np.cross(np.cross(z,[1,0,0]),z)),nz(np.cross(z,np.cross(np.cross(z,[1,0,0]),z))),z],1),.046,.030,.0055,near_w([c],False)[0])
    for z_ in(1,-1):
        i=int(np.argmin(np.abs((C+d_*r_[:,None])[:,1]-yc)+np.where(d_[:,2]*z_>0,0,9)));q=C+d_[i]*(r_[i]+.0185);stud(q,nz(d_[i]*[.3,0,1]),near_w([q],False)[0],.0075)
# ---- belt, wide, with an iron buckle and a hanging end
n=60;th=np.linspace(0,2*np.pi,n,endpoint=False);SB=tree(HIGH['skirt'][1],HF);HB=.036;bt=blur(np.maximum(cast(JT,np.array([0,wy+HB,cz]),ring(th)),cast(JT,np.array([0,wy+.015,cz]),ring(th))),4)+.002;bb=blur(cast(SB,np.array([0,wy-HB,cz]),ring(th)),4)+.002;bb=np.maximum(bb,bt-.012);base=(bt+bb)/2;wb=mixw(1,b=.8,torso=.2)[0]
F,p=loft([(lambda R:np.stack([np.sin(th)*R,np.full(n,wy+y),np.cos(th)*R+cz],1))(base+(bt-bb)*y/HB/2+o) for y,o in((-HB,-.006),(-HB,.0065),(-HB+.004,.009),(HB-.004,.009),(HB,.0065),(HB,-.006))]);add('leather','belt',F,p,np.tile(wb,(len(p),1)))
fz=cz+base[0]+.0135;c=np.array([0,wy,fz])
for a,b in(((-.036,0,0),(.0125,.084,.009)),((.036,0,0),(.0125,.084,.009)),((0,.036,0),(.072,.0125,.009)),((0,-.036,0),(.072,.0125,.009)),((.004,0,.005),(.060,.0085,.0065))):F,p=box(np.zeros(3),b,k=5,n=3);add('metal','buckle',F,p+np.array(a)+c,np.tile(wb,(len(p),1)))
for s in(-1,1):
    for q in(-.021,.021):i=4*s%n;d_=ring(th)[i];stud(np.array([0,wy+q,cz])+d_*(base[i]+.009),d_,wb,.0058)
q=[(.050+.003*np.sin(i*.8),wy-.02-i*.021,cz+base[3]+.012-.004*np.exp(-i)+.0045*i**.8) for i in range(7)];rows=[[np.array(c)+[x*(1 if i<6 else .45),0,o] for x,o in((-.019,0),(-.0165,.005),(.0165,.005),(.019,0))] for i,c in enumerate(q)];F,p=loft(rows,False);add('leather','belt end',F[:,::-1],p,np.stack([mixw(1,b=1-.5*u,L1=.5*u)[0] for u in np.repeat(np.linspace(0,1,7),4)]))
def on_belt(i,y,out):a=th[i%n];d_=np.array([np.sin(a),0,np.cos(a)]);return np.array([0,wy+y,cz])+d_*(base[i%n]+out),frame(d_)
W1=lambda p,w:np.tile(w,(len(p),1));wp=mixw(1,b=.8,L0=.2)[0]
c,R3=on_belt(n-10,-.060,.040)          # pouch on his right hip
for dc,sz in(((0,0,0),(.092,.092,.046)),((0,.026,.006),(.100,.054,.050)),((0,.062,-.012),(.034,.04,.018))):F,p=box(c+R3@np.array(dc),sz,R3,k=4.5,n=4);add('leather','pouch',F,p,W1(p,wp))
stud(c+R3@np.array([0,.004,.0305]),R3[:,2],wp,.0075)
# ---- bracers: stiff leather with two straps
AT=tree(TP,TT[(arm[TT]>.6).all(1)|(hand[TT]>.3).all(1)]);NB=16
for s,q in((1,'L'),(0,'R')):
    e0,h0=J['lowerarm01.'+q],J['wrist.'+q];ta=np.linspace(0,2*np.pi,NB,endpoint=False);E,H_='E%d'%s,'H%d'%s
    def rg(y,o,bl=1):u=(y-h0[1])/(e0[1]-h0[1]);c=np.array([h0[0]+(e0[0]-h0[0])*u,y,h0[2]+(e0[2]-h0[2])*u]);r=np.minimum(cast(AT,c,ring(ta),.10),.075);r=blur(r,bl)+o;return np.stack([c[0]+np.sin(ta)*r,np.full(NB,y),c[2]+np.cos(ta)*r],1)
    y0=h0[1]+.010;y1=h0[1]+.108;F,p=loft([rg(y0+.010,.001),rg(y0-.002,.0075),rg(y0+.004,.0105)]+[rg(y0+(y1-y0)*u,.0140+.008*u) for u in(.35,.7,.95)]+[rg(y1,.0205),rg(y1-.008,.012)]);u=sm(h0[1]+.03,h0[1]-.01,p[:,1]);w=np.zeros((len(p),15));w[:,I(E)]=1-.3*u;w[:,I(H_)]=.3*u;add('leather','bracer',F,p,w,True)
    for yy in(.036,.082):
        o=.0145+.007*yy/.1;F,p=loft([rg(h0[1]+yy+a,o+b) for a,b in((-.0085,-.001),(-.008,.0045),(.008,.0045),(.0085,-.001))]);add('leather','bracer strap',F,p,one(E,len(p)),True)
        c=rg(h0[1]+yy,o+.0065)[int(NB*(.25 if s else .75))];n0=nz(c-np.array([h0[0],h0[1]+yy,h0[2]]));sv=len(PARTS);buckle('metal',c,frame(n0),.022,.020,.0042,one(E,1)[0]);PARTS[sv:]=[(a,b,F_,apose(p_,w_),w_) for a,b,F_,p_,w_ in PARTS[sv:]]
# ---- shoulder plate on his left: a small dome and two lames under it, riveted
Ca=apose(np.array([A1_]),one('A1',1))[0]+[-.012,-.014,0];wp_=mixw(1,A1=.70,torso=.30)[0]
def lame(t0,t1,f1,out,nt,nf=11,nm='lame'):
    a=np.linspace(t0,t1,nt);f=np.linspace(-1,1,nf);G=np.zeros((nt,nf,3))
    for i,x in enumerate(a):
        for k_,y in enumerate(f):
            fi=y*f1*(1-.10*((x-(t0+t1)/2)/(t1-t0)*2)**2 if nt>3 else 1);G[i,k_]=[np.sin(x)*np.cos(fi),np.cos(x)*np.cos(fi),np.sin(fi)]
    D_=G.reshape(-1,3);r=cast(AL,Ca,D_,.3);return G,r.reshape(nt,nf)
G0,r0=lame(-.85,1.95,1.15,0,20,21);from_=lambda x,y:None
import itertools
rs=r0.copy()
for _ in range(14):
    q=np.pad(rs,1,'edge');rs=np.maximum((q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:])/4,rs*0);
rs=rs+max(0,(r0-rs)[3:,2:-2].max())*.35          # a smooth form that clears the cloth
def rad(x,y):          # radius of that form at angle x, y
    i=np.clip((x+.85)/2.8*19,0,18.999);k_=np.clip((y+1.15)/2.3*20,0,19.999);a,b=int(i),int(k_);u,v=i-a,k_-b;return (rs[a,b]*(1-u)+rs[a+1,b]*u)*(1-v)+(rs[a,b+1]*(1-u)+rs[a+1,b+1]*u)*v
for t0_,t1_,f1,out,nt in((-.42,.62,.86,.0135,8),(.50,.98,.80,.0100,4),(.86,1.34,.72,.0065,4)):
    nf=11;P_=[]
    for u in np.r_[-.03,np.linspace(0,1,nt),1.03]:
        row_=[]
        for v in np.r_[-1.03,np.linspace(-1,1,nf),1.03]:
            x=t0_+(t1_-t0_)*np.clip(u,0,1);w_=f1*(1-.22*(1-np.clip(u,0,1))**2 if t0_<0 else 1);y=v*w_;in_=abs(v)>1 or u<0 or u>1;d_=np.array([np.sin(x)*np.cos(y),np.cos(x)*np.cos(y),np.sin(y)]);bead=.0022 if (abs(abs(v)-1)<1e-6 or u in(0.,1.)) else 0;row_.append(Ca+d_*(rad(x,y)+out+bead-(.007 if in_ else 0)))
        P_.append(row_)
    F,p=loft(P_,False);add('metal','lame',F if t0_<0 else F,p,W1(p,wp_))
    for v in((-.78,.78) if t0_>0 else (-.70,0,.70)):
        x=t0_+(t1_-t0_)*(.80 if t0_>0 or 1 else .8);y=v*f1;d_=np.array([np.sin(x)*np.cos(y),np.cos(x)*np.cos(y),np.sin(y)]);stud(Ca+d_*(rad(x,y)+out+.0005),d_,wp_,.0055)
# ---- boots: thick leather, iron toe caps, heavy soles
c_=(TP[TT][:,:,1]<BT-.012).all(1);F,p,w,nn_=compact(TT[c_],TP,TW,TN);n0=len(p);F0=F;F,p,w,nn_=subdiv(F,p,w,nn_);fat=.0150+.004*(1-sm(.08,.14,p[:,1]));p=smooth(p+nz(nn_)*fat[:,None],F,7);HF_,hp,hw_=subdiv(F,p,w);fl=lambda p:np.where(p[:,1]<.045,np.maximum(np.minimum(p[:,1],.032),.026),p[:,1])
an=lambda p:np.exp(-((p[:,1]-ank-.03)/.035)**2);q=hp.copy();q[:,1]*=3;hp=smooth(hp,HF_,2);hp=hp+vn(hp,HF_)*(vnoise(q,24)*.0055*an(hp)+vnoise(q+3,36)*.002*sm(.1,.2,hp[:,1]))[:,None];hp[:,1]=fl(hp);HIGH['boots']=(HF_,hp);add('boot','boots',F0,hp[:n0]+0,w[:n0])
for s,q in((1,'L'),(0,'R')):
    kn_,fo=J['lowerleg01.'+q],J['foot.'+q];side=lambda P_,F_:(P_[F_][:,:,0]>0).all(1) if s else (P_[F_][:,:,0]<0).all(1);BO=tree(hp,HF_[side(hp,HF_)]);PS=tree(tq,tF[side(tq,tF)]);N_,F_='N%d'%s,'F%d'%s;NL=22;tl=np.linspace(0,2*np.pi,NL,endpoint=False)
    def lg(y,o,tr=None):u=(y-fo[1])/(kn_[1]-fo[1]);c=np.array([fo[0]+(kn_[0]-fo[0])*u,y,fo[2]+(kn_[2]-fo[2])*u]);r=blur(np.minimum(cast(tr or BO,c,ring(tl),.16),.13),1)+o;return np.stack([c[0]+np.sin(tl)*r,y+0*tl,c[2]+np.cos(tl)*r],1)
    top=BT-.030;tp=lambda y,o:lg(BT-.062,o)*1+np.array([0,y-(BT-.062),0]);F,p=loft([tp(top-.050,.0),tp(top-.052,.009),tp(top-.022,.0118),tp(top+.005,.0140),tp(top+.007,.0085),tp(top-.010,.0)]);p=p+vnoise(p,30)[:,None]*np.array([.0012,.0025,.0012]);add('boot','boot cuff',F,p,one(N_,len(p)))
    for yy in(ank+.055,):
        F,p=loft([lg(yy+a,b) for a,b in((-.0135,-.002),(-.013,.006),(.013,.006),(.0135,-.002))]);add('leather','boot strap',F,p,one(N_,len(p)));c=lg(yy,.009)[int(NL*(.25 if s else .75))];cc=np.array([fo[0],yy,fo[2]]);buckle('metal',c,frame(nz(c-cc)*[1,0,1]),.028,.032,.005,one(N_,1)[0])
    # iron cap over the toes, and the sole
    fp=hp[(hp[:,1]<.06)&((hp[:,0]>0) if s else (hp[:,0]<0))];c=np.array([(fp[:,0].min()+fp[:,0].max())/2,.040,(fp[:,2].min()+fp[:,2].max())/2]);zt=fp[:,2].max();rows=[];ct=np.array([hp[(hp[:,2]>zt-.06)&((hp[:,0]>0) if s else (hp[:,0]<0)),0].mean(),.036,zt-.074]);wd=np.linspace(-1,1,13)
    for a in np.linspace(0,1,6):          # from the seam over the toes down to the sole
        el=np.pi/2*(1-a)*.98;d_=np.stack([np.sin(wd*np.pi/2)*np.cos(el),0*wd+np.sin(el),np.cos(wd*np.pi/2)*np.cos(el)],1);r=cast(BO,ct,d_,.2);r=np.convolve(np.pad(r,1,'edge'),[.25,.5,.25],'valid');rows.append(ct+d_*(r+.0042)[:,None])
    F,p=loft(rows,False);add('metal','toe cap',F,p,one(F_,len(p)));e_=np.array(rows[0][:1].tolist())
    seam=[];ph=np.linspace(-1.45,1.45,13)          # raised rim where the cap ends
    for a in ph:d_=np.array([np.sin(a),np.cos(a),0.]);r=cast(BO,ct,d_[None],.2)[0];seam.append(ct+d_*r)
    seam=np.array(seam);o_=nz(seam-ct);F,p=loft([[seam[i]+o_[i]*x+np.array([0,0,z]) for x,z in((-.002,-.006),(.0075,-.005),(.0078,.006),(-.002,.007))] for i in range(13)]);add('metal','toe rim',F,p,one(F_,len(p)))
    tz=np.linspace(0,2*np.pi,30,endpoint=False);r=blur(cast(BO,c,ring(tz),.3),1);sole=lambda y,o:np.stack([c[0]+np.sin(tz)*(r+o),np.full(30,y),c[2]+np.cos(tz)*(r+o)],1);rows=[sole(.040,-.002),sole(.037,.0095),sole(.016,.0105),sole(.0065,.006),np.tile(c*[1,0,1]+[0,.0065,0],(30,1))+(sole(.0065,0)-[c[0],.0065,c[2]])*.2];F,p=loft(rows);z=p[:,2]-c[2]
    p[:,1]=np.where((z<-.02)&(p[:,1]<.02),p[:,1]-.0065,p[:,1]);p[:,1]=np.where((z>.07)&(p[:,1]<.03),p[:,1]+.008*sm(.07,.15,z),p[:,1]);add('leather','sole',F[:,::-1],p,one(F_,len(p)))
if __name__=='__main__':
    pickle.dump((PARTS,HIGH,QUILT),open('parts.pkl','wb'));tot={};nm={}
    for a,b,F,p,w in PARTS:tot[a]=tot.get(a,0)+len(F)*2;nm[b]=nm.get(b,0)+len(F)*2;assert np.isfinite(p).all(),b
    print('triangles',tot,sum(tot.values()));print(nm)
    if len(sys.argv)>1:
        reset();col=dict(coat='1f4a4f',trim='6d5a44',pants='55565c',boot='3b2a22',leather='5a3a22',metal='9aa0a8');obj('b',apose(P0,WG)[:13380],BF,mat('s','c08a68',.6))
        for a,b,F,p,w in PARTS:
            if b in HIGH:F,p=HIGH[b][:2]
            obj(b,p,F,mat(a,col[a],.35 if a=='metal' else .85,.8 if a=='metal' else 0))
        shots(sys.argv[1],[((0,1.0,3.4),(0,.70,0)),((2.4,1.0,2.2),(0,.70,0)),((-1.6,1.1,-2.9),(0,.70,0)),((.7,1.3,.95),(.12,1.0,0)),((.8,.35,.9),(.05,.16,.05))],(440,520),10,29)
