# Walking, running, standing and the spell casts. make_file.py runs this, so it can use everything made there.
import math
rx=lambda a:eu((a,0,0))
# ---- loops. One loop is two steps: foot 0 lands on frame 0, foot 1 halfway. The game runs them by distance walked, so feet do not slide
def gait(n,N,foot,xs,frames):
    a=begin(n,dict(loop=0,end=N));grip_with(False,0);half=N//2
    for i in(0,1):
        for f,z,y,p in foot:
            for q in {(f+i*half)%N}|({N} if (f+i*half)%N==0 else set()):
                setloc('FOOT%d'%i,(xs*(1-2*i),y,z),q);setrot('FOOT%d'%i,rx(p),q)
    for f,o in frames:staff(f,*o['staff']);free(f,o['free']);k=o['body'];setloc('b',k['hips'],f);setrot('b',eu(k['b']),f);setrot('torso',eu(k['t']),f);setrot('head',eu(k['h']),f)
    loop(a)
    for c in curves(a):                       # a foot on the ground moves back evenly
        if 'FOOT' in c.data_path and 'location' in c.data_path:
            i=int(c.data_path.split('FOOT')[1][0]);st=[f for f,z,y,p in foot if z is not None][:CONTACT[n]]
            for k in c.keyframe_points:
                if (round(k.co[0])-i*half)%N in st[:-1]:k.interpolation='LINEAR'
