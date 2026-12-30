import numpy as np
def rx(a,ax):
    c,s=np.cos(a),np.sin(a);o=0*a;l=o+1
    return np.stack({'X':[l,o,o,o,c,-s,o,s,c],'Y':[c,o,s,o,l,o,-s,o,c],'Z':[c,-s,o,s,c,o,o,o,l]}[ax],-1).reshape(a.shape+(3,3))
def load(f):
    L=open(f).read().split('\n');J=[];st=[];i=0;ch=[]
    while 'MOTION' not in L[i]:
        t=L[i].split()
        if t and t[0] in('ROOT','JOINT'):J.append(dict(n=t[1],p=st[-1] if st else None));cur=len(J)-1
        elif t and t[0]=='End':J.append(dict(n=J[st[-1]]['n']+'_end',p=st[-1]));cur=len(J)-1
        elif t and t[0]=='{':st.append(cur)
        elif t and t[0]=='}':st.pop()
        elif t and t[0]=='OFFSET':J[cur]['o']=np.array(t[1:],float)
        elif t and t[0]=='CHANNELS':J[cur]['c']=t[2:];ch+=[(cur,c) for c in t[2:]]
        i+=1
    n=int(L[i+1].split()[1]);dt=float(L[i+2].split()[2]);D=np.array([l.split() for l in L[i+3:i+3+n]],float)
    P={};R={};k=0
    for q,j in enumerate(J):
        m=np.broadcast_to(np.eye(3),(n,3,3));p=np.broadcast_to(j['o'],(n,3)).copy()
        for c in j.get('c',[]):
            v=D[:,k];k+=1
            if c.endswith('position'):p[:,'XYZ'.index(c[0])]=v if j['p'] is None else p[:,'XYZ'.index(c[0])]+v
            else:m=m@rx(np.radians(v),c[0])
        if j['p'] is None:P[q]=p;R[q]=m
        else:P[q]=P[j['p']]+np.einsum('nij,nj->ni',R[j['p']],p);R[q]=R[j['p']]@m
    N=[j['n'] for j in J];return {a:P[i] for i,a in enumerate(N)},{a:R[i] for i,a in enumerate(N)},dt,N
