import numpy as np,col,sys
from collections import Counter
z=np.load('marche_ok.npz',allow_pickle=True); C=col.Corps(); J=[str(j) for j in z['jn']]; Q=np.degrees(z['q'][:,7:]); print(len(Q),'instants'); c=Counter()
S=Q[::3]; 
for q in S:
    for v,a,pa,b,pb in C.choc(dict(zip(J,q)),vmin=5): c[(a,pa,b,pb)]=max(c[(a,pa,b,pb)],v)
print('marche',len(S),'poses contrôlées,',len(c),'contacts',c.most_common(8))
