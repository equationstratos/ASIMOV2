import rend
from lib import *
P=rend.lit('etape.pkl'); Q=[]
for p in P:
    k=(p['seg'],p['nom'])
    if k==('delto','pad_av') and p['m'].volume()<1000 or k==('epaule','fil_pad_h'): continue
    if k==('epaule','pad_bande_h'): p['m']=rend.neuf(p['m'].split_by_plane((0,0,1),1477.)[0])
    if k==('epaule','pad_petale_h'): p['m']=rend.neuf(p['m'].split_by_plane((0,0,1),1475.)[0])
    Q.append(p)
rend.sauve(Q,'etape.pkl')
