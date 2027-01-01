import pickle,sys,os,struct,numpy as np
d=pickle.load(open('/tmp/s/m.pkl','rb')); import trimesh
bad=0
for p in d:
    m=trimesh.Trimesh(p['v'],p['t'],process=True); 
    if not m.is_watertight or m.volume<=0: bad+=1; print('non étanche',p['seg'],p['nom'],round(m.volume),m.body_count)
print(bad,'/',len(d), sum(len(p['t']) for p in d))
