# Turns Gaea's exported pictures into people/land.json, which build.py puts in the game, and finds the paths.
# python3 pack.py [light|medium|strong]
import sys,os,io,json,base64,heapq,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur,map_coordinates as mc
H=os.path.dirname(os.path.abspath(__file__));K=sys.argv[1] if len(sys.argv)>1 else 'strong';N=512;SZ=680
rd=lambda n:np.array(Image.open(f'{H}/export/{n}_{K}.png')).astype(float)/65535
big=rd('height')*130-20;flow,wear,dep=rd('flow'),rd('wear'),rd('deposits')
def grid(a,n,s):q=np.linspace(0,1023,n+1);y,x=np.meshgrid(q,q,indexing='ij');return mc(blur(a,s),[y,x],order=1,mode='nearest')
h=grid(big,N,.7)
ax=np.linspace(-340,340,N+1);X,Z=np.meshgrid(ax,ax);sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t;near=lambda a,b,r0,r1:1-sm(r0,r1,np.hypot(X-a,Z-b))
# the village stays level and the harbour stays deep enough for the pier
h=mix(h,np.minimum(h,-4.2),sm(214,236,Z)*(1-sm(13,49,np.abs(X-2))));h=mix(h,3.2,near(2,204,24,48)*(1-sm(212,226,Z)));h=np.clip(h,-12,120)
cm=np.round(h*100).astype(int);p=np.zeros_like(cm);p[1:,1:]=cm[1:,:-1]+cm[:-1,1:]-cm[:-1,:-1];p[0,1:]=cm[0,:-1];p[1:,0]=cm[:-1,0];r=cm-p;out=bytearray()
for v in r.ravel():
    v=int(v)
    if -127<=v<=126:out.append(v+127)
    else:out.append(255);v+=32768;out+=bytes((v>>8,v&255))
b64=lambda b:base64.b64encode(bytes(b)).decode();u8=lambda a:np.clip(a*255,0,255).astype('uint8')
fl=np.clip(flow/np.percentile(flow[big>0],99),0,1)**.6;we=np.clip(wear/np.percentile(wear[big>0],98.5),0,1)**.7;de=np.clip(dep/np.percentile(dep[big>0],98.5),0,1)**.8
occ=sum(k*np.clip((blur(big,s)-big)/(s*.66),-.25,.6) for s,k in((2,.5),(6,1.),(18,1.3)));ao=np.clip(.86-occ*.75,.3,1)
j=io.BytesIO();Image.fromarray(np.dstack([u8(fl),u8(we),u8(ao)])).save(j,'JPEG',quality=80,subsampling=0)
small=lambda a:b64(u8(grid(a,256,1.5)).ravel())
# paths: the easiest way between the places, along the valleys and never too steep
L=dict(hive=(-72,96,9),marsh=(-172,8,9),mesa=(172,24,9),cliff=(92,-78,9),ninth=(5,-172,26));f=h.copy();hs={}
for n,(x,z,a) in L.items():
    y=max(1.6,h[int((z+340)/SZ*N+.5),int((x+340)/SZ*N+.5)]);hs[n]=y;t=near(x,z,a,a+13);f=mix(f,y,t)
S=2;M=341;q=np.linspace(0,N,M);yy,xx=np.meshgrid(q,q,indexing='ij');g=mc(blur(f,1.3),[yy,xx],order=1);gy,gx=np.gradient(g,S);side=np.hypot(gx,gy)
used=np.zeros((M,M))
def way(a,b,cap=.34,reuse=True):
    s=(int((a[1]+340)/S+.5),int((a[0]+340)/S+.5));e=(int((b[1]+340)/S+.5),int((b[0]+340)/S+.5));D=np.full((M,M),1e18);P={};D[s]=0;pq=[(0,s)];nb=[(i,j) for i in range(-3,4) for j in range(-3,4) if (i or j) and np.gcd(i,j)==1]
    while pq:
        d,c=heapq.heappop(pq)
        if c==e:break
        if d>D[c]:continue
        for i,j in nb:
            v=(c[0]+i,c[1]+j)
            if not(0<=v[0]<M and 0<=v[1]<M) or g[v]<.9:continue
            l=np.hypot(i,j)*S;sl=abs(g[v]-g[c])/l;w=l*(1+(sl/.2)**2+60*max(0,sl-cap)+.9*side[v]**2)*(.55 if reuse and used[v] else 1)
            if d+w<D[v]:D[v]=d+w;P[v]=c;heapq.heappush(pq,(d+w,v))
    o=[e]
    while o[-1]!=s:o.append(P[o[-1]])
    o=o[::-1]
    for y,x in o:used[y,x]=1
    p=np.array([(x*S-340,y*S-340) for y,x in o],float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];n=max(3,int(d[-1]/7));t=np.linspace(0,d[-1],n+1);c=np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]
    for _ in range(2):c[1:-1]=(c[:-2]+2*c[1:-1]+c[2:])/4
    return [[round(float(u),1),round(float(v),1)] for u,v in c]
