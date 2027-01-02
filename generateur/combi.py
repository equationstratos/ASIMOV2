# tirages au hasard dans toute la plage : mécanisme d'un même membre, puis corps entier
import numpy as np,col,sys
C=col.Corps(); r=np.random.default_rng(1); L=col.LIM
bras=['epaule','roulis_e','rot_b','coude','poignet']; jam=['hanche','roulis_h','rot_h','genou','cheville','roulis_c']
def tir(js,z,k=1.): return {j+'_'+z:float(k*r.uniform(*L[j])) for j in js}
from collections import Counter
for n,js,segs in (('bras',bras,[s+'_g' for s in('epaule','delto','bras','avbras','main')]),('jambe',jam,['bassin']+[s+'_g' for s in('hanche','pivot','cuisse','tibia','croix','pied','man_a','man_b','biel_a','biel_b')]),('tete',['cou','tang_c'],['torse','cou','tete'])):
    c=Counter(); k=0; ex={}
    for i in range(60):
        q=tir(js,'g') if n!='tete' else {j:float(r.uniform(*L[j])) for j in js}
        x=C.choc(q,segs,segs)
        if x: k+=1
        for v,a,pa,b,pb in x: c[(a,pa,b,pb)]+=1; ex.setdefault((a,pa,b,pb),(v,{j:round(w) for j,w in q.items()}))
    print(n,k,'/60 poses avec contact'); 
    for p,m in c.most_common(12): print('  ',m,p,ex[p])
