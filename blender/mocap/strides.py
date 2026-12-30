# Turns recordings of real people (Carnegie Mellon motion capture, .bvh) into one clean looping stride each, fitted to
# the mage's body, and saves them as strides.json. moves_more.py puts them in mage.blend.  Run: python3 strides.py
import json,os,sys
import numpy as np
D=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D)
from bvh import load,q_of,m_of,rx
J={k:np.array(v) for k,v in json.load(open(D+'/../../people/hero.json'))['bones'].items()};SHOW=1.12     # the game draws people 1.12 times as big
# name: recording, frames of one stride (left foot ahead to left foot ahead), frames kept, seconds per stride and speed it is made for (game m/s), lean of hips and chest, how even left and right are made
CLIPS=dict(walk=('16_47',131,264,40,1.10,1.55,.03,.05,.5),jog=('35_18',25,118,40,.735,2.9,.07,.12,.5),run=('104_37',29,118,40,.60,6.6,.17,.29,.6),sneak=('136_09',589,740,40,1.26,1.2,None,None,.6),
# the men: walk, jog and sprint of one man (subject 104, "neutral male walk"), and a soldier-like creeping walk (77). Longer and slower strides than the woman's, feet wider apart, more swing in the arms
 walk_m=('104_19',368,513,40,1.18,1.55,.02,.02,.5),jog_m=('104_04',81,181,40,.79,2.9,.07,.10,.5),run_m=('104_48',12,99,40,.645,6.6,.16,.27,.7),sneak_m=('77_30',272,396,40,1.28,1.2,.24,.62,.6))
FREE=dict(walk=(.36,.85,.22,.3),jog=(.26,1.7,.12,0),run=(.29,1.15,.18,0),walk_m=(.40,1.0,.22,.3),jog_m=(.30,1.45,.14,0),run_m=(.33,1.15,.2,0))          # how far the upper arm goes out, how much wider it swings, how far the forearm goes out, how much of its way across the chest stays
# how much of the recorded rocking is kept: turn and side tilt of the hips, of the chest and of the head, the bounce, and how far a leg may stretch. The sprint recording waddled: hips tilting 23 degrees, head swaying 13 cm. The turn of the chest and the bounce stay as lively as in the jog, or the body looks stiff
CALM=dict(sneak_m=dict(b=(.7,.5),t=(.7,.5),h=(.2,.2),up=.6,reach=.985),run=dict(b=(.7,.35),t=(.97,.5),h=(.9,.8),up=.95,reach=.975),run_m=dict(b=(.7,.4),t=(.95,.5),h=(.8,.7),up=.9,reach=.98),jog_m=dict(b=(.85,.7),t=(1,.8),h=(.9,.8),up=.8,reach=.985),walk_m=dict(b=(.9,.6),t=(1.15,.8),h=(.8,.8),up=.72,reach=.992))
def calm(m,turn,tilt):
    y=np.arctan2(-m[:,2,0],m[:,0,0])*turn;z=np.arcsin(np.clip(m[:,1,0],-1,1))*tilt;x=np.arctan2(-m[:,1,2],m[:,1,1]);c,s,o=np.cos,np.sin,0*x
    f=lambda *r:np.stack([np.stack(q,-1) for q in r],-2);i=o+1
    return f((c(y),o,s(y)),(o,i,o),(-s(y),o,c(y)))@f((c(z),-s(z),o),(s(z),c(z),o),(o,o,i))@f((i,o,o),(o,c(x),-s(x)),(o,s(x),c(x)))
def smooth(x,s):
    # soften round the loop, s samples wide
    k=np.exp(-.5*(np.arange(-3*int(s+1),3*int(s+1)+1)/s)**2);k/=k.sum();h=len(k)//2;y=np.concatenate([x[-h:],x,x[:h]]);return np.stack([np.convolve(c,k,'valid') for c in y.reshape(len(y),-1).T],-1).reshape(x.shape)
def at(x,t):
    # value of a looped track at t (0 to 1), any shape
    n=len(x);u=(t%1)*n;i=np.floor(u).astype(int);f=(u-i).reshape(-1,*[1]*(x.ndim-1));return x[i%n]*(1-f)+x[(i+1)%n]*f
