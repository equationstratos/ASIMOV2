import sys; D=sys.argv[1]
import json
J=[f'{n}_{s}' for n in('hanche','genou','cheville','epaule','coude') for s in 'gd']+['taille','cou']
def d(t,j,to,most='60 N·m',dur='1.2 s',**k): return dict({"t":f"{t} s","for":dur,"drive":j,"to":f"{to} deg","most":most},**k)
def pose(t,b,first=True,**q):
    out=[]
    for i,(j,v) in enumerate(q.items()): out.append(d(t,j,v,**({"button":b} if i==0 else {})))
    return out
neutral=dict(epaule_g=0,epaule_d=0,coude_g=0,coude_d=0,hanche_g=0,hanche_d=0,genou_g=0,genou_d=0,taille=0,cou=0)
salut=dict(epaule_d=112,coude_d=38,cou=15,taille=8)
pas=dict(hanche_g=-40,genou_g=60,epaule_g=28,coude_g=-35,epaule_d=35,coude_d=35,cou=0,taille=-8)
sc={"title":"Prendre la pose","duration":"9 s","expect":["design stays upright"],"steps":pose(1,"Saluer",**salut)+pose(3.8,"Lever la jambe",**pas)+pose(6.6,"Remettre droit",**neutral)}
T={"title":"Try it","about":"Mouvements prévus une fois les moteurs montés","show":"world","format":"4.160","physics":8,"result":"illustrated","place":"garage","scaleProp":False,
 "design":{"fixed":True,"finish":{"tete_visiere_":"gloss"}},
 "joints":{j:{"friction":"25 N·m","sound":"motor"} for j in J},
 "camera":{"from":["28 deg","8 deg"],"at":[0,0,"880 mm"],"span":"3300 mm"},"scenes":[sc]}
import re
N=re.findall(r'use (\S+) = ',open(''+D+'/main.asm.txt').read())
T['design']['finish'].update({n:'glow' for n in N if 'lumiere' in n})
json.dump(T,open(''+D+'/try_it.tab.txt','w'),ensure_ascii=False,indent=1)
