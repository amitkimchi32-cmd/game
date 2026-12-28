# Builds mage.blend: the game's mage and staff, a rig with easy controls, and the staff attacks as actions.
# Only needed to start over, because it replaces mage.blend. To change a move, edit mage.blend and run export_moves.py.
import bpy,json,base64,os,math
import numpy as np
from mathutils import Vector as V,Matrix as M,Quaternion as Q,Euler
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));d=json.load(open(R+'/people/hero.json'));J=d['bones'];grip=V(d['grip'])
B=lambda p:V((p[0],-p[2],p[1]))                     # game (y up, faces +z) to Blender (z up, faces -y)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.fps=30
ORDER=['b','torso','head','L0','L1','N0','N1','F0','F1','A0','A1','E0','E1','H0','H1'];UP=dict(torso='b',head='torso',L0='b',L1='b',N0='L0',N1='L1',F0='N0',F1='N1',A0='torso',A1='torso',E0='A0',E1='A1',H0='E0',H1='E1')
arm=bpy.data.objects.new('Mage rig',bpy.data.armatures.new('Mage rig'));S.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm;arm.show_in_front=True
bpy.ops.object.mode_set(mode='EDIT');E=arm.data.edit_bones
def bone(n,a,b,up=None,roll=(0,0,1),deform=True):
    e=E.new(n);e.head=B(a);e.tail=B(b);e.align_roll(B(roll));e.use_deform=deform
    if up:e.parent=E[up]
    return e
hip=[0,1.0,0]
bone('ROOT',[0,0,0],[0,0,.4],roll=(0,1,0),deform=False)
end=dict(b=[0,1.11,0],torso=J['head'],head=[0,1.8,J['head'][2]])
for i in'01':end.update({'L'+i:J['N'+i],'N'+i:J['F'+i],'F'+i:[J['F'+i][0],.02,.2],'A'+i:J['E'+i],'E'+i:J['H'+i],'H'+i:[J['H'+i][0],J['H'+i][1]-.12,J['H'+i][2]]})
for n in ORDER:bone(n,hip if n=='b' else J[n],end[n],UP.get(n,'ROOT'))
bone('STAFF',list(grip),[grip[0],grip[1]+.5,grip[2]],'b',deform=False)
off=[J['H1'][i]-grip[i] for i in range(3)]
bone('HAND.R0',[grip[0],grip[1]-.42,grip[2]],[grip[0],grip[1]-.42,grip[2]+.1],'STAFF',(0,1,0),False)
bone('HAND.L1',list(grip),[grip[0],grip[1],grip[2]+.1],'STAFF',(0,1,0),False)
bone('FREE0',[-.26,.97,.1],[-.26,.97,.2],'torso',(0,1,0),False)
bone('SAIL',[0,2.4,0],[0,2.7,0],'b',(0,0,1),False)
bone('REACH0',[-.26,.97,.1],[-.26,.97,.2],'ROOT',(0,1,0),False)
bone('TIP',[grip[0],grip[1]+1.2,grip[2]],[grip[0],grip[1]+1.3,grip[2]],'STAFF',deform=False)
for i,x in(('0',-1),('1',1)):
    f=J['F'+i];bone('FOOT'+i,f,end['F'+i],'ROOT',(0,0,1),False);bone('KNEE'+i,[J['N'+i][0]+x*.05,.6,1.0],[J['N'+i][0]+x*.05,.7,1.0],'ROOT',deform=False);bone('ELBOW'+i,[x*.75,.75,-.55],[x*.75,.85,-.55],'torso',deform=False)
bpy.ops.object.mode_set(mode='POSE');pb=arm.pose.bones
def ik(b,base,tgt,pl):
    c=pb[b].constraints.new('IK');c.target=arm;c.subtarget=tgt;c.pole_target=arm;c.pole_subtarget=pl;c.chain_count=2;return c
for i,h in(('0','REACH0'),('1','HAND.L1')):
    ik('N'+i,'L'+i,'FOOT'+i,'KNEE'+i);ik('E'+i,'A'+i,h,'ELBOW'+i).name='hold staff'
    c=pb['F'+i].constraints.new('COPY_ROTATION');c.target=arm;c.subtarget='FOOT'+i
    c=pb['H'+i].constraints.new('DAMPED_TRACK');c.target=arm;c.subtarget='TIP';c.track_axis='TRACK_Z';c.influence=.6;c.name='grip'
