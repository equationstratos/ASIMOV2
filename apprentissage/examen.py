# examen d'une politique : vitesse réelle, chutes, phase aérienne, couples, chocs. JAX en 1 fil pour ne pas gêner l'entraînement
import sys,json,numpy as np,sim,ppo,jax.numpy as jnp
NOM=dict(hanche=72,roulis_h=72,rot_h=44,genou=44,cheville=80,roulis_c=29,taille=44,epaule=40,coude=25)
def examen(f,v,n=100,sec=12,xml='m65.xml',nsub=10,freq=None,duty=None,rand=1,push=0,P={},ms=None,seed=5,th=2,verb=1,noise=0):
    S=ppo.charge(f) if isinstance(f,str) else f; p=dict(a=[(jnp.array(w),jnp.array(b)) for w,b in S['p']['a']]); no=S['no']; Q=dict(S['cfg'].get('P',{})); Q.update(dict(v0=Q.get('v0',.3),v1=Q.get('v1',1.2)),rand=rand,push=push,noise=noise,Tmax=10**6,**P)
    s=sim.Sim(xml,n,seed=seed,nsub=nsub,th=th,P=Q); o,x=s.reset(); ve=np.broadcast_to(v,n).astype(float); u=np.clip((ve-Q['v0'])/(Q['v1']-Q['v0']),0,1); B=dict(sim.P0,**Q); nan=float('nan')
    F=np.broadcast_to(freq if freq is not None else B['f0']+(B['f1']-B['f0'])*u,n).astype(float); D_=np.broadcast_to(duty if duty is not None else B['duty0']+(B['duty1']-B['duty0'])*u,n).astype(float)
    for i in range(n):
        sim.L.setcmd(i,ve[i],F[i],D_[i])
        if ms is not None: sim.L.setphys(i,float(np.broadcast_to(ms,n)[i]),.8)
    o[:,9]=ve;o[:,11]=F;o[:,10]=(D_-.5)*5
    viv=np.ones(n,bool); A=[];PK=np.zeros((n,s.nj)); T2=np.zeros((n,s.nj)); X=[];Fm=[]; b=np.zeros(2*s.nj,'f'); k=int(sec*50); tc=np.full(n,sec*1.)
    for h in range(k):
        o,x,r,d=s.step(np.asarray(ppo.pij(p,no,o)),0); tc[viv&(d==1)]=h*.02; viv&=(d!=1)
        if h>=100: 
            A.append((s.st[:,3]<5)&(s.st[:,4]<5)); Fm.append(s.st[:,5].copy()); X.append(s.st[:,:3].copy())
            for i in range(n): sim.L.tau2(i,sim.f(b)); T2[i]+=b[:s.nj]/(k-100); PK[i]=b[s.nj:]
    X=np.array(X); A=np.array(A); Fm=np.array(Fm); vr=(X[-1,:,0]-X[0,:,0])/((len(X)-1)*.02); w=viv if viv.any() else np.ones(n,bool)
    import mujoco; J=[mujoco.MjModel.from_xml_path(xml).joint(i).name for i in range(1,s.nj+1)]; ef=np.sqrt(T2)
    R=dict(v=ve,f=F,du=D_,debout=viv,tc=tc,vr=vr,air=A.mean(0),choc=np.percentile(Fm,99.5,axis=0),ef={j:ef[:,i] for i,j in enumerate(J)},pk={j:PK[:,i] for i,j in enumerate(J)},lat=X[-1,:,1]-X[0,:,1],z=X[:,:,2].mean(0))
    if verb: print(f"v {np.mean(ve):.2f} -> {vr[w].mean():.2f} m/s, debout {viv.sum()}/{n}, en l'air {100*R['air'][w].mean():.0f} %, choc 99,5% {R['choc'][w].mean()/637.6:.2f} x poids, bassin {R['z'][w].mean():.3f}, dérive {abs(R['lat'][w]).mean():.2f} m | efficace/crête "+' '.join(f"{j[:-2]}:{max(R['ef'][j][w].mean(),R['ef'][j[:-1]+'d'][w].mean()):.0f}/{max(R['pk'][j][w].mean(),R['pk'][j[:-1]+'d'][w].mean()):.0f}" for j in J if j.endswith('_g') and j[:-2] in NOM),flush=True)
    return R
if __name__=='__main__':
    for v in map(float,sys.argv[2].split(',')): examen(sys.argv[1],v,push=float(sys.argv[3]) if len(sys.argv)>3 else 0)