hub=(38,16);R=[]
R.append([[2,216],[2,201],[0,187]]+way((-4,172),(-72,96))+way((-72,96),(-172,8))[1:]);R.append([[0,187]]+way((14,174),(172,24))+way((172,24),(92,-78))[1:])
R.append(way((-72,96),hub)+way(hub,(172,24))[1:]);R.append(way(hub,(92,-78)));
# the peak: out from the cliffs, then round the mountain, each step a little higher
gs=blur(g,3.2);at=lambda x,z:float(mc(gs,[[(z+340)/S],[(x+340)/S]],order=1)[0]);best=None
for st in((92,-128),(70,-112),(45,-105),(20,-95),(100,-150)):
  for way1 in(1,-1):
    A=way((92,-78),st,.34,False);x,z=A[-1];an=np.arctan2(z+172,x-5);r=np.hypot(x-5,z+172);y=at(x,z);c=[];cost=0;turn=0;RISE=.33
    while r>31 and len(c)<200:
        ds=4;tgt=min(96.2,y+RISE*ds);bestr=min(np.arange(max(29,r-3.2),r+1.3,.2),key=lambda q:abs(at(5+q*np.cos(an+way1*ds/r),-172+q*np.sin(an+way1*ds/r))-tgt)+.25*abs(q-r+.6))
        an+=way1*ds/r;turn+=ds/r;r=bestr;x,z=5+r*np.cos(an),-172+r*np.sin(an);y=tgt;cost+=abs(at(x,z)-y)
        c.append([round(float(x),1),round(float(z),1)])
        if y>=96.2 :r=min(r,31)
    if len(c)>=200:continue
    v=[at(*q) for q in c];late=abs(96.2-y);sc=cost/len(c)+late*.5+max(0,turn-6)*5
    print('  spiral from',st,way1,'len',len(c)*4,'turn %.1f mean gap %.1f end y %.1f'%(turn,cost/len(c),y))
    if best is None or sc<best[0]:best=(sc,A,c[1::2],np.arctan2(z+172,x-5),way1)
_,A,c,an,w1=best;e=[[round(5+q*np.cos(an+w1*k),1),round(-172+q*np.sin(an+w1*k),1)] for q,k in((27,.18),(18,.3),(8,.3))];up=A+c+e+[[5,-172]];R.append(up)
R.append(way((-172,8),(-88,-46),.34,False)+way((-88,-46),(-8,-48),.34,False)[1:]+way((-8,-48),hub,.34,False)[1:]);R.append([[-18,208],[2,201],[14,196],[21,193]])
for w in R:
    v=[float(mc(g,[[(z+340)/S],[(x+340)/S]],order=1)[0]) for x,z in w];d=[np.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(w,w[1:])];print('path %4d m, heights %.0f to %.0f, steepest %.2f'%(sum(d),min(v),max(v),max(abs(a-b)/c for a,b,c in zip(v,v[1:],d))))
print('lamps',{k:round(v,1) for k,v in hs.items()})
o=dict(n=N,h=b64(out),m=b64(j.getvalue()),k=256,flow=small(fl),wear=small(we),dep=small(de),routes=R);json.dump(o,open(H+'/../people/land.json','w'),separators=(',',':'));print('land.json',os.path.getsize(H+'/../people/land.json'),'bytes; heights',len(out),'picture',len(j.getvalue()))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.figure(figsize=(8,8));e=np.gradient(f,1.33);plt.imshow(np.where(f<0,np.nan,.5+(e[0]+e[1])*.4),cmap='gray',extent=(-340,340,340,-340),vmin=0,vmax=1)
for w in R:plt.plot(*np.array(w).T,lw=2)
plt.savefig('paths_check.png',dpi=90)
