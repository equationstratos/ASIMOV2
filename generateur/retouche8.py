# casque étiré vers le haut de 6,5 mm (progressif au-dessus de l'axe) : taille totale >= 1,75 m
import rend,numpy as np
P=rend.lit('etape.pkl'); Z0,Z1,D=1650.,1725.,6.5
def w(v):
    v=np.array(v); v[:,2]+=D*np.clip((v[:,2]-Z0)/(Z1-Z0),0,1); return v
for p in P:
    if p['seg']=='tete' and p['m'] is not None and p['nom'][:2]!='m_' : p['m']=p['m'].warp_batch(w)
rend.sauve(P,'etape.pkl')
d={p['nom']:p for p in P if p['seg']=='tete'}
f=d['fil_tete']['m']; s=f+f.mirror((1,0,0)) if d['fil_tete']['mir'] else f
d['visiere']['m']=rend.neuf(d['visiere']['m']-s); print('visiere',d['visiere']['m'].volume(),len(d['visiere']['m'].decompose()))
rend.sauve(P,'etape.pkl')
