import sys,glob,json; sys.path.insert(0,'.'); a_,b_=sys.argv[1:3]; sys.argv=sys.argv[:1]
import rend,numpy as np
from lib import *
P=rend.lit(a_); idx={p['id']:p for p in P}; n=0
for f in glob.glob('jf_*.pkl'):
    for q in rend.lit(f):
        p=idx[q['id']]; v=p['m'].volume(); m=p['m']^q['m']; c=sorted(m.decompose(),key=lambda x:-x.volume()); p['m']=rend.neuf(c[0].simplify(.01)) ; n+=1
        if c[0].volume()<.97*v: print(q['id'],round(c[0].volume()/v,3),[round(x.volume()) for x in c[1:] if x.volume()>40])
print(n,'pièces reprises'); rend.sauve(P,b_)
C=[(p['seg'],c,p['mir']) for p in P if p['cls']=='W' for c in p['m'].decompose()]; V={}
for p in P:
    if p['cls']!='W': V[p['id']]=sum(1 for s,c,mi in C if s==p['seg'] and rend.hit(rend.bb(c),rend.bb(p['m'])) and c.min_gap(p['m'],.5)<.4)
json.dump(dict(vis={i:[0]*k for i,k in V.items()}),open('vis.json','w')); print(len(C),'vis modélisées,',sum(2 if mi else 1 for _,_,mi in C),'sur le robot ; sans vis :',[(i,round(idx[i]['m'].volume()/1000)) for i,k in V.items() if k==0 and idx[i]['cls'] in 'SDKN' and idx[i]['m'].volume()>8000])
