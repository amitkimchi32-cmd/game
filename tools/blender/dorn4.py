# Dorn, the last part of step 3 (run by dorn3.py): lay the clothes out on one map, bake folds, quilting and shading in Blender, write the file
from rlib import *
NS=int(os.environ.get('NS',2048));NOUT=int(os.environ.get('NOUT',1280));reset();S=bpy.context.scene;S.cycles.use_denoising=False
GRAIN=dict(coat=(420,.00022),trim=(520,.0003),pants=(460,.0003),boot=(150,.0006),leather=(170,.0005))
nimg=bpy.data.images.new('nor',NS,NS,float_buffer=True);nimg.colorspace_settings.name='Non-Color';nimg.generated_color=(.5,.5,1,1)
def bmat(n,sc,h,quilted=False):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;K=m.node_tree.links;t=N.new('ShaderNodeTexImage');t.image=nimg;N.active=t
    c=N.new('ShaderNodeTexCoord');a=N.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=sc;a.inputs['Detail'].default_value=5;b=N.new('ShaderNodeBump');b.inputs['Distance'].default_value=h*6;b.inputs['Strength'].default_value=.55;K.new(c.outputs['Object'],a.inputs['Vector']);K.new(a.outputs[0],b.inputs['Height']);K.new(b.outputs[0],N['Principled BSDF'].inputs['Normal'])
    if quilted:          # soft cushions between two crossing rows of stitches
        u=N.new('ShaderNodeUVMap');u.uv_map='quilt';x=N.new('ShaderNodeSeparateXYZ');K.new(u.outputs[0],x.inputs[0])
        def op(k,p,q):
            z=N.new('ShaderNodeMath');z.operation=k
            for i,v in enumerate((p,q)):
                if v is None:continue
                if isinstance(v,float):z.inputs[i].default_value=v
                else:K.new(v,z.inputs[i])
            return z.outputs[0]
        l=[op('ABSOLUTE',op('SINE',op('MULTIPLY',op(k,x.outputs[0],x.outputs[1]),math.pi),None),None) for k in('ADD','SUBTRACT')];hq=op('POWER',op('MULTIPLY',op('POWER',l[0],.55),op('POWER',l[1],.55)),1.);e=N.new('ShaderNodeBump');e.inputs['Distance'].default_value=.0075;e.inputs['Strength'].default_value=1.;K.new(hq,e.inputs['Height']);K.new(e.outputs[0],b.inputs['Normal'])
    return m
ap=[(p if i<len(PARTS)-NLE else p) for i,(mt,n,f,p,w) in enumerate(PARTS)]
soft=[i for i,q in enumerate(PARTS) if q[0]!='metal'];Fs=[];Ps=[];own=[];o=0
for i in soft:mt,n,f,p,w=PARTS[i];Fs.append(f+o);Ps.append(p);own+=[i]*len(f);o+=len(p)
Fs=np.concatenate(Fs);Ps=np.concatenate(Ps);own=np.array(own);u=obj('all',Ps,Fs);bpy.context.view_layer.objects.active=u;u.select_set(True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.002,area_weight=.6,correct_aspect=False,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=.0024,rotate=True);bpy.ops.object.mode_set(mode='OBJECT')
uv=np.zeros(len(u.data.loops)*2);u.data.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,4,2);assert len(uv)==len(Fs),(len(uv),len(Fs));bpy.data.objects.remove(u)
objs={}
for i,(mt,n,f,p,w) in enumerate(PARTS):
    if mt=='metal':continue
    ob=obj('low%d'%i,p,f);objs[i]=ob;l=ob.data.uv_layers.new(name='uv');l.data.foreach_set('uv',uv[own==i].ravel());ob.data.materials.append(bpy.data.materials.get('n_'+mt) or bmat('n_'+mt,*GRAIN[mt]))
def sel(a,*o):
    for x in bpy.context.selected_objects:x.select_set(False)
    for x in (a,*o):x.select_set(True)
    bpy.context.view_layer.objects.active=a
S.render.bake.margin=6;S.cycles.samples=6
for i in soft:
    mt,n,f,p,w=PARTS[i]
    if n in HIGH:
        hf,hq_=HIGH[n];h=obj('hi'+n,hq_,hf)
        if n in QUILT:l=h.data.uv_layers.new(name='quilt');l.data.foreach_set('uv',QUILT[n].reshape(-1,2).ravel());h.data.materials.append(bmat('q_'+n,*GRAIN[mt],True))
        else:h.data.materials.append(objs[i].data.materials[0])
        sel(objs[i],h);bpy.ops.object.bake(type='NORMAL',use_selected_to_active=True,cage_extrusion=.014,max_ray_distance=.036,margin=6,use_clear=False);h.hide_render=True
    else:sel(objs[i]);bpy.ops.object.bake(type='NORMAL',margin=6,use_clear=False)
