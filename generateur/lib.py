import numpy as np, manifold3d as m3, bpy, bmesh, math
from manifold3d import Manifold, Mesh, CrossSection, JoinType
def H(w,s,y): return (.78*w,.78*(s-1190),1794.5-.78*y)
def B(w,s,y): return (.869*w,.869*(s-1107),.869*(1250-y))
A=lambda l:np.array(l,float)
def mani(v,f):
    m=Manifold(Mesh(np.array(v,np.float32),np.array(f,np.uint32)))
    if m.status()!=m3.Error.NoError: raise ValueError(str(m.status()))
    if m.volume()<0: m=Manifold(Mesh(np.array(v,np.float32),np.array(f,np.uint32)[:,::-1]))
    return m
MX=lambda m:m.mirror((1,0,0))
def sym(m): return m+MX(m)
def hull(p,both=False):
    p=[tuple(q) for q in p]
    if both: p+=[(-x,y,z) for x,y,z in p]
    return Manifold.hull_points(np.array(p,np.float32))
def loft(secs):
    n=len(secs[0]); v=[p for s in secs for p in s]; f=[]
    c=lambda k:sum(A(p) for p in secs[k])/n
    v=[A(p) for p in v]
    for k in range(len(secs)-1):
        for i in range(n):
            a,b,cc,d=k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i
            m=(v[a]+v[cc])/2-(v[b]+v[d])/2; ce=(c(k)+c(k+1))/2
            f+=[(a,b,cc),(a,cc,d)] if np.dot(m,(v[a]+v[cc])/2-ce)>=0 else [(a,b,d),(b,cc,d)]
    v+=[c(0),c(-1)]; q=len(v)
    for i in range(n): f+=[(q-2,(i+1)%n,i),(q-1,(len(secs)-1)*n+i,(len(secs)-1)*n+(i+1)%n)]
    return mani(v,f)
# section : polygone normalisé (latéral, avant) dans une boîte wi..wo, sb..sf (px)
OCT=[(-1,-.4),(-1,.35),(-.5,.9),(0,1),(.55,.85),(1,.3),(1,-.4),(.5,-.95),(-.4,-1)]
def sec(F,y,wi,wo,sb,sf,P=OCT,off=0):
    p=F(0,0,0); k=abs(F(1,0,0)[0]-p[0]); o=off/k
    return [F((wi+wo)/2+u*((wo-wi)/2-o),(sb+sf)/2+v*((sf-sb)/2-o),y) for u,v in P]
def lo(F,rows,P=OCT,off=0): return loft([sec(F,*r,P=P,off=off) for r in rows])
def shell(F,rows,t=4,P=OCT,off=0,ext=8):
    o=lo(F,rows,P,off); r=[list(x) for x in rows]; r[0][0]-=ext*(1 if r[0][0]<r[-1][0] else -1); r[-1][0]+=ext*(1 if r[0][0]<r[-1][0] else -1)
    return o-lo(F,r,P,off+t)
def planer(v,f,n=400):
    v0=np.array(v); v=v0.copy(); c=np.abs(v0[:,0])<.01
    for k in range(n):
        s=np.zeros_like(v); w=np.zeros(len(v))
        for q in f:
            q=list(q); p=v[q]; g=p.mean(0); u=np.linalg.svd(p-g)[2][2]; s[q]+=p-np.outer((p-g)@u,u); w[q]+=1
        z=.004 if k<n*.6 else 0
        m=w>0; v[m]=(s[m]/w[m][:,None])*(1-z)+v0[m]*z; v[c,0]=0
    return [x for x in v]
