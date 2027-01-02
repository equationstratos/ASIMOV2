
python3 - <<'P'
import pickle,json,glob
B=[];R={}
for n in('bassin','hanche','tibia','torse'): B+=pickle.load(open(f'etape_f0_{n}.pkl','rb')); R|=json.load(open(f'demontage_{n}.json'))
pickle.dump(B,open('etape_f0.pkl','wb')); json.dump(R,open('demontage.json','w'),ensure_ascii=False); print(len(B),len({b['id'] for b in B}))
P
rm -f etape_f_*.pkl
for g in bassin,cuisse,man_a,man_b,biel_a,biel_b tibia,cou hanche,pivot,pied,croix,tete,main torse,epaule,delto,bras,avbras; do python3 vis.py $g > vis_${g%%,*}.txt 2>&1 & done; wait
python3 - <<'P'
import pickle,json
B=[];V={};S=[]
for n in('bassin','tibia','hanche','torse'): B+=pickle.load(open(f'etape_f_{n}.pkl','rb')); j=json.load(open(f'vis_{n}.json')); V|=j['vis']; S+=j['sans']
pickle.dump(B,open('etape_f.pkl','wb')); json.dump(dict(vis=V,sans=S),open('vis.json','w'),ensure_ascii=False)
Q={b['id']:b for b in B}; import numpy as np
v=lambda b:abs(np.einsum('ij,ij->i',b['mv'][b['mt'][:,0]],np.cross(b['mv'][b['mt'][:,1]],b['mv'][b['mt'][:,2]])).sum()/6000)
print('vis',sum(map(len,V.values())),'sans',len([i for i in S if Q[i]['cls']!='A']),[(round(v(Q[i]),1),i) for i in sorted(S,key=lambda i:-v(Q[i])) if Q[i]['cls']!='A' and v(Q[i])>2])
P
