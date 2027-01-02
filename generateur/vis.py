"""vis : chaque pièce imprimée est fixée au châssis (ou au noyau imprimé) ; etape_f0.pkl -> etape_f.pkl + vis.json"""
import rend,lib,numpy as np,json,math,sys,collections,trimesh
from lib import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
hit=rend.hit; bb=rend.bb
STD=[6,8,10,12,14,16,20,25,30,35,40,45,50]
def tm(m):
    e=m.to_mesh64(); return np.array(e.vert_properties)[:,:3],np.array(e.tri_verts).astype(int)
def bvh(m): v,t=tm(m); return BVHTree.FromPolygons(v.tolist(),t.tolist())
def ray(B,o,d,L=200.):
    r=B.ray_cast(Vector(o),Vector(d),L); return (r[3],np.array(r[1])) if r[0] is not None else None
RG={}
CEN=('bassin','torse','cou','tete')
def pose(b,S,cibles,nb,acces,M3=True,dmin=None,cosm=.6,gmax=45,seed=0,epais=False):
    """cherche nb vis pour b dans les corps S du même segment ; modifie b et les cibles"""
    V,T=tm(b['m']); me=trimesh.Trimesh(V,T,process=False); np.random.seed(seed)
    pts,fi=trimesh.sample.sample_surface(me,2600,seed=seed); N=me.face_normals[fi]; B=bvh(b['m'])
    rt,rtet,htet,rp,rf,ins=(1.7,3.1,3.0,1.25,4.6,2.0) if M3 else (2.2,3.8,4.,1.65,5.,2.8)
    autres=[]
    for q in S:
        if q is b: continue
        autres.append((q,bvh(q['m']),False))
        if q['mir'] and q['seg'] in CEN: autres.append((q,bvh(MX(q['m'])),True))
    loin=[(q,B_) for q,B_,mi in autres if hit([x-60 for x in bb(b['m'])[:3]]+[x+60 for x in bb(b['m'])[3:]],bb(q['m']) if not mi else bb(MX(q['m'])))]
    C=[]
    for p,n in zip(pts,N):
        if b['mir'] and b['seg'] in CEN and p[0]<7: continue
        x=ray(B,p-.02*n,-n,110)
        if x is None or not 1.6<x[0]<(14 if not epais else 105): continue
        t=x[0]
        if ray(B,p+.05*n,n,45): continue
        best=None
        for q,B_,mi in autres:
            r=ray(B_,p-n*(t-.01),-n,gmax)
            if r and (best is None or r[0]<best[0]): best=(r[0],r[1],q,B_,mi)
        if best is None or best[4] or best[2]['cls'] not in cibles or best[1]@n<cosm: continue
        g,nq,q,B_,_=best; r0=min(RG.get(b['id'],0),RG.get(q['id'],0))
        # accès de l'outil : rien devant la tête au moment du montage
        if any(ray(Bz,p+.05*n,n,45) for z,Bz in loin if z is not q and z['cls']!='W' and RG.get(z['id'],999)>=r0): continue
        h=p-n*(t+g+.02); r=ray(B_,h-.02*n,-n,60); tt=r[0] if r else 0
        if tt<(2.4 if q['cls']=='A' else 1.8): continue
        # assise : le pourtour doit exister
        a=np.cross(n,(0,0,1) if abs(n[2])<.9 else (1,0,0)); a/=np.linalg.norm(a); c=np.cross(n,a); ok=True
        for k in range(8):
            o=p+(rtet+1.4)*(a*math.cos(k*math.pi/4)+c*math.sin(k*math.pi/4))+3*n; y=ray(B,o,-n,8)
            if y is None or abs(y[0]-3)>2.2: ok=False; break
            o2=p+2.9*(a*math.cos(k*math.pi/4)+c*math.sin(k*math.pi/4))-n*(t-.01); y=ray(B_,o2,-n,gmax+6)
            if y is None or abs(y[0]-g)>3.5: ok=False; break
        if ok: C.append((p,n,t,g,tt,q))
    if not C: return []
    X=np.array([c[0] for c in C]); ch=[]; ex=(X.max(0)+X.min(0))/2
    ordre=[int(np.argmax(np.linalg.norm(X-ex,axis=1)))]; essais=0; faits=[]; interdit=np.zeros(len(C),bool); dmin=dmin or 14
    while len(faits)<nb and essais<60:
        essais+=1
        d=np.min([np.linalg.norm(X-f[0],axis=1) for f in faits],0) if faits else np.linalg.norm(X-ex,axis=1)
        d=np.where(interdit,-1,d)
        if d.max()<(dmin if faits else 0): break
        # préfère les entretoises courtes et les cibles en aluminium
        sc=np.minimum(d,70)-np.array([.5*c[3]-(8 if c[5]['cls']=='A' else 0) for c in C]); sc[interdit|(d<(dmin if faits else -.5))]=-1e9; i=int(np.argmax(sc))
        if sc[i]<-1e8: break
        p,n,t,g,tt,q=C[i]; interdit|=np.linalg.norm(X-X[i],axis=1)<3
        ent=None
        if g>.45:
            ent=cyl(p-n*max(t-.8,.5),p-n*(t+g+4),rf,ch=.01)-q['m']-q['m'].translate(tuple(n*.1)); c_=[z for z in ent.decompose() if z.volume()>5]
            if not c_: continue
            ent=max(c_,key=lambda z:float(-np.linalg.norm(np.array(z.bounding_box()[:3])/2+np.array(z.bounding_box()[3:])/2-(p-n*t)))); lg=True
            if any(hit(bb(ent),bb(o['m'])) and (ent^o['m']).volume()>1 for o in S if o is not b and o is not q): continue
        # taraudage ou insert
        act=min(tt,8 if q['cls']=='A' else 6.5); auto=False; bos=None
        if q['cls']!='A' and tt<6.2:
            bos=cyl(p-n*(t+g+.6),p-n*(t+g+7.4),rf,ch=.01)
            if any(hit(bb(bos),bb(o['m'])) and (bos^o['m']).volume()>1 for o in S if o is not q): bos=None; auto=True
            else: act=6.5
        prof=min(htet,max(0,t+(g if ent is not None else 0)-2.)) if t+(g if ent is not None else 0)>3.6 else .0
        if t>14: prof=t-5.
        L0=t+g-prof+ (min(act,6) if not auto else tt); L=[l for l in STD if l<=L0+.4+(20 if q['cls']=='A' and False else 0)]; 
        if not L: continue
        L=L[-1]; prise=L-(t+g-prof)
        if prise<2.2: 
            L2=[l for l in STD if l>=t+g-prof+2.4]
            if not L2: continue
            L=L2[0]; prise=L-(t+g-prof)
            if prise>tt+4 and q['cls']!='A' and bos is None: pass
        if ent is not None: b['m']=b['m']+ent
        b['m']=b['m']-cyl(p+n*3,p-n*(t+g+1),rt,ch=.01)-(cyl(p+n*6,p-n*prof,rtet,ch=.01) if prof>0 else Manifold())
        if bos is not None: q['m']=q['m']+bos
        trou=cyl(p-n*(t+g-1),p-n*(t+g+max(prise+.6,act)),rp if q['cls']=='A' or auto else ins,ch=.01)
        q['m']=q['m']-trou-(MX(trou) if b['mir'] and not q['mir'] else Manifold())
        for z in(b,q): z['m'].num_tri(); z['m']=rend.neuf(z['m'])
        tete=p-n*prof; v=cyl(tete+n*(htet-.2),tete,rtet-.35,ch=.35)-cyl(tete+n*9,tete+n*(htet-1.9),1.25 if M3 else 1.6,n=6,ch=.01)+cyl(tete+n*.1,tete-n*L,1.48 if M3 else 1.98,ch=.3)
        faits.append((p,n,L,q['id'],'M3' if M3 else 'M4','taraudé' if q['cls']=='A' else 'direct' if auto else 'insert',round(float(g),1),v))
    return faits
