# collisions réelles sur les maillages finaux (FCL puis volume d'interpénétration)
import pickle,numpy as np,fcl,sys,math,json
import manifold3d as m3
from manifold3d import Manifold
sys.argv=[sys.argv[0]]+sys.argv[1:]
from interne import AX
TREE=dict(bassin=None,torse=('bassin','taille'),cou=('torse','cou'),tete=('cou','tang_c'))
for z in 'gd':
    for c,p,j in [('hanche','bassin','hanche'),('pivot','hanche','roulis_h'),('cuisse','pivot','rot_h'),('tibia','cuisse','genou'),('croix','tibia','cheville'),('pied','croix','roulis_c'),('epaule','torse','epaule'),('delto','epaule','roulis_e'),('bras','delto','rot_b'),('avbras','bras','coude'),('main','avbras','poignet')]:
        TREE[c+'_'+z]=((p if p in('bassin','torse') else p+'_'+z),j)
for z in 'gd':
    for n in 'ab': TREE[f'man_{n}_{z}']=('tibia_'+z,'man_'+n); TREE[f'biel_{n}_{z}']=(f'man_{n}_{z}','biel_'+n)
ORD=list(TREE)
def R4(o,k,a):
    k=np.array(k,float); k/=np.linalg.norm(k); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); R=np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K; o=np.array(o,float)
    T=np.eye(4); T[:3,:3]=R; T[:3,3]=o-R@o; return T
def fk(q):
    """q en degrés, repère monde (y arrière) ; côté d = miroir du côté g (mêmes signes)"""
    M={}
    for c in ORD:
        if TREE[c] is None: M[c]=np.eye(4); continue
        p,j=TREE[c]; o,k=AX[j]; o=np.array([o[0],-o[1],o[2]]); k=np.array([k[0],-k[1],k[2]]); z=c[-1] if c[-2:] in('_g','_d') else ''
        a=math.radians(q.get(('cheville' if j[:4] in('man_','biel') else j)+('_'+z if z else ''),0))*(-1 if j[:4]=='biel' else 1)
        if z=='d': o=o*[-1,1,1]; k=k*[-1,1,1]; a=-a
        M[c]=M[p]@R4(o,k,a)
    return M
