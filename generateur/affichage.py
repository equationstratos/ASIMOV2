# onglet « Affichage » : châssis, moteurs, pièces imprimées, ensemble ou séparément. python3 affichage.py PROJET
import re,json,sys,os
D=sys.argv[1]; s=open(D+'/main.asm.txt').read(); U=dict(re.findall(r'use (\w+) = part\("(\w+)\.part"',s)); cat={'c':[],'m':[],'i':[]}
for v,f in U.items():
    cat['c' if re.search(r'_(structure|roulements|boulons)(_c)?$',f) else 'm' if re.search(r'_(moteurs(_c)?|batterie|calculateur)$',f) else 'i'].append(v)
c,m,i=cat['c'],cat['m'],cat['i']
L=[('Tout afficher',[]),('Cacher le châssis',c),('Cacher les moteurs',m),('Cacher les pièces imprimées',i),('Châssis seul',m+i),('Moteurs seuls',c+i),('Pièces imprimées seules',c+m)]
N={'Châssis seul':'Structure en aluminium, axes, roulements et boulons. Les moteurs, cachés ici, relient ces pièces entre elles.','Moteurs seuls':'Moteurs, batterie et calculateur.','Pièces imprimées seules':'Coques, carters et habillages, avec leurs vis.'}
T=dict(title='Affichage',about='Montrer ou cacher le châssis, les moteurs, les pièces imprimées',show='model',format='4.0',headline='Touchez une ligne',look='home',
 rows=[dict(name=n,hide=h,**({'note':N[n]} if n in N else {})) if h else dict(name=n,hide=[]) for n,h in L])
json.dump(T,open(D+'/affichage.tab.txt','w'),ensure_ascii=False,indent=1); print(len(c),'châssis',len(m),'moteurs',len(i),'imprimées')