if __name__=='__main__':
    seul=sys.argv[1].split(','); X_=seul[0]; B=[b for b in rend.lit('etape_f0.pkl')+rend.lit('vis_ch.pkl') if b['seg'] in seul]; RG.update({i:k for g in json.load(open('demontage.json')).values() for k,i in enumerate([x[0] for x in g['ordre']])}); R={}; W=[]; sans=[]
    segs=list(dict.fromkeys(b['seg'] for b in B))
    def taille(b): x=bb(b['m']); return max(x[3]-x[0],x[4]-x[1],x[5]-x[2])
    for s in segs:
        S=[b for b in B if b['seg']==s]; L=[]
        # châssis démontable, puis noyaux et carters noirs, puis coques
        det=[b for b in S if b['cls']=='A' and any(k in b['nom'] for k in('joue','_ar','plateau','flanc','patte','cadre','liaison','mat','support'))]
        K=sorted([b for b in S if b['cls'] in 'KN'],key=lambda b:-b['m'].volume()); F=sorted([b for b in S if b['cls'] in 'SD'],key=lambda b:-b['m'].volume())
        for b in K+F:
            t=taille(b); nb=(1 if t<45 else 2) if b['m'].volume()<6000 else 2 if t<75 else 3 if t<140 else 4
            f=pose(b,S,'A' if b['cls'] in 'KN' else 'AK',nb,'AXKN' if b['cls'] in 'KN' else 'AXKNSD')
            if len(f)<min(nb,2): f+=pose(b,S,'AKN' if b['cls'] in 'KN' else 'AKNSD',nb-len(f),'AXKN' if b['cls'] in 'KN' else 'AXKNSD',cosm=.35,dmin=9,seed=3)
            if not f and b['m'].volume()>5000: f=pose(b,S,'AKNSD',2,'',cosm=.3,dmin=9,gmax=75,seed=5)
            if not f and b['m'].volume()>5000: f=pose(b,S,'AKNSD',2,'',cosm=.3,dmin=9,gmax=75,seed=5,epais=True)
            L.append((b,f))
        for b,f in L:
            b['vis']=len(f); R[b['id']]=[(x[2],x[3],x[4],x[5],x[6]) for x in f]
            for x in f: W.append(dict(seg=s,nom='vis',cls='W',mir=b['mir'],bev=0,o=b.get('o',s),i=0,id=f"{s}_vis",vis=0,m=x[7]))
            if not f: sans.append(b['id'])
        print(s,'vis',sum(len(f) for _,f in L),{b['id']:len(f) for b,f in L},flush=True)
    G=collections.OrderedDict()
    for w_ in W: G.setdefault((w_['seg'],w_['mir']),[]).append(w_)
    V=[{**l[0],'m':Manifold.compose([x['m'] for x in l]),'id':l[0]['id']+('' if k[1] else '_c'),'nom':'vis' if k[1] else 'vis_c'} for k,l in G.items()]
    rend.sauve(B+V,f'etape_f_{X_}.pkl'); json.dump(dict(vis=R,sans=sans),open(f'vis_{X_}.json','w'),ensure_ascii=False)
    n=sum(len(v) for v in R.values()); print('vis',n,'sans vis',len(sans),sans)