for t,n in(('HAND.R0','on the staff'),('FREE0','free hand')):       # the arm reaches for REACH0, which sits on one of these two
    c=pb['REACH0'].constraints.new('COPY_LOCATION');c.target=arm;c.subtarget=t;c.name=n
for n in('N0','N1','E0','E1'):pb[n].lock_ik_y=pb[n].lock_ik_z=True       # knees and elbows are hinges
# Turn each limb's pole angle until the limb is not twisted: with the pole straight ahead of the knee, or straight behind the elbow, the bone must face as it does at rest
def twist(b):
    r=pb[b].bone.matrix_local.to_quaternion();q=pb[b].matrix.to_quaternion();ax=pb[b].bone.vector.normalized();ax=(pb[b].bone.matrix_local.to_3x3().col[1]).normalized();d=q@r.inverted();return 2*math.atan2(V((d.x,d.y,d.z)).dot(ax),d.w)
def to(b,p):pb[b].matrix=M.Translation(B(p))@pb[b].bone.matrix_local.to_3x3().to_4x4();bpy.context.view_layer.update()
for base,low,t,pl,z in(('L0','N0','FOOT0','KNEE0',1),('L1','N1','FOOT1','KNEE1',1),('A0','E0','FREE0','ELBOW0',-1),('A1','E1','HAND.L1','ELBOW1',-1)):
    c=[k for k in pb[low].constraints if k.type=='IK'][0];m=J[low];e=J[t[0:0]+dict(N0='F0',N1='F1',E0='H0',E1='H1')[low]];to(pl,[m[0],m[1],m[2]+z]);to(t,[e[0],e[1]+.1,e[2]]);best=(9,0)
    for k in range(-180,180,2):
        c.pole_angle=math.radians(k);bpy.context.view_layer.update();w=abs((twist(base)+math.pi)%math.tau-math.pi);best=min(best,(w,k))
    c.pole_angle=math.radians(best[1]);print('pole',low,best);pb[pl].matrix_basis.identity();pb[t].matrix_basis.identity()
ctl=['ROOT','SAIL','FREE0','b','torso','head','STAFF','FOOT0','FOOT1','HAND.R0','HAND.L1','KNEE0','KNEE1','ELBOW0','ELBOW1']
for g,ns,col in(('Controls',ctl,'THEME09'),('Body',[n for n in ORDER if n not in ctl]+['TIP','REACH0'],'THEME08')):
    c=arm.data.collections.new(g)
    for n in ns:c.assign(arm.data.bones[n]);arm.data.bones[n].color.palette=col
arm.data.collections['Body'].is_visible=False
for p in pb:p.rotation_mode='QUATERNION'
bpy.ops.object.mode_set(mode='OBJECT')
# ---- body mesh
raw=lambda s,t:np.frombuffer(base64.b64decode(s),t)
col=dict(skin='c08a68',coat='c8432f',trim='8a6a4a',pants='3a3540',boot='4a3022',leather='54361f',metal='c9a25a',eye='ffffff',lash='101010',hair='3a2430')
def mat(n,h):
    m=bpy.data.materials.new(n);c=[(int(h[i:i+2],16)/255)**2.2 for i in(0,2,4)]+[1];m.diffuse_color=c;m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=c;return m
for n,q in d['parts'].items():
    P=raw(q['p'],'<i2').reshape(-1,3)/32767*2.5;I=raw(q['i'],'<u2').reshape(-1,3);jj=raw(q['j'],'u1').reshape(-1,4);ww=raw(q['w'],'u1').reshape(-1,4)/255
    if n=='trim':I=I[~((I>=172)&(I<940)).any(1)]
    me=bpy.data.meshes.new(n);me.from_pydata([B(p) for p in P],[],I.tolist());me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(mat(n,col.get(n,'888888')));o=bpy.data.objects.new('mage '+n,me);S.collection.objects.link(o)
    vg=[o.vertex_groups.new(name=b) for b in ORDER]
    for k in range(4):
        for v in np.nonzero(ww[:,k]>0)[0]:vg[jj[v,k]].add([int(v)],float(ww[v,k]),'ADD')
    o.parent=arm;m=o.modifiers.new('rig','ARMATURE');m.object=arm;o.hide_select=True
