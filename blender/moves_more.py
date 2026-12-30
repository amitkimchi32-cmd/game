# Walking, running, standing and the spell casts. make_file.py runs this, so it can use everything made there.
import math,json
rx=lambda a:eu((a,0,0))
# ---- loops. One loop is two steps: foot 0 lands on frame 0, foot 1 halfway. The game runs them by distance walked, so feet do not slide
# They are recordings of real people: mocap/strides.py fits them to the mage and evens them out. Here they become ordinary
# key frames, and the arm with the staff is posed by hand, because the recorded people carried nothing
STR=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/mocap/strides.json'));C,Sn=math.cos,math.sin
def stride(n,carry,src=STR,marks={}):
    c=src[n];N=c['n'];again=src is STR or 'loop' in c;a=begin(n,dict(end=N,**(dict(loop=0) if again else {}),**marks));grip_with(False,0)
    if 'stride' in c:a['stride']=c['stride']
    if 'go' in c:a['go']=json.dumps(c['go'])
    if 'limbs' in c:a['limbs']=json.dumps(c['limbs'])
    mt=lambda m:M([list(r) for r in m])
    A1=sum((V(p) for p in c['H1'][:N]),V((0,0,0)))/N
    for f in range(N+1):
        i=f%N if again else f;q=lambda k:Q((c[k][i][3],*c[k][i][:3]));Bw,Tw=mt(c['bw'][i]),mt(c['tw'][i]);hp=V((0,1,0))+V(c['hips'][i])
        setloc('b',c['hips'][i],f);setrot('b',q('b'),f);setrot('torso',q('t'),f);setrot('head',q('h'),f)
        for k in'01':
            setloc('FOOT'+k,V(c['F'+k][i])-V(J['F'+k]),f);setrot('FOOT'+k,q('R'+k),f)
            kn=V(c['K'+k][i]);an=V(c['F'+k][i]);h=hp+Bw@(V(J['L'+k])-V((0,1,0)));m=(h+an)/2;d=kn-m;d-=d.project(an-h);d=(d.normalized() if d.length>.02 else V((0,0,1)));d=(d+(Bw@V((0,0,.1)) if 'tuck' in c else V((0,0,.25)))).normalized()
            # in the staff attacks the knees follow the toes
            if 'T0' in c:d=kn-m;d-=d.project(an-h);d=(d*.5+V(c['T'+k][i])*.16).normalized()
            to_=m+d*.9;setloc('KNEE'+k,to_-V([J['N'+k][0]+(-1,1)[int(k)]*.05,.6,1.0]),f)
        ws=hp+Bw@V((0,.114,0));inT=lambda p:Tw.transposed()@(V(p)-ws)+V((0,1.114,0))          # the chest's own space
        free(f,inT(c['H0'][i]))
        sh,el,wr=(V(c[k][i]) for k in('A0','E0','H0'));m=(sh+wr)/2;d=el-m;d-=d.project(wr-sh);d=d.normalized() if d.length>.015 else V((0,0,-1));setloc('ELBOW0',inT(m+d*.8)-V((-.75,.75,-.55)),f)
        hand,dr=carry(f/N*math.tau,V(c['H1'][i])-A1,A1,c);staff(f,V((0,1,0))+Bw.transposed()@(hand-hp),Bw.transposed()@dr)
    if again:loop(a)
def with_stick(p,d,mid,c):
    # walking: the staff is a walking stick. It is set down with the right foot, stays put while the body passes, then swings ahead
    u=(p/math.tau)%1;s=c['stride']/1.12;on=.56;z0=.47
    if u<on:tz,ty=z0-s*u,0
    else:
        k=(u-on)/(1-on);e=k*k*(3-2*k);z1=z0-s*on;v=s*(1-on);tz=z1+(z0-z1)*e-v*(k*(1-k)*(1-2*k));ty=.13*Sn(k*math.pi)
    hz=.23+.10*C(p-.35);dz=tz-hz;L=1.10;hy=ty+.02+math.sqrt(L*L-dz*dz-.0009);hand=V((.31,hy,hz));return hand,(hand-V((.34,ty+.02,tz))).normalized()
def trail(lift,swing,pitch,out,ahead):
    # running: the staff is carried level at the side, like a spear. The arm still pumps, but less, and the staff stays steady
    def f(p,d,mid,c):
        h=c['hips'][0];return V((out,lift+d.y*.55,ahead+d.z*swing)),V((.05,pitch+d.z*.35,1)).normalized()
    return f
