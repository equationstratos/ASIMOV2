# Apprentissage par essai et erreur : des centaines de robots essaient, la politique garde ce qui marche (PPO),
# et on conserve les meilleures générations mesurées à l'examen.
import sys,os,json,time,pickle,numpy as np,jax,jax.numpy as jnp
from functools import partial
import sim
PO,SO,PA,SA=[jnp.array(x) for x in(sim.PO,sim.SO.astype('f'),sim.PAc,sim.SAc.astype('f'))]
def couches(k,t): 
    o=[]
    for i,(a,b) in enumerate(zip(t[:-1],t[1:])):
        k,s=jax.random.split(k); w=jax.random.orthogonal(s,max(a,b))[:a,:b]*(1.4 if i<len(t)-2 else .01 if b==sim.NA else 1.); o.append((w,jnp.zeros(b)))
    return o
def mlp(p,x):
    for w,b in p[:-1]: x=jax.nn.elu(x@w+b)
    return x@p[-1][0]+p[-1][1]
def norm(n,x): return jnp.clip((x-n['m'])/jnp.sqrt(n['v']+1e-4),-8,8)
def pi(p,n,o): # politique symétrique gauche/droite par construction
    f=lambda o:mlp(p['a'],norm(n,o)[...,:sim.NO])
    return .5*(f(o)+f(o[...,PO]*SO)[...,PA]*SA)
pij=jax.jit(pi)
def val(p,n,ox): return mlp(p['c'],norm(n,ox))[...,0]
LS=np.log(2*np.pi)
def logp(mu,ls,a): return (-.5*((a-mu)/jnp.exp(ls))**2-ls-.5*LS).sum(-1)
def init(k=0): k=jax.random.PRNGKey(k); a,b=jax.random.split(k); return dict(a=couches(a,[sim.NO,256,128,128,sim.NA]),c=couches(b,[sim.NO+sim.NX,256,256,128,1]),ls=jnp.full(sim.NA,np.log(.5)))
@jax.jit
def agir(p,no,nc,o,ox,k): mu=pi(p,no,o); a=mu+jnp.exp(p['ls'])*jax.random.normal(k,mu.shape); return a,logp(mu,p['ls'],a),mu,val(p,nc,ox)
@jax.jit
def gae(r,d,v,last,g=.99,l=.95):
    def f(c,x): r,d,v=x; adv,nv=c; nd=1-d; de=r+g*nv*nd-v; adv=de+g*l*nd*adv; return (adv,v),adv
    _,A=jax.lax.scan(f,(jnp.zeros_like(last),last),(r,d,v),reverse=True); return A
def perte(p,no,nc,b,ent):
    mu=pi(p,no,b['o']); ls=p['ls']; lp=logp(mu,ls,b['a']); ra=jnp.exp(lp-b['lp']); A=b['A']
    L=-jnp.minimum(ra*A,jnp.clip(ra,.8,1.2)*A).mean(); v=val(p,nc,b['ox']); L+=((v-b['R'])**2).mean()*1.-ent*ls.sum()+.001*(jax.nn.relu(jnp.abs(mu)-4)**2).sum(-1).mean()
    kl=(ls-b['ls']+(jnp.exp(2*b['ls'])+(b['mu']-mu)**2)/(2*jnp.exp(2*ls))-.5).sum(-1).mean(); return L,kl
@partial(jax.jit,static_argnums=(8,9))
def maj(p,opt,no,nc,B,lr,k,ent,ep,nb):
    n=B['o'].shape[0]; 
    def mb(c,ix):
        p,m,v,t,lr=c; (L,kl),g=jax.value_and_grad(perte,has_aux=True)(p,no,nc,jax.tree.map(lambda x:x[ix],B),ent)
        gn=jnp.sqrt(sum((x**2).sum() for x in jax.tree.leaves(g))); g=jax.tree.map(lambda x:x*jnp.minimum(1,1/(gn+1e-6)),g)
        lr=jnp.where(kl>.02,jnp.maximum(1e-5,lr/1.5),jnp.where(kl<.005,jnp.minimum(1e-3,lr*1.5),lr)); t=t+1
        m=jax.tree.map(lambda m,g:.9*m+.1*g,m,g); v=jax.tree.map(lambda v,g:.999*v+.001*g*g,v,g)
        p=jax.tree.map(lambda p,m,v:p-lr*(m/(1-.9**t))/(jnp.sqrt(v/(1-.999**t))+1e-8),p,m,v); p['ls']=jnp.clip(p['ls'],np.log(.08),np.log(.8)); return (p,m,v,t,lr),(L,kl)
    ix=jnp.concatenate([jax.random.permutation(s,n).reshape(nb,-1) for s in jax.random.split(k,ep)]); c,(L,kl)=jax.lax.scan(mb,(p,*opt,lr),ix); return c[0],c[1:4],c[4],L.mean(),kl.mean()
