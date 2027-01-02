import json,sys,web_export as w,ppo,jax,pickle,numpy as np
def ecrire(liste,scenes): json.dump(dict(liste=[dict(nom=n,**w.pol(f)) for n,f in liste],scenes=scenes),open(w.W+'/generations.json','w'),ensure_ascii=False)
