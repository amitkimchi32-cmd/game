# Draws the new base island (island_guide2.png) and writes the Gaea project (island2.terrain) with three strengths of erosion.
# python3 make_guide2.py <island.terrain from the first run>
import json,sys,copy,os,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur,zoom
HERE=os.path.dirname(os.path.abspath(__file__));N=1024;ax=np.linspace(-340,340,N);X,Z=np.meshgrid(ax,ax);rng=np.random.default_rng(41)
def grad(sx,sz):           # gradient noise about -1..1, no grid look
    g=rng.random((256,256))*2*np.pi;gx,gz=np.cos(g),np.sin(g)
    xi=np.floor(sx).astype(int);zi=np.floor(sz).astype(int);fx=sx-xi;fz=sz-zi;f=lambda t:t*t*t*(t*(t*6-15)+10);u,v=f(fx),f(fz)
    d=lambda a,b:gx[(zi+b)%256,(xi+a)%256]*(fx-a)+gz[(zi+b)%256,(xi+a)%256]*(fz-b)
    return 1.5*((d(0,0)*(1-u)+d(1,0)*u)*(1-v)+(d(0,1)*(1-u)+d(1,1)*u)*v)
def fbm(s,o=5,x=X,z=Z):
    r=0;a=1;t=0
    for i in range(o):r=r+a*grad(x/s*2**i+17.3*i+40,z/s*2**i+9.1*i+40);t+=a;a*=.5
    return r/t
def ridge(s,o=5,x=X,z=Z,g=.5):  # sharp crests, 0..1
    r=0;a=1;t=0;w=1
    for i in range(o):
        n=(1-np.abs(grad(x/s*2**i+31*i+50,z/s*2**i+13*i+50)))**2;r=r+a*n*w;w=np.clip(n*1.6,0,1);t+=a;a*=g
    return r/t
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t
near=lambda a,b,r0,r1,x=X,z=Z:1-sm(r0,r1,np.hypot(x-a,z-b))
wx=X+26*fbm(110,4);wz=Z+26*fbm(110,4)
# coast: headlands and bays
r=np.hypot(wx,wz*1.02)/290+.27*fbm(105,5)+.06*fbm(38,3)
inl=1-sm(.7,.98,r);h=-10+inl*17.5+5*sm(.0,.75,inl)*(fbm(120,5)+.35)
h+=sm(.45,1,inl)*(15*ridge(120,5,wx,wz,.42)+9*fbm(75,3)-5.5)
# rocky headlands on the coast in places
h+=sm(.12,.5,inl)*(1-sm(.5,1,inl))*sm(.05,.4,fbm(130,3))*9
# the mountain: ridges run down and out from the summit
dx,dz=X-5,Z+172;d=np.hypot(dx,dz);dw=np.hypot(dx+20*fbm(75,4)*sm(20,70,d),dz+20*fbm(75,4)*sm(20,70,d));an=np.arctan2(dz,dx)
t=np.clip(1-dw/158,0,1);spine=1-np.abs(np.sin(an*2.5+.6+1.5*fbm(80,3)));rg=ridge(85,5,wx,wz,.38)
h+=82*t**1.4*(1+.62*(spine-.42)*sm(24,75,d))+(rg-.45)*26*sm(.05,.4,t)*sm(24,60,d)
# Heron Cliffs: a high shoulder that breaks off
u=((X-95)*.72+(Z+80)*.7)+14*fbm(45,4);c=near(88,-86,30,95,wx,wz);h+=c*(15*(1-sm(14,27,u))+5*(1-sm(34,52,u))-2)
# Kiln Barrens: stepped rock
e=near(178,12,40,88,wx,wz);q=(fbm(70,5)+.9)*2.4;st=np.floor(q)+sm(.72,.98,q-np.floor(q));h+=e*(st*6.2-4)
# Reedmarsh, creek and harbour stay as in the story
h=mix(h,.9+.9*fbm(16,3),near(-172,8,40,82,wx,wz))
ck=np.abs(Z+18-8*np.sin(X*.075)-3*np.sin(X*.16));h=mix(h,-2.8+.6*fbm(12,2),(1-sm(3,16,ck))*(1-sm(-159,-126,X)))
h=mix(h,-5+1.5*fbm(24,3),sm(209,234,Z)*(1-sm(13,49,np.abs(X-2))));h=mix(h,3.2,near(2,204,20,46)*(1-sm(214,226,Z)))
# the lamps keep their heights and get level ground
for x,z,y,a in((-72,96,13.7,9),(-172,8,1.8,9),(172,24,20.7,9),(92,-78,27.7,9),(5,-172,96.25,24)):
    s=near(x,z,a,a+(36 if y>50 else 24),X+5*fbm(30,3)*(np.hypot(X-x,Z-z)>a),Z+5*fbm(37,3)*(np.hypot(X-x,Z-z)>a));h=mix(h,y,s)
edge=np.minimum.reduce([X+340,340-X,Z+340,340-Z]);h=mix(-9.5,h,sm(0,34,edge));h=blur(h,.8);h=np.clip(h,-14,106)
print('heights %.1f to %.1f, land %.1f%%'%(h.min(),h.max(),(h>0).mean()*100))
Image.fromarray(((h+20)/130*65535).round().astype('uint16')).save(HERE+'/island_guide2.png')
# the project: one import, three erosions, four exports each
J=json.load(open(sys.argv[1]));mx=[0]
def walk(o,f):
    if isinstance(o,dict):
        f(o)
        for v in o.values():walk(v,f)
    elif isinstance(o,list):
        for v in o:walk(v,f)
walk(J,lambda o:mx.__setitem__(0,max(mx[0],int(o.get('$id',0)))))
T=J['Assets']['$values'][0]['Terrain'];Nd=T['Nodes'];Nd['345']['Filename']=Nd['345']['Filename'].replace('island_guide.png','island_guide2.png')
base={k:copy.deepcopy(Nd.pop(k)) for k in('702','509','945','592','887')};k0=0
for w,(nm,dur,soft,cut) in enumerate((('light',.18,.4,.1),('medium',.4,.45,.25),('strong',.75,.5,.4))):
    B=copy.deepcopy(base);ids={}
    def new(o):
        if '$id' in o:mx[0]+=1;ids[o['$id']]=str(mx[0]);o['$id']=str(mx[0])
    walk(B,new);nid={702:702+w*1000,509:509+w*1000,945:945+w*1000,592:592+w*1000,887:887+w*1000}
    def fix(o):
        if '$ref' in o:o['$ref']=ids.get(o['$ref'],o['$ref'])
        for k in('Id','Node','From','To'):
            if o.get(k) in nid:o[k]=nid[o[k]]
        if 'SaveDefinition' in o:o['Name']+='_'+nm;o['SaveDefinition']['Filename']+='_'+nm
        if 'Position' in o:o['Position']['Y']+=w*700
    walk(B,fix);E=B['702'];E.update(Duration=dur,RockSoftness=soft,Downcutting=cut,Name='Erosion '+nm)
    for k,v in B.items():Nd[str(nid[int(k)])]=v
seen=[];refs=[];walk(J,lambda o:(seen.append(o['$id']) if '$id' in o else None,refs.append(o['$ref']) if '$ref' in o else None))
assert len(seen)==len(set(seen)) and set(refs)<=set(seen),'ids'
json.dump(J,open(HERE+'/island2.terrain','w'),indent=2);print('project nodes',[n['Name'] for k,n in Nd.items() if k!='$id'])
