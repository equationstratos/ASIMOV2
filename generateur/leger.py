import pickle,numpy as np,manifold3d as m3; from manifold3d import Manifold
M=pickle.load(open('m.pkl','rb')); a=sum(len(p['t']) for p in M)
for p in M:
    e={'W':.22,'K':.18,'X':.06,'M':.05,'A':.06}.get(p['cls'],.05)
    m=Manifold(m3.Mesh64(np.array(p['v'],float),np.array(p['t']).astype(np.uint64)))
    if m.status()!=m3.Error.NoError or not m.num_tri(): print('tel quel',p['id']); continue
    s=m.simplify(e).to_mesh64(); v,t=np.array(s.vert_properties)[:,:3],np.array(s.tri_verts).astype(int)
    if abs(Manifold(s).volume()/m.volume()-1)<(.25 if p['cls']=='W' else .04): p['v'],p['t']=v,t
pickle.dump(M,open('m.pkl','wb')); print(a,'->',sum(len(p['t']) for p in M))
