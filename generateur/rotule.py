import sys; sys.path.insert(0,'.'); a_,b_=sys.argv[1:3]; sys.argv=sys.argv[:1]
import rend,numpy as np
from lib import *
P=rend.lit(a_); I={p['id']:p for p in P}; s=I['pied_semelle_a']; v0=s['m'].volume()
for i,x in (('biel_a_bielle_a',132.),('biel_b_bielle_b',172.)):
    c=(x,40,127.7); b=I[i]['m']-cyl((x-30,40,127.7),(x+30,40,127.7),4.6,ch=.01); print(i,[round(t) for t in rend.bb(b)])
    for a in range(-10,11,2):
        for t in(-20,-10,0,10,20):
            u=rend.tourne(rend.tourne(b,c,(0,1,0),a),c,(1,0,0),t); w=(s['m']^u).volume(); s['m']=s['m']-u; s['m'].num_tri()
    print('reste',s['m'].volume()/v0)
c=sorted(s['m'].decompose(),key=lambda x:-x.volume()); print([round(x.volume()) for x in c]); s['m']=rend.neuf(c[0].simplify(.02)); rend.sauve(P,b_)