stride('walk',with_stick)
stride('jog',trail(.93,.75,.16,.33,.1))
stride('run',trail(.96,.62,.1,.34,.08))
low_carry=lambda p,d,mid,c:(mid+d,V((.06,.1,1)).normalized())          # the staff hangs level in the left hand, like a suitcase
stride('sneak',low_carry)
stride('walk_m',with_stick)
stride('jog_m',trail(.93,.75,.16,.36,.1))
stride('run_m',trail(.96,.62,.1,.37,.08))
stride('sneak_m',low_carry)
# where the staff is held at rest: high enough that the forearm is nearly level, so the elbow bends and not the wrist. The hand holds 6 cm above
# the usual place for this; the game slides the staff down through the hand by as much (SLIDE in src.html), so its foot stands on the ground
REST=(.30,1.15,.24)
# standing: slow breathing, weight on one leg, the free hand clear of the bag on the hip
a=begin('idle',dict(loop=0,end=96));grip_with(False,0)
for f in range(0,97,16):
    p=f/96*math.tau;q=Sn(p);staff(f,(REST[0],REST[1]+.004*q,REST[2]),(.02,1,.08));free(f,(-.345,.985+.008*q,.14));setloc('b',(-.02+.006*Sn(p+1),-.022+.004*q,0),f);setrot('b',eu((.0,.1,-.02)),f);setrot('torso',eu((.025*q+.01,-.02,.03)),f);setrot('head',eu((-.02*q,-.06+.05*Sn(p+2),.0)),f)
    for i,(x,z,t) in enumerate(((-.03,.07,-.12),(.03,-.07,.3))):setloc('FOOT%d'%i,(x,0,z),f);setrot('FOOT%d'%i,eu((0,t,0)),f)
loop(a)
# a man standing: from the same man's recording. Weight on both legs, feet a good hip apart and side by side, toes a little out, hips square, chest up, arms hanging a little away from the body
a=begin('idle_m',dict(loop=0,end=96));grip_with(False,0)
for f in range(0,97,16):
    p=f/96*math.tau;q=Sn(p);staff(f,(REST[0]+.035,REST[1]+.003*q,REST[2]-.02),(.02,1,.08));free(f,(-.385,.955+.006*q,.075));setloc('b',(.008*Sn(p+1),-.024+.003*q,.008),f);setrot('b',eu((-.02,.02,.0)),f);setrot('torso',eu((.022*q-.035,.0,.0)),f);setrot('head',eu((-.015*q+.045,.05*Sn(p+2),.0)),f)
    for i,(x,z,t) in enumerate(((-.035,.015,-.17),(.035,-.025,.2))):setloc('FOOT%d'%i,(x,0,z),f);setrot('FOOT%d'%i,eu((0,t,0)),f)
loop(a)
# ---- casts: casts.py holds them. make_file.py and this file share their helpers
I=dict(s=(REST,(.02,1,.08)),l=(-.25,.985,.1),hips=(-.02,-.022,0),b=(0,.1,-.02),t=(.01,-.02,.03),h=(0,-.06,0),F0=(-.03,0,.07),F1=(.03,0,-.07),yaw=0,p0=0,p1=0)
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
# ---- jumping, falling, landing and climbing, from recordings of real people too: mocap/leaps.py fits them to the mage
LP=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/mocap/leaps.json'))
def spear(p,d,mid,c):
    # a running leap: the staff stays level at the side, the arm floats up with the jump
    return V((.36,.98+max(-.06,min(.16,d.y*.4)),.12+d.z*.3)),V((.08,.12+d.z*.3,1)).normalized()
def upright(k):
    def f(p,d,mid,c):
        h=mid+d;t=k*Sn(min(1,p/math.tau)*math.pi);return V((.34+.08*t,1.06+(h.y-1.06)*.55*t,.2+(h.z-.2)*.4*t)),V((.02+.3*t,1,.02+.12*t)).normalized()
    return f
def balance(p,d,mid,c):
    h=mid+d;return V((max(.42,h.x),h.y,h.z)),V((.5,1,.1+.6*d.z)).normalized()
def low(p,d,mid,c):
    # landing: the staff props the crouch, then comes back upright
    t=min(1,p/math.tau);k=(1-t)**1.5;return V((.35+.06*k,1.07+.08*k,.2+.1*k)),V((.02+.2*k,1,.02+.18*k)).normalized()