MIR=np.diag([-1.,1,1]);out={}
for name,(f,a,b,N,T,speed,lh,lt,even) in CLIPS.items():
    kind=name.split('_')[0]
    n,off,R,P=load(D+'/'+f+'.bvh');leg=np.linalg.norm(off['LeftLeg'])+np.linalg.norm(off['LeftFoot']);LEG=np.linalg.norm(J['N0']-J['L0'])+np.linalg.norm(J['F0']-J['N0']);sc=LEG/leg
    d=P['Hips'][b]-P['Hips'][a];y=np.arctan2(d[0],d[2]);c,s=np.cos(y),np.sin(y);Y=np.array([[c,0,-s],[0,1,0],[s,0,c]]);M=240;u=np.linspace(0,b-a,M,endpoint=False)
    i=np.floor(u).astype(int);w=(u-i)[:,None];tr=np.linspace(0,1,M,endpoint=False)[:,None]
    def pos(j):
        x=(P[j][a:b+1]-(P['Hips'][a:b+1]*[1,0,1]))@Y.T*sc;x=x-np.linspace(0,1,b-a+1)[:,None]*(x[-1]-x[0]);return x[i]*(1-w)+x[i+1]*w
    def turn(j):
        q=q_of(Y@R[j][a:b+1]);e=q[-1]*(1 if q[-1]@q[0]>0 else -1);q=q-np.linspace(0,1,b-a+1)[:,None]*(e-q[0]);return q[i]*(1-w)+q[i+1]*w
    p={j:pos(j) for j in('LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightUpLeg','RightLeg','RightFoot','RightToeBase','LeftArm','LeftForeArm','LeftHand','RightArm','RightForeArm','RightHand')}
    r={'b':m_of(turn('Hips')),'t':m_of(turn('Spine1')),'h':m_of(turn('Head')),'F1':m_of(turn('LeftFoot')),'F0':m_of(turn('RightFoot'))}
    hy=((P['Hips'][a:b+1]@Y.T)*sc)[:,1];hy=hy-np.linspace(0,1,b-a+1)*(hy[-1]-hy[0]);hy=hy[i]*(1-w[:,0])+hy[i+1]*w[:,0];hx=(P['Hips'][a:b+1]@Y.T*sc)[:,0];hx=hx-np.linspace(hx[0],hx[-1],b-a+1);hx=hx[i]*(1-w[:,0])+hx[i+1]*w[:,0];hx-=hx.mean()
    # limb directions: 0 right, 1 left. Each limb keeps its direction, with the mage's own bone lengths
    v={}
    for k,S in((0,'Right'),(1,'Left')):
        for o,x,z in(('L','UpLeg','Leg'),('N','Leg','Foot'),('A','Arm','ForeArm'),('E','ForeArm','Hand')):v[o+str(k)]=p[S+z]-p[S+x]
    # the other half of the stride, mirrored, evens out left and right
    half=lambda x:np.roll(x,-M//2,0);e=even
    for o in'LNAE':
        l,q=v[o+'0'].copy(),v[o+'1'].copy();v[o+'0'],v[o+'1']=l*(1-e/2)+half(q)*[-1,1,1]*e/2,q*(1-e/2)+half(l)*[-1,1,1]*e/2
    mir=lambda m:MIR@half(m)@MIR
    F0,F1=r['F0'].copy(),r['F1'].copy();r['F0'],r['F1']=F0*(1-e/2)+mir(F1)*e/2,F1*(1-e/2)+mir(F0)*e/2
    for k in'bth':r[k]=r[k]*(1-e/2)+mir(r[k])*e/2
    hy=hy*(1-e/2)+half(hy)*e/2;hx=hx*(1-e/2)-half(hx)*e/2
    for k in r:
        x=np.linalg.svd(r[k]);r[k]=x[0]@x[2]
    for k in v:v[k]=smooth(v[k]/np.linalg.norm(v[k],axis=1,keepdims=True),1.5 if k[0]in'LN' else 3);v[k]/=np.linalg.norm(v[k],axis=1,keepdims=True)
    pit=lambda m:np.arctan2(m[:,2,1],m[:,1,1])
    if lh is None:lh,lt=pit(r['b']).mean(),pit(r['t']).mean();print('  crouch lean',lh.round(2),lt.round(2))      # the crouch keeps the lean of the recording
    r['b']=rx(lh-pit(r['b']).mean())@r['b'];r['t']=rx(lt-pit(r['t']).mean())@r['t'];r['h']=rx(.02-pit(r['h']).mean())@r['h']
    if name in CALM:
        for k in'bth':r[k]=calm(r[k],*CALM[name][k])
    if kind=='sneak':          # the person held the hands against the body: here the arms hang loose and swing a little against the legs
        for k,s,o in(('0',-1,'1'),('1',1,'0')):
            w=smooth(v['L'+o][:,2:3]-v['L'+o][:,2].mean(),3)
            for q,d0,sw in(('A',[s*.2,-.95,.0],.3),('E',[s*.2,-.9,.42],.2)):x=np.array(d0)+w*[0,0,-sw];v[q+k]=x/np.linalg.norm(x,axis=1,keepdims=True)
    # the sprint recording has a tracking wobble in the shins: keep only the four slowest waves of the leg swing
    if kind=='run':
        for k in('L0','L1','N0','N1'):
            q=np.fft.rfft(v[k],axis=0);q[5:]=0;v[k]=np.fft.irfft(q,M,0);v[k]/=np.linalg.norm(v[k],axis=1,keepdims=True)
    # the free arm: the runners held it across the chest, where the mage has a thick coat, a belt and a bag. The rhythm stays, the elbow and the hand go outwards, and the swing is wider
    if name in FREE:
        out_,sw,fo,fx=FREE[name];x=v['A0'];m=x.mean(0);x=m+(x-m)*[1,1,sw]+[-out_,0,0];v['A0']=x/np.linalg.norm(x,axis=1,keepdims=True)
        y=v['E0'];y=y*[fx,1,1]+[-fo,0,0];v['E0']=y/np.linalg.norm(y,axis=1,keepdims=True)
    # hips: height and sway; feet from the leg directions
    hip=np.stack([hx,hy-hy.mean(),0*hx],-1);L=lambda x:np.linalg.norm(x);foot={};HIP=np.array([0,1.0,0])
    def feet(dy):
        for k in'01':
            h=HIP+hip+[0,dy,0]+np.einsum('nij,j->ni',r['b'],J['L'+k]-HIP);kn=h+v['L'+k]*L(J['N'+k]-J['L'+k]);foot['K'+k]=kn;foot['F'+k]=kn+v['N'+k]*L(J['F'+k]-J['N'+k])
    feet(0)
    # each foot is flat when it stands: heel and toe points tell which part touches
    heel,toe=np.array([0,-.104,-.06]),np.array([0,-.098,.13])
    for k in'01':
        f1=foot['F'+k];low=f1[:,1]<f1[:,1].min()+.012;r['F'+k]=rx(-np.median(pit(r['F'+k])[low]))@r['F'+k]
    # the foot's angle comes from where the toes point, kept to what an ankle can do compared with the shin
    for k,S in(('0','Right'),('1','Left')):
        d=p[S+'ToeBase']-p[S+'Foot'];d2=half(p[{'Right':'Left','Left':'Right'}[S]+'ToeBase']-p[{'Right':'Left','Left':'Right'}[S]+'Foot']);pa,pb=[np.arctan2(-x[:,1],x[:,2]) for x in(d,d2)];sh=np.arctan2(-v['N'+k][:,2],-v['N'+k][:,1])      # toes down is plus; shin leaning forward is plus
        wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi;ra=wrap(pa-sh);rb=wrap(pb-sh);ref=np.median(ra);ra=ref+wrap(ra-ref);rb=ref+wrap(rb-ref);rel=ra*(1-e/2)+rb*e/2;low=foot['F'+k][:,1]<foot['F'+k][:,1].min()+.012;zero=np.median((rel+sh)[low]);rel=smooth(np.clip(rel-zero,-.42,.62)[:,None],9 if kind=='run' else 3)[:,0];yaw=.13*(1 if k=='1' else -1);cy,sy=np.cos(yaw),np.sin(yaw)
        r['F'+k]=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([rx(x) for x in rel+sh])
    def touch(k):
        h=foot['F'+k]+np.einsum('nij,j->ni',r['F'+k],heel);t=foot['F'+k]+np.einsum('nij,j->ni',r['F'+k],toe);return h,t
    m=min(min(x[:,1].min() for x in touch(k)) for k in'01');dy=-m;feet(dy)
    # when is a foot on the ground: low, and moving back
    st={}
    for k in'01':
        h,t=touch(k);y1=np.minimum(h[:,1],t[:,1]);z=np.where(h[:,1]<t[:,1],h[:,2],t[:,2]);back=np.gradient(foot['F'+k][:,2])<0;on=(y1<(.055 if kind in('walk','sneak') else .05))&back;on=np.concatenate([on]*3);best=(0,0)
        q=0
        while q<M*2:
            if on[q]:
                g=q
                while g<M*3 and on[g]:g+=1
                best=max(best,(g-q,q));q=g
            else:q+=1
        st[k]=(best[1]%M/M,best[0]/M)
    # on average a standing foot is exactly on the ground
    o=[]
    for k in'01':
        h,t=touch(k);o.append(at(np.minimum(h[:,1:2],t[:,1:2]),st[k][0]+st[k][1]*np.linspace(.1,.9,20)).mean())
    dy-=np.mean(o);feet(dy)
    stride=speed*T/SHOW                                                  # ground covered by one stride, in body sizes
    t0=st['0'][0];t1=(st['1'][0]-t0)%1;on=(st['0'][1]+st['1'][1])/2
    trav=np.mean([ (lambda F:at(F,np.array([st[k][0]+.12*on]))[0,2]-at(F,np.array([st[k][0]+.85*on]))[0,2])(foot['F'+k])/(.73) for k in'01'])      # how far a standing foot goes back under the hips
    con=min(trav/stride,on*1.0 if kind in('walk','sneak') else .95*on+.05) if kind not in('walk','sneak') else on;print(name,'stride %.2f'%stride,'stands',round(on,3),'travel %.2f'%trav,'-> stands',round(con,3),'left lands at',round(t1,3))
    # new clock: foot 0 lands at 0, foot 1 at one half. The body keeps the recorded timing; each foot has its own clock, in which standing takes `con` of the stride
    U=np.linspace(0,1,N,endpoint=False)
    def ease(x,X,Y):
        # smooth rising curve through the points (X,Y), the same slope at both ends
        X,Y=np.array(X),np.array(Y);h=np.diff(X);dl=np.diff(Y)/h;m=np.zeros(len(X));m[1:-1]=2*dl[:-1]*dl[1:]/(dl[:-1]+dl[1:]);m[0]=m[-1]=2*dl[0]*dl[-1]/(dl[0]+dl[-1]);i=np.clip(np.searchsorted(X,x,'right')-1,0,len(h)-1);t=(x-X[i])/h[i]
        return Y[i]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+Y[i+1]*t*t*(3-2*t)+m[i+1]*h[i]*t*t*(t-1)
    old=ease(U,[0,.5,1],[0,t1,1])+t0;g=lambda x:at(x,old)
    own={'0':ease(U,[0,con,1],[0,on,1])+t0,'1':ease((U-.5)%1,[0,con,1],[0,on,1])+t0+t1}
    R2={k:smooth(at(r[k],own[k[1]]) if k[0]=='F' else g(r[k]),.7 if k[0]=='F' else 1.6 if kind=='run' else 1.1) for k in r}
    for k in R2:
        x=np.linalg.svd(R2[k]);R2[k]=x[0]@x[2]
    F={k:smooth(at(foot[k],own[k[1]]),.7) for k in foot};H=g(hip)+[0,dy,0]
    if kind not in('walk','sneak') or name in CALM:
        # in the air a body rises and falls like a thrown ball: scale the bounce to the time in the air
        air=(.5-con)*T;H[:,1]=H[:,1].mean()+(H[:,1]-H[:,1].mean())*CALM.get(name,{}).get('up',1.0)
    # nail the standing foot to the ground, and fade that correction through the swing
    for k,p0 in(('0',0),('1',.5)):
        h=F['F'+k]+np.einsum('nij,j->ni',R2['F'+k],heel);t=F['F'+k]+np.einsum('nij,j->ni',R2['F'+k],toe);ph=(U-p0)%1;o2=np.argsort(ph);ph=ph[o2];s=ph<con
        yy=np.minimum(h[o2,1],t[o2,1]);u2=np.clip((t[o2,1]-h[o2,1])/.06*-.5+.5,0,1)          # 1: standing on the toe
        z=(h[o2,2]*(1-u2)+t[o2,2]*u2) if False else F['F'+k][o2,2]
        # the ankle's own path over a rolling foot: contact point is still, ankle moves over it
        rel=F['F'+k][o2]-(h[o2]*(1-u2[:,None])+t[o2]*u2[:,None]);cz=(F['F'+k][o2,2]-rel[:,2]);fz=u2*(toe[2]-heel[2])      # contact point, minus the way from heel to toe
        want=-stride*ph;e0=(cz-fz)-want;c0=np.mean(e0[s]);fix=np.zeros(N);fix[s]=c0-e0[s];fy=np.zeros(N);fy[s]=-yy[s];ns=np.nonzero(s)[0][-1]
        for arr in(fix,fy):
            m2=N-1-ns;kk=np.arange(1,m2+1)/(m2+1);kk=kk*kk*(3-2*kk);arr[ns+1:]=arr[ns]*(1-kk)+arr[0]*kk
        fy=np.maximum(fy,-yy+0) if False else fy
        F['F'+k][o2,2]+=fix;F['F'+k][o2,1]+=fy;low=np.minimum(h[o2,1],t[o2,1])+fy;F['F'+k][o2,1]+=np.maximum(0,(~s)*(.012-low))
        print('  foot',k,'moved at most %.3f m along, %.3f m up'%(abs(fix).max(),abs(fy).max()))
    # legs must reach: lower the hips a little if a leg would be stretched
    for q in range(N):
        for k in'01':
            for _ in range(8):
                h=HIP+H[q]+R2['b'][q]@(J['L'+k]-HIP);l=L(F['F'+k][q]-h)
                far=LEG*CALM.get(name,{}).get('reach',.992)
                if l>far:H[q,1]-=(l-far)
    H[:,1]=smooth(H[:,1:2],.8)[:,0]
    if kind=='sneak':H[:,1]-=.09 if name=='sneak' else .17          # the person only half crouched: bend the knees more, the feet stay where they are
    A={}
    for k in'01':
        h=np.array([0,1.114,0]);B2=R2['b'];wa=HIP+H+np.einsum('nij,j->ni',B2,h-HIP);sh=wa+np.einsum('nij,j->ni',R2['t'],J['A'+k]-h);el=sh+g(v['A'+k])*L(J['E'+k]-J['A'+k]);A['A'+k]=sh;A['E'+k]=el;A['H'+k]=el+g(v['E'+k])*L(J['H'+k]-J['E'+k])
    rel=lambda a,b:np.einsum('nji,njk->nik',a,b);z=lambda x:np.round(x,5).tolist()
    out[name]=dict(n=N,stride=round(stride*SHOW,3),stand=round(con,3),hips=z(H),b=z(q_of(R2['b'])),t=z(q_of(rel(R2['b'],R2['t']))),h=z(q_of(rel(R2['t'],R2['h']))),bw=z(R2['b']),tw=z(R2['t']),**{k:z(F[k]) for k in F},**{'R'+k:z(q_of(R2['F'+k])) for k in'01'},**{k:z(A[k]) for k in A})
    print('  bounce %.3f'%np.ptp(H[:,1]),'hands x/y/z',[ [round(float(x),2) for x in(A['H'+k][:,0].mean(),A['H'+k][:,1].min(),A['H'+k][:,1].max(),A['H'+k][:,2].min(),A['H'+k][:,2].max())] for k in'01'],'left hand ahead at',int(A['H1'][:,2].argmax()),'ankle height',round(F['F0'][:,1].max(),2))
json.dump(out,open(D+'/strides.json','w'),separators=(',',':'))
