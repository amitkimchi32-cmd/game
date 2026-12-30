# Makes stylized low-poly weapons and saves each one as its own .glb file: sword, bow, arrow, mage staff, starter staff and axe.
#   blender -b -P tools/blender/weapons.py -- [output folder] [--preview picture.png]
#   python tools/blender/weapons.py [output folder] [--preview picture.png]       (with pip install bpy)
# Sizes are metres. The origin (0,0,0) of every weapon is where the hand holds it. In Blender the weapons point up (+Z) and
# the bow shoots towards -Y. In the .glb files, as in three.js, Unity and Godot importers, up is +Y and the bow shoots towards +Z.
import bpy,bmesh,math,os,random,sys
from mathutils import Vector as V

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [] if bpy.app.binary_path else sys.argv[1:]
PREVIEW=None
if '--preview' in args:
    i=args.index('--preview');PREVIEW=os.path.abspath(args[i+1]);del args[i:i+2]
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT=os.path.abspath(args[0]) if args else os.path.join(ROOT,'weapons')

# ---- materials: colour, metallic, roughness, glow
MATS=dict(
    steel=('9aa6b4',1,.34,0),edge=('e2e9f0',1,.2,0),iron=('4d535c',1,.5,0),gold=('d9a441',1,.32,0),
    wood=('7a4a26',0,.75,0),wood_dark=('4a2b17',0,.8,0),wood_light=('b98a55',0,.7,0),leather=('3c2218',0,.85,0),
    string=('e6dcc0',0,.9,0),feather=('b8322a',0,.9,0),feather_pale=('efe6d2',0,.9,0),ruby=('c0182c',0,.15,0),crystal=('4fc3ff',0,.12,2.5),
    branch=('8c6a45',0,.85,0),branch_cut=('cfae7c',0,.8,0),cord=('b39a6b',0,.95,0),cloth=('5d6b4a',0,.95,0),rough_stone=('7f9db0',0,.45,.25),
    wood_ash=('5f422b',0,.75,0),wood_worn=('86643f',0,.6,0),steel_dark=('7d8894',1,.45,0),leather_pale=('5a3a26',0,.8,0))
