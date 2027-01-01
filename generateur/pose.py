# rendu d'une pose : python3 pose.py "j=a,..." vue sortie
import sys,rendu,numpy as np,pickle
import col
q={k:float(v) for k,v in (x.split('=') for x in sys.argv[1].split(',') if x)}
C=col.Corps(); M=col.fk(q); o=[]
for p in C.P: m=M[p['c']]; o.append((p['cls'],p['v']@m[:3,:3].T+m[:3,3],p['t']))
rendu.VUES.update(col1=((-.9,-1.3,1.95),(-.02,-.05,1.5),150),col2=((.55,-1.3,2.1),(.05,-.05,1.5),170),ep2=((-1.5,-1.0,1.55),(-.24,0,1.44),150),large=((-3.0,-7.2,1.3),(0,0,.95),100),hanche=((-1.2,-1.9,.95),(-.12,0,.93),95),epaule=((-1.0,-1.7,1.5),(-.24,0,1.36),95),coude=((-1.5,-1.3,1.2),(-.28,-.03,1.2),110))
for v in sys.argv[2].split(','): rendu.scene(o,'gris',v,sys.argv[3]+'_'+v+'.png',700,800,10)
