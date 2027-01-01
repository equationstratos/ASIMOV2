import sys,pickle,rendu,numpy as np
o=pickle.load(open(sys.argv[1],'rb')); pal=sys.argv[2]
for v in sys.argv[3].split(','):
    rendu.scene(o,pal,v,sys.argv[4]+'_'+v+'.png',*( (620,1150) if v in('face','profil','dos','34') else (900,900)),12)
