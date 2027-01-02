"""mouvements combinés : pieds (tangage x roulis de cheville), biellettes, cuisse contre câble de hanche"""
import sys; sys.path.insert(0,'.'); a_,b_=sys.argv[1:3]; sys.argv=sys.argv[:1]
import rend,col,itertools,numpy as np
from lib import *
P=rend.lit(a_); I={p['id']:p for p in P}; F=np.diag([1,-1,1,1.])
def taille(ids,outils,poses,e=.4):
    for i in ids:
        p=I[i]; s=p['seg']; cs=s if s in('bassin','torse') else s+'_g'; m=p['m']; v0=m.volume()
        for o in outils:
            q=I[o]; co=q['seg']+'_g'; qm=q['m'].simplify(.06); D=[qm.translate(tuple(d)) for d in ([0,0,0],[e,0,0],[-e,0,0],[0,e,0],[0,-e,0],[0,0,e],[0,0,-e])]
            for z in poses:
                M=col.fk(z); T=F@np.linalg.inv(M[cs])@M[co]@F
                for d in D:
                    u=d.transform(T[:3]); 
                    if rend.hit(rend.bb(m),rend.bb(u)): m=m-u; m.num_tri()
            m=rend.neuf(m.simplify(.03))
        c=sorted([x for x in m.decompose() if x.volume()>40],key=lambda x:-x.volume()); p['m']=c[0]; print(i,outils,'-%.2f%%'%(100-100*c[0].volume()/v0),[round(x.volume()) for x in c[1:]],flush=True)
ch=[dict(cheville_g=float(a),roulis_c_g=float(b)) for a in range(-20,21,4) for b in(-9,-4.5,0,4.5,9)]
et=[i for i in I if i.startswith('pied_etrier') ]; taille(et,['tibia_berceau','tibia_roul_t','tibia_roul_t_2'],ch)
taille([i for i in I if i.startswith('tibia_arete')],['biel_a_bielle_a','biel_b_bielle_b'],[dict(cheville_g=float(a)) for a in range(-20,21,4)])
taille([i for i in I if i.startswith('bassin_cable_h2')],['cuisse_coque0','cuisse_coque0_2','cuisse_coque0_3'],[dict(hanche_g=-90.,roulis_h_g=float(r),rot_h_g=float(t)) for r in(-10,-5,0) for t in(-15,0,15)]+[dict(hanche_g=-85.,roulis_h_g=float(r),rot_h_g=float(t)) for r in(-10,0) for t in(-15,0,15)])
rend.sauve(P,b_)
