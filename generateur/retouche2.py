# renfort du tibia et jeu rotule / façade
import rend,lib,numpy as np
from lib import *; from interne import AX
P=rend.lit('etape.pkl'); hit=rend.hit; bb=rend.bb; G=[(0,0,0),(.8,0,0),(-.8,0,0),(0,.8,0),(0,-.8,0),(0,0,.8),(0,0,-.8)]
T=[p for p in P if p['seg']=='tibia']; b=next(p for p in T if p['nom']=='berceau')
def balaye(n,seg,outs,j,ang,sg,seg2):
    O=[q_['m'].translate([1.9*e for e in d]) for q_ in P if q_['seg']==seg2 and q_['nom'] in outs for d in G]
    for p in P:
        if p['seg']==seg and p['nom'] in n:
            m=p['m']; v=m.volume()
            for a in ang:
                for o in O:
                    u=rend.tourne(o,AX[j][0],AX[j][1],sg*a)
                    if hit(bb(m),bb(u)): m=m-u; m.num_tri()
            c=[x for x in m.decompose() if x.volume()>60]; m=Manifold.compose(c) if c else m; p['m']=rend.neuf(m.simplify(.02)); print(p['nom'],'-%.2f%%'%(100-100*m.volume()/v))
balaye(['rotule'],'tibia',['facade'],'genou',np.arange(0,86.1,1),-1,'cuisse')
V=[p['nom'] for p in P if p['seg']=='cuisse' and p['nom'][:5]=='verin']; balaye(['genou_i'],'tibia',V,'genou',np.arange(0,86.1,1),-1,'cuisse')
rend.sauve(P,'etape.pkl')
