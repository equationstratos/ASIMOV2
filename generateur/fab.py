"""fabrication : corps séparés, découpe pour le plateau et pour le montage, vis, contrôle de démontage.
etape.pkl (pièces avec jeux) -> etape_f.pkl (pièces fabricables + vis) + fab.json (rapport)"""
import rend,lib,numpy as np,pickle,sys,json,math,fcl,collections
from lib import *; from interne import AX
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import trimesh
hit=rend.hit; bb=rend.bb; PLAT=246.
GR={'bassin':'bassin','hanche':'hanche','pivot':'hanche','cuisse':'cuisse','tibia':'tibia','man_a':'tibia','man_b':'tibia','biel_a':'tibia','biel_b':'tibia','croix':'pied','pied':'pied','torse':'torse','epaule':'epaule','delto':'epaule','bras':'bras','avbras':'avbras','main':'main','cou':'cou','tete':'tete'}
def tm(m):
    e=m.to_mesh64(); return np.array(e.vert_properties)[:,:3],np.array(e.tri_verts).astype(int)
def plateau(v):
    """plus petit cube (a,a,h) contenant la pièce en tournant à plat ; True si elle tient"""
    best=1e9
    h=v[trimesh.convex.ConvexHull(v).vertices] if False else v
    for ax in range(3):
        o=[i for i in range(3) if i!=ax]; H_=np.ptp(h[:,ax])
        for t in np.radians(np.arange(0,90,7.5)):
            a=h[:,o[0]]*math.cos(t)+h[:,o[1]]*math.sin(t); b=-h[:,o[0]]*math.sin(t)+h[:,o[1]]*math.cos(t); best=min(best,max(np.ptp(a),np.ptp(b),H_))
    return best
P0=rend.lit(sys.argv[1] if len(sys.argv)>1 else 'etape.pkl')
for p in P0:
    if p['nom'][:4] in('roul','biel'): p['clo']=p['cls']; p['cls']='A'
 
BOD=[]; miettes=[]
for p in P0:
    c=p['m'].decompose(); vm=max(x.volume() for x in c)
    for i,x in enumerate(sorted(c,key=lambda m:-m.volume())):
        v=x.volume(); b=x.bounding_box(); d=sorted([b[3]-b[0],b[4]-b[1],b[5]-b[2]])
        if p['cls'] not in 'AXB' and (v<(25 if p['cls'] in 'GM' else 250) or d[0]<.9 or (v<1200 and v<.02*vm)): miettes.append((p['seg'],p['nom'],round(v))); continue
        if p['cls'] in 'AXB' and v<.02*vm: miettes.append((p['seg'],p['nom'],round(v))); continue
        BOD.append({**{k:p[k] for k in p if k!='m'},'m':rend.neuf(x),'i':i,'id':f"{p['seg']}_{p['nom']}"+(f'_{i+1}' if len(c)>1 and i else ''),'vis':0})
print(len(P0),'pièces ->',len(BOD),'corps ;',len(miettes),'miettes retirées',miettes[:40])
# ---- 1. plateau d'impression
def coupe(b,n,o,nom=('a','b'),trait=.15):
    n=A(n)/np.linalg.norm(n); x,y=b['m'].split_by_plane(tuple(n),float(n@A(o))); out=[]
    x=x.trim_by_plane(tuple(n),float(n@A(o))+trait/2) if trait else x
    for q,s in((x,nom[0]),(y,nom[1])):
        for k,z in enumerate([z for z in q.decompose() if z.volume()>150]): out.append({**b,'m':rend.neuf(z),'id':b['id']+'_'+s+(str(k+1) if k else '')})
    return out
