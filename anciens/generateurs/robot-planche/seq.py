import lib,importlib,sys
from lib import *
for m in sys.argv[1:]: importlib.import_module(m)
pr={'G':0,'V':1,'M':2,'S':3,'D':4,'K':5}
for s in sys.argv[1:]:
    acc=None
    for p in sorted([p for p in lib.P if p['seg']==s],key=lambda p:pr[p['cls']]):
        print(s,p['nom'],flush=True)
        m=p['m']-acc if acc is not None else p['m']; m.num_tri(); q=sym(m) if p['mir'] else m; q.num_tri(); acc=q if acc is None else acc+q; n=acc.num_tri()