cu=bpy.data.curves.new('staff','CURVE');cu.dimensions='3D';cu.bevel_depth=.0165;sp=cu.splines.new('POLY');pts=[(0,-1.02,0),(0,0,0),(0,.86,-.01),(0,1.08,-.03),(0,1.24,.03),(0,1.27,.14),(0,1.19,.215),(0,1.0,.215)];sp.points.add(len(pts)-1)
for a,p in zip(sp.points,pts):a.co=(*B(V(p)+grip),1)
cu.materials.append(mat('staff','5d3f29'));o=bpy.data.objects.new('staff',cu);S.collection.objects.link(o);o.hide_select=True;o.parent=arm;c=o.constraints.new('CHILD_OF');c.target=arm;c.subtarget='STAFF';c.inverse_matrix=(arm.matrix_world@arm.data.bones['STAFF'].matrix_local).inverted()
# ---- the glider's sail: the same shape the game draws. It is shrunk to nothing in every other move
vs=[];fs=[]
for j in range(11):
    for i in range(25):
        x=i/12-1;z=j/5-1;vs.append(B((x*2.2,2.4+.55-x*x*.75-z*z*.12-.03*math.sin(abs(x)*16),z*.85*(1-abs(x)*.55)-abs(x)*.35)))
        if i<24 and j<10:k=j*25+i;fs.append((k,k+1,k+26,k+25))
me=bpy.data.meshes.new('sail');me.from_pydata(vs,[],fs);me.materials.append(mat('sail','d8c8a6'));sail=bpy.data.objects.new('sail',me)
cu=bpy.data.curves.new('sail ropes','CURVE');cu.dimensions='3D';cu.bevel_depth=.005;cu.materials.append(mat('rope','5d3f29'))
for k in(-1,1):
    for e in(.5,1.7):
        sp=cu.splines.new('POLY');sp.points.add(1)
        for a,p in zip(sp.points,((k*.42,1.98,0),(k*e,2.9-(e/2.2)**2*.7,-.1))):a.co=(*B(p),1)
for o in(sail,bpy.data.objects.new('sail ropes',cu)):
    S.collection.objects.link(o);o.hide_select=True;o.parent=arm;c=o.constraints.new('CHILD_OF');c.target=arm;c.subtarget='SAIL';c.inverse_matrix=(arm.matrix_world@arm.data.bones['SAIL'].matrix_local).inverted()
# ---- the moves. Times are frames at 30 per second. Positions and angles use the game's axes: x to the mage's left, y up, z ahead.
rest={n:arm.data.bones[n].matrix_local.copy() for n in arm.data.bones.keys()}
C3=M(((1,0,0),(0,0,-1),(0,1,0)))
def rotG(q):return (C3@q.to_matrix()@C3.transposed())
def setrot(n,q,f):
    r=rest[n].to_3x3();p=pb[n];nq=(r.inverted()@rotG(q)@r).to_quaternion()
    if p.rotation_quaternion.dot(nq)<0:nq.negate()
    p.rotation_quaternion=nq;p.keyframe_insert('rotation_quaternion',frame=f)
def setloc(n,off,f):p=pb[n];p.location=rest[n].to_3x3().inverted()@B(off);p.keyframe_insert('location',frame=f)
eu=lambda a:Euler(a,'YXZ').to_quaternion()
def staff(f,pos,dr,roll=0):
    # aim the staff along dr. Its hook keeps facing up or ahead
    y=V(dr).normalized();z=V((0,1,0)) if abs(y.y)<.75 else V((0,0,1));x=y.cross(z).normalized();z=x.cross(y);m=M((x,y,z)).transposed()
    r=rest['STAFF'].to_3x3();p=pb['STAFF'];nq=(r.inverted()@(C3@m@C3.transposed())@r).to_quaternion()
    if p.rotation_quaternion.dot(nq)<0:nq.negate()
    p.rotation_quaternion=nq;p.keyframe_insert('rotation_quaternion',frame=f);setloc('STAFF',V(pos)-grip,f)
