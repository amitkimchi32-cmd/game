# puts the baked people into the page: python3 build.py <folder with baked .json>
import sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';s=open(R+'src.html').read();d=''
for n in('hero','bram','isk','maro','odile','pell'):d+='<script type="application/json" id="p-%s">'%n+open(sys.argv[1]+'/'+n+'.json').read()+'</script>\n'
import json,base64,array
def pack(f):return base64.b64encode(array.array('h',[max(-32767,min(32767,round(x*(32767 if i<64 else 8192)))) for r in f for i,x in enumerate(r)]).tobytes()).decode()      # 16 turns and a place for each frame, as small whole numbers
m=json.load(open(R+'people/moves.json'))
for q in m.values():q['f']=pack(q['f'])
d+='<script type="application/json" id="p-moves">'+json.dumps(m,separators=(',',':'))+'</script>\n'
from PIL import Image
import io,base64
b=io.BytesIO();Image.open(sys.argv[2]).convert('RGB').resize((768,768),3).save(b,'JPEG',quality=88);d+='<script type="text/plain" id="p-eye">'+base64.b64encode(b.getvalue()).decode()+'</script>\n'
d+='<script type="application/json" id="p-land">'+open(R+'people/land.json').read()+'</script>\n<script type="text/plain" id="p-ground">'+base64.b64encode(open(R+'people/ground.jpg','rb').read()).decode()+'</script>\n'
d+='<script type="text/plain" id="p-fx">'+base64.b64encode(open(R+'people/fire.jpg','rb').read()).decode()+'</script>\n'
import json,glob,re
c={}   # sounds/<name>.ogg or <name>-1.ogg, -2 ... for several takes of one sound
for f in sorted(glob.glob(R+'sounds/*.ogg')):c.setdefault(re.sub(r'-\d+$','',os.path.basename(f)[:-4]),[]).append(base64.b64encode(open(f,'rb').read()).decode())
d+='<script type="application/json" id="p-snd">'+json.dumps(c)+'</script>\n'
s=s.replace('<script src="tools/three.min.js"></script>', '<script>'+open(R+'tools/three.min.js').read()+'</script>')
open(R+'index.html','w').write(s.replace('<!--PEOPLE-->',d));print(len(s)+len(d))
