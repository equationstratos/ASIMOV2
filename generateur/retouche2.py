# renfort du tibia et jeu rotule / façade
import rend,lib,numpy as np
from lib import *; from interne import AX
P=rend.lit('etape.pkl'); hit=rend.hit; bb=rend.bb; G=[(0,0,0),(.8,0,0),(-.8,0,0),(0,.8,0),(0,-.8,0),(0,0,.8),(0,0,-.8)]
T=[p for p in P if p['seg']=='tibia']; b=next(p for p in T if p['nom']=='berceau')
q=lambda x0,x1,y0,y1,z0,z1,X0=None,X1=None,Y0=None,Y1=None:hull([(x,y,z1) for x in(x0,x1) for y in(y0,y1)]+[(x,y,z0) for x in(X0 or x0,X1 or x1) for y in(Y0 or y0,Y1 or y1)])
ext=q(127,203,-66.5,-39.2,272,535)-q(133.5,196.5,-60,-46,271,508)          # dos plus épais
ext+=q(112,203,-66.5,-39.2,508,541)+q(127,203,-66.5,-10,527,541)             # noeud sous le genou
ext+=(q(125,203,-66.5,-39.2,255,352,125,187,-36,22)-q(133.5,196.5,-60,-46,254,353,132,180,-28,14))
v0=b['m'].volume(); others=[p for p in T if p is not b and p['cls']!='K']+[p for p in P if p['seg'] in('croix','cuisse')]
for p in others:
    if hit(bb(ext),bb(p['m'])):
        for d in G: ext=ext-p['m'].translate(d)
        ext.num_tri()
c=[x for x in ext.decompose() if x.volume()>800]; ext=Manifold.compose(c); b['m']=rend.neuf((b['m']+ext).simplify(.02)); print('berceau',round(v0),'->',round(b['m'].volume()),len(b['m'].decompose()))
for p in T:
    if p['cls']=='K' and hit(bb(p['m']),bb(ext)):
        m=p['m']
        for d in G: m=m-ext.translate(d); m.num_tri()
        p['m']=rend.neuf(m.simplify(.02))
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
