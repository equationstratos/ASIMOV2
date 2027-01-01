# épaulières : coupe nette. Le bas (52° à 162° autour de l'axe latéral) suit le bras, le haut reste fixe et est creusé d'une surface de révolution
import trimesh,lib,rend,numpy as np
from lib import *; from interne import AX
src=open('bras.py').read().split('# ---------- épaule : le dessus')[0]; exec(compile(src,'bras','exec'))
NP=('pad_av','pad_ar','pad_bande','pad_petale','fil_pad'); O={p['nom']:p for p in lib.P if p['nom'] in NP and p['m'] is not None}
o=AX['roulis_e'][0]; RC=A((208.3,-19.5,1417)); E2=A(H(345,1162,752)); ad=E2-RC; ad/=np.linalg.norm(ad)
def secteur(a,b,R=260):
    L=[(o[0],o[2])]+[(o[0]+R*np.sin(np.radians(t)),o[2]+R*np.cos(np.radians(t))) for t in np.linspace(a,b,24)]
    return hull([(x,y,z) for x,z in L for y in(-200,200)]) if b-a<175 else None
x_=np.cross(ad,(0,1,0)); x_/=np.linalg.norm(x_); y_=np.cross(ad,x_)
dm=cs([(-500,-500),(500,-500),(500,500),(-500,500)]).extrude(900).transform(np.array([x_,y_,ad,RC+ad*53]).T)
bas=secteur(51,110)+secteur(108,162); haut=secteur(42-100,42)+secteur(-170,-50)
coeur_=cyl((o[0],-200,o[2]),(o[0],200,o[2]),42,ch=.01,n=120); tr=hull([(x,y,z) for x in(0,500) for y in(-90.3,34.2) for z in(1000,1800)])
def ev(m): m.num_tri(); return m
dm=ev(dm); bas=ev(bas); haut=ev(haut); low={}
for n,p in O.items():
    m=rend.neuf(ev(p['m'])); p['m']=m
    for f in(lambda m:m-dm,lambda m:m^bas,lambda m:m^tr,lambda m:m-coeur_): m=rend.neuf(ev(f(m)))
    low[n]=m; print('bas',n,m.num_tri(),flush=True)
# profil du rayon balayé par le bas
TM=lambda m:(lambda e:trimesh.Trimesh(np.array(e.vert_properties)[:,:3],np.array(e.tri_verts),process=False))(m.to_mesh())
V=np.vstack([x for m in low.values() if m.num_tri() for x in(TM(m).vertices,trimesh.sample.sample_surface(TM(m),15000,seed=1)[0])]); r=np.hypot(V[:,0]-o[0],V[:,2]-o[2])
ys=np.arange(-104,50,2.); prof=[]
for y in ys: k=abs(V[:,1]-y)<3.2; prof.append(r[k].max()+1.3 if k.any() else 0)
prof=np.array(prof); print('rayon',prof.round()[::4])
rev=hull([(float(o[0]+R*np.cos(t)),float(y),float(o[2]+R*np.sin(t))) for y,R in zip(ys,prof) if R>1 for t in np.linspace(0,2*np.pi,96,endpoint=False)]); print('rev',rev.num_tri())
P=rend.lit('etape.pkl'); Q=[p for p in P if p['nom'] not in NP and p['nom'] not in [n+'_h' for n in NP]]
fix_=[p['m'] for p in Q if p['seg'] in('epaule','delto') and p['cls'] in 'AX']; mod={p['nom']:p for p in P}
def net(m,v=150):
    c=[x for x in m.decompose() if x.volume()>v]; return Manifold.compose(c) if c else None
for n,p in O.items():
    hi=net((p['m']^haut)-rev); lo_=net(low[n])
    for m,s,nn in((hi,'epaule',n+'_h'),(lo_,'delto',n)):
        if m is None: print('absent',nn); continue
        ou=[q['m'] for q in Q if q['seg']==s and q['cls'] in 'AX']
        for q in ou:
            if rend.hit(rend.bb(m),rend.bb(q)): m=m-q
        m=net(m); Q.append({**{k:v for k,v in mod.get(nn,mod.get(n,p)).items() if k not in('m',)},'seg':s,'nom':nn,'cls':p['cls'],'mir':p['mir'],'bev':p['bev'],'m':rend.neuf(m.simplify(.02))}); print(nn,[round(x.volume()) for x in m.decompose()])
rend.sauve(Q,'etape.pkl')
