import pickle,numpy as np,rendu,sys
d=pickle.load(open('/tmp/t/m.pkl','rb')); o=[]
for p in d:
    c=p['cls']; ext=c in 'SDVNGMK' and p['nom'][:6]!='bielle'
    for m in ((0,1) if p['mir'] else (0,)):
        v,t=p['v'],p['t']
        if m: v,t=v*[-1,1,1],t[:,::-1]
        # vue de face : moitié gauche de l'image (x<0) habillée, l'autre ouverte
        if ext:
            if p['mir']:
                if v[:,0].mean()>0: continue
            else:
                import manifold3d as m3
                k=m3.Manifold(m3.Mesh64(v.astype(float),t.astype(np.uint64)))
                if k.num_tri():
                    k=k.split_by_plane((-1,0,0),0.)[0].to_mesh64(); v,t=np.array(k.vert_properties)[:,:3],np.array(k.tri_verts)
                else:
                    t=t[v[t][:,:,0].max(1)<=.5]
                if not len(t): continue
        o.append((c if c not in 'M' or ext else 'M',v,t))
import bpy
mt=rendu.mats
def mats(pal):
    q=mt(pal)
    for k,c,me in(('X',(.03,.16,.42),.3),('A',(.55,.56,.58),.8),('B',(.05,.32,.12),0)):
        p=q[k].node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*c,1); p.inputs['Metallic'].default_value=me
    return q
rendu.mats=mats
W,H,N=map(int,sys.argv[1].split('x'))
for v in sys.argv[2:]: rendu.scene(o,'gris',v,'/tmp/t/int_%s.png'%v,W,H,N)
