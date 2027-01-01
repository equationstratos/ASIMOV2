import pickle,trimesh,numpy as np
from lib import *
for p in pickle.load(open('etape.pkl','rb')):
    if (p['seg'],p['nom']) in (('cuisse','coque0'),('bras','pad_ar'),('pied','cou_pied')):
        M=Manifold(m3.Mesh64(p['mv'],p['mt'].astype(np.uint64))); print(p['nom'],M.num_tri(),M.genus())
        for s in(0,.02,.05,.2,.5):
            q=M.simplify(s) if s else M
            for k in(1.5,.7,0):
                for ang in (14,30):
                    v,t=bvl(q,k,ang); m=trimesh.Trimesh(v,t,process=False); m.merge_vertices(digits_vertex=4); m.update_faces(m.nondegenerate_faces(height=1e-6)); m.update_faces(m.unique_faces()); print(s,k,ang,(np.unique(m.edges_sorted,axis=0,return_counts=True)[1]!=2).sum(),round(m.volume/M.volume(),3),end=' | ')
            print()
