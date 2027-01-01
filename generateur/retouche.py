# dernières retouches : tête (rotation + tangage combinés), épaulière arrière, hanche
import rend,lib,pickle,numpy as np
from lib import *; from interne import AX
import manifold3d as m3
P=rend.lit('etape.pkl'); tourne=rend.tourne; bb=rend.bb if hasattr(rend,'bb') else lib.bb; hit=rend.hit if hasattr(rend,'hit') else lib.hit
MXm=lambda m:m.mirror((1,0,0))
O=[]
for p in P:
    if p['seg']=='tete' and p['nom'] in('menton','visiere','joue','machoire'):
        for m in [p['m']]+([MXm(p['m'])] if p['mir'] else []):
            for x in np.linspace(-20,23,15): O.append(tourne(m.simplify(.05),AX['tang_c'][0],AX['tang_c'][1],x).translate((0,0,-1.2)))
def fin(p,outs,j,ang):
    m=p['m']; v=m.volume(); b0=bb(m)
    for a in ang:
        for o in outs:
            u=tourne(o,AX[j][0],AX[j][1],a)
            if hit(b0,bb(u)): m=m-u; m.num_tri()
        if m.num_tri()>3000: m=m.simplify(.05)
    c=[x for x in m.decompose() if x.volume()>60]; m=Manifold.compose(c) if c else m
    p['m']=rend.neuf(m.simplify(.02)); print(p['seg'],p['nom'],'-%.2f%%'%(100*(1-m.volume()/v)),flush=True)
for p in P:
    if p['seg']=='torse' and p['nom'] in('trapeze','col','epaulette','coeur','plastron','dos'): fin(p,O,'cou',np.arange(-91,91.1,1.75))
B=[q['m'].translate(d) for q in P if q['seg']=='delto' and q['nom']=='pad_bande' for d in((0,0,0),(.8,0,0),(-.8,0,0),(0,0,.8),(0,0,-.8),(0,.8,0),(0,-.8,0))]
for p in P:
    if p['seg']=='epaule' and p['nom']=='pad_ar_h': fin(p,B,'roulis_e',np.arange(-16,75,2))
L=[rend.gros(q['m'],.01).scale((1,1,1)) if 0 else q['m'].translate(d) for q in P if q['seg']=='hanche' and q['nom']=='liaison' for d in((0,0,0),(.9,0,0),(-.9,0,0),(0,0,.9),(0,0,-.9),(0,.9,0),(0,-.9,0))]
for p in P:
    if p['seg']=='bassin' and p['nom'][:9]=='tambour_h': fin(p,L,'hanche',np.arange(-90,91,6))
rend.sauve(P,'etape.pkl')