class Corps:
    def __init__(s,f=__import__('os').environ.get('MP','m.pkl')):
        s.P=[]; s.ET=None
        for p in pickle.load(open(f,'rb')):
            v,t=p['v'],p['t']
            L=[(p['seg'] if p['seg'] in('bassin','torse','cou','tete') else p['seg']+'_g',v,t)]
            if p['mir']: L.append((L[0][0] if L[0][0][-2:]!='_g' else p['seg']+'_d',v*[-1,1,1],t[:,::-1]))
            for c,v,t in L:
                b=fcl.BVHModel(); b.beginModel(len(v),len(t)); b.addSubModel(v,t); b.endModel()
                s.P.append(dict(c=c,nom=p['id'] if __import__('os').environ.get('IDS') else p['nom'],cls=p['cls'],v=v,t=t,o=fcl.CollisionObject(b),lo=v.min(0),hi=v.max(0)))
        s.par={}
        for i,p in enumerate(s.P): s.par.setdefault(p['c'],[]).append(i)
        for p in s.P: p['man']=None
    def man(s,p):
        if p['man'] is None:
            m=Manifold(m3.Mesh64(p['v'].astype(float),p['t'].astype(np.uint64)))
            if m.status()!=m3.Error.NoError or m.volume()<=0:
                mm=m3.Mesh64(p['v'].astype(float),p['t'].astype(np.uint64)); mm.merge(); m=Manifold(mm)
            if m.num_tri()==0 or m.volume()<=0:   # maillage chanfreiné non fermé : on reprend le volume d'origine
                if s.ET is None: s.ET={(e['seg'],e['nom']):e for e in pickle.load(open('etape.pkl','rb'))}
                e=s.ET[(p['c'][:-2] if p['c'][-2:] in('_g','_d') else p['c'],p['nom'])]; m=Manifold(m3.Mesh64(e['mv'],e['mt'].astype(np.uint64))).mirror((0,1,0)); b=m.bounding_box()
                if abs(b[0]-p['lo'][0])+abs(b[3]-p['hi'][0])>3: m=m.mirror((1,0,0))
                if m.num_tri()==0: print('INVALIDE',p['c'],p['nom'])
            p['man']=m
        return p['man']
    def choc(s,q,segsA=None,segsB=None,vmin=15,rest=None,igno=()):
        M=fk(q); A=segsA or ORD; B=segsB or ORD; out=[]; vu=set(); bx={}
        for c in set(A)|set(B):
            for i in s.par.get(c,[]):
                p=s.P[i]; p['o'].setTransform(fcl.Transform(M[c][:3,:3],M[c][:3,3])); ce=(p['lo']+p['hi'])/2; h=(p['hi']-p['lo'])/2
                ce=M[c][:3,:3]@ce+M[c][:3,3]; h=abs(M[c][:3,:3])@h; bx[i]=(ce-h,ce+h)
        L={c:(np.array(s.par.get(c,[]),int),np.array([bx[i][0] for i in s.par.get(c,[])]),np.array([bx[i][1] for i in s.par.get(c,[])])) for c in set(A)|set(B)}
        for a in A:
            for b in B:
                if a==b or (b,a) in vu: continue
                vu.add((a,b)); ia,la,ha=L[a]; ib,lb,hb=L[b]
                if not len(ia) or not len(ib): continue
                ok=((la[:,None]<hb[None])&(lb[None]<ha[:,None])).all(2)
                for x,y in zip(*np.nonzero(ok)):
                    pi,pj=s.P[ia[x]],s.P[ib[y]]
                    if fcl.collide(pi['o'],pj['o'],fcl.CollisionRequest(),fcl.CollisionResult()):
                        v=(s.man(pi).transform(M[a][:3])^s.man(pj).transform(M[b][:3])).volume()
                        if v>vmin: out.append((round(v),a,pi['nom'],b,pj['nom']))
        return sorted(out,reverse=True)
DES={}
for c in ORD:
    x=c
    while TREE[x]: DES.setdefault(x,set()).add(c); x=TREE[x][0]
LIM=dict(taille=(-90,90),cou=(-90,90),tang_c=(-20,23),epaule=(-186,44),roulis_e=(-16,74),rot_b=(-90,90),coude=(-84,36),poignet=(-90,90),hanche=(-90,90),roulis_h=(-45,45),rot_h=(-45,45),genou=(0,86),cheville=(-20,20),roulis_c=(-9,9))
VOIS={'taille':('bassin',),'cou':('torse','epaule_g'),'tang_c':('torse','cou','epaule_g')}
if __name__=='__main__':
    C=Corps(); print('repos',C.choc({})[:12],flush=True)
    js=sys.argv[1].split(',') if len(sys.argv)>1 else list(LIM)
    for j in js:
        lo,hi=LIM[j]; c=next(x for x in ORD if TREE[x] and TREE[x][1]==j); B=DES[c]; A=[x for x in ORD if x not in B]
        prem={}; n=max(3,int((hi-lo)/6)+1)
        for a in np.unique(np.r_[np.linspace(lo,hi,n)]):
            for v,c1,n1,c2,n2 in C.choc({j+('' if c in('torse','cou','tete') else '_g'):float(a)},A,list(B)):
                k=(c1,n1,c2,n2); prem.setdefault(k,[]).append((round(float(a)),v))
        print('==',j,len(prem),'paires')
        for k,l in sorted(prem.items(),key=lambda x:-max(v for _,v in x[1]))[:14]: print('   ',k,'angles',l[0][0],'->',l[-1][0],'max',max(v for _,v in l))
        sys.stdout.flush()
