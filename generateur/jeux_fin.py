"""après vissage : rejeu de chaque articulation, les pièces imprimées s'effacent devant les vis et la structure. python3 jeux_fin.py ENTREE joint -> jf_JOINT.pkl ; 'mesure' seulement si 3e argument"""
import os,sys; os.environ['IDS']='1'; sys.path.insert(0,'.')
f,jo=sys.argv[1:3]; mes=len(sys.argv)>3; sys.argv=sys.argv[:1]
import rend,lib,numpy as np,pickle,col
from lib import *; from interne import AX
hit=rend.hit; bb=rend.bb
D6=[(0,0,0),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]; RG=dict(K=0,M=1,D=2,S=3,V=4,G=3.5,N=2,A=8,X=9,B=9,W=9)
CENT=('bassin','torse','cou','tete'); seg=lambda c:c[:-2] if c[-2:] in('_g','_d') else c
C=col.Corps(); S={}
for c,(pa,j) in ((c,col.TREE[c]) for c in col.ORD if col.TREE[c]):
    k=j if j in col.LIM else 'cheville'
    if c[-2:]=='_d' or k!=jo: continue
    if j!=k: pa='tibia_g' if c[:3]=='man' else 'pied_g'
    n=k+('_g' if c[-2:]=='_g' else ''); lo,hi=col.LIM[k]
    for a in np.unique(np.r_[np.arange(0,hi+.1,4),np.arange(0,lo-.1,-4),hi,lo]):
        autres=[pa]+(['pied_g'] if c=='croix_g' and False else [])
        for v,c1,n1,c2,n2 in C.choc({n:float(a)},autres,[c],vmin=3): S[(j,c1,n1,c2,n2)]=max(S.get((j,c1,n1,c2,n2),0),round(float(v)))
print(jo,S,flush=True)
if not mes:
    P=rend.lit(f); idx={p['id']:p for p in P}; fait=set()
    for (j,c1,n1,c2,n2),v in S.items():
        a,b=idx[n1],idx[n2]
        if j not in col.LIM: print('  BIELLE',j,n1,n2,v); continue
        lo,hi=col.LIM[j]; an=np.unique(np.r_[np.arange(0,hi+.1,2),np.arange(0,lo-.1,-2),hi,lo])
        if RG[a['cls']]>=8 and RG[b['cls']]>=8: print('  RIGIDES',j,n1,n2,v); continue
        cib,ou,sg=(a,b,1) if RG[a['cls']]<=RG[b['cls']] else (b,a,-1); cen=seg(c1) in CENT and seg(c2) in CENT
        os_=[ou['m']]
        if ou['cls']=='W': os_=[x for x in ou['m'].decompose()]   # seules les vis proches comptent
        if ou['mir'] and seg(c1) in CENT and (cen or cib['seg'] not in CENT): os_=os_+[MX(o) for o in os_]
        m=cib['m']; v0=m.volume(); os_=[o.simplify(.06) for o in os_]
        for o in os_:
            touche=any(hit(bb(m),bb(rend.tourne(o,AX[j][0],AX[j][1],sg*x))) for x in an[::3])
            if not touche: continue
            for d in D6:
                for x in an:
                    u=rend.tourne(o.translate(tuple(.5*np.array(d))),AX[j][0],AX[j][1],sg*x)
                    if hit(bb(m),bb(u)): m=m-u; m.num_tri()
                m=rend.neuf(m.simplify(.03))
        cc=[x for x in m.decompose() if x.volume()>40]
        if not cc: print('!! vide',cib['id']); continue
        cib['m']=rend.neuf(max(cc,key=lambda x:x.volume())); fait.add(cib['id']); print('  jeu',j,cib['id'],'/',ou['id'],'-%.2f%%'%(100-100*cib['m'].volume()/v0),[round(x.volume()) for x in cc][1:] ,flush=True)
    rend.sauve([idx[i] for i in fait],f'jf_{jo}.pkl')
