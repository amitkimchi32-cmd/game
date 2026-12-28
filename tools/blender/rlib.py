# small Blender helpers: game space is y up, faces +z
import os,bpy,math,numpy as np
from mathutils import Vector as V,Matrix as M
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);import addon_utils;addon_utils.enable('cycles');bpy.context.scene.render.engine='CYCLES'
g2b=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1)
b2g=lambda p:np.stack([p[...,0],p[...,2],-p[...,1]],-1)
def mat(n,c,ro=.8,me=0):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*[((int(c[i:i+2],16)/255)**2.2) for i in(0,2,4)],1);b.inputs['Roughness'].default_value=ro;b.inputs['Metallic'].default_value=me;return m
def obj(n,p,f,m=None,smooth=True):
    me=bpy.data.meshes.new(n);me.from_pydata(g2b(np.asarray(p,float)).tolist(),[],[list(map(int,dict.fromkeys(q))) for q in np.asarray(f).tolist()] if not isinstance(f,list) else f);me.update()
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o)
    if m:me.materials.append(m)
    return o
def shots(out,views,size=(420,620),samples=12,fov=30):
    S=bpy.context.scene;S.cycles.samples=samples;S.cycles.use_denoising=False;S.render.resolution_x,S.render.resolution_y=size;S.view_settings.view_transform='Standard'
    try:S.cycles.use_denoising=True
    except Exception:pass
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.72,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
    l=bpy.data.lights.new('s','SUN');l.energy=3;l.angle=.1;lo=bpy.data.objects.new('s',l);S.collection.objects.link(lo);lo.rotation_euler=(.8,.3,.5)
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(c);S.camera=c;c.data.angle=math.radians(fov);c.data.clip_start=.01;S.render.image_settings.file_format='JPEG'
    for i,(e,t) in enumerate(views):
        e,t=V(g2b(np.array(e,float))),V(g2b(np.array(t,float)));c.location=e;c.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler();S.render.filepath=os.path.abspath(f'{out}{i}.jpg');bpy.ops.render.render(write_still=True)