def linear(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return[x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c]+[1]
def material(n):
    m=bpy.data.materials.get(n)
    if m:return m
    h,metal,rough,glow=MATS[n];m=bpy.data.materials.new(n);m.use_nodes=True;c=linear(h);m.diffuse_color=c
    b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=c;b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
    if glow:b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=glow
    return m

# ---- one weapon is one mesh, built from closed parts
class Weapon:
    def __init__(s,name):s.name=name;s.bm=bmesh.new();s.mats=[]
    def slot(s,m):
        if m not in s.mats:s.mats.append(m)
        return s.mats.index(m)
    def loft(s,rings,mat):
        """Skin a row of rings. A ring with one point is a tip. mat is a material, or a function of (ring, side)."""
        pick=mat if callable(mat) else lambda r,k:mat
        vs=[[s.bm.verts.new(p) for p in r] for r in rings];new=[]
        def face(p,r,k):
            f=s.bm.faces.new(p);f.material_index=s.slot(pick(r,k));new.append(f)
        for r,(a,b) in enumerate(zip(vs,vs[1:])):
            n=max(len(a),len(b))
            for k in range(n):
                j=(k+1)%n
                if len(a)==1:face((a[0],b[j],b[k]),r,k)
                elif len(b)==1:face((a[k],a[j],b[0]),r,k)
                else:face((a[k],a[j],b[j],b[k]),r,k)
        if len(vs[0])>2:face(vs[0][::-1],0,0)
        if len(vs[-1])>2:face(vs[-1],len(vs)-2,0)
        bmesh.ops.recalc_face_normals(s.bm,faces=new)
    def tube(s,path,sizes,mat,sides=6,side=V((1,0,0)),turn=0,box=False):
        """A tube along a path. sizes: radius, or (half width along side, half thickness). Size 0 at an end makes a tip."""
        path=[V(p) for p in path];rings=[]
        for i,p in enumerate(path):
            t=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized();u=(side-t*side.dot(t)).normalized();w=t.cross(u)
            z=sizes[i] if isinstance(sizes,(list,tuple)) else sizes;a,b=z if isinstance(z,tuple) else (z,z)
            if a==0:rings.append([p]);continue
            if box:rings.append([p+u*x*a+w*y*b for x,y in((1,1),(-1,1),(-1,-1),(1,-1))])
            else:rings.append([p+u*math.cos(q)*a+w*math.sin(q)*b for q in(turn+k*math.tau/sides for k in range(sides))])
        s.loft(rings,mat)
    def lathe(s,prof,mat,sides=8,turn=None):
        """prof: (height, radius) from bottom to top, round the Z axis."""
        t=math.pi/sides if turn is None else turn
        s.loft([[V((0,0,z))] if r==0 else [V((r*math.cos(t+k*math.tau/sides),r*math.sin(t+k*math.tau/sides),z)) for k in range(sides)] for z,r in prof],mat)
    def wrap(s,z0,z1,n,r,mat,sides=8,at=lambda z:V((0,0,0)),flat=1):
        """Leather wound round a grip: a row of small ridges."""
        h=(z1-z0)/n
        for i in range(n):
            a=z0+i*h;s.loft([[at(z)+V((q*math.cos(k*math.tau/sides),q*flat*math.sin(k*math.tau/sides),z)) for k in range(sides)] for z,q in((a,r*.9),(a+h*.5,r*1.07),(a+h*.98,r*.9))],mat)
    def done(s):
        me=bpy.data.meshes.new(s.name);s.bm.normal_update();s.bm.to_mesh(me);s.bm.free()
        for m in s.mats:me.materials.append(material(m))
        for p in me.polygons:p.use_smooth=False          # flat facets: the low-poly look
        o=bpy.data.objects.new(s.name,me);bpy.context.scene.collection.objects.link(o);return o

def sword():
    w=Weapon('sword')
    # blade: a flat face in the middle and a bright bevel along each edge
    def cut(z,a,t):return[V(p) for p in((a,0,z),(a*.55,t,z),(-a*.55,t,z),(-a,0,z),(-a*.55,-t,z),(a*.55,-t,z))]
    w.loft([cut(.115,.034,.0085),cut(.16,.038,.0085),cut(.62,.031,.007),cut(.80,.027,.006),[V((0,0,.93))]],lambda r,k:'steel' if k in(1,4) else 'edge')
    # crossguard: bends towards the blade and widens at the ends
    X=[-.125,-.108,-.06,0,.06,.108,.125];w.tube([(x,0,.105+1.5*x*x) for x in X],[(.014,.013),(.017,.017),(.010,.011),(.017,.016),(.010,.011),(.017,.017),(.014,.013)],'gold',side=V((0,1,0)),box=True)
    w.lathe([(-.092,.0135),(.094,.0135)],'wood_dark');w.wrap(-.085,.085,8,.0165,'leather')
    w.lathe([(-.150,.013),(-.142,.024),(-.120,.031),(-.098,.024),(-.090,.015)],'gold')
    for y in(-1,1):w.loft([[V((.012*math.cos(k*math.tau/6),y*.026,-.120+.012*math.sin(k*math.tau/6))) for k in range(6)],[V((0,y*.037,-.120))]],'ruby')
    return w.done()

def bow():
    w=Weapon('bow');H=.66
    # the limbs bend back towards the archer (+Y), and the tips curl ahead again
    def y(t):t=abs(t);return .21*t**1.7-(.55*(t-.8)**1.5 if t>.8 else 0)
    P=lambda t:V((0,y(t),H*t));T=[-1,-.93,-.82,-.68,-.5,-.32,-.2,-.13,0,.13,.2,.32,.5,.68,.82,.93,1]
    w.tube([P(t) for t in T],[(.0205-.0115*abs(t),.0145-.0065*abs(t)) if abs(t)>.15 else (.0135,.0145) for t in T],'wood',box=True)
    N=.93
    for k in(-1,1):
        w.tube([P(k*t) for t in(.965,1,1.035)],[(.0115,.0105),(.0115,.0105),(.005,.005)],'iron',box=True)          # tip caps
        for t in(.2,.60):w.tube([P(k*(t-.014)),P(k*(t+.014))],(.0245-.0115*t,.0185-.0065*t),'gold',box=True)          # bands
    w.wrap(-.082,.082,8,.0245,'leather',at=lambda z:V((0,y(z/H),0)),flat=1.05)
    w.tube([(.018,-.004,.094),(.040,-.004,.098)],[(.005,.009),(.004,.007)],'wood_dark',side=V((0,0,1)),box=True)          # arrow rest
    a,b=P(-N),P(N);w.tube([a,b],.0022,'string',sides=4)
    for q in(a,b):w.tube([q+V((0,0,-.012)),q+V((0,0,.012))],.0125,'string',sides=6)          # where the string is tied on
    m=(a+b)/2;w.tube([m+V((0,0,.05)),m+V((0,0,.125))],.0036,'leather',sides=5)          # where the arrow is nocked
    return w.done()

def arrow():
    # held at the nock, so the origin is there. It points up (+Z)
    w=Weapon('arrow');L=.72
    w.lathe([(.012,.0052),(L,.0052)],'wood_light',6)
    w.lathe([(-.004,.0045),(.004,.0078),(.022,.0078),(.028,.0055)],'wood_dark',6)
    for z in(.036,.178):w.lathe([(z,.0066),(z+.012,.0066)],'string',6)
    w.lathe([(L-.03,.0072),(L+.008,.0082)],'iron',6)
    w.loft([[V((.0035,0,L)),V((0,.0035,L)),V((-.0035,0,L)),V((0,-.0035,L))],[V(p) for p in((.024,0,L+.012),(0,.0065,L+.016),(-.024,0,L+.012),(0,-.0065,L+.016))],[V(p) for p in((.014,0,L+.05),(0,.005,L+.05),(-.014,0,L+.05),(0,-.005,L+.05))],[V((0,0,L+.095))]],'edge')
    for i in range(3):
        a=math.pi/2+i*math.tau/3;d=V((math.cos(a),math.sin(a),0));n=V((-d.y,d.x,0))*.0011
        o=[d*.004+V((0,0,.046)),d*.029+V((0,0,.040)),d*.031+V((0,0,.066)),d*.022+V((0,0,.125)),d*.004+V((0,0,.180))]
        w.loft([[p-n for p in o],[p+n for p in o]],'feather' if i==0 else 'feather_pale')
    return w.done()

def staff():
    w=Weapon('mage_staff');R=random.Random(7);TOP=.985
    # a branch: a little crooked, thicker towards the head. It is straight and thin wherever the hands hold it (see STAFF SIZES in README.txt)
    zs=[-.97,-.81,-.67,-.40,-.13,.13,.27,.44,.62,.80,TOP];off={z:V((R.uniform(-.011,.011),R.uniform(-.011,.011),0)) if z>.2 or -.9<z<-.7 else V((0,0,0)) for z in zs}
    w.tube([off[z]+V((0,0,z)) for z in zs],[.0140+.0065*(z+.97)/1.955+(R.uniform(-.0012,.0018) if z>.2 else 0) for z in zs],'wood',sides=7)
    w.lathe([(-1.020,0),(-1.0,.012),(-.955,.0185),(-.925,.0175)],'iron')
    w.wrap(-.105,.105,8,.0215,'leather');[w.lathe([(z-.007,.0215),(z,.0262),(z+.007,.0215)],'gold') for z in(-.114,.114)]
    w.lathe([(TOP-.055,.0235),(TOP-.045,.030),(TOP-.012,.034),(TOP+.004,.028)],'gold')
    # four roots grow out of the head and close round the crystal
    for i in range(4):
        a=math.pi/4+i*math.pi/2;d=V((math.cos(a),math.sin(a),0));h=.03*(i%2)
        w.tube([d*r+V((0,0,TOP+z)) for r,z in((.012,-.02),(.040,.025),(.071,.075),(.080,.130+h*.4),(.062,.190+h),(.030,.232+h))],[.0135,.0135,.012,.0098,.0072,0],'wood_dark',sides=5,side=V((-d.y,d.x,0)))
    c=TOP+.115;w.lathe([(c-.085,0),(c-.022,.042),(c+.022,.042),(c+.105,0)],'crystal',6)
    for i in range(3):          # small loose shards
        a=.4+i*math.tau/3;p=V((math.cos(a)*.105,math.sin(a)*.105,TOP+.13+.045*i));w.loft([[p-V((0,0,.02))],[p+V((.008*math.cos(k*math.tau/4),.008*math.sin(k*math.tau/4),0)) for k in range(4)],[p+V((0,0,.026))]],'crystal')
    return w.done()

def starter_staff():
    # what a new mage begins with: a branch cut in the woods, a rag for a grip, and a rough stone tied into the fork. No metal, hardly any glow
    w=Weapon('starter_staff');TOP=.985;K=1.2;c=TOP+.105*K
    path=[(.014,-.004,-1.015),(.022,.006,-.86),(.004,.008,-.74),(0,0,-.66),(0,0,-.40),(0,0,-.13),(0,0,.13),(.010,-.006,.27),(-.007,.005,.42),(.006,.005,.60),(-.006,-.004,.78),(0,0,TOP)]
    w.tube(path,[.0130,.0160,.0150,.0158,.0165,.0165,.0168,.0180,.0172,.0185,.0180,.0225],'branch',sides=7)
    w.tube([(.0142,-.0046,-1.020),(.0137,-.0034,-1.006)],.0108,'branch_cut',sides=7)          # the pale cut end
    # two stubs where twigs were broken off, away from the places where the hands hold
    for a,b in(((.018,.006,-.84),(.050,.020,-.805)),((.008,-.004,.27),(-.028,-.026,.305))):
        a,b=V(a),V(b);w.tube([a,b],[.0095,.0065],'branch',sides=5);w.tube([b-(b-a)*.02,b+(b-a)*.05],.0048,'branch_cut',sides=5)
    # the fork: one long arm that curls over, one that snapped short
    y=V((0,1,0));A=lambda*q:[(x*K,d*K,TOP+z*K) for x,d,z in q];R_=lambda*q:[r*K for r in q]
    w.tube(A((.004,0,-.022),(.034,0,.030),(.050,.002,.085),(.050,.004,.140),(.034,.004,.190),(.006,.002,.216)),R_(.0135,.0135,.0118,.0100,.0075,0),'branch',sides=6,side=y)
    w.tube(A((-.004,0,-.022),(-.034,0,.028),(-.049,-.003,.078),(-.054,-.004,.128)),R_(.0135,.0130,.0112,.0088),'branch',sides=6,side=y)
    w.tube(A((-.0539,-.004,.127),(-.0545,-.004,.133)),.0066*K,'branch_cut',sides=6,side=y)
    # an uncut stone, and the cord that holds it
    R=random.Random(3);ring=lambda z,q:[V(((q+R.uniform(-.004,.004))*K*math.cos(k*math.tau/6),(q+R.uniform(-.004,.004))*K*.85*math.sin(k*math.tau/6),z+R.uniform(-.004,.004)*K)) for k in range(6)]
    w.loft([[V((.003,0,c-.044*K))],ring(c-.020*K,.026),ring(c+.012*K,.031),[V((-.005,.002,c+.047*K))]],'rough_stone')
    for h,t in((-.004,.10),(.012,-.12)):          # two turns of cord round the arms and the stone
        w.tube([(x*K,d*K,c+(h+t*u)*K) for x,d,u in((-.068,0,-.06),(-.030,-.034,-.03),(.030,-.034,.03),(.068,0,.06),(.030,.034,.03),(-.030,.034,-.03),(-.068,0,-.06))],.0046,'cord',sides=4,side=V((0,0,1)))
    for i in range(3):z=TOP-.050+i*.013;w.lathe([(z,.0225),(z+.0065,.0262),(z+.0125,.0225)],'cord',7)          # keeps the fork from splitting
    w.wrap(-.115,.165,10,.0208,'cloth',8)
    w.tube([(.016,.004,.162),(.030,.010,.150),(.031,.012,.128)],[(.0085,.0020),(.0100,.0020),(.0065,.0016)],'cloth',side=y,box=True)          # the loose end of the rag
    return w.done()

def axe():
    # the dwarf's bearded axe, for one hand or two. The edge looks towards -Y (towards +Z in the .glb). Straight from 21 cm below to 8 cm above the grip, where the hands hold it
    w=Weapon('axe');C=.345
    H=lambda z:V((0,.010*math.sin(max(0,z-.08)/.32*math.pi) if z>.08 else .012*min(0,z+.17)/.05*-1,z))          # a slight bend above the hand, a hook at the foot
    zs=[-.222,-.200,-.165,-.09,0,.08,.14,.21,.28,.40]
    w.tube([H(z) for z in zs],[(.0150,.0205),(.0165,.0225),(.0150,.0190),(.0145,.0178),(.0145,.0178),(.0142,.0178),(.0140,.0180),(.0138,.0182),(.0140,.0185),(.0135,.0180)],lambda r,k:'wood_worn' if r in(5,6) and k%3==1 else 'wood_ash',sides=8,turn=math.pi/8)
    w.tube([H(-.236),H(-.229),H(-.206),H(-.201)],[(.0130,.0185),(.0185,.0245),(.0190,.0250),(.0165,.0225)],'iron',sides=8,turn=math.pi/8)          # iron foot
    # leather wound where the hand holds, a second, shorter one for the other hand
    for a,b,n in((-.058,.058,7),(-.182,-.082,6)):
        h=(b-a)/n
        for i in range(n):w.tube([H(a+i*h),H(a+(i+.5)*h),H(a+(i+.97)*h)],[(.0158,.0192),(.0176,.0212),(.0158,.0192)],'leather_pale' if (a<-.1 and i==4) or (a>-.1 and i==5) else 'leather',sides=8,turn=math.pi/8)
    w.tube([V((.0165,.004,-.060)),V((.0205,.006,-.072)),V((.0195,.005,-.094))],[(.0065,.0016),(.0075,.0018),(.0045,.0014)],'leather',side=V((0,1,0)),box=True)          # loose end of the strip
    # the head: a socket round the handle with a square back, then the blade. P(u,v): u from the handle to the edge, v from the top corner to the beard
    top=[(.020,.046),(.045,.041),(.080,.046),(.112,.062),(.128,.072),(.142,.082)]
    low=[(.020,-.040),(.045,-.034),(.074,-.041),(.101,-.080),(.114,-.112),(.130,-.132)]
    thick=[.0215,.0120,.0076,.0062,.0052,.0006];mid=[.020,.045,.077,.112,.1290,.1560];N=7
    nick={2:.0022,5:.0015}          # two small notches in the edge
    def ring(i):
        a,b=top[i],low[i];p=[]
        for k in range(N):
            v=k/(N-1);q=4*v*(1-v);d=a[0]*(1-v)+b[0]*v;d+=(mid[i]-(a[0]+b[0])/2)*q-(nick.get(k,0) if i==5 else 0);z=a[1]*(1-v)+b[1]*v;p.append((d,z,thick[i]*(.72 if k in(0,N-1) and i<5 else 1)))
        return [V((t,-d,C+z)) for d,z,t in p]+[V((-t,-d,C+z)) for d,z,t in p[::-1]]
    def paint(r,k):
        if r==4:return'edge'
        if r==0:return'iron'
        return'steel_dark' if (r,k) in((2,4),(3,9),(1,1)) else'steel'
    w.loft([ring(i) for i in range(6)],paint)
    w.loft([[V((x*a,y,C+z*b)) for x,z in((.75,1),(1,.75),(1,-.75),(.75,-1),(-.75,-1),(-1,-.75),(-1,.75),(-.75,1))] for y,a,b in((-.026,.0215,.043),(0,.0245,.046),(.024,.0215,.043),(.034,.0165,.032),(.058,.0170,.031),(.063,.0140,.027))],lambda r,k:'steel_dark' if r==4 else'iron')
    w.tube([H(.392),H(.402),H(.409)],[(.0145,.0195),(.0150,.0200),(.0110,.0150)],'wood_ash',sides=8,turn=math.pi/8);w.tube([V((0,0,.400)),V((0,0,.412))],[(.0030,.0130),(.0025,.0120)],'iron',side=V((1,0,0)),box=True)          # the end of the handle and its wedge
    for s in(-1,1):          # iron straps down both sides, with rivets
        w.tube([V((s*.0150,.004,.312)),V((s*.0152,.0085,.262)),V((s*.0148,.0100,.205)),V((s*.0138,.0098,.188))],[(.0082,.0024),(.0078,.0024),(.0080,.0024),(.0030,.0016)],'iron',side=V((0,1,0)),box=True)
        for z in(.285,.222):w.loft([[V((s*.0165,.0075+.0042*math.cos(k*math.tau/6),z+.0042*math.sin(k*math.tau/6))) for k in range(6)],[V((s*.0192,.0075+.0024*math.cos(k*math.tau/6),z+.0024*math.sin(k*math.tau/6))) for k in range(6)]],'steel')
    return w.done()

def export(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    f=os.path.join(OUT,o.name+'.glb');bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False)
    o.data.calc_loop_triangles();print('saved',f,len(o.data.loop_triangles),'triangles',os.path.getsize(f),'bytes','size',[round(x,3) for x in o.dimensions])

def preview(objs):
    """A picture of all of them, each drawn to the same height."""
    S=bpy.context.scene
    for i,o in enumerate(objs):
        z=[v.co.z for v in o.data.vertices];k=1.7/(max(z)-min(z));o.scale=(k,)*3;o.rotation_euler=(0,0,dict(bow=math.radians(68)).get(o.name,math.radians(22)));o.location=((i-(len(objs)-1)/2)*.68,0,-(max(z)+min(z))/2*k)
    def add(d,loc,rot):
        o=bpy.data.objects.new(d.name,d);o.location=loc;o.rotation_euler=rot;S.collection.objects.link(o);return o
    c=bpy.data.cameras.new('cam');c.type='ORTHO';c.ortho_scale=3.4;S.camera=add(c,(0,-6,0),(math.pi/2,0,0))
    for loc,e,size in(((-3,-4,3),260,2),((3.5,-2,1),130,3),((0,3,3),220,2)):
        l=bpy.data.lights.new('light','AREA');l.energy=e;l.size=size;o=add(l,loc,(0,0,0));o.rotation_euler=(-V(loc)).to_track_quat('-Z','Y').to_euler()
    W=bpy.data.worlds.new('world');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.16,.18,.23,1)
    S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.device='CPU';S.render.resolution_x=1600;S.render.resolution_y=950;S.view_settings.view_transform='Standard';S.render.filepath=PREVIEW;bpy.ops.render.render(write_still=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
os.makedirs(OUT,exist_ok=True)
made=[f() for f in(sword,bow,arrow,staff,starter_staff,axe)]
for o in made:export(o)
if PREVIEW:preview(made)
