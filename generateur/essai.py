import sys; D=sys.argv[1]
import json
J=[f'{n}_{s}' for n in('hanche_tangage','hanche_roulis','hanche_rotation','genou','cheville','cheville_roulis','epaule_tangage','epaule_roulis','bras_rotation','coude','poignet') for s in 'gd']+['taille','cou_rotation','tete_tangage']
def d(t,j,to,most='120 N·m',dur='1.2 s',**k): return dict({"t":f"{t} s","for":dur,"drive":j,"to":f"{to} deg","most":most},**k)
def pose(t,b,first=True,**q):
    out=[]
    for i,(j,v) in enumerate(q.items()): out.append(d(t,j,v,'1000 N·m' if j=='tete_tangage' else '120 N·m',**({"button":b} if i==0 else {})))
    return out
neutral=dict(epaule_tangage_g=0,epaule_tangage_d=0,coude_g=0,coude_d=0,hanche_tangage_g=0,hanche_tangage_d=0,genou_g=0,genou_d=0,taille=0,cou_rotation=0,tete_tangage=0,poignet_d=0,poignet_g=0,epaule_roulis_d=0,bras_rotation_d=0,hanche_roulis_g=0)
salut=dict(epaule_tangage_d=112,coude_d=38,cou_rotation=15,taille=8,poignet_d=60,epaule_roulis_d=-12,bras_rotation_d=25,tete_tangage=8)
pas=dict(hanche_tangage_g=-40,genou_g=60,epaule_tangage_g=28,coude_g=-35,epaule_tangage_d=35,coude_d=35,cou_rotation=0,taille=-8,poignet_d=0,epaule_roulis_d=0,bras_rotation_d=0,tete_tangage=0,hanche_roulis_g=8)
sc={"title":"Prendre la pose","duration":"9 s","expect":["design stays upright"],"steps":pose(1,"Saluer",**salut)+pose(3.8,"Lever la jambe",**pas)+pose(6.6,"Remettre droit",**neutral)}
grand=dict(epaule_roulis_g=70,epaule_roulis_d=-70,coude_g=30,coude_d=-30,hanche_tangage_g=-85,genou_g=84,cou_rotation=60,taille=0)
ecart=dict(hanche_tangage_g=0,genou_g=0,hanche_roulis_g=42,hanche_roulis_d=-42,cou_rotation=-60)
demi=dict(hanche_roulis_g=0,hanche_roulis_d=0,taille=75,cou_rotation=0,epaule_tangage_g=-150,epaule_tangage_d=150,epaule_roulis_g=0,epaule_roulis_d=0)
fin=dict(taille=0,epaule_tangage_g=0,epaule_tangage_d=0,coude_g=0,coude_d=0)
sc2={"title":"Grands angles","duration":"12 s","expect":["design stays upright"],"steps":pose(1,"Lever le genou à 85°",**grand)+pose(3.8,"Écarter les jambes",**ecart)+pose(6.6,"Tourner le buste",**demi)+pose(9.4,"Remettre droit",**fin)}
T={"title":"Try it","about":"Mouvements prévus, aux angles d'Asimov v1","show":"world","format":"4.160","physics":8,"result":"illustrated","place":"garage","scaleProp":False,
 "design":{"fixed":True,"finish":{"tete_visiere_":"gloss"}},
 "joints":{j:{"friction":"25 N·m","sound":"motor"} for j in J},
 "camera":{"from":["28 deg","8 deg"],"at":[0,0,"880 mm"],"span":"3300 mm"},"scenes":[sc,sc2]}
import re
N=re.findall(r'use (\S+) = ',open(''+D+'/main.asm.txt').read())
T['design']['finish'].update({n:'glow' for n in N if 'lumiere' in n})
json.dump(T,open(''+D+'/try_it.tab.txt','w'),ensure_ascii=False,indent=1)
