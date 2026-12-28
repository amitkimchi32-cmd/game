# turns recordings into game clips: python3 sounds.py <folder with list.json and raw/*.mp3>
# list.json maps a recording to the words it was made from; the first words of those decide its name.
import sys,os,json,subprocess,numpy as np
SR=48000;D=sys.argv[1]+'/';OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/sounds/'
EL='fire water stone wind ice storm shadow light wild arcane life shield poison gravity metal time sound'.split()
C='Fireball launched|Jet of water|Heavy boulder heaved|Sharp gust|Ice shard forming|Electric spark|Dark breathy|Bright shimmering|Thorny vine|Humming energy|Soft warm healing|Protective barrier|Thick slimy|Deep sub bass warp|Steel blades|Clockwork ticks|Deep horn-like'.split('|')
H='Fireball impact|Mass of water|Boulder smashing|Hard punch|Ice shard shattering|Electric shock|Dull dark|Bright crystalline|Branch cracking|Energy beam burning|Soft warm pulse|Blow stopped|Acid splatter|Crushing sub|Iron blade|Large clock|Sonic shockwave'.split('|')
B='Huge fire|Massive tidal|Earthquake|Violent tornado|Giant block|Lightning striking|Dark implosion|Radiant burst|Huge tree roots|Powerful energy|Warm deep bloom|Giant magical|Large toxic|Black hole|Storm of iron|Time stopping|Enormous sonic'.split('|')
# name: (first words, how: takes = cut into separate sounds, one = a single sound, loop), longest length, loudness
N={'step_grass':('Leather boots walking slowly through grass','takes',.42,.05),'step_gravel':('Leather boots walking slowly on loose','takes',.42,.06),'step_rock':('Leather boots walking slowly on solid','takes',.4,.06),'step_mud':('Boots walking slowly through wet','takes',.45,.06),'step_wood':('Leather boots walking slowly on old','takes',.42,.07),'step_sand':('Leather boots walking slowly on dry sand','takes',.42,.05),
'swing':('Wooden staff swung','takes',.4,.12),'hit':('Heavy wooden staff striking','takes',.45,.2),'swim':('Swimming strokes','takes',1.3,.1),
'timber':('Thick tree trunk','one',2.2,.16),'thud':('Large tree falling','one',2.6,.18),'crumble':('Stone wall crumbling','one',2.6,.15),'gravel':('Handful of gravel','one',2,.1),'clack':('Single stones','takes',.4,.1),'splash':('Person jumping into','one',2,.16),'land':('Leather boots landing','takes',.4,.12),'roll':('Person in cloth','one',.8,.1),'sail':('Canvas sail','one',1.3,.13),'grab':('Hands gripping','takes',.45,.06),'hurt':('Body hit','takes',.4,.16),'lamp':('Large oil lamp','one',2.4,.13),'chest':('Old wooden chest','one',1.6,.12),
'sea':('Gentle ocean','loop',12,.07),'wind':('Steady mountain','loop',12,.07),'day':('Quiet countryside','loop',12,.05),'night':('Calm night','loop',12,.045),'fire':('Burning wood','loop',12,.07),
'mus_roam':('Calm orchestral','music',90,.09),'mus_night':('Quiet night music','music',90,.08),'mus_fight':('Urgent','music',60,.1),'mus_boss':('Huge dark','music',60,.11)}
for e,w in dict(fire='Blazing epic',water='Surging epic',stone='Colossal slow',wind='Soaring epic',ice='Glacial',storm='Electrifying',shadow='Sinister',light='Majestic choir',wild='Primal').items():N['ult_'+e]=(w,'theme',8.5,.15)
for i,e in enumerate(EL):N[e+'_b']=(C[i],'one',.9,.13);N[e+'_hit']=(H[i],'one',1.1,.17);N[e+'_boom']=(B[i],'one',3.6,.2)
def load(f,ch=1):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').copy();return x.reshape(-1,ch)
def env(x,n=SR//200):e=np.sqrt(np.convolve((x**2).mean(1),np.ones(n)/n,'same'));return e[::n]
def takes(x):
    e=env(x);k=e>max(e.max()*.09,np.percentile(e,30)*2.5);o=[];i=0
    while i<len(k):
        if k[i]:
            j=last=i
            while j<len(k) and j-last<44:
                if k[j]:last=j
                j+=1
            o.append((i,last+1,e[i:last+1].max()));i=j
        else:i+=1
    top=sorted(o,key=lambda q:-q[2])[:5];top=[q for q in top if q[2]>top[0][2]*.14];return[x[max(0,a-3)*240:(b+16)*240]for a,b,_ in sorted(top)]
def fade(x,a,b):
    n=len(x);a=min(a,n//3);b=min(b,n//2);x[:a]*=np.linspace(0,1,a)[:,None];x[n-b:]*=(np.linspace(1,0,b)**2)[:,None];return x
def level(x,v):
    e=np.sort(env(x))[-max(4,int(len(x)/240*.12)):].mean();x=x*(v*1.6/max(e,1e-6));p=abs(x).max()
    return np.tanh(x/.9)*.9 if p>.9 else x
def put(n,x,kb):
    f=OUT+n+'.ogg';subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac',str(x.shape[1]),'-i','-','-c:a','libopus','-b:a',kb,'-map_metadata','-1',f],input=x.astype('f4').tobytes(),check=True);return os.path.getsize(f)
if __name__=='__main__':
    L=json.load(open(D+'list.json'));tot=0;miss=[]
    for n,(w,how,mx,v) in N.items():
        g=[i for i,p in L.items() if p.startswith(w)]
        if not g:miss.append(n);continue
        m=how in('music','theme');x=load(D+'raw/'+g[-1]+'.mp3',2 if m else 1);s=[]
        if how=='takes':
            for i,t in enumerate(takes(x)):t=fade(t[:int(mx*SR)].copy(),60,2400);s.append((put(n+'-%d'%(i+1),level(t,v),'40k'),round(len(t)/SR,2)))
        elif how=='theme':   # music for an ultimate: its big hit lands .9 s in, when the spell is let go, and it keeps its own ending
            q=np.sqrt((x[:len(x)//(SR//10)*(SR//10)].reshape(-1,SR//10*2)**2).mean(1));last=np.nonzero(q>q.max()*.06)[0][-1]+1
            up=[(q[i:i+3].mean()-(q[max(0,i-3):i].mean() if i else 0),i) for i in range(max(0,last-80),max(1,last-30))];near=[u for u in up if u[1]<max(1,last-50)];h=int(max(near if near and max(near)[0]>.35*max(up)[0] else up)[1]*SR//10);k=int(.9*SR);end=min(len(x),last*SR//10+SR//4)
            y=np.array(x[h:end]);pre=x[h-k:h].copy() if h>=k else y[:k][::-1].copy();pre*=(np.linspace(.0 if h<k else .25,1,k)**(2 if h<k else 1))[:,None]*(.6 if h<k else 1)
            t=fade(np.concatenate([pre,y])[:int(mx*SR)],200,int(.5*SR));print(' hit at',h/SR,'of',round(len(x)/SR,1),'length',round(len(t)/SR,1));s.append((put(n,level(t,v),'48k'),round(len(t)/SR,2)))
        elif how=='one':
            e=env(x);a=max(0,int(np.argmax(e>e.max()*.06))-2)*240;t=x[a:a+int(mx*SR)].copy();e=env(t);z=np.nonzero(e>e.max()*.012)[0][-1];t=fade(t[:(z+20)*240],60,int(.3*len(t)));s.append((put(n,level(t,v),'44k'),round(len(t)/SR,2)))
        else:
            if m:
                k=3*SR;x=x[:int((mx+3)*SR)];q=np.linspace(0,1,k)[:,None];y=x[:-k].copy();y[:k]=y[:k]*np.sqrt(q)+x[-k:]*np.sqrt(1-q);x=y   # the end runs into the start
            r=np.sqrt((x**2).mean());x=x*v/r;s.append((put(n,np.tanh(x/.9)*.9,'40k' if m else '32k'),round(len(x)/SR,2)))
        tot+=sum(q[0] for q in s);print(n,s)
    print('total',tot,'bytes; not recorded yet:',' '.join(miss))
