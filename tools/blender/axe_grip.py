# python3 axe_grip.py <in.glb> <out.glb>: makes the handle of the axe slimmer where Dorn holds it, so that his fists close round it.
# Run it once on a fresh axe.glb from weapons.py, never twice. (numpy)
import sys,json,struct,numpy as np
b=bytearray(open(sys.argv[1],'rb').read());n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);o=28+n
for p in g['meshes'][0]['primitives']:
    if g['materials'][p['material']]['name'] not in('wood_ash','wood_worn','leather','leather_pale'):continue
    a=g['accessors'][p['attributes']['POSITION']];v=g['bufferViews'][a['bufferView']];P=np.frombuffer(b,'<f4',a['count']*3,o+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3);m=(P[:,1]>-.205)&(P[:,1]<.20);P[m]*=np.array([.9,1,.8],'<f4');a['min'],a['max']=P.min(0).tolist(),P.max(0).tolist()
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4);out=b[:12]+struct.pack('<I',len(j))+b[16:20]+j+b[20+n:];out[8:12]=struct.pack('<I',len(out));open(sys.argv[2],'wb').write(out)
