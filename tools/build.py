# puts the baked people into the page: python3 build.py <folder with baked .json>
import sys,os,json,base64,array
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';s=open(R+'src.html').read();d=''
for n in('hero','bram','isk','maro','odile','pell','dorn'):d+='<script type="application/json" id="p-%s">'%n+json.dumps({k:v for k,v in json.load(open(sys.argv[1]+'/'+n+'.json')).items() if k!='staffM'},separators=(',',':'))+'</script>\n'
def pack(f):return base64.b64encode(array.array('h',[max(-32767,min(32767,round(x*(32767 if i<64 else 8192)))) for r in f for i,x in enumerate(r)]).tobytes()).decode()      # 16 turns and a place for each frame, as small whole numbers
# the staff in the mage's hand is one of the models in the folder weapons. It is measured first: a staff that does not suit the mage's hands and moves stops the build
STAFF='starter_staff'
def staff(name,fit=True):
    import struct,math
    b=open(R+'weapons/'+name+'.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);bn=b[28+n:];parts=[];glow=[]
    def read(i,code,k):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);assert v.get('byteStride',0) in(0,k*struct.calcsize(code));q=struct.unpack('<%d%s'%(a['count']*k,code),bn[o:o+a['count']*k*struct.calcsize(code)]);return [q[i:i+k] for i in range(0,len(q),k)] if k>1 else list(q)
    bad=set();lo=9;hi=-9
    for q in g['meshes'][0]['primitives']:
        P=read(q['attributes']['POSITION'],'f',3);N=read(q['attributes']['NORMAL'],'f',3);I=read(q['indices'],{5123:'H',5125:'I'}[g['accessors'][q['indices']]['componentType']],1)
        m=g['materials'][q['material']];r=m['pbrMetallicRoughness'];e=max(m.get('emissiveFactor',[0]))*m.get('extensions',{}).get('KHR_materials_emissive_strength',{}).get('emissiveStrength',1);em=m.get('emissiveFactor',[0,0,0])
        lo=min(lo,min(p[1] for p in P));hi=max(hi,max(p[1] for p in P))
        for t in range(0,len(I),3):
            for a,c in((0,1),(1,2),(2,0)):
                a,c=P[I[t+a]],P[I[t+c]]
                for k in range(9):
                    x,y,z=(a[j]+(c[j]-a[j])*k/8 for j in range(3));d=math.hypot(x,z)
                    if -.66<=y<=.06 and d>.027:bad.add('it is thicker or more crooked than 2.7 cm where the hands hold it (66 cm below to 6 cm above the grip)')
                    if .38<=y<=.96 and d>.041:bad.add('it is wider than 4.1 cm where the element bands sit (38 to 96 cm above the grip)')
                    if d>.13:bad.add('it reaches further than 13 cm to the side')
        if e>0:glow+=P
        parts.append(dict(n=m['name'],c=[round(x*12.92 if x<=.0031308 else 1.055*x**(1/2.4)-.055,4) for x in r.get('baseColorFactor',[1,1,1,1])[:3]]      # the game keeps its colours as they are on the screen
            ,m=r.get('metallicFactor',1),r=round(r.get('roughnessFactor',1),3),e=round(e,3),
            p=base64.b64encode(array.array('h',[round(x/2.5*32767) for p in P for x in p]).tobytes()).decode(),q=base64.b64encode(array.array('b',[round(x*127) for p in N for x in p]).tobytes()).decode(),i=base64.b64encode(array.array('H',I).tobytes()).decode()))
    if not fit:return dict(parts=parts)
    if not -1.05<=lo<=-.99:bad.add('its foot is %.2f m below the grip, and the walk sets it down at 1.02 m'%-lo)
    if not 1.15<=hi<=1.32:bad.add('its top is %.2f m above the grip, it should be 1.15 to 1.32 m'%hi)
    if not glow:bad.add('it has no glowing part, and spells leave from there')
    if bad:sys.exit('The staff '+name+' does not fit the mage: '+'; '.join(sorted(bad)))
    y=[p[1] for p in glow];print('staff',name,'fits: %.2f to %.2f m'%(lo,hi));return dict(at=[0,round((min(y)+max(y))/2,4),0],parts=parts)
d+='<script type="application/json" id="p-staff">'+json.dumps(staff(sys.argv[3] if len(sys.argv)>3 else STAFF),separators=(',',':'))+'</script>\n'
d+='<script type="application/json" id="p-axe">'+json.dumps(staff('axe',False),separators=(',',':'))+'</script>\n'          # the dwarf's axe
for n in('bow','arrow'):d+='<script type="application/json" id="p-%s">'%n+json.dumps(staff(n,False),separators=(',',':'))+'</script>\n'          # Isk's
d+='<script type="application/json" id="p-dornmoves">'+open(R+'people/dorn_moves.json').read()+'</script>\n'          # his own moves, made by tools/dorn_moves.py
m=json.load(open(R+'people/moves.json'))
for q in m.values():q['f']=pack(q['f'])
d+='<script type="application/json" id="p-moves">'+json.dumps(m,separators=(',',':'))+'</script>\n'
from PIL import Image
import io,base64
b=io.BytesIO();Image.open(sys.argv[2]).convert('RGB').resize((768,768),3).save(b,'JPEG',quality=88);d+='<script type="application/json" id="p-bodies">'+open(R+'people/bodies.json').read()+'</script>\n'
d+='<script type="application/json" id="p-faces">'+open(R+'people/faces.json').read()+'</script>\n'          # faces, hair and beards, made by tools/blender/faces.py
d+='<script type="application/json" id="p-marks">'+open(R+'people/marks.json').read()+'</script>\n'          # wrinkles, freckles, scars and markings, made by tools/blender/marks.py
d+='<script type="text/plain" id="p-eye">'+base64.b64encode(b.getvalue()).decode()+'</script>\n'
d+='<script type="application/json" id="p-land">'+open(R+'people/land.json').read()+'</script>\n<script type="text/plain" id="p-ground">'+base64.b64encode(open(R+'people/ground.jpg','rb').read()).decode()+'</script>\n'
d+='<script type="text/plain" id="p-fx">'+base64.b64encode(open(R+'people/fire.jpg','rb').read()).decode()+'</script>\n'
import json,glob,re
c={}   # sounds/<name>.ogg or <name>-1.ogg, -2 ... for several takes of one sound
for f in sorted(glob.glob(R+'sounds/*.ogg')):c.setdefault(re.sub(r'-\d+$','',os.path.basename(f)[:-4]),[]).append(base64.b64encode(open(f,'rb').read()).decode())
d+='<script type="application/json" id="p-snd">'+json.dumps(c)+'</script>\n'
v={}   # voices/<name>/call_<warrior>_<order>.ogg: the voices the mage can have
for f in sorted(glob.glob(R+'voices/*/call_*.ogg')):v.setdefault(f.split(os.sep)[-2],{})[os.path.basename(f)[:-4]]=base64.b64encode(open(f,'rb').read()).decode()
d+='<script type="application/json" id="p-voc">'+json.dumps(v)+'</script>\n'
s=s.replace('<script src="tools/three.min.js"></script>', '<script>'+open(R+'tools/three.min.js').read()+'</script>')
open(R+'index.html','w').write(s.replace('<!--PEOPLE-->',d));print(len(s)+len(d))
