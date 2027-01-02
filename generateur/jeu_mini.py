"""jeu d'impression : chaque pièce imprimée mobile garde au moins 0,35 mm de la pièce voisine sur toute la course. python3 jeu_mini.py ENTREE joint [mesure]"""
import sys; sys.path.insert(0,'.'); f,jo=sys.argv[1:3]; mes=len(sys.argv)>3; sys.argv=sys.argv[:1]
import rend,col,numpy as np,time
from lib import *; from interne import AX
hit,bb=rend.hit,rend.bb; RG=dict(K=0,N=1,M=2,D=3,S=4,V=5,G=4.5,A=8,X=9,B=9,W=9); CEN=('bassin','torse','cou','tete')
P=rend.lit(f); pa=[(c,p) for c,(p,j) in ((c,t) for c,t in col.TREE.items() if t) if j==jo and c[-2:]!='_d'][0]; sg=lambda c:c[:-2] if c[-2:] in('_g','_d') else c
c,p=map(sg,pa); lo,hi=col.LIM[jo]; an=np.unique(np.r_[np.arange(0,hi+.1,6),np.arange(0,lo-.1,-6),hi,lo]); o,k=AX[jo]; cen=c in CEN; N=[]; fait=set()
E_=[q for q in P if q['seg']==c]; A_=[q for q in P if q['seg']==p]
b0=lambda b,e:[x-e for x in b[:3]]+[x+e for x in b[3:]]
t0=time.time(); import os; EP=float(os.environ.get('EP','.44')); SE=float(os.environ.get('SE','.34'))
for q in E_:
    for a in A_:
        if min(RG[q['cls']],RG[a['cls']])>=8 or 'roul'in(q['nom'][:4],a['nom'][:4]): continue
        g=9; 
        for z in ([a['m']] if not(a['mir'] and p in CEN) else [a['m'],MX(a['m'])]):
            for x in an:
                u=rend.tourne(q['m'],o,k,x)
                if hit(b0(bb(u),.4),bb(z)): g=min(g,u.min_gap(z,.4)) 
                if g<.02: break
        if g<SE: N.append((round(float(g),2),q,a))
print(jo,len(N),'paires serrées',round(time.time()-t0),'s',[(g,q['id'],a['id']) for g,q,a in sorted(N,key=lambda x:x[0])][:14],flush=True)
if not mes:
    import itertools; D26=list(itertools.product((-1,0,1),repeat=3)); D6=[(0,0,0),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]; an2=np.unique(np.r_[np.arange(0,hi+.1,2),np.arange(0,lo-.1,-2),hi,lo])
    for g,q,a in N:
        # q tourne avec l'enfant ; on creuse la pièce la moins « rigide »
        if RG[q['cls']]<=RG[a['cls']]: cib,ou,s=q,a,-1
        else: cib,ou,s=a,q,1
        os_=ou['m'].decompose() if ou['cls']=='W' else [ou['m']]
        if ou['mir'] and ou['seg'] in CEN and (cib['seg'] in CEN or not 0): os_=os_+[MX(w) for w in os_]
        m=cib['m']; v0=m.volume(); B=b0(bb(m),1)
        for w in os_:
            if not any(hit(B,bb(rend.tourne(w,o,k,s*x))) for x in an2[::2]): continue
            # outil réduit à ce qui passe près de la pièce, puis épaissi de 0,42 mm
            z=Manifold.batch_boolean([rend.tourne(Manifold.cube(tuple(B[i+3]-B[i] for i in range(3))).translate(tuple(B[:3])),o,k,-s*x)^w for x in an2[::3]],m3.OpType.Add) if ou['cls']!='W' else w
            w=z.simplify(.05); w.num_tri()
            if not w.num_tri(): continue
            w=Manifold.batch_boolean([w.translate(tuple(EP*np.array(d)/max(np.linalg.norm(d),1e-9))) for d in D26],m3.OpType.Add).simplify(.03); w=rend.neuf(w)
            for x in an2:
                u=rend.tourne(w,o,k,s*x)
                if hit(bb(m),bb(u)): m=m-u; m.num_tri()
                if m.num_tri()>15000: m=rend.neuf(m.simplify(.03))
            m=rend.neuf(m.simplify(.02))
        cc=sorted([x for x in m.decompose() if x.volume()>40],key=lambda x:-x.volume())
        if not cc or cc[0].volume()<.6*v0: print('!! trop creusé',cib['id'],ou['id'],cc and cc[0].volume()/v0); continue
        cib['m']=rend.neuf(cc[0]); fait.add(cib['id'])
        if 1-cc[0].volume()/v0>.01: print('  ',cib['id'],'/',ou['id'],'-%.1f%%'%(100-100*cc[0].volume()/v0),[round(x.volume()) for x in cc[1:]],flush=True)
    rend.sauve([x for x in P if x['id'] in fait],f'jf_{jo}.pkl')
print(round(time.time()-t0),'s')
