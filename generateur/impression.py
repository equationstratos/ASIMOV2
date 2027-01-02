"""fichiers d'impression : une pièce = un STL fermé, posé à plat, qui tient sur un plateau de 256 mm ; tableau pieces.csv"""
import pickle,numpy as np,trimesh,sys,os,csv,json,math
D=sys.argv[1]; os.makedirs(D,exist_ok=True); R=[]; vis=json.load(open('vis.json'))['vis']
NG={'S':'coque','D':'carter','K':'habillage noir','N':'habillage noir','G':'lumiere','V':'visiere','M':'bague'}; MAT={'G':'PETG translucide','V':'PETG fumé','M':'PETG argent'}
def pose(m):
    h=m.convex_hull; n=h.facets_normal if len(h.facets) else h.face_normals; a=h.facets_area if len(h.facets) else h.area_faces; L=[n[i] for i in np.argsort(-np.array(a))[:14]]+[np.array(v,float) for v in((0,0,1),(0,0,-1),(0,1,0),(0,-1,0),(1,0,0),(-1,0,0))]; best=None
    for d in L:
        T=trimesh.geometry.align_vectors(d,(0,0,-1)); x=m.copy(); x.apply_transform(T); z=x.bounds[0][2]; fn=x.face_normals; c=x.triangles_center[:,2]-z
        sup=x.area_faces[(fn[:,2]<-.72)&(c>.6)].sum(); app=x.area_faces[(fn[:,2]<-.99)&(c<.3)].sum(); H=x.extents[2]; s=sup-.6*app+4*H
        if H>250: s+=1e6
        if best is None or s<best[0]: best=(s,x,sup,app)
    _,x,sup,app=best; bt=None
    for t in np.radians(np.arange(0,90,3)):
        v=x.vertices[:,:2]@np.array([[math.cos(t),-math.sin(t)],[math.sin(t),math.cos(t)]]).T; e=np.ptp(v,0).max()
        if bt is None or e<bt[0]: bt=(e,t)
    x.apply_transform(trimesh.transformations.rotation_matrix(bt[1],(0,0,1))); x.apply_translation(-np.r_[x.bounds.mean(0)[:2],x.bounds[0][2]]); return x,sup,app
for p in pickle.load(open('m_plein.pkl','rb')):
    if p['cls'] in 'AXBW' or p['nom'][:4] in('roul','biel'): continue
    i=p.get('id') or p['seg']+'_'+p['nom']; m=trimesh.Trimesh(p['v'],p['t'],process=False); x,sup,app=pose(m); ok=x.is_watertight; e=x.extents; cote=['_g','_d'] if p['mir'] else ['']
    for c in cote:
        y=x.copy()
        if c=='_d': y.apply_transform(np.diag([-1,1,1,1]).astype(float)); y=trimesh.Trimesh(y.vertices,y.faces if y.volume>0 else y.faces[:,::-1],process=False)
        y.export(f'{D}/{i}{c}.stl')
    R.append([i,NG[p['cls']],MAT.get(p['cls'],'PETG'),len(cote),*[round(float(v)) for v in e],round(abs(m.volume)/1000,1),round(float(sup)/100),round(float(app)/100),len(vis.get(i,[])),'oui' if ok else 'NON','oui' if max(e)<=256 else 'NON'])
R.sort(); w=csv.writer(open(D+'/pieces.csv','w')); w.writerow(['piece','type','matiere','quantite','x_mm','y_mm','z_mm','volume_cm3','surplomb_cm2','appui_cm2','vis','fermee','tient_sur_256']); w.writerows(R)
print(len(R),'pièces différentes',sum(r[3] for r in R),'à imprimer ; ouvertes',[r[0] for r in R if r[-2]=='NON'],'trop grandes',[(r[0],r[4:7]) for r in R if r[-1]=='NON'],'volume',round(sum(r[3]*r[7] for r in R)/1000,1),'L')
