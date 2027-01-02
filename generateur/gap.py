import sys; sys.path.insert(0,'.'); import rend,col,pickle,numpy as np
from lib import *
import manifold3d as m3
F=np.diag([1,-1,1,1.]); M=pickle.load(open('m.pkl','rb'))
def L(segs):
    o=[]
    for p in M:
        if p['seg'] in segs:
            m=Manifold(m3.Mesh64(np.array(p['v'],float),np.array(p['t']).astype(np.uint64))); o.append((p['seg'],p['id'],m)); 
            if p['mir']: o.append((p['seg'],p['id']+"'",m.mirror((1,0,0))))
    return o
T=L(['tete']); C=L(['cou','torse'])
for a in(0,2.6,5,8):
    for cou in(0,5,15):
        K=col.fk(dict(tang_c=a,cou=cou)); R=[]
        for s,i,m in T:
            u=m.transform(K['tete'][:3])
            for s2,j,n in C:
                n=n.transform(K[s2][:3])
                b,c=rend.bb(u),rend.bb(n)
                if all(b[k]-1<c[k+3] and c[k]-1<b[k+3] for k in range(3)):
                    v=(u^n).volume(); g=0 if v>0 else u.min_gap(n,1)
                    if g<.5: R.append((round(g,2),round(v,1),i,j))
        print(a,cou,sorted(R)[:6],flush=True)