a=np.zeros(NS*NS*4,'f4');nimg.pixels.foreach_get(a);nor=a.reshape(NS,NS,4)[::-1][...,:3]
# soft shadows on the points of every piece
reset();S=bpy.context.scene;w_=bpy.data.worlds.new('w');S.world=w_;w_.light_settings.distance=.10;S.cycles.samples=72;S.cycles.use_denoising=False;exec("def apose_(p,w):\n    T=np.zeros((len(p),4,4))\n    for i,b in enumerate(GB):\n        m=np.eye(4)\n        if b[0] in'AEH':s=1 if b[1]=='1' else -1;q=J['upperarm01.'+('L' if s>0 else 'R')];c,n=np.cos(s*ARM),np.sin(s*ARM);R=np.array([[c,-n,0],[n,c,0],[0,0,1.]]);m[:3,:3]=R;m[:3,3]=q-R@q\n        T+=w[:,i,None,None]*m\n    return np.einsum('nij,nj->ni',T[:,:3,:3],p)+T[:,:3,3]")
bm_=mat('s','c08a68');obj('body',apose_(P[:13380],WG[:13380]),F,bm_);O=[];BRD=HP[:,1]<chin[1]-.0;fb=(BRD[HF]).all(1);obj('beard',HP,HF[fb],bm_)
for i,(mt,n,f,p,w) in enumerate(PARTS):
    ob=obj('low%d'%i,p,f,mat('m','888888'));a=ob.data.color_attributes.new('ao','FLOAT_COLOR','POINT');ob.data.color_attributes.active_color=a;O.append(ob)
for x in bpy.context.selected_objects:x.select_set(False)
for x in O:x.select_set(True)
bpy.context.view_layer.objects.active=O[0];bpy.ops.object.bake(type='AO',target='VERTEX_COLORS');AO=[]
for ob,(mt,n,f,p,w) in zip(O,PARTS):
    c=np.zeros(len(p)*4,'f4');ob.data.color_attributes['ao'].data.foreach_get('color',c);c=c.reshape(-1,4)[:,0].astype(float);f=np.asarray(f);s=c*2;q=np.full(len(c),2.)
    for a in range(4):
        for b in(1,3):np.add.at(s,f[:,a],c[f[:,(a+b)%4]]);np.add.at(q,f[:,a],1)
    AO.append(s/q)
# ---------- pack
TONE={'sole':.50,'belt':1.0,'belt end':1.,'strap':1.05,'pouch':.92,'bracer':.80,'bracer strap':1.15,'boot strap':1.1,'boot cuff':1.12,'braid tie':.8,'collar':1.25,'hem':.95,'placket':1.,'toe cap':.62,'toe rim':.72,'lame':1.0,'rivet':1.15,'buckle':.80,'clasp':.75,'ring':.8}
b64=lambda a:base64.b64encode(a.tobytes()).decode();parts={}
def put(name,p,n,w,a,T,uv=None,morph=None,amax=1.):
    ix=np.argsort(-w,1)[:,:4];ww=np.take_along_axis(w,ix,1);ww=ww/ww.sum(1,keepdims=True);ww=np.round(ww*255).astype(int);ww[:,0]+=255-ww.sum(1);assert len(p)<65535
    q=dict(n=len(p),p=b64((p/2.5*32767).round().astype('<i2')),m=b64(np.round(n*127).astype('i1')),a=b64(np.round(a/amax*255).clip(0,255).astype('u1')),i=b64(T.astype('<u2')),j=b64(ix.astype('u1')),w=b64(ww.astype('u1')))
    if uv is not None:q['u']=b64((np.clip(uv,0,1)*65535).round().astype('<u2'))
    if morph is not None:q['b']=b64(np.round(morph/.05*32767).clip(-32767,32767).astype('<i2'))
    parts[name]=q;return len(T)
# the two braids hang on bones of their own (15 his right, 16 his left), turned by the game
def hang(p,w):
    k=sm(BR[0][1]+.010,BR[0][1]-.026,p[:,1])*(p[:,2]>chin[2]-.04)*(np.abs(p[:,0])<.075);o=np.zeros((len(p),17));o[:,2]=1-k;o[np.arange(len(p)),15+(p[:,0]>0)]=k;return o
