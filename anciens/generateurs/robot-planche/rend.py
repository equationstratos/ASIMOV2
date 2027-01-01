import sys,time,pickle,os,importlib
import lib; from lib import *
def resout(P):
    pr={'G':0,'V':1,'M':2,'S':3,'N':4,'D':4,'K':5}; segs={}
    for p in P: segs.setdefault(p['seg'],[]).append(p)
    bb=lambda m:m.bounding_box(); hit=lambda a,b:all(a[i]<b[i+3] and b[i]<a[i+3] for i in range(3))
    for l in segs.values():
        l.sort(key=lambda p:pr[p['cls']]); done=[]
        for p in l:
            m=p['m']
            for q in done:
                if m.num_tri() and hit(bb(m),bb(q)):
                    m=m-q; m.num_tri()
                    if p['nom'] in('arete','pont_ar','facade','dos_main','coude_bloc','chape_t') or (p['seg'],p['nom']) in(('bassin','coeur'),('tibia','coeur')):
                        for d in ((.4,0,0),(-.4,0,0),(0,.4,0),(0,-.4,0),(0,0,.4),(0,0,-.4)): m=m-q.translate(d); m.num_tri()
            p['m']=m
            if m.num_tri(): done.append(m)
            if m.num_tri() and p['mir']: x=MX(m); x.num_tri(); done.append(x)
    for p in P:
        # éclats
        c=[x for x in p['m'].decompose() if x.volume()>60]; p['m']=Manifold.compose(c) if c else None
import trimesh,json
w=lambda q:np.array([q[0],q[1],q[2]])   # repère auteur (y avant)
JT={'taille':('bassin','torse',w(H(0,1220,838)),2,(-25,25)),'cou':('torse','tete',w(H(0,1208,372)),2,(-45,45)),
'epaule':('torse','bras',w(H(210,1165,470)),0,(-120,40)),'coude':('bras','avbras',w(H(345,1136,752)),0,(-45,15)),
'hanche':('bassin','cuisse',w(H(110,1200,1052)),0,(-45,15)),'genou':('cuisse','tibia',w(B(188,1135,554)),0,(0,70)),'cheville':('tibia','pied',w(B(259,1062,1103)),0,(-15,15))}
def tourne(m,o,ax,a):  # a dans le repère monde (y arrière) : +x monde = +x auteur, sens inversé
    r=[0,0,0]; r[ax]=-a
    return m.translate(tuple(-o)).rotate(tuple(r)).translate(tuple(o))
bb=lambda m:m.bounding_box(); hit=lambda a,b:all(a[i]<b[i+3] and b[i]<a[i+3] for i in range(3))
def pieces(P,s,tout=True):
    l=[]
    for p in P:
        if p['seg']==s and p['m'] is not None and p['m'].num_tri():
            l.append((p,p['m']))
            if p['mir'] and tout: l.append((p,MX(p['m'])))
    return l
def degage(P):
    c=lambda a,b,r:cyl(a,b,r,ch=.01,n=64)
    ep=H(0,1165,470); co=H(0,1136,752); ge=B(0,1135,554); X=lambda o,x0,x1,r:c((x0,o[1],o[2]),(x1,o[1],o[2]),r)
    N=H(0,1208,0); col=c((0,N[1],H(0,0,440)[2]),(0,N[1],H(0,0,322)[2]),64); anneau=c((0,N[1],H(0,0,460)[2]),(0,N[1],H(0,0,344)[2]),140)-c((0,N[1],H(0,0,470)[2]),(0,N[1],H(0,0,330)[2]),62.5)
    Z={'bras':[X(ep,140,187.5,68.5)],'avbras':[X(co,236,302,33.5),X(co,248,291,42)],'tibia':[X(ge,86,125,53.5),X(ge,120,206,50),X(ge,202,232,53.5)],'tete':[anneau]}
    for p in P:
        if p['m'] is None: continue
        L=Z.get(p['seg'],[])
        if p['seg']=='torse' and p['nom'] in('col','epaulette','plastron','dos','trapeze','coeur'): L=[col]
        for z in L: p['m']=p['m']-z; p['m'].num_tri()
        if not p['m'].num_tri(): p['m']=None; print('dégagé en entier',p['seg'],p['nom'])
def jeux(P,pas=9):
    """creuse la mécanique noire là où passent les coques voisines, sur toute la course"""
    for j,(a,b,o,ax,(lo_,hi)) in JT.items():
        if j=='cou': continue
        t1=time.time(); lat=ax==0; ang=sorted(set(np.linspace(lo_,hi,int((hi-lo_)/pas)+2).round(2).tolist()+[0]))
        def creuse(cibles,outils,sg,g):
            for p in cibles:
                m=p['m']
                for x in ang:
                    for q,mq in outils:
                        t=tourne(mq,o,ax,sg*x)
                        if not hit(bb(m),bb(t)): continue
                        for d in (g if x==0 else g[:1]): 
                            m=m-t.translate(d); m.num_tri()
                            if not m.num_tri(): break
                        if not m.num_tri(): break
                    if not m.num_tri(): break
                if m.num_tri(): p['m']=m
                else: p['m']=None; print('disparu',p['seg'],p['nom'])
        G6=[(0,0,0),(0,.8,0),(0,-.8,0),(0,0,.8),(0,0,-.8),(.8,0,0),(-.8,0,0)]
        A_=pieces(P,a); B_=pieces(P,b,not lat); fx=lambda p:p['cls']!='K' or p['nom'][:3] in('dh_','ep_') and p['nom']!='ep_axe'; dur=lambda l:[x for x in l if fx(x[0])]; mou=lambda l:list({id(x[0]):x[0] for x in l if not fx(x[0])}.values())
        if lat: A_=[(p,m) for p,m in A_ if bb(m)[3]>0]
        creuse(mou(B_),dur(A_),-1,G6[:3]+G6[5:]); creuse(mou(A_),dur(B_),1,G6[:3]+G6[5:])
        creuse(mou(B_),[(p,p['m']) for p in mou(A_) if p['m'] is not None]+([(p,MX(p['m'])) for p in mou(A_) if p['m'] is not None and p['mir']] if not lat else []),-1,G6); print('  jeu',j,round(time.time()-t1,1),flush=True)
