# onglets 3D Builds « Marche » et « Course » à partir de la simulation : python3 onglets.py DOSSIER_PROJET marche.pkl 1.2 course.pkl 2.3
import sys,json,os,subprocess,numpy as np,mujoco,film
NOM=dict(hanche='hanche_tangage',roulis_h='hanche_roulis',rot_h='hanche_rotation',genou='genou',cheville='cheville',roulis_c='cheville_roulis',epaule='epaule_tangage',roulis_e='epaule_roulis',rot_b='bras_rotation',coude='coude',poignet='poignet',taille='taille',cou='cou_rotation',tang_c='tete_tangage')
R0=np.array([0,-.0078,.974]); COL={}
def onglet(D,nf,titre,pol,v,course):
    if (pol,v) in COL: L,nq,nj,F,jn,d=COL[(pol,v)]
    else:
        L,s,d,F=film.rejoue(pol,v,sec=12,xml='complet.xml',nsub=20); m=mujoco.MjModel.from_xml_path('complet.xml'); jn=[m.joint(i).name for i in range(1,m.njnt)]; nq,nj=s.nq,s.nj; COL[(pol,v)]=(L,nq,nj,F,jn,d)
    assert d!=1,'chute'; dt=.001; n=round(4.5*F); T=n/F; i0=int(5/dt); k=int(round(T/dt)); hz=.02; ts=np.linspace(0,T,int(round(T/hz))+1); ix=np.minimum(i0+np.round(ts/dt).astype(int),len(L)-1); q=L[ix]; ax=[0,round(T,3)]; tab={}
    def table(nm,y,u,dc=2):
        y=np.array(y,float); y=y-(y[-1]-y[0])*(ts/T) if nm!='pz_' else y # raccord de boucle
        tab[nm]=dict(axes=[ax],values=[round(float(a),dc) for a in y],units=['time (s)',u])
    let={}; qa={j:7+i for i,j in enumerate(jn)}
    for j in jn:
        b,z=(j[:-2],j[-2:]) if j[-2:] in('_g','_d') else (j,''); y=np.degrees(q[:,qa[j]]); y=-y if z=='_d' else y
        if np.abs(y).max()<.4: continue
        table('a_'+NOM[b]+z,y,'angle (deg)'); let[NOM[b]+z]=f'a_{NOM[b]}{z}(temps)'
    vit=-(q[-1,1]-q[0,1])/T; table('px',(q[:,0]-R0[0]-q[0,0])*1000,'length (mm)',1); table('py',(q[:,1]-q[0,1])*1000,'length (mm)',1); table('pz',(q[:,2]-R0[2])*1000,'length (mm)',1); tab['py']['values']=[round(a-float(np.mean(tab['py']['values'])),1) for a in tab['py']['values']]
    A=[]
    for r in q:
        M=np.zeros(9); mujoco.mju_quat2Mat(M,r[3:7].astype(float)); M=M.reshape(3,3); A.append((np.degrees(np.arctan2(M[2,1],M[2,2])),np.degrees(-np.arcsin(M[2,0])),np.degrees(np.arctan2(M[1,0],M[0,0]))))
    for i,a in enumerate(('rx','ry','rz')): table(a,np.array(A)[:,i],'angle (deg)')
    S=lambda j:np.array([np.abs(L[max(0,i-10):i+10,nq+jn.index(j)]).mean() for i in ix])
    for nm,j in(('c_genou','genou_g'),('c_hanche','hanche_g'),('c_chev','cheville_g')): table(nm,S(j),'torque (N·m)',1)
    G=L[:,nq+nj:nq+nj+2]; vol=float((G[i0:i0+k].max(1)==0).mean()); tf=f'{nf}_tables.json'; json.dump(tab,open(tf,'w'),ensure_ascii=False)
    o=[0,-7.8,974]; piv=[0,"-7.8 mm","974 mm"]; i1=i0+k
    O={"title":titre,"about":"Rejoue la course apprise en simulation" if course else "Rejoue la marche apprise en simulation","show":"model","format":"4.163","headline":("Course" if course else "Marche")+" simulée, {v as speed (m/s):2}",
     "note":("Les deux pieds sont en l'air %d %% du temps. "%round(100*vol) if course else "")+"Mouvement appris par des centaines de robots simulés (65 kg), puis enregistré. Aucun robot n'a été construit ni testé.",
     "look":[.75,-1,.18],"let":{"v":f"{vit:.3f} m/s",**let},
     "moves":[{"parts":"all","turn":f"{a}(temps)","axis":x,"about":piv} for a,x in(('rx','x'),('ry','y'),('rz','z'))]+[{"parts":"all","by":["px(temps)","py(temps)","pz(temps)"]}],
     "rows":[{"name":"Temps","slider":"temps","range":[0,f"{T:.3f} s"],"start":0,"shownAs":"time","loop":True}]+[{"name":n_,"value":"{%s(temps) as torque}"%c,"bar":f"{c}(temps) / {p} N·m","note":f"Barre pleine = couple maximal, {p} N·m."} for n_,c,p in(("Genou gauche","c_genou",200),("Hanche gauche","c_hanche",320),("Cheville gauche","c_chev",240))],
     "charts":[{"name":"Couple des moteurs, jambe gauche","shownAs":"torque","x":"temps","label":"Temps","yrange":[0,"%d N·m"%(20*np.ceil(max(max(tab[c]['values']) for c in('c_genou','c_hanche','c_chev'))/20))],"lines":[{"name":a,"y":f"{b}(temps)"} for a,b in(("Genou","c_genou"),("Hanche","c_hanche"),("Cheville","c_chev"))]}],"marks":[]}
    json.dump(O,open(f'{D}/{nf}.tab.txt','w'),ensure_ascii=False,indent=1); r=subprocess.run([os.environ['CAD3DB'],'tab.packTables',D,json.dumps(dict(tab=nf,file=os.path.abspath(tf)))],capture_output=True,text=True); print(titre,'vitesse %.2f vol %.2f cycle %.3f s x%d'%(vit,vol,1/F,n),(r.stdout+r.stderr)[-400:])
if __name__=='__main__': # DOSSIER peut être une liste séparée par des virgules
    for D in sys.argv[1].split(','):
        for a in('tab','tables'):
            if os.path.exists(f'{D}/marche.{a}.txt') and not os.path.exists(f'{D}/marche_ancienne.{a}.txt'): os.rename(f'{D}/marche.{a}.txt',f'{D}/marche_ancienne.{a}.txt')
        p=f'{D}/marche_ancienne.tab.txt'; j=json.load(open(p)); j['title']='Ancienne marche'; json.dump(j,open(p,'w'),ensure_ascii=False,indent=1)
        if len(sys.argv)>6: print(subprocess.run([os.environ['CAD3DB'],'tab.packTables',D,json.dumps(dict(tab='marche_ancienne',file=os.path.abspath(sys.argv[6])))],capture_output=True,text=True).stdout[-150:])
        onglet(D,'marche','Marche',sys.argv[2],float(sys.argv[3]),False); onglet(D,'course','Course',sys.argv[4],float(sys.argv[5]),True)
        json.dump(dict(title='Nouvelle marche et course',reason="Marche et course apprises en simulation ; l'ancienne marche reste dans son onglet"),open(f'{D}/change.json','w'),ensure_ascii=False)
