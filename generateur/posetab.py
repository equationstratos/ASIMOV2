import os; os.environ['IDS']='1'
import json,gzip,base64,re,numpy as np,col
C=col.Corps(); inv=dict(hanche_tangage='hanche',hanche_roulis='roulis_h',hanche_rotation='rot_h',genou='genou',cheville='cheville',cheville_roulis='roulis_c',epaule_tangage='epaule',epaule_roulis='roulis_e',bras_rotation='rot_b',coude='coude',poignet='poignet',taille='taille',cou_rotation='cou',tete_tangage='tang_c')
for t in('marche','course','marche_ancienne'):
    s=open(f'onglets/{t}.tables.txt').read(); d=json.loads(gzip.decompress(base64.b64decode(re.search(r'base64,([A-Za-z0-9+/=\s]+)',s).group(1))))
    T=d.get('tables',d); A={k[2:]:np.array(v['values']) for k,v in T.items() if k[:2]=='a_'}; n=len(next(iter(A.values()))); S={}; 
    for i in range(0,n,max(1,n//26)):
        q={}
        for k,v in A.items():
            z=k[-2:] if k[-2:] in('_g','_d') else ''; b=k[:-2] if z else k; q[inv[b]+z]=float(v[i])*(-1 if z=='_d' else 1)
        for x in C.choc(q,vmin=15):
            if x[1][:4] in('biel',) or x[3][:4]=='biel': continue
            S[x[1:]]=max(S.get(x[1:],0),round(x[0]))
    print(t,n,S,{k:[round(v.min()),round(v.max())] for k,v in A.items() if k[:6] in('genou_','hanche')},flush=True)