wt=hang(HP,wt)
one2=np.eye(15)[2];cnt={}
cnt['skin']=put('skin',SP,SN,SW,SA,SI,SU,bl_);u,i=np.unique(eT,return_inverse=True);cnt['eye']=put('eye',eP[u],eN[u],np.tile(one2,(len(u),1)),np.ones(len(u)),i.reshape(-1,3),eU[u]);cnt['lash']=put('lash',lash['P'],vn(lash['P'],lash['T']),np.tile(one2,(len(lash['P']),1)),np.ones(len(lash['P'])),lash['T'],lash['U'],lb);cnt['hair']=put('hair',HP,HN,wt,HA,tri(HF),HU)
acc={}
for i,(mt,n,f,p,w) in enumerate(PARTS):
    f=np.asarray(f);p=CL[i][3];N=qn(p,f);sh=TONE.get(n,1.)*(.34+.66*np.clip(AO[i],0,1)**1.1);a=acc.setdefault(mt,dict(p=[],n=[],w=[],u=[],a=[],i=[],o=0))
    if mt=='metal':q=(p,N,w,None,sh);I=f
    else:U_=uv[own==i];c=np.concatenate([f.reshape(-1,1),np.round(U_.reshape(-1,2)*65535).astype(int)],1);kk,inv=np.unique(c,axis=0,return_inverse=True);v=kk[:,0];q=(p[v],N[v],w[v],kk[:,1:]/65535,sh[v]);I=inv.reshape(-1,4)
    a['p'].append(q[0]);a['n'].append(q[1]);a['w'].append(hang(q[0],q[2]) if n=='braid tie' else np.pad(q[2],((0,0),(0,2))));a['a'].append(q[4])
    if q[3] is not None:a['u'].append(q[3])
    a['i'].append(tri(I)+a['o']);a['o']+=len(q[0])
for mt in('coat','trim','pants','boot','leather','metal'):
    a=acc[mt];p,n,w=(np.concatenate(a[k]) for k in'pnw');cnt[mt]=put(mt,p,n,w,np.concatenate(a['a']),np.concatenate(a['i']),np.concatenate(a['u']) if a['u'] else None,amax=1.25)
def jpg(a,q,s):
    im=Image.fromarray((np.clip(a.astype('f4'),0,1)*255+.5).astype('u1')).resize((s,s),Image.LANCZOS);b=io.BytesIO();im.save(b,'JPEG',quality=q,subsampling=0);im.save(b.__class__(),'PNG') if 0 else None;return base64.b64encode(b.getvalue()).decode(),im
nor[nor[...,2]<.55]=(.5,.5,1);nj,ni=jpg(nor,80,NOUT);ni.save('nor.jpg')
B=lambda n:[round(float(x),4) for x in n];out={'bones':{'b':[0,0,0],'torso':B(J['spine03']),'head':B(J['neck02']),'J0':B(BR[0]+[0,.012,-.004]),'J1':B(BR[1]+[0,.012,-.004])}}
for s,q in(('0','R'),('1','L')):
    for a,b in(('L','upperleg01'),('N','lowerleg01'),('F','foot'),('A','upperarm01'),('E','lowerarm01'),('H','wrist')):out['bones'][a+s]=B(J[b+'.'+q])
# the loose coat of the other people is not used for him, but the game reads its outline: his own coat, sampled
si=[i for i,q in enumerate(PARTS) if q[1]=='skirt'][0];sp_=HIGH['skirt'][1].reshape(33,205,3)[::4][:, ::3][:,:69];wy=J['spine04'][1]+.01
out['skirt']=dict(rows=9,cols=69,cz=float(P[(np.abs(P[:,1]-wy)<.03)][:,2].mean()),y=float(wy),p=b64((sp_.reshape(-1,3)/2.5*32767).astype('<i2')))
out.update(grip=B(d['grip']),top=float(top),eye=B(eyc),neck=B(J['neck01']),waist=float(wy),skin=meta,parts=parts,nor=nj,fist=dict(at=int(FI['at']),n=int(FI['n']),p=b64((P[FI['v']]*[-1,1,1]/2.5*32767).round().astype('<i2')),m=b64((BN_[FI['v']]*[-1,1,1]*127).round().astype('i1'))))
json.dump(out,open(OUTF,'w'));Image.open(io.BytesIO(base64.b64decode(meta))).save('skin.jpg');print(cnt,'triangles',sum(cnt.values()));print('KB: all',os.path.getsize(OUTF)//1024,'face map',len(meta)//1024,'folds',len(nj)//1024,'hair',len(json.dumps(parts['hair']))//1024)
