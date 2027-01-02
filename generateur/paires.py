import lib,importlib,sys,time
from lib import *
s=sys.argv[1]; importlib.import_module(s)
pr={'G':0,'V':1,'M':2,'S':3,'D':4,'K':5}
L=sorted(lib.P,key=lambda p:pr[p['cls']]); done=[]
bb=lambda m:m.bounding_box()
def hit(a,b): return all(a[i]<b[i+3] and b[i]<a[i+3] for i in range(3))
for p in L:
    m=p['m']
    for n,q in done:
        if hit(bb(m),bb(q)):
            print(p['nom'],'-',n,m.num_tri(),q.num_tri(),flush=True); t=time.time(); m=m-q; m.num_tri()
            if time.time()-t>1: print('LENT')
    done.append((p['nom'],m)); 
    if p['mir']: x=MX(m); x.num_tri(); done.append((p['nom']+"'",x))
