import sys; sys.path.insert(0,'.')
import rend,numpy as np
from lib import *
B=rend.lit(sys.argv[1]); A=[b for b in B if b['cls'] in 'AX' or b['nom'][:4]=='roul']
def aire(a,b,e=.15):
    # surface de contact approchée : épaisseur e
    v=0
    for d in np.eye(3):
        for s in(1,-1): v=max(v,(a['m'].translate(tuple(s*e*d))^b['m']).volume()/e)
    return v
for i,a in enumerate(A):
    L=[]
    for b in A:
        if b is a or not rend.hit([x-4 for x in rend.bb(a['m'])[:3]]+[x+4 for x in rend.bb(a['m'])[3:]],rend.bb(b['m'])): continue
        g=a['m'].min_gap(b['m'],4)
        if g<4: L.append((b['id'],round(g,2),round(aire(a,b)) if g<.15 else 0))
    print(a['id'],a['cls'],[round(v) for v in rend.bb(a['m'])],L)