def majn(n,x): # moyenne et variance courantes
    c=x.shape[0]; m=x.mean(0); v=x.var(0); t=n['n']+c; d=m-n['m']; return dict(m=(n['m']+d*c/t).astype('f'),v=((n['v']*n['n']+v*c+d*d*n['n']*c/t)/t).astype('f'),n=min(t,2e7))
def sauve(f,S): pickle.dump(jax.tree.map(np.asarray,S),open(f+'.tmp','wb')); os.replace(f+'.tmp',f)
def charge(f): return pickle.load(open(f,'rb'))
def entraine(nom,cfg,depart=None,N=1024,H=24,duree=3000,seed=0,ent=.003,out='ck',lr=3e-4,ls=None,verb=20,prog=None):
    os.makedirs(out,exist_ok=True); s=sim.Sim('m65.xml',N,seed=seed,P=cfg.get('P',{}),W=cfg.get('W',{})); 
    if depart: S=charge(depart) ; p,no,nc=jax.tree.map(jnp.asarray,S['p']),S['no'],S['nc']; no['n']=nc['n']=min(no['n'],2e6)
    else: p=init(seed); z=lambda n:dict(m=np.zeros(n,'f'),v=np.ones(n,'f'),n=1e-4); no,nc=z(sim.NO),z(sim.NO+sim.NX)
    if ls is not None: p['ls']=jnp.full(sim.NA,np.log(ls))
    zz=jax.tree.map(jnp.zeros_like,p); opt=(zz,zz,jnp.zeros(())); k=jax.random.PRNGKey(seed+1); lr=jnp.float32(lr)
    o,x=s.reset(); t0=time.time(); it=0; ep=[]; cur=np.zeros(N); best=-1e9; tot=0; hist=[]
    while time.time()-t0<duree:
        if prog: prog(s,(time.time()-t0)/duree)
        B={q:[] for q in('o','ox','a','lp','mu','v','r','d')}; T=np.zeros(sim.NR); nf=0
        for h in range(H):
            k,kk=jax.random.split(k); ox=np.concatenate([o,x],1); a,lp,mu,v=[np.asarray(y) for y in agir(p,no,nc,o,ox,kk)]
            o2,x2,r,d=s.step(a); cur+=1; T+=s.T.mean(0)/H; nf+=(d==1).sum(); e=np.nonzero(d)[0]; ep+=list(cur[e]); cur[e]=0; r=r+.99*v*(d==2)
            for q,y in zip(B,(o,ox,a,lp,mu,v,r,d>0)): B[q].append(y)
            o,x=o2,x2
        B={q:np.stack(y).astype('f') for q,y in B.items()}; last=val(p,nc,np.concatenate([o,x],1)); A=np.asarray(gae(B['r'],B['d'],B['v'],last)); R=A+B['v']; fl=lambda y:y.reshape((-1,)+y.shape[2:])
        b=dict(o=fl(B['o']),ox=fl(B['ox']),a=fl(B['a']),lp=fl(B['lp']),mu=fl(B['mu']),A=fl((A-A.mean())/(A.std()+1e-6)),R=fl(R)); b['ls']=jnp.broadcast_to(p['ls'],b['a'].shape)
        k,kk=jax.random.split(k); p,opt,lr,L,kl=maj(p,opt,no,nc,b,lr,kk,ent,4,4)
        if it<400 or it%4==0: no,nc=majn(no,b['o']),majn(nc,b['ox'])
        it+=1; tot+=N*H; ep=ep[-400:]; hist.append((tot,float(B['r'].mean()),float(np.mean(ep)) if ep else 0,nf))
        if it%verb==0:
            t=time.time()-t0; print(f"[{nom}] it {it} {tot/1e6:.1f}M {t:.0f}s {tot/t:.0f}/s r {np.mean([h[1] for h in hist[-verb:]])*50:.2f} durée {np.mean(ep or [0])*.02:.1f}s chutes {nf} lr {float(lr):.1e} std {float(jnp.exp(p['ls']).mean()):.2f} | "+' '.join(f'{n[:7]}:{v:.2f}' for n,v in zip(sim.TERMES,T)),flush=True)
        if it%100==0: sauve(f'{out}/{nom}.pkl',dict(p=p,no=no,nc=nc,cfg=cfg,it=it,tot=tot,hist=hist)); sauve(f'{out}/{nom}_{it//100:03d}.pkl',dict(p=p,no=no,nc=nc,cfg=cfg,it=it,tot=tot))
    sauve(f'{out}/{nom}.pkl',dict(p=p,no=no,nc=nc,cfg=cfg,it=it,tot=tot,hist=hist)); return p
if __name__=='__main__':
    c=json.loads(sys.argv[2]); E=c.get('E',{}); D=E.pop('depuis',None); fr=E.pop('montee',.2)
    def prog(s,t): # passage progressif des réglages de départ aux réglages visés
        u=min(1,t/fr); s.cfg(P={k:D[k]+(c['P'][k]-D[k])*u for k in D})
    entraine(sys.argv[1],c,prog=prog if D else None,**E)
