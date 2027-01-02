# zoom libre : python3 zo.py o.pkl sortie x,y,z:cx,cy,cz:foc ...
import sys,pickle,rendu
from PIL import Image
o=pickle.load(open(sys.argv[1],'rb')); L=[]
for i,a in enumerate(sys.argv[3:]):
    p,c,f=a.split(':'); rendu.VUES['z%d'%i]=(tuple(map(float,p.split(','))),tuple(map(float,c.split(','))),float(f)); rendu.scene(o,'gris','z%d'%i,'z%d.png'%i,700,700,10); L.append(Image.open('z%d.png'%i).convert('RGB'))
W=Image.new('RGB',(700*len(L),700)); [W.paste(m,(700*i,0)) for i,m in enumerate(L)]; W.save(sys.argv[2])