def body(f,hips=(0,0,0),b=(0,0,0),t=(0,0,0),h=(0,0,0),yaw=0,F0=(0,0,0),F1=(0,0,0),a0=0,a1=0):
    setloc('b',hips,f);setrot('b',eu(b),f);setrot('torso',eu(t),f);setrot('head',eu(h),f);p=pb['ROOT'];p.rotation_mode='XYZ';p.rotation_euler=(0,0,0)
    setloc('FOOT0',F0,f);setloc('FOOT1',F1,f)
    p.rotation_euler[2]=yaw;p.keyframe_insert('rotation_euler',frame=f)
# the second hand is either on the staff or free. It is keyed in every move
def sail_at(f,off,turn,size):setloc('SAIL',off,f);setrot('SAIL',eu(turn),f);pb['SAIL'].scale=size;pb['SAIL'].keyframe_insert('scale',frame=f)
def grip_with(two,f):
    if f==0:pb['SAIL'].scale=(.001,)*3;pb['SAIL'].keyframe_insert('scale',frame=0)
    c=pb['REACH0'].constraints['free hand'];c.influence=0 if two else 1;c.keyframe_insert('influence',frame=f);c=pb['H0'].constraints['grip'];c.influence=.6 if two else 0;c.keyframe_insert('influence',frame=f)
