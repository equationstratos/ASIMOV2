import sys,numpy as np,sim,ppo,jax.numpy as jnp,ctypes as ct
f,v,ty,h=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]); S=ppo.charge(f); p=dict(a=[(jnp.array(w),jnp.array(b)) for w,b in S['p']['a']]); Q=dict(sim.P0,**S['cfg']['P']); Q.update(rand=0,noise=0,push=0,Tmax=10**6,obst=0,courb=0); n=64
s=sim.Sim('m65.xml',n,th=2,P=Q); s.reset(); u=(v-Q['v0'])/(Q['v1']-Q['v0'])
for i in range(n): sim.L.setcmd(i,v,Q['f0']+(Q['f1']-Q['f0'])*u,Q['duty0']+(Q['duty1']-Q['duty0'])*u); sim.L.setobst(i,ty,h)
a=np.zeros((n,18),'f'); viv=np.ones(n,bool); b=np.zeros(15); H=[];C=[]
for t in range(500):
    o,x,r,d=s.step(a,0); a=np.asarray(ppo.pij(p,S['no'],o))
    for i in np.nonzero(viv)[0]:
        sim.L.getobst(int(i),sim.f(b)); B=b.reshape(5,3); j=np.argmin(np.abs(B[:,0]-s.st[i,0])); q=s.st[i,0]-B[j,0]
        if s.st[i,5]>4*637: H.append((round(q,1),round(s.st[i,5]/637,1),round(float(s.st[i,7]),1)))
        if d[i]==1: C.append(round(q,2))
    viv&=d!=1
print('debout',viv.sum(),'chutes à (m après le bord avant)',sorted(C)); H=np.array(H); e=np.arange(-2,5,.5); print('chocs >4 par position',[(x,int(((H[:,0]>=x)&(H[:,0]<x+.5)).sum()),round(H[(H[:,0]>=x)&(H[:,0]<x+.5),1].mean(),1) if ((H[:,0]>=x)&(H[:,0]<x+.5)).any() else 0) for x in e])