CONTACT=dict(walk=5,run=4)
Z=lambda z0,s,f:z0-s*f
w=lambda f:Z(.36,.05125,f);r=lambda f:Z(.30,.1205,f)
cyc=lambda N,fn:[(f,fn(f/N*math.tau)) for f in range(0,N+1,N//8)]
C,Sn=math.cos,math.sin
gait('walk',32,[(0,w(0),.02,-.3),(2,w(2),0,0),(8,w(8),0,0),(12,w(12),.015,.12),(16,w(16),.11,.6),(20,-.31,.19,.72),(24,.04,.14,.25),(28,.32,.075,-.2)],.025,
 cyc(32,lambda p:dict(staff=((.31,1.09+.03*C(p),.17+.13*C(p)),(.02,1,.1-.16*C(p))),free=(-.26+.03*C(p),1.0+.035*C(2*p)-.03*C(p),.12-.2*C(p)),
  body=dict(hips=(-.012*Sn(p),-.06-.022*C(2*p-.6),0),b=(.05,.15*C(p),-.045*Sn(p)),t=(.05,-.3*C(p),.05*Sn(p)),h=(-.07,.15*C(p),-.01*Sn(p))))))
gait('run',24,[(0,r(0),.015,-.1),(2,r(2),0,0),(5,r(5),.035,.28),(7,r(7),.14,.85),(10,-.55,.36,1.3),(12,-.27,.41,1.15),(17,.36,.25,.2),(21,.46,.1,-.2)],.05,
 cyc(24,lambda p:dict(staff=((.31,1.0+.06*C(p),.13+.2*C(p)),(-.04,.34-.16*C(p),1)),free=(-.2-.07*C(p),1.12-.09*C(p),.14-.24*C(p)),
  body=dict(hips=(-.01*Sn(p),-.07-.04*C(2*(p-.9)),.02),b=(.2,.2*C(p),-.05*Sn(p)),t=(.1,-.48*C(p),.05*Sn(p)),h=(-.22,.26*C(p),0)))))
# standing: slow breathing, weight on one leg
a=begin('idle',dict(loop=0,end=96));grip_with(False,0)
for f in range(0,97,16):
    p=f/96*math.tau;q=Sn(p);staff(f,(.33,1.06+.004*q,.2),(.02,1,.02));free(f,(-.25,.985+.008*q,.1));setloc('b',(-.02+.006*Sn(p+1),-.022+.004*q,0),f);setrot('b',eu((.0,.1,-.02)),f);setrot('torso',eu((.025*q+.01,-.02,.03)),f);setrot('head',eu((-.02*q,-.06+.05*Sn(p+2),.0)),f)
    for i,(x,z,t) in enumerate(((-.03,.07,-.12),(.03,-.07,.3))):setloc('FOOT%d'%i,(x,0,z),f);setrot('FOOT%d'%i,eu((0,t,0)),f)
loop(a)
# ---- casts: casts.py holds them. make_file.py and this file share their helpers
I=dict(s=((.33,1.06,.2),(.02,1,.02)),l=(-.25,.985,.1),hips=(-.02,-.022,0),b=(0,.1,-.02),t=(.01,-.02,.03),h=(0,-.06,0),F0=(-.03,0,.07),F1=(.03,0,-.07),yaw=0,p0=0,p1=0)
D=dict
wide=D(F0=(-.14,0,.03),F1=(.14,0,-.03))
T=math.tau
exec(compile(open(os.path.dirname(os.path.abspath(__file__))+'/casts.py').read(),'casts.py','exec'))
# ---- the glider. The sail starts folded on the back, is pulled overhead and snaps open. The staff becomes the bar it hangs from
def glide(n,end,keys,again=False):
    a=begin(n,dict(sail=0,end=end,**(dict(loop=0) if again else {})));pb['HAND.R0'].location=rest['HAND.R0'].to_3x3().inverted()@B((0,.94,0))
    for f in(0,end):pb['HAND.R0'].keyframe_insert('location',frame=f)
    for f,k in keys:
        grip_with(k['two'],f);staff(f,*k['s']);free(f,k['l']);body(f,k['hips'],k['b'],k['t'],k['h'],0,k['F0'],k['F1']);sail_at(f,*k['sail'])
        for i in'01':setrot('FOOT'+i,rx(k['p'+i]),f)
    if again:loop(a)
bar=((.26,1.88,0),(-1,0,0))
fall=D(two=False,s=((.36,1.2,.22),(.15,1,.05)),l=(-.42,1.3,.08),hips=(0,0,0),b=(.05,.05,0),t=(.03,0,0),h=(.1,0,0),F0=(0,.3,.1),F1=(0,.36,-.28),p0=.5,p1=.9,sail=((0,-1.05,-.2),(-1.5,0,0),(.05,.25,.4)))
def fly(q=0,r=0):return D(two=True,s=bar,l=(-.26,1.84,.02),hips=(0,.01*q,0),b=(.32+.02*q,0,.05*r),t=(-.08,0,-.04*r),h=(-.2-.02*q,.04*r,0),F0=(-.02,.13+.02*q,-.4-.05*r),F1=(.02,.2-.02*q,-.5+.05*r),p0=1,p1=1.15,sail=((0,-.1+.008*q,0),(-.12+.02*q,0,-.03*r),(1,1+.05*q,1)))
glide('glide_open',16,[(0,fall),
 (4,{**fall,**D(s=((.36,1.35,.2),(.05,1,.1)),l=(-.1,1.64,-.06),t=(-.05,.12,0),h=(.05,-.1,0),b=(.1,0,0),sail=((0,-.98,-.2),(-1.5,0,0),(.07,.35,.6)))}),
 (7,{**fall,**D(s=((.3,1.7,.12),(-.6,.8,0)),l=(-.2,1.84,.02),t=(-.1,0,0),h=(-.25,0,0),F0=(0,.2,.12),F1=(0,.26,-.2),sail=((0,-.3,-.12),(-.6,0,0),(.14,.45,.85)))}),
 (9,{**fly(),**D(b=(.05,0,0),t=(-.1,0,0),h=(-.3,0,0),F0=(0,.14,.1),F1=(0,.2,-.1),p0=.5,p1=.6,sail=((0,-.12,-.03),(-.25,0,0),(.4,.8,.95)))}),
 (11,{**fly(),**D(hips=(0,.05,0),b=(-.12,0,0),t=(-.14,0,0),h=(-.1,0,0),F0=(0,.12,.3),F1=(0,.14,.16),p0=.3,p1=.5,sail=((0,-.05,0),(-.05,0,0),(1.08,1.25,1.06)))}),
 (16,fly())])
glide('glide',64,[(f,fly(Sn(f/64*T*2),Sn(f/64*T))) for f in range(0,65,8)],True)
glide('glide_close',10,[(0,fly()),(3,{**fly(),**D(b=(.12,0,0),F0=(0,.2,-.1),F1=(0,.28,-.3),sail=((0,-.2,-.08),(-.5,0,0),(.45,.6,1)))}),
 (6,{**fall,**D(s=((.33,1.55,.15),(-.2,1,.0)),l=(-.12,1.62,-.05),t=(-.05,.08,0),sail=((0,-.85,-.2),(-1.4,0,0),(.08,.35,.6)))}),(10,{**fall,**D(sail=((0,-1.05,-.2),(-1.5,0,0),(.02,.05,.1)))})])
# ---- falling: arms out and circling, legs treading air. Then two landings: a crouch, and a hard one down on a knee
def plain(n,end,keys,again=False):
    a=begin(n,dict(end=end,**(dict(loop=0) if again else dict(hit0=0))));grip_with(False,0)
    for f,k in keys:
        o={**I,**k};staff(f,*o['s']);free(f,o['l']);body(f,o['hips'],o['b'],o['t'],o['h'],0,o['F0'],o['F1'])
        for i in'01':setrot('FOOT'+i,rx(o['p'+i]),f)
    if again:loop(a)
def drop(p):
    c,q=C(p),Sn(p)
    return D(s=((.43+.02*c,1.5+.1*q,.08+.1*c),(.45,1,.1+.25*c)),l=(-.44+.02*q,1.52-.1*q,.06-.1*c),hips=(0,0,0),b=(.1+.05*q,.08*c,.07*q),t=(-.08,-.1*c,-.05*q),h=(.2,0,-.03*q),F0=(-.05,.26+.1*q,.12+.2*c),F1=(.05,.26-.1*q,-.02-.24*c),p0=.45-.25*c,p1=.55+.3*c)
plain('fall',32,[(f,drop(f/32*T)) for f in range(0,33,4)],True)
plain('land',16,[(0,D(s=((.38,1.2,.2),(.35,1,.1)),l=(-.4,1.15,.2),hips=(0,-.2,0),b=(.15,0,0),t=(.08,0,0),h=(-.05,0,0),**wide)),(3,D(s=((.36,1.08,.26),(.15,1,.15)),l=(-.34,.95,.28),hips=(0,-.36,-.02),b=(.38,0,0),t=(.15,0,0),h=(-.3,0,0),**wide)),(8,D(s=((.35,1.07,.23),(.08,1,.08)),l=(-.3,.97,.18),hips=(0,-.2,0),b=(.2,0,0),t=(.08,0,0),h=(-.15,0,0),**wide)),(16,{})])
kn=D(F0=(-.05,0,.3),F1=(.05,0,-.3),p1=.75)
plain('land_hard',34,[(0,D(s=((.38,1.2,.2),(.35,1,.1)),l=(-.38,1.1,.25),hips=(0,-.26,0),b=(.2,0,0),t=(.1,0,0),h=(-.05,0,0),F0=(-.05,0,.24),F1=(.05,0,-.24),p1=.5)),(4,D(s=((.33,1.1,.32),(.1,1,.25)),l=(-.24,1.0,.36),hips=(0,-.47,.02),b=(.6,0,0),t=(.3,0,0),h=(.1,0,0),**kn)),(13,D(s=((.33,1.1,.32),(.08,1,.22)),l=(-.24,1.0,.34),hips=(0,-.45,.02),b=(.52,0,0),t=(.27,0,0),h=(-.15,0,0),**kn)),(23,D(s=((.34,1.07,.27),(.04,1,.1)),l=(-.28,.98,.2),hips=(0,-.22,0),b=(.25,0,0),t=(.12,0,0),h=(-.2,0,0),F0=(-.04,0,.2),F1=(.04,0,-.2),p1=.35)),(34,{})])
