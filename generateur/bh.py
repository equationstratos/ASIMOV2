import numpy as np,col,os,sys
C=col.Corps(); r=np.random.default_rng(1); L=col.LIM; jam=['hanche','roulis_h','rot_h','genou','cheville','roulis_c']; k=[0,0,0]; E=[]
for i in range(150):
    q={j+'_g':float(r.uniform(*L[j])) for j in jam}; x=C.choc(q,['bassin'],['cuisse_g'])
    if x: k[0]+=1; E.append([round(q[j+'_g']) for j in jam[:3]])
# plages de la marche et de la course (rentrée/sortie et rotation limitées)
for h in range(-90,31,10):
    for ro in(-10,-5,0,10,20):
        for rt in(-15,0,15):
            x=C.choc(dict(hanche_g=h,roulis_h_g=ro,rot_h_g=rt),['bassin'],['cuisse_g','hanche_g'])
            if x: k[1]+=1; k[2]=max(k[2],max(a[0] for a in x)); E.append(('usage',h,ro,rt,round(x[0][0]),x[0][2],x[0][4]))
print(k,E[:60])
