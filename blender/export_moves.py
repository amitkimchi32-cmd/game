# Turns every action in mage.blend into people/moves.json, which build.py puts in the game.
# In Blender: open the Scripting tab, pick export_moves.py and press Run. Or: blender -b mage.blend -P export_moves.py
import bpy,json,os
from mathutils import Matrix as M,Vector as V
HERE=os.path.dirname(bpy.data.filepath) if bpy.data.filepath else os.path.dirname(os.path.abspath(__file__));OUT=os.path.join(os.path.dirname(HERE),'people','moves.json')
arm=bpy.data.objects['Mage rig'];S=bpy.context.scene;C=M(((1,0,0),(0,0,-1),(0,1,0)));CT=C.transposed();was=arm.animation_data.action
UP=dict(torso='b',head='torso',L0='b',L1='b',N0='L0',N1='L1',F0='N0',F1='N1',A0='torso',A1='torso',E0='A0',E1='A1',H0='E0',H1='E1',STAFF='H1');ORDER=['b','torso','head','L0','L1','N0','N1','F0','F1','A0','A1','E0','E1','H0','H1','STAFF'];out={}
# a move that leaves a joint alone keeps it as the move before left it, so the order matters: moves added later go last, the men's own moves (_m) after everything
LATER=('crouch','roll','sneak','attack1','attack2','attack3','attack4')
# the casts do not say where the knees point: they took it from the sprint before them. This is what they took, so that the sprint can change without them
KNEES={'KNEE0':[0.08485,0.17841,0.03872],'KNEE1':[-0.01578,-0.47218,-0.65485]}
def knees():
    for n,l in KNEES.items():arm.pose.bones[n].location=l
start=1;LEFT={}
for a in sorted(bpy.data.actions,key=lambda a:2 if a.name.endswith('_m') else a.name in LATER):
    arm.animation_data.action=a
    if hasattr(arm.animation_data,'action_suitable_slots') and arm.animation_data.action_suitable_slots:arm.animation_data.action_slot=arm.animation_data.action_suitable_slots[0]
    if start:knees();start=0
    # a man's move takes the joints it leaves alone (where the staff elbow points) from the woman's move of the same name, not from whatever came before
    for n,(l,q) in LEFT.get(a.name[:-2] if a.name.endswith('_m') else '',{}).items():arm.pose.bones[n].location=l;arm.pose.bones[n].rotation_quaternion=q
    mk={m.name:m.frame for m in a.pose_markers};end=int(mk.get('end',a.frame_range[1]));fr=[];sl=[];gr=[];loop='loop' in mk
    for f in range(end+1):
        S.frame_set(f);bpy.context.view_layer.update();D={};row=[]
        if f==0:LEFT[a.name]={p.name:(p.location.copy(),p.rotation_quaternion.copy()) for p in arm.pose.bones}
        for n in ORDER:
            p=arm.pose.bones[n];D[n]=p.matrix.to_3x3().normalized()@p.bone.matrix_local.to_3x3().inverted()
        for n in ORDER:
            L=D[UP[n]].inverted()@D[n] if n in UP else D[n]
            if n[0]=='F':L=D[UP[n]].inverted()@D[n]
            q=(CT@L@C).to_quaternion();row+=[round(x,3) for x in(q.x,q.y,q.z,q.w)]
        p=arm.pose.bones['b'];t=CT@(p.matrix.translation-D['b']@p.bone.matrix_local.translation);fr.append(row+[round(x,4) for x in t])
        w=1-arm.pose.bones['REACH0'].constraints['free hand'].influence;st=arm.pose.bones['STAFF'].matrix;gr.append([round((arm.pose.bones['HAND.R0'].matrix.translation-st.translation).dot(st.to_3x3().col[1].normalized()),3),round(w,3)] if w>.01 else 0)      # where on the staff the right hand holds, and how firmly
        if 'sail' in mk:                      # the glider's sail, as the hips see it: place, turn, size
            p=arm.pose.bones['SAIL'];b=arm.pose.bones['b'];m=(b.matrix@b.bone.matrix_local.inverted()).inverted()@p.matrix;o=CT@m.translation;q=(CT@(m.to_3x3().normalized()@p.bone.matrix_local.to_3x3().inverted())@C).to_quaternion()
            sl.append([round(x,3) for x in(*o,q.x,q.y,q.z,q.w,*m.to_scale())])
    out[a.name]=dict(**(dict(loop=1) if loop else {}),**(dict(sail=sl) if sl else dict(g=gr) if any(gr) else {}),**(dict(stride=a['stride']) if 'stride' in a else {}),**(dict(go=json.loads(a['go'])) if 'go' in a else {}),**(dict(limbs=json.loads(a['limbs'])) if 'limbs' in a else {}),n=end,hit=sorted(v for k,v in mk.items() if k.startswith('hit')),f=fr)
    if a.name=='run':knees()
arm.animation_data.action=was;json.dump(out,open(OUT,'w'),separators=(',',':'));print('moves saved:',{k:v['n'] for k,v in out.items()},os.path.getsize(OUT),'bytes')
