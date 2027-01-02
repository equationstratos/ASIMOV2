import pickle,json
B=[];R={}
for n in('bassin','hanche','tibia','torse'): B+=pickle.load(open(f'etape_f0_{n}.pkl','rb')); R|=json.load(open(f'demontage_{n}.json'))
json.dump(R,open('demontage.json','w'),ensure_ascii=False); print(len(B),{g:v['bloque'] for g,v in R.items() if v['bloque']},[a for v in R.values() for a in v['actions']])
pickle.dump(B+pickle.load(open('vis_tout.pkl','rb')),open('etape_fin.pkl','wb'))