def course(P):
    """première rencontre de part et d'autre du repos, pièces visibles comprises"""
    R={}
    for j,(a,b,o,ax,(lo_,hi)) in JT.items():
        A_=pieces(P,a); B_=pieces(P,b,ax!=0); R[j]=[lo_,hi]
        def choc(x):
            n=[]
            for q,mq in B_:
                t=tourne(mq,o,ax,x)
                for p,mp in A_:
                    if hit(bb(mp),bb(t)):
                        v=(mp^t).volume()
                        if v>15: n.append((round(v),p['nom'],q['nom']))
            return sorted(n,reverse=True)
        z=choc(0); 
        if z: print('REPOS',j,z[:5])
        for k,end in ((0,lo_),(1,hi)):
            x=0; st=3 if end>0 else -3
            while abs(x+st)<=abs(end):
                c=choc(x+st)
                if c and not z: print(j,x+st,c[:4]); break
                x+=st
            R[j][k]=x
    json.dump(R,open('/tmp/s/lim.json','w')); print(R)
def propre(p):
    ms=p['m'].simplify(.02)
    if not ms.num_tri(): ms=p['m']
    pire=None
    for k in (1,.7,.45,.25,0):
        for q in (ms,p['m'],p['m'].simplify(.05),p['m'].simplify(.12)):
            try: v,t=bvl(q,p['bev']*k)
            except Exception: continue
            m=trimesh.Trimesh(v,t,process=False); m.merge_vertices(digits_vertex=4); m.update_faces(m.nondegenerate_faces(height=1e-6)); m.update_faces(m.unique_faces())
            nb=(np.unique(m.edges_sorted,axis=0,return_counts=True)[1]!=2).sum()
            if k and nb<=35 and .8<abs(m.volume)/ms.volume()<1.1 and (pire is None or nb<pire[0]): pire=(nb,k,np.array(m.vertices),np.array(m.faces))
            if m.is_watertight and m.is_winding_consistent and .8<m.volume/ms.volume()<1.1:
                if k<.45 and p['bev']: print('biseau',k,p['seg'],p['nom'],p['cls'])
                if k>=.45 or not p['bev'] or pire is None: return np.array(m.vertices),np.array(m.faces)
                break
        if k==.25 and pire: break
    if pire: print('~',pire[0],pire[1],p['seg'],p['nom']); return pire[2],pire[3]
    me=ms.to_mesh(); print('BRUT',p['seg'],p['nom'],p['cls']); return np.array(me.vert_properties)[:,:3],np.array(me.tri_verts)
def morceaux(v,t):
    m=trimesh.Trimesh(v,t,process=False); c=m.split(only_watertight=False,repair=False)
    if len(c)<2: return v,t
    g=[x for x in c if x.volume>40]
    if len(g)==len(c) or not g: return v,t
    x=trimesh.util.concatenate(g); return np.array(x.vertices),np.array(x.faces)
def monde(P):
    o=[]
    for p in P:
        if p['m'] is None or not p['m'].num_tri(): p['m']=None; print('vide',p['seg'],p['nom']); continue
        v,t=propre(p); v,t=morceaux(v,t); v=v*[1,-1,1]; t=t[:,::-1]; p['v'],p['t']=v,t; o.append((p['cls'],v,t))
        if p['mir']: o.append((p['cls'],v*[-1,1,1],t[:,::-1]))
    return o
if __name__=='__main__':
    t0=time.time()
    if len(sys.argv)<3:
        for m in sys.argv[1].split(','): importlib.import_module(m)
    if len(sys.argv)<3:
        resout(lib.P); degage(lib.P); jeux(lib.P)
        for p in lib.P:
            if p['m'] is not None:
                c=[x for x in p['m'].decompose() if x.volume()>60]; p['m']=Manifold.compose(c) if c else None
        course(lib.P); print('course',round(time.time()-t0,1))
        S_=[]
        for p in lib.P:
            if p['m'] is None: continue
            me=p['m'].to_mesh64(); S_.append({**{k:p[k] for k in p if k!='m'},'mv':np.array(me.vert_properties)[:,:3],'mt':np.array(me.tri_verts)})
        pickle.dump(S_,open('/tmp/s/etape.pkl','wb'))
    S_=pickle.load(open('/tmp/s/etape.pkl','rb')); lib.P[:]=[{**{k:p[k] for k in p if k[0]!='m' or k=='mir'},'m':Manifold(m3.Mesh64(p['mv'],p['mt'].astype(np.uint64)))} for p in S_]
    o=monde(lib.P); print(len(lib.P),'pièces',sum(len(t) for _,_,t in o),'tri',round(time.time()-t0,1),'s')
    pickle.dump([{k:p[k] for k in('seg','nom','cls','mir','v','t')} for p in lib.P if p['m'] is not None],open('/tmp/s/m.pkl','wb')); pickle.dump(o,open('/tmp/s/o.pkl','wb'))
