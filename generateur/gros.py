# gros plans : python3 gros.py o.pkl sortie
import sys,pickle,rendu
o=pickle.load(open(sys.argv[1],'rb'))
V=dict(epaule_av=((-.95,-1.5,1.62),(-.25,0,1.40),170),epaule_cote=((-2.2,-.2,1.45),(-.25,0,1.40),170),epaule_ar=((-.9,1.5,1.6),(-.25,0,1.4),170),
 coude=((-1.5,-.9,1.25),(-.28,0,1.18),190),coude_c=((-2.0,0,1.2),(-.28,0,1.17),190),hanche_av=((-.7,-1.7,1.05),(-.1,0,.95),170),hanche_c=((-2.2,-.3,1.0),(-.13,0,.95),170),hanche_ar=((-.8,1.7,1.05),(-.1,0,.95),170),
 genou_av=((-.9,-1.5,.7),(-.15,0,.6),190),genou_c=((-2.0,-.1,.62),(-.15,0,.6),190),genou_ar=((-.9,1.5,.7),(-.15,0,.6),190),chev_av=((-.8,-1.3,.35),(-.15,-.03,.13),190),chev_c=((-1.9,-.1,.18),(-.15,-.03,.13),190),chev_ar=((-.7,1.4,.3),(-.15,0,.15),190),cou=((-.9,-1.0,1.7),(0,0,1.55),170),taille=((-.8,-1.5,1.2),(0,0,1.09),150))
rendu.VUES.update(V); pal=sys.argv[3] if len(sys.argv)>3 else 'gris'; L=sys.argv[4].split(',') if len(sys.argv)>4 else list(V)
from PIL import Image
for v in L: rendu.scene(o,pal,v,f'g_{v}.png',560,560,10)
n=4; W=Image.new('RGB',(560*n,560*((len(L)+n-1)//n)))
for i,v in enumerate(L): W.paste(Image.open(f'g_{v}.png').convert('RGB'),(i%n*560,i//n*560))
W.save(sys.argv[2])