def plate(v,f,t=4,out=None):
    """surface à facettes épaissie vers l'intérieur ; out = point intérieur"""
    v=planer([A(p) for p in v],f); c=A(out) if out is not None else sum(v)/len(v)-A((0,0,0)); tri=[]
    for q in f:
        for i in range(1,len(q)-1): tri.append([q[0],q[i],q[i+1]])
    # orientation cohérente
    T=[tri.pop(0)]; rest=tri
    a,b,d=[v[i] for i in T[0]]
    if np.dot(np.cross(b-a,d-a),(a+b+d)/3-c)<0: T[0]=T[0][::-1]
    while rest:
        ok=False
        for q in list(rest):
            for r in T:
                er={(r[i],r[(i+1)%3]) for i in range(3)}; eq=[(q[i],q[(i+1)%3]) for i in range(3)]
                if any(e in er for e in eq): q2=q[::-1]
                elif any((e[1],e[0]) in er for e in eq): q2=q
                else: continue
                T.append(q2); rest.remove(q); ok=True; break
        if not ok: raise ValueError('plate disjointe')
    N=[np.zeros(3) for _ in v]; L=[[] for _ in v]
    for q in T:
        a,b,d=[v[i] for i in q]; n=np.cross(b-a,d-a); n/=np.linalg.norm(n)+1e-9
        for i in q: L[i].append(n)
    w=[]
    for i,l in enumerate(L):
        if not l: w.append(v[i]); continue
        u=[]
        for n in l:
            if not any(np.dot(n,x)>.999 for x in u): u.append(n)
        s,_,_,_=np.linalg.lstsq(np.array(u),np.ones(len(u)),rcond=.25); 
        if np.linalg.norm(s)>1.8: s*=1.8/np.linalg.norm(s)
        w.append(v[i]-t*s)
    m=Manifold.batch_boolean([hull([v[k] for k in q]+[w[k] for k in q]) for q in T],m3.OpType.Add); m.num_tri(); return m
def cs(p):
    p=np.array(p,float); a=sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))
    return CrossSection([p if a>0 else p[::-1]])
def cutF(F,poly,f0=-400,f1=400,grow=0):
    c=cs([(F(w,0,y)[0],F(w,0,y)[2]) for w,y in poly]); c=c.offset(grow,JoinType.Miter,3) if grow else c
    return c.extrude(f1-f0).rotate((90,0,0)).translate((0,f1,0))
def cutS(F,poly,x0=-600,x1=600,grow=0):
    c=cs([(F(0,s,y)[1],F(0,s,y)[2]) for s,y in poly]); c=c.offset(grow,JoinType.Miter,3) if grow else c
    m=c.extrude(x1-x0); return m.transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))
def ligne(poly,l):
    """bande de largeur l (px) autour d'une ligne brisée -> polygone"""
    p=[A(q) for q in poly]; g=[];d=[]
    for i in range(len(p)):
        t=[]; 
        if i: x=p[i]-p[i-1]; t.append(x/np.linalg.norm(x))
        if i<len(p)-1: x=p[i+1]-p[i]; t.append(x/np.linalg.norm(x))
        n=[A((-u[1],u[0])) for u in t]; m=sum(n); m/=np.dot(m,n[0]) 
        g.append(p[i]+m*l/2); d.append(p[i]-m*l/2)
    return [tuple(q) for q in g+d[::-1]]
def rep(a,b):
    a,b=A(a),A(b); z=(b-a)/np.linalg.norm(b-a); x=np.cross(z,(0,0,1) if abs(z[2])<.9 else (0,1,0)); x/=np.linalg.norm(x); return a,x,np.cross(z,x),z,np.linalg.norm(b-a)
NR=lambda r:int(max(32,min(160,math.ceil(2*math.pi/(2*math.acos(1-min(.03/r,.5)))/8)*8)))   # flèche <= 0,03 mm
def tour(a,b,prof,n=None):
    """solide de révolution d'axe a->b ; prof=[(distance le long, rayon)] en mm"""
    R=max(r for h,r in prof); n=max(n or 0,NR(R)); o,x,y,z,L=rep(a,b); c=cs([(0,prof[0][0])]+[(r,h) for h,r in prof]+[(0,prof[-1][0])])
    return c.revolve(n).transform(np.array([x,y,z,o]).T)
def cyl(a,b,r,r2=None,n=None,ch=1):
    L=np.linalg.norm(A(b)-A(a)); r2=r2 or r; return tour(a,b,[(0,r-ch),(ch,r),(L-ch,r2),(L,r2-ch)],n)
