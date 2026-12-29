import numpy as np,re
def rot(ax,a):
    c,s=np.cos(a),np.sin(a);o=np.zeros_like(a);i=o+1
    return np.stack([np.stack(r,-1) for r in {'X':[[i,o,o],[o,c,-s],[o,s,c]],'Y':[[c,o,s],[o,i,o],[-s,o,c]],'Z':[[c,-s,o],[s,c,o],[o,o,i]]}[ax]],-2)
def load(f):
    """joints: name -> parent, offset; R: world turn of every joint, P: world place"""
    t=open(f).read().split('MOTION');names=[];par={};off={};ch=[];st=[]
    for l in t[0].splitlines():
        w=l.split()
        if not w:continue
        if w[0] in('ROOT','JOINT'):
            names.append(w[1]);par[w[1]]=next((x for x in st[::-1] if x),None);cur=w[1]
        elif w[0]=='End':cur=None
        elif w[0]=='{':st.append(cur)
        elif w[0]=='}':st.pop()
        elif w[0]=='OFFSET' and st[-1]:off[st[-1]]=np.array(w[1:],float)
        elif w[0]=='OFFSET':off['end '+st[-2]]=np.array(w[1:],float)
        elif w[0]=='CHANNELS':ch+=[(st[-1],c) for c in w[2:]]
    D=np.array([l.split() for l in t[1].splitlines()[3:] if l.strip()],float);R={};P={}
    if abs(D[0,:3]).sum()>=0 and not D[0,3:].any():D=D[1:]
    for n in names:
        L=np.broadcast_to(np.eye(3),(len(D),3,3));p=np.broadcast_to(off[n],(len(D),3)).copy()
        for k,(j,c) in enumerate(ch):
            if j!=n:continue
            if 'position' in c:p[:,'XYZ'.index(c[0])]+=D[:,k]
            else:L=L@rot(c[0],np.radians(D[:,k]))
        q=par[n];R[n]=L if q is None else R[q]@L;P[n]=p if q is None else P[q]+np.einsum('nij,nj->ni',R[q],p)
    return names,off,R,P
def q_of(R):
    # turn matrices to quaternions x,y,z,w, without sign jumps
    o=[]
    for m in R:
        K=np.array([[m[0,0]-m[1,1]-m[2,2],0,0,0],[m[0,1]+m[1,0],m[1,1]-m[0,0]-m[2,2],0,0],[m[0,2]+m[2,0],m[1,2]+m[2,1],m[2,2]-m[0,0]-m[1,1],0],[m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1],m[0,0]+m[1,1]+m[2,2]]])/3
        q=np.linalg.eigh(K,'L')[1][:,-1];o.append(-q if o and q@o[-1]<0 else q)
    return np.array(o)
def m_of(q):
    q=q/np.linalg.norm(q,axis=-1,keepdims=True);x,y,z,w=np.moveaxis(q,-1,0);return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
rx=lambda a:np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
