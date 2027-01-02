# jeu minimal partout : paires d'un même joint qui se frôlent, et pièces fixes qui se recouvrent
import rend,lib,numpy as np,pickle,sys,col
from lib import *; from interne import AX
P=rend.lit('etape.pkl'); hit=rend.hit; bb=rend.bb
D6=[(0,0,0),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]; RG=dict(K=0,M=1,D=2,S=3,V=4,G=3.5,N=2,A=8,X=9,B=9,W=9)
MI=lambda m:m.mirror((1,0,0)); CENT=('bassin','torse','cou','tete'); idx={(p['seg'],p['nom']):p for p in P}
def propre_(m,p):
    c=[x for x in m.decompose() if x.volume()>40]; p['m']=rend.neuf((Manifold.compose(c) if c else m).simplify(.01))
# 1. recouvrements dans un même solide
for s in('hanche','bras','cuisse','tibia','delto','epaule','avbras','pied'):
    L=sorted([p for p in P if p['seg']==s],key=lambda p:-RG[p['cls']])
    for i,p in enumerate(L):
        m=p['m']; v=m.volume()
        for q in L[:i]:
            if q['cls']==p['cls'] and q['cls'] in 'AX' : continue
            if hit(bb(m),bb(q['m'])) and (m^q['m']).volume()>.5: m=m-q['m']; m.num_tri()
        if m.volume()<v-.5 and m.num_tri(): propre_(m,p); print('double',s,p['nom'],round(v-m.volume()))
rend.sauve(P,'etape.pkl')
# 2. frôlements : paires trouvées sur les maillages finaux
def joint(): return {c:col.TREE[c] for c in col.ORD if col.TREE[c]}
def paires():
    C=col.Corps(); S={}
    for c,(pa,j) in joint().items():
        if c[-2:]=='_d' or j not in col.LIM: continue
        n=j+('_g' if c[-2:]=='_g' else ''); lo,hi=col.LIM[j]
        for a in np.unique(np.r_[np.arange(0,hi+.1,4),np.arange(0,lo-.1,-4),hi,lo]):
            for v,c1,n1,c2,n2 in C.choc({n:float(a)},[pa],[c],vmin=.05): S[(j,c1,n1,c2,n2)]=max(S.get((j,c1,n1,c2,n2),0),v)
    return S
seg=lambda c:c[:-2] if c[-2:] in('_g','_d') else c
for tour_ in range(int(sys.argv[1]) if len(sys.argv)>1 else 1):
    import subprocess; subprocess.run(['python3','rend.py','a','b','c'],capture_output=True)
    S=paires(); print('tour',tour_,len(S),'paires',S,flush=True)
    for (j,c1,n1,c2,n2),v in S.items():
        a,b=idx[(seg(c1),n1)],idx[(seg(c2),n2)]; lo,hi=col.LIM[j]; an=np.unique(np.r_[np.arange(0,hi+.1,2),np.arange(0,lo-.1,-2)])
        cib,ou,sg=(a,b,1) if RG[a['cls']]<=RG[b['cls']] and a['nom'][:3]!='dh_' else (b,a,-1); cen=seg(c1) in CENT and seg(c2) in CENT
        os_=[ou['m']]+([MI(ou['m'])] if ou['mir'] and (cen or ou['seg'] in CENT and cib['seg'] not in CENT) else []); m=cib['m']; v0=m.volume()
        os_=[o.simplify(.04).translate(d) for o in os_ for d in D6]
        for x in an:
            for o in os_:
                u=rend.tourne(o,AX[j][0],AX[j][1],sg*x)
                if hit(bb(m),bb(u)): m=m-u; m.num_tri()
            if m.num_tri()>4000: m=m.simplify(.05)
        if m.num_tri(): propre_(m,cib); print('  jeu',j,cib['seg'],cib['nom'],'/',ou['seg'],ou['nom'],'-%.2f%%'%(100-100*m.volume()/v0),flush=True)
        else: print('!! vide',cib['nom'])
    rend.sauve(P,'etape.pkl')
subprocess.run(['python3','rend.py','a','b','c'],capture_output=True); S=paires(); print('reste',S)