def cable(pts,r,n=12):
    p=[A(q) for q in pts]; q=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,len(p)-1)]
        for t in np.linspace(0,1,5)[:-1]: q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    q.append(p[-1]); ref=None; S=[]
    for i,u in enumerate(q):
        t=q[min(i+1,len(q)-1)]-q[max(i-1,0)]; t/=np.linalg.norm(t)
        ref=np.cross(t,(1,0,0) if abs(t[0])<.9 else (0,1,0)) if ref is None else ref-t*np.dot(ref,t); ref/=np.linalg.norm(ref); e=np.cross(t,ref)
        S.append([u+r*(math.cos(a)*ref+math.sin(a)*e) for a in np.linspace(0,2*math.pi,n,endpoint=False)])
    return loft(S)
def disque(c,n,r,l,anneau=.72):
    """articulation : carter noir + anneau métal + coeur ; n = direction, l = saillie"""
    c=A(c); n=A(n)/np.linalg.norm(n); e=c+n*l
    K=tour(c,e,[(0,r),(l-2,r),(l,r-2),(l,r*.86),(l-2.5,r*.84),(l-2.5,r*.55),(l-5,r*.52),(l-5,r*.3),(l-2,r*.28),(l-2,0.01)])
    M=tour(c+n*(l-2.5),e,[(0,r*.80),(2.6,r*.78),(3.2,r*.74),(3.2,r*.64),(2.4,r*.60),(0,r*.60)])-tour(c+n*(l-4),e+n*4,[(0,r*.59),(9,r*.59)])
    G=tour(c+n*(l-5),e,[(0,r*.46),(1.5,r*.46)])-tour(c+n*(l-7),e+n*4,[(0,r*.40),(9,r*.40)])
    B_=hull([tuple(c+n*(l-9)+A(q)) for q in((-r,-r,-r),(r,-r,-r),(-r,r,-r),(r,r,-r),(-r,-r,-r*.05),(r,-r,-r*.05),(-r,r,-r*.05),(r,r,-r*.05))]+[tuple(e+A(q)) for q in((-r,-r,-r),(r,-r,-r),(-r,r,-r),(r,r,-r),(-r,-r,-r*.05),(r,-r,-r*.05),(-r,r,-r*.05),(r,r,-r*.05))])
    return K,M,(G^B_ if r>18 else G)
P=[]
CR={}
def add(seg,nom,cls,m,bev=1.2,mir=False): 
    if m.volume()<1: raise ValueError(nom+' vide')
    P.append(dict(seg=seg,nom=nom,cls=cls,m=m,bev=bev,mir=mir))
COURT=1.2   # les bords de trous de vis restent vifs
def bvl(m,w,ang=14,seg=2):
    """chanfreins ; les arêtes qui ouvriraient le maillage sont écartées une à une"""
    me=m.to_mesh64(); V=np.array(me.vert_properties)[:,:3]; T=np.array(me.tri_verts); mal=np.zeros((0,3)); ray=1.
    for essai in range(7 if w else 1):
        d=bpy.data.meshes.new('x'); d.from_pydata(V.tolist(),[],T.tolist()); bm=bmesh.new(); bm.from_mesh(d)
        bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.004)
        bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(1.5),verts=bm.verts,edges=bm.edges)
        if w:
            es=[]
            for e in bm.edges:
                if len(e.link_faces)==2 and e.calc_face_angle(0)>math.radians(ang) and e.is_convex and e.calc_length()>COURT:
                    if len(mal):
                        a,b=np.array(e.verts[0].co),np.array(e.verts[1].co); u=b-a; t=np.clip(((mal-a)@u)/(u@u+1e-12),0,1); 
                        if np.linalg.norm(mal-a-t[:,None]*u,axis=1).min()<w*1.2*ray: continue
                    es.append(e)
            bmesh.ops.bevel(bm,geom=es,offset=w,offset_type='OFFSET',segments=seg,profile=.5,affect='EDGES',clamp_overlap=True,miter_outer='SHARP')
            bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.01)
        bmesh.ops.triangulate(bm,faces=bm.faces,ngon_method='EAR_CLIP')
        nv=[tuple((e.verts[0].co+e.verts[1].co)/2) for e in bm.edges if len(e.link_faces)!=2]
        bm.to_mesh(d); v=np.array([x.co for x in d.vertices]); t=np.array([list(p.vertices) for p in d.polygons]); bm.free(); bpy.data.meshes.remove(d)
        if not nv: break
        mal=np.vstack([mal,np.array(nv)]); ray*=1.25
    return v,t
