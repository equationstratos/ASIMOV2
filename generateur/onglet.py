# onglet « Marche » : rejoue les angles enregistrés par la simulation MuJoCo
import numpy as np,json,sys,subprocess,re
D=sys.argv[1]; z=np.load('marche_ok.npz',allow_pickle=True); q=z['q']; jn=[str(x) for x in z['jn']]; T=z['t']; dt=.02
NOM=dict(hanche='hanche_tangage',roulis_h='hanche_roulis',rot_h='hanche_rotation',genou='genou',cheville='cheville',roulis_c='cheville_roulis',epaule='epaule_tangage',roulis_e='epaule_roulis',rot_b='bras_rotation',coude='coude',poignet='poignet',taille='taille',cou='cou_rotation',tang_c='tete_tangage')
TP=.58; CY=2*TP; n=4; t0=1+12*TP; L=n*CY   # 4 cycles (8 pas) en régime établi
ts=np.arange(0,L+1e-9,dt); k=np.arange(len(q))*dt
I=lambda y:np.interp(t0+ts,k,y)
tab={}; let={}; ax=[round(float(x),3) for x in (0,ts[-1])]
def table(nm,y,u,d=2): tab[nm]=dict(axes=[ax],values=[round(float(v),d) for v in y],units=['time (s)',u])
for i,j in enumerate(jn):
    b,s=(j[:-2],j[-2:]) if j[-2:] in('_g','_d') else (j,''); y=np.degrees(q[:,7+i]); y=-y if s=='_d' else y
    if np.abs(y).max()<.4: continue
    table('a_'+NOM[b]+s,I(y),'angle (deg)'); let[NOM[b]+s]=f'a_{NOM[b]}{s}(temps)'
# bassin
y=I(q[:,1]); table('px',I(q[:,0])*1000,'length (mm)',1); table('py',(y-(y[0]+y[-1])/2)*1000,'length (mm)',1); table('pz',I(q[:,2])*1000,'length (mm)',1)
import mujoco
R=[]; 
for r in q:
    m=np.zeros(9); mujoco.mju_quat2Mat(m,r[3:7]); m=m.reshape(3,3); R.append((np.degrees(np.arctan2(m[2,1],m[2,2])),np.degrees(-np.arcsin(m[2,0])),np.degrees(np.arctan2(m[1,0],m[0,0]))))
R=np.array(R)
for i,a in enumerate(('rx','ry','rz')): table(a,I(R[:,i]),'angle (deg)')
# couples : signal lissé 20 ms, enregistré tous les 5 ms
tt=np.arange(len(T))*.005; S=lambda y:np.interp(t0+ts,tt,np.convolve(np.abs(y),np.ones(4)/4,'same'))
for nm,j in (('c_genou','genou_g'),('c_hanche','roulis_h_g'),('c_chev','cheville_g')): table(nm,S(T[:,jn.index(j)]),'torque (N·m)',1)
json.dump(tab,open('marche_tables.json','w'),ensure_ascii=False)
v=-(y[-1]-y[0])/ts[-1]; print('vitesse',round(v,3),'m/s')
piv=["0 mm","0 mm","0 mm"]
O={"title":"Marche","about":"Rejoue la marche calculée en simulation physique","show":"model","format":"4.163","headline":"Marche simulée, {v as speed (m/s):2}",
"note":"Mouvement enregistré dans une simulation physique (65 kg, 8 pas sur 60), rejoué à l'échelle réelle. Aucun robot n'a été construit ni testé.",
"look":[0.75,-1,0.18],"let":{"v":f"{v:.3f} m/s",**let},
"moves":[{"parts":"all","turn":"rx(temps)","axis":"x","about":[0,0,0]},{"parts":"all","turn":"ry(temps)","axis":"y","about":[0,0,0]},{"parts":"all","turn":"rz(temps)","axis":"z","about":[0,0,0]},{"parts":"all","by":["px(temps)","py(temps)","pz(temps)"]}],
"rows":[{"name":"Temps","slider":"temps","range":[0,f"{ts[-1]:.2f} s"],"start":0,"shownAs":"time","loop":True},
{"name":"Genou gauche","value":"{c_genou(temps) as torque}","bar":"c_genou(temps) / 200 N·m","note":"Barre pleine = couple maximal du moteur, 200 N·m."},
{"name":"Hanche, côté","value":"{c_hanche(temps) as torque}","bar":"c_hanche(temps) / 320 N·m","note":"Barre pleine = couple maximal du moteur, 320 N·m."},
{"name":"Cheville gauche","value":"{c_chev(temps) as torque}","bar":"c_chev(temps) / 240 N·m","note":"Barre pleine = couple maximal des deux moteurs, 240 N·m."}],
"charts":[{"name":"Couple des moteurs, jambe gauche","shownAs":"torque","x":"temps","label":"Temps","yrange":[0,"160 N·m"],"lines":[{"name":"Genou","y":"c_genou(temps)"},{"name":"Hanche","y":"c_hanche(temps)"},{"name":"Cheville","y":"c_chev(temps)"}]}],
"marks":[]}
# empreintes : position des semelles à l'appui
json.dump(O,open(D+'/marche.tab.txt','w'),ensure_ascii=False,indent=1)
cad=__import__("os").environ["CAD3DB"]
r=subprocess.run([cad,'tab.packTables',D,json.dumps({"tab":"marche","file":"marche_tables.json"})],capture_output=True,text=True); print((r.stdout+r.stderr)[-700:])
