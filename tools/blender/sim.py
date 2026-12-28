import sys;sys.path.insert(0,".");import mfix
# Fire simulated in Blender: python sim.py boom|flame|smoke [resolution]  ->  sim_<kind>.npz (density, flame and heat of every frame, seen from the front)
import bpy,numpy as np,sys,time,os,math
kind=sys.argv[1];RES=int(sys.argv[2]) if len(sys.argv)>2 else 64;N=dict(boom=42,flame=46,smoke=32)[kind]
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.frame_start=1;S.frame_end=N;S.render.fps=24
size=dict(boom=(3.4,3.4,3.4),flame=(1.6,1.6,2.8),smoke=(3,3,3))[kind]
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,size[2]/2));D=bpy.context.object;D.scale=size;bpy.ops.object.transform_apply(scale=True,location=False)
m=D.modifiers.new('f','FLUID');m.fluid_type='DOMAIN';d=m.domain_settings;d.domain_type='GAS';d.resolution_max=RES;d.cache_directory=os.path.abspath('cache_'+kind);d.cache_type='REPLAY';d.cache_frame_start=1;d.cache_frame_end=N;d.use_adaptive_domain=False
for a in('front','back','left','right','top','bottom'):setattr(d,'use_collision_border_'+a,a=='bottom' and kind!='flame')
d.time_scale=dict(boom=1.0,flame=.9,smoke=.9)[kind];d.vorticity=dict(boom=.45,flame=.5,smoke=.35)[kind];d.alpha=dict(boom=.5,flame=.7,smoke=.4)[kind];d.beta=dict(boom=1.2,flame=1.6,smoke=.7)[kind];d.use_dissolve_smoke=True;d.dissolve_speed=dict(boom=46,flame=14,smoke=34)[kind];d.use_dissolve_smoke_log=True
d.burning_rate=dict(boom=.36,flame=1.25,smoke=.7)[kind];d.flame_smoke=dict(boom=1.1,flame=.25,smoke=1)[kind];d.flame_vorticity=dict(boom=.8,flame=.9,smoke=.3)[kind];d.flame_max_temp=2.6;d.flame_ignition=1.4
rng=np.random.default_rng(4)
def src(loc,r,typ,vel,first,last,fuel=1.):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r,location=loc);o=bpy.context.object
    for v in o.data.vertices:v.co*=1+.22*math.sin(v.co.x*17/r*.3+loc[0]*9)*math.cos(v.co.z*13/r*.3)
    q=o.modifiers.new('f','FLUID');q.fluid_type='FLOW';f=q.flow_settings;f.flow_type=typ;f.flow_behavior='INFLOW';f.fuel_amount=fuel;f.density=1;f.temperature=1.5;f.use_initial_velocity=True;f.velocity_coord=vel;f.velocity_normal=dict(boom=2.2,flame=.15,smoke=1.6)[kind]
    f.use_inflow=True;f.keyframe_insert('use_inflow',frame=first)
    if last:f.use_inflow=False;f.keyframe_insert('use_inflow',frame=last)
if kind=='boom':
    src((0,0,1.0),.46,'BOTH',(0,0,.5),1,5,1.8)
    for i in range(12):
        z=1-2*(i+.5)/12;a=i*2.39996;r=math.sqrt(1-z*z);v=(math.cos(a)*r,math.sin(a)*r,z*.8+.25);k=.85+.3*rng.random();src((v[0]*.5,v[1]*.5,1.02+v[2]*.42),.2+.07*rng.random(),'BOTH',tuple(3.1*k*x for x in v),1,4+i%2,1.6)
elif kind=='flame':
    for x,y,r in((0,0,.2),(.2,.07,.12),(-.19,-.05,.13),(.05,-.19,.1),(-.06,.18,.1)):src((x,y,.2),r,'FIRE',(x*1.5,y*1.5,.5),1,0,.8+r)
else:
    for i in range(12):
        z=1-2*(i+.5)/12;a=i*2.39996;r=math.sqrt(1-z*z);v=(math.cos(a)*r,math.sin(a)*r,z*.7+.2);src((v[0]*.4,v[1]*.4,1.05+v[2]*.4),.25+.06*rng.random(),'SMOKE',tuple(2.2*x for x in v),1,4+i%2)
t0=time.time();out=[]
for f in range(1,N+1):
    S.frame_set(f);e=D.evaluated_get(bpy.context.evaluated_depsgraph_get()).modifiers['f'].domain_settings;r=tuple(e.domain_resolution);n=r[0]*r[1]*r[2]
    g=[]
    for k in('density_grid','flame_grid','temperature_grid'):
        a=np.array(getattr(e,k),'f4');g.append(a.reshape(r[::-1]) if len(a)==n else np.zeros(r[::-1],'f4'))
    out.append(np.stack(g).astype('f2'))
    if f in(2,8) or f%12==0:print(kind,f,r,[round(float(x.max()),2) for x in g],round(time.time()-t0,1),'s',flush=True)
np.savez('sim_%s.npz'%kind,v=np.array(out))
sys.stdout.flush();os._exit(0)
