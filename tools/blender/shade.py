# Step 4b: soft shadows baked straight onto the points of each piece (no texture, so no specks at its seams)
import sys;sys.path.insert(0,'.')
from rlib import *
import pickle
_a=sys.argv;sys.argv=['x','none'];exec(open('wear1.py').read().split("which=sys.argv[1]")[0]);sys.argv=_a
PARTS,HIGH=pickle.load(open('parts.pkl','rb'));reset();S=bpy.context.scene;obj('body',apose(P0,WG)[:13380],BF,mat('s','c08a68'));O=[]
for i,(mt,n,f,p,w) in enumerate(PARTS):
    o=obj('low%d'%i,p,f);o.data.materials.append(mat('m','888888')) if not i else o.data.materials.append(bpy.data.materials['m']);a=o.data.color_attributes.new('ao','FLOAT_COLOR','POINT');o.data.color_attributes.active_color=a;O.append(o)
w_=bpy.data.worlds.new('w');S.world=w_;w_.light_settings.distance=.11;S.cycles.samples=96;S.cycles.use_denoising=False;out=[]
for x in bpy.context.selected_objects:x.select_set(False)
for o in O:o.select_set(True)
bpy.context.view_layer.objects.active=O[0];bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
for o,(mt,n,f,p,w) in zip(O,PARTS):
    c=np.zeros(len(p)*4,'f4');o.data.color_attributes['ao'].data.foreach_get('color',c);c=c.reshape(-1,4)[:,0].astype(float);f=np.asarray(f)
    for _ in range(2 if n in HIGH else 1):
        s=c*2;k=np.full(len(c),2.)
        for a in range(4):
            for b in(1,3):np.add.at(s,f[:,a],c[f[:,(a+b)%4]]);np.add.at(k,f[:,a],1)
        c=s/k
    out.append(c)
pickle.dump(out,open('ao.pkl','wb'));print('points',sum(map(len,out)),'mean',np.concatenate(out).mean(),'jacket',[round(float(x),2) for x in np.percentile(out[0],[1,10,50,90])])
