import sys; sys.path.insert(0,'.'); a_,b_=sys.argv[1:3]; sys.argv=sys.argv[:1]
import rend,numpy as np
from lib import *
P=[p for p in rend.lit(a_) if p['id']!='hanche_coque0_ar2']; I={p['id']:p for p in P}; b=I['tibia_berceau']; W=I['tibia_vis']
g=[]; 
for c in W['m'].decompose():
    x=rend.bb(c); ce=A([(x[i]+x[i+3])/2 for i in range(3)])
    if x[0]<206 and x[3]>197 and ce[1]>36 and 505<ce[2]<525: print('vis retirée',[round(t) for t in x]); b['m']=b['m']+(cyl(ce-A((8,0,0)),ce+A((8,0,0)),.1) if 0 else Manifold()); tr=c; 
    else: g.append(c)
W['m']=Manifold.compose(g)
bo=hull([(x,y,z) for x in(197.2,205.8) for y in(37.5,45) for z in(508,522)]); b['m']=b['m']+bo
v=hull([(x,y,z) for z in(431,458) for x,y in((127.5,-34.8),(127.5,-25),(137.5,-34.8))]); 
for q in P:
    if q['seg'] in('tibia','man_a') and q is not b and rend.hit(rend.bb(v),rend.bb(q['m'])): print(q['id'],round((v^q['m']).volume()))
b['m']=b['m']+v
for q in P:
    if q['seg']=='tibia' and q is not b and rend.hit(rend.bb(bo),rend.bb(q['m'])) and (bo^q['m']).volume()>.1: print('retouche',q['id'],round((bo^q['m']).volume())); q['m']=rend.neuf(q['m']-bo)
b['m']=rend.neuf(b['m']); print(len(b['m'].decompose())); rend.sauve(P,b_)