COUPE_Z={('tibia','S'):373.,('tibia','K'):373.}
def decoupe_plateau(L):
    out=[]; todo=list(L)
    while todo:
        b=todo.pop(0)
        if b['cls'] in 'AXB': out.append(b); continue
        v,_=tm(b['m']); e=plateau(v)
        if e<=PLAT: out.append(b); continue
        x=b['m'].bounding_box(); d=[x[3+i]-x[i] for i in range(3)]; ax=int(np.argmax(d)); o=[(x[i]+x[i+3])/2 for i in range(3)]; n=[0,0,0]; n[ax]=1
        if ax==2 and (b['seg'],b['cls']) in COUPE_Z and x[2]+40<COUPE_Z[(b['seg'],b['cls'])]<x[5]-40: o[2]=COUPE_Z[(b['seg'],b['cls'])]
        if not b['mir'] and ax==0: o[0]=0.
        r=coupe(b,n,o); print('plateau',b['id'],[round(q) for q in d],'->',[q['id'] for q in r]); todo=r+todo if len(r)>1 else todo; 
        if len(r)<2: out.append(b)
    return out
BOD=decoupe_plateau(BOD)
# ---- 2. démontage : chaque corps sort-il en ligne droite, dans un ordre possible ?
def fo(v,t):
    m=fcl.BVHModel(); m.beginModel(len(v),len(t)); m.addSubModel(v,t); m.endModel(); return fcl.CollisionObject(m)
DIR=[A(d)/np.linalg.norm(d) for d in [(x,y,z) for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1) if (x,y,z)!=(0,0,0)]]
PAS=[1.2,2.5,4,6,9,13,18,25,33,42,52,64]
TOUS=[]; import os; SEUIL=float(os.environ.get("SEUIL","12"))
def prepa(b):
    if not any(x is b for x in TOUS): TOUS.append(b)
    v,t=tm(b['m'].simplify(.05)); c=v.mean(0); # léger retrait : les faces en contact ne comptent pas
    b['o']=fo(v,t); b['ms']=rend.neuf(b['m'].simplify(.02)); b['ms'].num_tri(); b['lo'],b['hi']=v.min(0),v.max(0)
def heurte(b,q,d):
    b['o'].setTranslation(d)
    r=fcl.CollisionResult(); return fcl.collide(b['o'],q['o'],fcl.CollisionRequest(num_max_contacts=12,enable_contact=True),r),r
def libre(b,R,d):
    """translation le long de d sans traverser ; le contact rasant (< 0,35 mm) est toléré"""
    for s in PAS:
        D=d*s; lo,hi=b['lo']+D,b['hi']+D; reste=False
        for q in R:
            if (lo<q['hi']).all() and (hi>q['lo']).all():
                reste=True; n,r=heurte(b,q,D)
                if n and max(abs(c.penetration_depth) for c in r.contacts)>0: 
                    w=(b['ms'].translate(tuple(D))^q['ms']).volume()
                    if w>SEUIL: return False,(q['id'],round(w),s)
        if not reste: return True,None
    return True,None
def trainee(m,d,L=70.):
    """volume balayé par m le long de d (exact : prismes sur les faces avant)"""
    m=m.simplify(.08); v,t=tm(m); q=v[t]; n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); f=q[(n@d)>1e-4*np.linalg.norm(n,axis=1)+1e-9]
    pr=[]
    for tr in f:
        try:
            h=Manifold.hull_points(np.vstack([tr-d*.02,tr+d*L]).astype(np.float32))
            if h.num_tri(): pr.append(h)
        except Exception: pass
    S=[m]
    for j in range(0,len(pr),16): S.append(Manifold.batch_boolean(pr[j:j+16],m3.OpType.Add)); S[-1].num_tri()
    while len(S)>1:
        S=[S[a]+S[a+1] if a+1<len(S) else S[a] for a in range(0,len(S),2)]; [x.num_tri() for x in S]
    return S[0]
