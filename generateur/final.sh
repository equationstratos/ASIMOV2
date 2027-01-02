
python3 - <<'P'
import sys; sys.path.insert(0,'.')
import rend; bb=rend.bb
B=rend.lit('etape_f.pkl'); W=[b for b in B if b['cls']=='W']; L=[b for b in B if b['cls']!='W']; n=0
for i,a in enumerate(L):
    for b in L[i+1:]:
        if a['seg']==b['seg'] and rend.hit(bb(a['m']),bb(b['m'])):
            v=(a['m']^b['m']).volume()
            if v>2:
                k,p=(a,b) if (a['cls'] in 'AX' or (b['cls'] not in 'AX' and a['m'].volume()<b['m'].volume())) else (b,a)
                if p['cls'] in 'AX': continue
                g=k['m']
                p['m']=p['m']-g.translate((.15,0,0))-g.translate((-.15,0,0))-g.translate((0,0,.15))-g.translate((0,0,-.15))-g.translate((0,.15,0))-g.translate((0,-.15,0)); c=[z for z in p['m'].decompose() if z.volume()>60]; p['m']=rend.neuf(max(c,key=lambda z:z.volume())); n+=1
for b in L: b['nom0']=b['nom']; b['nom']=b['id'][len(b['seg'])+1:]; b.pop('o',None)
rend.sauve(L,'etape_f2.pkl'); rend.sauve(W,'vis_tout.pkl'); print('recouvrements nettoyés',n)
P
bash fabtout.sh etape_f2.pkl
python3 - <<'P'
import pickle,json
B=[];R={}
for n in('bassin','hanche','tibia','torse'): B+=pickle.load(open(f'etape_f0_{n}.pkl','rb')); R|=json.load(open(f'demontage_{n}.json'))
json.dump(R,open('demontage.json','w'),ensure_ascii=False); print(len(B),{g:v['bloque'] for g,v in R.items() if v['bloque']},[a for v in R.values() for a in v['actions']])
pickle.dump(B+pickle.load(open('vis_tout.pkl','rb')),open('etape_fin.pkl','wb'))
P
