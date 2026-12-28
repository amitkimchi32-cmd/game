# Step 4: lay all clothes out on one texture, bake folds and shading in Blender, and write people/hero.json
import sys;sys.path.insert(0,'.')
from rlib import *
import pickle,json,base64,io,time
_a=sys.argv;sys.argv=['x','none'];exec(open('wear1.py').read().split("which=sys.argv[1]")[0]);sys.argv=_a
t0=time.time();PARTS,HIGH=pickle.load(open('parts.pkl','rb'));NS=2048;AS=1024
reset();S=bpy.context.scene;S.cycles.use_denoising=False
GRAIN=dict(coat=(420,.00035),trim=(520,.0003),pants=(460,.0003),boot=(150,.0006),leather=(170,.0006),scarf=(300,.0006))
def bmat(n,img,sc,h):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;t=N.new('ShaderNodeTexImage');t.image=img;N.active=t
    if h:
        c=N.new('ShaderNodeTexCoord');a=N.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=sc;a.inputs['Detail'].default_value=5;b=N.new('ShaderNodeBump');b.inputs['Distance'].default_value=h*6;b.inputs['Strength'].default_value=.55;L.new(c.outputs['Object'],a.inputs['Vector']);L.new(a.outputs[0],b.inputs['Height']);L.new(b.outputs[0],N['Principled BSDF'].inputs['Normal'])
    return m
nimg=bpy.data.images.new('nor',NS,NS,float_buffer=True);nimg.colorspace_settings.name='Non-Color';nimg.generated_color=(.5,.5,1,1);aimg=bpy.data.images.new('ao',AS,AS);aimg.colorspace_settings.name='Non-Color';aimg.generated_color=(1,1,1,1)
# one mesh to unwrap, so every piece gets its own room
soft=[(i,q) for i,q in enumerate(PARTS) if q[0]!='metal'];F=[];P=[];own=[];o=0
for i,(mt,n,f,p,w) in soft:F.append(f+o);P.append(p);own+=[i]*len(f);o+=len(p)
F=np.concatenate(F);P=np.concatenate(P);u=obj('all',P,F);own=np.array(own);bpy.context.view_layer.objects.active=u;u.select_set(True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0018,area_weight=.6,correct_aspect=False,scale_to_bounds=False);bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=.0022,rotate=True);bpy.ops.object.mode_set(mode='OBJECT')
uv=np.zeros(len(u.data.loops)*2);u.data.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,4,2);assert len(uv)==len(F);print('unwrapped',round(time.time()-t0),'s, used up to',uv.max(0).max(0),flush=True);bpy.data.objects.remove(u)
objs={};body=obj('body',apose(P0,WG)[:13380],BF,mat('s','c08a68'))
for i,(mt,n,f,p,w) in enumerate(PARTS):
    ob=obj('low%d'%i,p,f);objs[i]=ob
    if mt=='metal':ob.data.materials.append(mat('me','c9a25a'));continue
    l=ob.data.uv_layers.new(name='uv');l.data.foreach_set('uv',uv[own==i].ravel());ob.data.materials.append(bpy.data.materials.get('n_'+mt) or bmat('n_'+mt,nimg,*GRAIN[mt]))
S.render.bake.margin=6;S.render.bake.use_clear=False
def sel(a,*o):
    for x in bpy.context.selected_objects:x.select_set(False)
    for x in (a,*o):x.select_set(True)
    bpy.context.view_layer.objects.active=a
S.cycles.samples=4
hi={}
for i,(mt,n,f,p,w) in soft:
    if n in HIGH:
        hf,hp=HIGH[n];h=obj('hi'+n,hp,hf,objs[i].data.materials[0]);m=h.modifiers.new('s','SUBSURF');m.levels=m.render_levels=1;hi[i]=h;sel(objs[i],h);bpy.ops.object.bake(type='NORMAL',use_selected_to_active=True,cage_extrusion=.012,max_ray_distance=.03,margin=6,use_clear=False);h.hide_render=True
    else:sel(objs[i]);bpy.ops.object.bake(type='NORMAL',margin=6,use_clear=False)
print('folds baked',round(time.time()-t0),'s',flush=True)
for m in bpy.data.materials:
    if m.name.startswith('n_'):
        N=m.node_tree.nodes;t=[x for x in N if x.type=='TEX_IMAGE'][0];t.image=aimg
        for l in list(m.node_tree.links):
            if l.to_socket.name=='Normal':m.node_tree.links.remove(l)
w_=bpy.data.worlds.new('w');S.world=w_;w_.light_settings.distance=.11;S.cycles.samples=40
for i,_ in soft:sel(objs[i]);bpy.ops.object.bake(type='AO',margin=5,use_clear=False)
print('shading baked',round(time.time()-t0),'s',flush=True)
def px(im,n):a=np.zeros(n*n*4,'f4');im.pixels.foreach_get(a);return a.reshape(n,n,4)[::-1]
nor=px(nimg,NS)[...,:3];ao=px(aimg,AS)[...,0];np.savez('tex.npz',nor=nor.astype('f2'),ao=ao.astype('f2'));pickle.dump((uv,own),open('uv.pkl','wb'))