def libre2(b,R,d1):
    '''chemin coudé : on dégage d'abord de quelques millimètres, puis on sort dans une autre direction'''
    for s1 in(5.5,8.,12.,20.,32.):
        D1=d1*s1; c=0
        for q in R:
            if (b['lo']+D1<q['hi']).all() and (b['hi']+D1>q['lo']).all() and heurte(b,q,D1)[0]: c+=(b['ms'].translate(tuple(D1))^q['ms']).volume()
        if c>SEUIL: return None
        for d2 in DIR:
            ok=True
            for s in PAS:
                D=D1+d2*s
                for q in R:
                    if (b['lo']+D<q['hi']).all() and (b['hi']+D>q['lo']).all() and heurte(b,q,D)[0] and (b['ms'].translate(tuple(D))^q['ms']).volume()>SEUIL: ok=False; break
                if not ok: break
            if ok: return s1,d2
    return None
def estime(b,R,d,mx=1e9):
    w=collections.Counter()
    for s in PAS:
        D=d*s; lo,hi=b['lo']+D,b['hi']+D
        for q in R:
            if (lo<q['hi']).all() and (hi>q['lo']).all() and heurte(b,q,D)[0]:
                x=(b['ms'].translate(tuple(D))^q['ms']).volume()
                if x>SEUIL:
                    w[q['id']]=max(w[q['id']],x)
                    if sum(w.values())>mx or q['cls'] in 'AXB': w['stop']=1e9; return w
    return w
CARVE=collections.defaultdict(list)
def demonte(L,g=''):
    """retourne l'ordre, et modifie les pièces imprimées qui bloquent (passage) ou les coupe en deux"""
    for b in L:
        if 'o' not in b: prepa(b)
    R=list(L); ordre=[]; act=[]; PR='GVMSDNK'
    while R:
        prog=False
        for b in sorted(R,key=lambda b:('GVMSDNKXBA'.index(b['cls']),b['m'].volume())):
            autres=[q for q in R if q is not b]; ce=(b['lo']+b['hi'])/2-np.mean([(q['lo']+q['hi'])/2 for q in R],0); ds=sorted(DIR,key=lambda d:-d@ce)
            for d in ds:
                if libre(b,autres,d)[0]: ordre.append((b['id'],[round(float(x),2) for x in d])); R=autres; prog=True; break
            if prog: break
        if prog: continue
        for b in sorted([b for b in R if b['cls'] in 'MAXB'],key=lambda b:b['m'].volume()):
            autres=[q for q in R if q is not b]
            for d in DIR:
                z=libre2(b,autres,d)
                if z: ordre.append((b['id'],[round(float(x),2) for x in d],z[0],[round(float(x),2) for x in z[1]])); R=autres; prog=True; break
            if prog: break
        if prog: continue
        import time; t1=time.time(); idx={b['id']:b for b in R}; best=[]
        for b in R:
            for d in DIR:
                w=estime(b,[q for q in R if q is not b],d,1.5*min([x[0] for x in best]+[6000.])+50)
                if 'stop' in w: continue
                best.append((sum(w.values()),b['id'],tuple(d)))
        best.sort(key=lambda x:x[0]); fait=False; print('  bloqué à',len(R),'estime',round(time.time()-t1,1),best[:2],flush=True)
        for c,i,d in best[:3]:
            b=idx[i]; d=A(d); sw=trainee(b['m'],d); cut=[]
            for q in R:
                if q is b or not hit(bb(sw),bb(q['m'])): continue
                x=(q['m']^sw).volume()
                if x>SEUIL: cut.append((q,x))
            if not cut: ordre.append((i,[round(float(x),2) for x in d])); R=[q for q in R if q is not b]; fait=True; break
            if all(x<max(900,.06*q['m'].volume()) and q['cls'] in PR for q,x in cut):
                for q,x in cut: 
                    m=q['m']-sw; cc=[z for z in m.decompose() if z.volume()>max(40,.01*m.volume())]
                    if len(cc)>1: act.append(('fragments',q['id'],len(cc)))
                    q['m']=rend.neuf(Manifold.compose(cc)); prepa(q); act.append(('passage',b['id'],q['id'],round(x)))
                fait=True; break
        print('   exact',round(time.time()-t1,1),act[-1:],flush=True)
        if fait: continue
        # garnitures noires coincées dans le châssis : supprimées (le châssis est déjà noir derrière)
        vmx=collections.defaultdict(float)
        for b in TOUS: vmx[(b['seg'],b['nom'])]=max(vmx[(b['seg'],b['nom'])],b['m'].volume())
        J=[b for b in R if b['cls'] in 'SDNK' and ((b['nom']=='coeur' and g in('hanche','cuisse','tibia','pied','bras','avbras','epaule') and (b.get('cou',0)>=(2 if g=='pied' else 1) or b['m'].volume()<.35*vmx[(b['seg'],'coeur')])) or b['m'].volume()<.05*vmx[(b['seg'],b['nom'])])]
        if J:
            b=min(J,key=lambda b:b['m'].volume()); R=[q for q in R if q is not b]; act.append(('supprimé',b['id'],round(b['m'].volume()))); continue
        # coupe : la plus grande pièce imprimée bloquée, avant/arrière puis gauche/droite
        C=sorted([b for b in R if b['cls'] in 'SDNK' and b.get('cou',0)<3],key=lambda b:(b.get('cou',0),b['cls']!='K',-b['m'].volume()))
        if not C: break
        b=C[0]; k_=b.get('cou',0); x=bb(b['m']); c=[(x[k]+x[k+3])/2 for k in range(3)]
        if k_==0 and AXE_Y.get(g) and x[1]+15<AXE_Y[g]<x[4]-15: c[1]=AXE_Y[g]
        if k_==1 and not b['mir']: c[0]=0.
        if b['id'][-1]=="'": break
        n=[(0,1,0),(1,0,0),(0,0,1)][k_]; r=coupe(b,n,c,[('av','ar'),('e','i'),('h','b')][k_])
        for q in r: q['cou']=k_+1; q.pop('o',None); prepa(q)
        R=[q for q in R if q is not b]+r; act.append(('coupe',b['id'],['avant/arrière','côtés','haut/bas'][k_],len(r)))
    return ordre,[b['id'] for b in R],act