for n in('leap','leap_b','leap_m','leap_b_m'):stride(n,spear,LP)
stride('hop',upright(1),LP);stride('fall',balance,LP);stride('hop_land',upright(.3),LP,dict(hit0=0));stride('land',low,LP,dict(hit0=0));stride('land_hard',low,LP,dict(hit0=0))
stride('crouch',low_carry,LP)
# the roll: the staff turns crossways in front of the body, goes over with it, and comes back to the side
def across(p,d,mid,c):
    u=min(1,p/math.tau);i=round(u*c['n']);k=max(0,min(1,u/.16))*max(0,min(1,(1-u)/.3));k=k*k*(3-2*k);Tw=M([list(r) for r in c['tw'][i]]);hp=V((0,1,0))+V(c['hips'][i]);ch=hp+M([list(r) for r in c['bw'][i]])@V((0,.114,0))+Tw@V((.16,.2,.34));side=V((.36,hp.y+.02,hp.z+.1))
    at=side.lerp(ch,k);d=(V((.05,.12,1))*(1-k)+(Tw@V((1,.1,0)))*k).normalized()
    # neither end of the staff may dig into the ground
    y=max((.07-at.y)/1.2,min((at.y-.04)/.95,d.y));h=V((d.x,0,d.z)).normalized()*math.sqrt(max(0,1-y*y));return at,V((h.x,y,h.z))
stride('roll',across,LP)
# the staff attacks: the staff lies in both hands as the weapon did. The upper hand is where it was recorded, and the lower one takes the place on the staff that suits its arm
def strike(n,hits):
    c=LP[n];stride(n,lambda p,d,mid,c:(V((.3,1,.3)),V((0,1,0))),LP,{'hit%d'%i:h for i,h in enumerate(hits)});N=c['n']
    grip_with(True,0)
    for f in range(N+1):
        Bw,Tw=(M([list(r) for r in c[k][f]]) for k in('bw','tw'));hp=V((0,1,0))+V(c['hips'][f]);d=V(c['S'][f]);staff(f,V((0,1,0))+Bw.transposed()@(V(c['H1'][f])-hp),Bw.transposed()@d.normalized())
        ws=hp+Bw@V((0,.114,0));inT=lambda p:Tw.transposed()@(V(p)-ws)+V((0,1.114,0));sh,el,wr=(V(c[k][f]) for k in('A1','E1','H1'));m=(sh+wr)/2;q=el-m;q-=q.project(wr-sh);q=q.normalized() if q.length>.015 else V((0,0,-1));setloc('ELBOW1',inT(m+q*.8)-V((.75,.75,-.55)),f)
    clear_staff(list(range(N+1)),lambda f:True)
    if 'k' in c:          # the lower hand slides up the staff, as a wood chopper's does
        for f in range(N+1):p=pb['HAND.R0'];p.location=rest['HAND.R0'].to_3x3().inverted()@B((0,c['k'][f]+.42,0));p.keyframe_insert('location',frame=f)
    else:second_hand(list(range(N+1)))
strike('attack1',[7]);strike('attack2',[8]);strike('attack3',[9,12]);strike('attack4',[13])
# climbing: in the game the staff hangs on the back; here the left hand only shows where it holds
stride('climb',lambda p,d,mid,c:(mid+d,V((.3,1,-.3)).normalized()),LP)
# the spells do not say where the free elbow points. They used to take over what the move before them left behind, so a new run changed them: now each has its own fixed place
ELBOW_AT={'arcane shadow shield sound spray stone storm thrust time':(.4547,.7852,-.2364),'fire glide gravity hold':(.4055,.6655,-.2419),'idle':(.3,.3894,-.2003),'ice':(.5812,.3894,-.2003),'life light metal plunge poison':(1.0447,.5689,-.1065),'water wild wind x':(.8075,.3689,-.1568)}
for ks,at in ELBOW_AT.items():
    for a in list(bpy.data.actions):
        if a.name.split('_')[0] in ks.split() and not any('ELBOW0' in c.data_path for c in curves(a)):
            arm.animation_data.action=a
            if arm.animation_data.action_suitable_slots:arm.animation_data.action_slot=arm.animation_data.action_suitable_slots[0]
            pb['ELBOW0'].location=at;pb['ELBOW0'].keyframe_insert('location',frame=0)
