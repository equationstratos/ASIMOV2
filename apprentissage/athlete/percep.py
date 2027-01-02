# qualité de la perception : erreur entre obstacles vus et vrais, selon la distance
import sys,numpy as np,sim,ppo,jax.numpy as jnp,time
f,v,ty,h=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]); S=ppo.charge(f); p=dict(a=[(jnp.array(w),jnp.array(b)) for w,b in S['p']['a']]); Q=dict(sim.P0,**S['cfg']['P']); Q.update(rand=1,noise=1,push=0,Tmax=10**6,obst=0,courb=0,reel=1); n=64
s=sim.Sim('m65.xml',n,th=4,P=Q); s.reset(); u=(v-Q['v0'])/(Q['v1']-Q['v0'])
for i in range(n): sim.L.setcmd(i,v,Q['f0']+(Q['f1']-Q['f0'])*u,Q['duty0']+(Q['duty1']-Q['duty0'])*u); sim.L.setobst(i,ty,h)
a=np.zeros((n,18),'f'); viv=np.ones(n,bool); b=np.zeros(15); c=np.zeros(6); R=[]; t0=time.time()
for t in range(400):
    o,x,r,d=s.step(a,0); viv&=d!=1; a=np.asarray(ppo.pij(p,S['no'],o))
    for i in range(n):
        if not viv[i] or t<60: continue
        sim.L.getobst(i,sim.f(b)); sim.L.getper(i,sim.f(c)); B=b.reshape(5,3); sb=s.st[i,0]; B=B[B[:,1]>sb-.45]; B=B[B[:,0].argsort()]
        R.append([B[0,0]-sb,c[0],B[0,1]-sb,c[1],B[0,2],c[2]])
R=np.array(R); print('debout',viv.sum(),'/',n,round(time.time()-t0,1),'s')
for lo,hi in((-.4,.3),(.3,.8),(.8,1.5),(1.5,2.5),(2.5,3.5)):
    w=(R[:,0]>lo)&(R[:,0]<=hi)
    if w.sum(): X=R[w]; vu=np.abs(X[:,1]-X[:,0])<.5; print(f"distance {lo}..{hi}: vu {vu.mean()*100:.0f}% erreur avant {np.std((X[:,1]-X[:,0])[vu])*100:.1f} cm (biais {np.mean((X[:,1]-X[:,0])[vu])*100:+.1f}) arrière {np.std((X[:,3]-X[:,2])[vu])*100:.1f} ({np.mean((X[:,3]-X[:,2])[vu])*100:+.1f}) hauteur {np.std((X[:,5]-X[:,4])[vu])*100:.1f} ({np.mean((X[:,5]-X[:,4])[vu])*100:+.1f})")