AXE_Y={'cuisse':20.,'tibia':12.,'bras':None,'avbras':None}
if __name__=='__main__':
    RAP={}; NB=[]; seul=sys.argv[2].split(',') if len(sys.argv)>2 else None
    import time
    for g in dict.fromkeys(GR.values()):
        L=[b for b in BOD if GR[b['seg']]==g]
        if seul and g not in seul: continue
        t0=time.time()
        for b in L: b.pop('o',None); b['cou']=0
        LL=L+[{**b,'m':rend.neuf(MX(b['m'])),'id':b['id']+"'"} for b in L if b['mir'] and g in('bassin','torse','cou','tete') and b['cls'] in 'AXB']
        LL=[dict(b) for b in LL]; reste=LL
        ORD_=[]; vivants={b['id']:b for b in LL}; import types
        o,re,act=demonte(LL,g); RAP[g]=dict(ok=not re,ordre=o,bloque=re,actions=act); print('démontage',g,len(o),'sortis, bloqués',re,round(time.time()-t0),'s\n   ',act,flush=True)
        NB+=[b for b in TOUS if GR[b['seg']]==g and b['id'] in {x[0] for x in o}|set(re) and b['id'][-1]!="'"]
        TOUS.clear()
    for b in NB: b['cls']=b.pop('clo',b['cls']); [b.pop(k_,None) for k_ in('ms','lo','hi')]; b.pop('o',None); b.pop('lo',None); b.pop('hi',None)
    for b in NB: b['nom']=b.pop('nom0',b['nom'])
    X_='_'+seul[0] if seul else ''; rend.sauve(NB,f'etape_f0{X_}.pkl'); json.dump(RAP,open(f'demontage{X_}.json','w'),ensure_ascii=False,indent=0)
    print(len(NB),'corps',{g:v['ok'] for g,v in RAP.items()})
