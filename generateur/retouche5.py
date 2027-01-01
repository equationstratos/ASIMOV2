# épaulière : balayage fin (0,5°) avec 1,2 mm de jeu
import rend,numpy as np
from lib import *; from interne import AX
P=rend.lit('etape.pkl'); hit=rend.hit; bb=rend.bb
F=[p for p in P if p['seg']=='epaule' and p['nom'].endswith('_h')]; O=[q for q in P if q['seg']=='delto' and q['cls'] in 'SDG' and (q['nom'][:3]=='pad' or q['nom'][:3]=='fil')]
D=[(0,0,0),(1.2,0,0),(-1.2,0,0),(0,0,1.2),(0,0,-1.2),(0,1,0),(0,-1,0)]
for p in F:
    m=p['m']; v=m.volume()
    for q in O:
        for d in D:
            o=q['m'].simplify(.03).translate(d)
            for a in np.arange(-16,74.6,.5 if d==(0,0,0) else 1.5):
                u=rend.tourne(o,AX['roulis_e'][0],AX['roulis_e'][1],a)
                if hit(bb(m),bb(u)): m=m-u; m.num_tri()
            m=m.simplify(.02)
    c=[x for x in m.decompose() if x.volume()>.02*m.volume()]; m=Manifold.compose(c); p['m']=rend.neuf(m); print(p['nom'],'-%.2f%%'%(100-100*m.volume()/v),flush=True)
rend.sauve(P,'etape.pkl')