def free(f,p):setloc('FREE0',V(p)-V((-.26,.97,.1)),f)
def curves(a):return [c for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
def begin(n,marks):
    a=bpy.data.actions.new(n);a.use_fake_user=True;arm.animation_data_create();arm.animation_data.action=a
    for p in pb:p.rotation_quaternion=(1,0,0,0);p.location=(0,0,0)
    for k,v in marks.items():a.pose_markers.new(k).frame=v
    return a
def loop(a):
    for c in curves(a):
        c.modifiers.new('CYCLES')
        for k in c.keyframe_points:k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
        c.update()
# ---- keep the staff out of the body. For a frame, try small shifts and turns of the staff and take the smallest that leaves the body clear and both arms able to reach
_g=np.array([(x,y,z,a,e) for x in np.arange(-.12,.281,.04) for y in(-.08,0,.08) for z in np.arange(-.08,.241,.04) for a in np.arange(-.75,.751,.25) for e in np.arange(-.75,.751,.25)]);_g=_g[np.argsort(np.abs(_g[:,:3]).sum(1)+.22*np.abs(_g[:,3:]).sum(1))]
_c=np.abs(_g[:,:3]).sum(1)*1.6+.3*np.abs(_g[:,3:]).sum(1);_u=np.arange(-1.02,1.26,.04)
def _turn(a,e):
    # yaw and pitch in the game's axes
    ca,sa,ce,se=np.cos(a),np.sin(a),np.cos(e),np.sin(e);o=np.zeros_like(a)
    Y=np.stack([np.stack([ca,o,sa],-1),np.stack([o,o+1,o],-1),np.stack([-sa,o,ca],-1)],-2);X=np.stack([np.stack([o+1,o,o],-1),np.stack([o,ce,-se],-1),np.stack([o,se,ce],-1)],-2);return Y@X
_R=_turn(_g[:,3],_g[:,4]);_K=np.array(C3)
def clear_staff(fs,two=lambda f:False,end=None):
    def fix(f,soft):
        S.frame_set(f);bpy.context.view_layer.update();p=pb['STAFF'];tm=pb['torso'].matrix@pb['torso'].bone.matrix_local.inverted();ti=np.array(tm.inverted());m=np.array(p.matrix)
        G=lambda v:v@_K      # Blender to game axes
        o=G(ti[:3,:3]@m[:3,3]+ti[:3,3]);ax=G(ti[:3,:3]@m[:3,1]/np.linalg.norm(m[:3,1]))
        L=np.array(J['A1']);H=np.array(J['A0']);k2=np.arange(-.6,-.25,.04);tw=two(f)
        def cost(g,R_,c0):
            O=o+g[:,:3];A=R_@ax;P=O[:,None]+A[:,None]*_u[None,:,None];y=P[...,1];w=np.zeros(len(g))
            for y0,y1,rx_,rz in((.70,1.0,.215,.175),(1.0,1.22,.19,.16),(1.22,1.5,.2,.17),(1.5,1.84,.13,.15)):w=np.maximum(w,np.where((y>=y0)&(y<y1),1-np.hypot(P[...,0]/rx_,P[...,2]/rz),0).max(1))
            d1=np.linalg.norm(O-L,axis=1);c=c0+25*np.maximum(0,w)+14*np.maximum(0,d1-.55)+6*np.maximum(0,.24-d1)
            if tw:c=c+14*np.maximum(0,np.linalg.norm(O[:,None]+A[:,None]*k2[None,:,None]-H,axis=2).min(1)-.53)
            return c
        c1=cost(np.zeros((1,5)),np.eye(3)[None],np.zeros(1))[0]
        if c1<.02:return False                       # already clear
        O=o+_g[:,:3];c=cost(_g,_R,_c);i=int(c.argmin())
        if c1-c[i]<.02:return False
        Bk=lambda v:_K@v;tq=np.array(tm);N=np.eye(4);r=_K@_R[i]@_K.T;t3=tq[:3,:3];N[:3,:3]=t3@r@ti[:3,:3]@m[:3,:3];N[:3,3]=t3@Bk(O[i])+tq[:3,3];q0=p.rotation_quaternion.copy();p.matrix=M(N.tolist());bpy.context.view_layer.update()
        if p.rotation_quaternion.dot(q0)<0:p.rotation_quaternion=-p.rotation_quaternion
        p.keyframe_insert('location',frame=f);p.keyframe_insert('rotation_quaternion',frame=f);return True
    fs=sorted(fs);done=set(fs)
    for f in fs:fix(f,0)
    for step in(4,2,1):                # then the frames in between, coarse to fine
        for f in range(fs[0]+step,fs[-1],step):
            if f not in done and fix(f,1):done.add(f)
    return sorted(done)
def second_hand(fs):
    # the right hand always stays on the lower end of the staff, at least 24 cm from the left one, and never passes it. Along the move it takes the places that suit the arm with the least sliding
    ks=[-.24-i*.03 for i in range(13)];cost=[]
    for f in fs:
        S.frame_set(f);bpy.context.view_layer.update();m=pb['STAFF'].matrix;o,ax=m.translation,m.to_3x3().col[1].normalized();sh=pb['A0'].head
        cost.append([abs(d-.46)+max(0,d-.56)*8+max(0,.26-d)*4+abs(k+.36)*.15 for k in ks for d in[((o+ax*k)-sh).length]])
    best=[[(c,None) for c in cost[0]]]
    for c in cost[1:]:best.append([min((best[-1][j][0]+c[i]+abs(ks[i]-ks[j])*.7,j) for j in range(len(ks))) for i in range(len(ks))])
    i=min(range(len(ks)),key=lambda i:best[-1][i][0]);path=[]
    for q in reversed(best):path.append(ks[i]);i=q[i][1] if q[i][1] is not None else i
    for f,k in zip(fs,reversed(path)):p=pb['HAND.R0'];p.location=rest['HAND.R0'].to_3x3().inverted()@B((0,k+.42,0));p.keyframe_insert('location',frame=f)
def action(n,hits,end,keys):
    a=bpy.data.actions.new(n);a.use_fake_user=True;arm.animation_data_create();arm.animation_data.action=a
    for p in pb:p.rotation_quaternion=(1,0,0,0);p.location=(0,0,0)
    grip_with(True,0)
    for f,st,bd in keys:staff(f,*st);body(f,**bd)
    second_hand(clear_staff([k[0] for k in keys],lambda f:True))
    for i,h in enumerate(hits):a.pose_markers.new('hit%d'%i).frame=h
    a.pose_markers.new('end').frame=end;return a
G0=((.1,1.2,.36),(.06,.8,.6));g=dict(hips=(0,-.05,0),b=(.04,.1,0),t=(.05,.05,0),F0=(0,0,.12),F1=(0,0,-.14))
action('attack1',[6],15,[
 (0,G0,g),
 (3,((.36,1.3,.0),(.75,.62,-.5)),dict(hips=(.03,-.05,-.05),b=(0,.5,0),t=(-.04,.5,0),h=(0,-.8,0),F0=(0,0,.1),F1=(0,0,-.2))),
 (5,((.34,1.2,.26),(1,.18,.35)),dict(hips=(0,-.09,.04),b=(.08,.2,0),t=(.06,.15,0),h=(0,-.25,0),F0=(0,.05,.3),F1=(0,0,-.22))),
 (6,((.12,1.12,.42),(.25,.0,1)),dict(hips=(0,-.12,.1),b=(.12,-.1,0),t=(.1,-.2,0),h=(0,.2,0),F0=(0,0,.4),F1=(0,0,-.24))),
 (8,((-.2,1.08,.33),(-1,-.06,.35)),dict(hips=(-.02,-.13,.12),b=(.12,-.42,0),t=(.08,-.5,0),h=(0,.7,0),F0=(0,0,.42),F1=(0,.03,-.24))),
 (11,((-.25,1.1,.27),(-1,.1,-.05)),dict(hips=(-.02,-.11,.11),b=(.1,-.45,0),t=(.06,-.5,0),h=(0,.75,0),F0=(0,0,.42),F1=(0,.03,-.22))),
 (15,G0,g)])
action('attack2',[6],15,[
 (0,((-.22,1.1,.27),(-1,.1,.0)),dict(hips=(-.02,-.1,.05),b=(.08,-.4,0),t=(.05,-.45,0),h=(0,.7,0),F0=(0,0,.25),F1=(0,0,-.2))),
 (3,((-.24,1.24,.2),(-.85,.4,-.4)),dict(hips=(-.04,-.08,.0),b=(.02,-.55,0),t=(-.02,-.55,0),h=(0,.9,0),F0=(0,0,.25),F1=(0,.04,-.1))),
 (5,((-.1,1.12,.38),(-.85,.05,.6)),dict(hips=(0,-.12,.08),b=(.1,-.2,0),t=(.08,-.2,0),h=(0,.35,0),F0=(0,0,.15),F1=(0,.06,.2))),
 (6,((.08,1.06,.45),(-.1,-.04,1)),dict(hips=(0,-.15,.14),b=(.14,.1,0),t=(.1,.1,0),h=(0,-.1,0),F0=(0,0,.06),F1=(0,0,.4))),
 (8,((.31,1.05,.36),(1,-.02,.25)),dict(hips=(.02,-.15,.15),b=(.12,.45,0),t=(.08,.4,0),h=(0,-.7,0),F0=(0,.03,.02),F1=(0,0,.42))),
 (11,((.34,1.1,.31),(.95,.12,-.28)),dict(hips=(.02,-.12,.13),b=(.1,.5,0),t=(.05,.45,0),h=(0,-.8,0),F0=(0,.03,.02),F1=(0,0,.42))),
 (15,G0,g)])
T=math.tau
action('attack3',[6,12],21,[
 (0,((.33,1.1,.22),(1,.1,.2)),dict(hips=(0,-.1,0),b=(.06,.4,0),t=(.05,.35,0),h=(0,-.4,0),F0=(0,0,.1),F1=(0,0,-.1))),
 (3,((.36,1.15,.05),(1,.2,-.35)),dict(hips=(0,-.17,0),b=(.08,.55,0),t=(.04,.45,0),h=(0,-.7,0),F0=(0,0,.12),F1=(0,0,-.12),yaw=.35)),
 (6,((.2,1.05,.4),(.5,-.03,1)),dict(hips=(0,-.12,0),b=(.12,.05,0),t=(.08,.0,0),h=(0,-.1,0),F0=(.04,.1,.12),F1=(-.02,0,-.05),yaw=-T*.18)),
 (9,((.2,1.08,.41),(.45,.02,1)),dict(hips=(0,-.04,0),b=(.1,0,0),t=(.08,.0,0),h=(0,-.1,0),F0=(.05,.16,.05),F1=(-.05,.02,-.02),yaw=-T*.52)),
 (12,((.18,1.05,.42),(.3,-.03,1)),dict(hips=(0,-.1,0),b=(.12,-.05,0),t=(.08,-.05,0),h=(0,.0,0),F0=(0,.04,.18),F1=(0,.05,-.1),yaw=-T*.86)),
 (15,((-.1,1.0,.38),(-.8,-.08,.6)),dict(hips=(0,-.18,.05),b=(.14,-.35,0),t=(.08,-.3,0),h=(0,.5,0),F0=(0,0,.32),F1=(0,0,-.24),yaw=-T)),
 (21,G0,dict(g,yaw=-T))])
action('attack4',[12],27,[
 (0,G0,g),
 (4,((.2,1.2,.2),(.1,.9,-.2)),dict(hips=(0,-.2,0),b=(.12,.1,0),t=(.1,.1,0),h=(-.1,0,0),F0=(0,0,.12),F1=(0,0,-.14))),
 (8,((.06,1.72,.12),(.02,.45,-.9)),dict(hips=(0,.2,.05),b=(-.12,0,0),t=(-.28,0,0),h=(.25,0,0),F0=(0,.26,.1),F1=(0,.3,-.1))),
 (10,((.06,1.72,.3),(.0,.95,.35)),dict(hips=(0,.12,.12),b=(.02,0,0),t=(-.05,0,0),h=(.08,0,0),F0=(0,.12,.26),F1=(0,.16,-.12))),
 (12,((.05,.92,.55),(0,-.22,1)),dict(hips=(0,-.27,.16),b=(.3,0,0),t=(.32,0,0),h=(-.3,0,0),F0=(0,0,.42),F1=(0,0,-.2))),
 (17,((.05,.88,.54),(0,-.26,1)),dict(hips=(0,-.29,.16),b=(.3,0,0),t=(.34,0,0),h=(-.34,0,0),F0=(0,0,.42),F1=(0,0,-.2))),
 (27,G0,g)])
action('thrust',[7],18,[
 (0,G0,g),
 (4,((.36,1.17,-.02),(.0,.1,1)),dict(hips=(0,-.12,-.1),b=(.05,.6,0),t=(0,.35,0),h=(0,-.8,0),F0=(0,0,.15),F1=(0,0,-.25))),
 (7,((.12,1.16,.6),(-.02,.0,1)),dict(hips=(0,-.25,.25),b=(.18,-.35,0),t=(.12,-.3,0),h=(-.15,.55,0),F0=(0,0,.62),F1=(0,0,-.3))),
 (10,((.12,1.15,.6),(-.02,-.02,1)),dict(hips=(0,-.26,.26),b=(.18,-.36,0),t=(.12,-.3,0),h=(-.15,.55,0),F0=(0,0,.62),F1=(0,0,-.3))),
 (18,G0,g)])
air=dict(F0=(0,.32,.12),F1=(0,.4,-.22))
action('plunge',[10],24,[
 (0,((.1,1.4,.3),(.05,.9,.2)),dict(hips=(0,0,0),b=(-.05,0,0),t=(-.1,0,0),**air)),
 (5,((.05,1.72,.22),(0,-.9,.35)),dict(hips=(0,.05,0),b=(.0,0,0),t=(-.2,0,0),h=(.35,0,0),**air)),
 (8,((.04,1.62,.33),(0,-.96,.25)),dict(hips=(0,.05,0),b=(.12,0,0),t=(.05,0,0),h=(.25,0,0),**air)),
 (10,((.04,1.2,.42),(0,-.98,.18)),dict(hips=(0,-.36,.0),b=(.24,0,0),t=(.22,0,0),h=(-.1,0,0),F0=(0,0,.25),F1=(0,0,-.25))),
 (15,((.04,1.18,.42),(0,-.98,.18)),dict(hips=(0,-.38,.0),b=(.24,0,0),t=(.24,0,0),h=(-.12,0,0),F0=(0,0,.25),F1=(0,0,-.25))),
 (24,G0,g)])
exec(compile(open(os.path.dirname(os.path.abspath(__file__))+'/moves_more.py').read(),'moves_more.py','exec'))
arm.animation_data.action=bpy.data.actions['run'];sl=getattr(arm.animation_data,'action_suitable_slots',None)
if sl and not arm.animation_data.action_slot:arm.animation_data.action_slot=sl[0]
S.frame_start=0;S.frame_end=24;S.frame_set(0)
li=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN'));li.data.energy=3;li.rotation_euler=(.8,.2,.5);S.collection.objects.link(li)
for f in('export_moves.py',):
    t=bpy.data.texts.new(f);t.write(open(os.path.dirname(os.path.abspath(__file__))+'/'+f).read())
bpy.ops.wm.save_as_mainfile(filepath=os.path.dirname(os.path.abspath(__file__))+'/mage.blend',compress=True)
