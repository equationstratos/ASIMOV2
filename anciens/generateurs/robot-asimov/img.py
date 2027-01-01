import sys,pickle,rendu
o=pickle.load(open('/tmp/t/o.pkl','rb')); pal=sys.argv[1]
W,H,N=map(int,sys.argv[2].split('x'))
for v in sys.argv[3:]: rendu.scene(o,pal,v,'/tmp/t/%s_%s.png'%(pal,v),W,H,N)
