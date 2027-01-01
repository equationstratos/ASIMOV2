import json,sys,web_export as w,ppo,jax,pickle,numpy as np
def gen0(f='ck/gen0.pkl'):
    p=ppo.init(0); z=lambda n:dict(m=np.zeros(n,'f'),v=np.ones(n,'f'),n=1e-4); ppo.sauve(f,dict(p=p,no=z(66),nc=z(77),cfg={},it=0,tot=0))
def ecrire(liste,scenes): json.dump(dict(liste=[dict(nom=n,**w.pol(f)) for n,f in liste],scenes=scenes),open(w.W+'/generations.json','w'),ensure_ascii=False)
