# This Blender build's smoke solver lost the links between its grid types (LevelsetGrid is a RealGrid, and so on). Put them back, in memory only
import bpy,ctypes,manta,sys
B=dict(tp_base=256,tp_bases=336,tp_mro=344);_keep=[]
g=lambda n:getattr(manta,n,None)
int_=g('IntGrid');chain=dict(GridBase='PbClass',RealGrid='GridBase',VecGrid='GridBase',IntGrid='GridBase',LevelsetGrid='RealGrid',MACGrid='VecGrid',FlagGrid='IntGrid',Solver='PbClass')
def setp(t,off,o,ref=1):
    if ref:_keep.append(o);ctypes.pythonapi.Py_IncRef(ctypes.py_object(o))
    ctypes.c_void_p.from_address(id(t)+off).value=id(o)
for n,b in chain.items():
    t,bt=g(n),g(b)
    if t is None or bt is None or t.__mro__[1:2]==(bt,):continue
    assert ctypes.c_void_p.from_address(id(t)+344).value==id(t.__mro__),'layout'
    setp(t,256,bt);setp(t,336,(bt,));setp(t,344,(t,)+bt.__mro__);ctypes.pythonapi.PyType_Modified(ctypes.py_object(t))
