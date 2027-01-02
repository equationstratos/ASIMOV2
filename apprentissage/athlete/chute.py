# pourquoi tombe-t-il aux haies ? vu / vrai dans la seconde avant la chute, et où se pose le pied d'appel
import sys,numpy as np,sim,ppo,jax.numpy as jnp
f,v,ty,h=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]); S=ppo.charge(f); p=dict(a=[(jnp.array(w),jnp.array(b)) for w,b in S['p']['a']]); Q=dict(sim.P0,**S['cfg']['P']); Q.update(rand=1,noise=1,push=0,Tmax=10**6,obst=0,courb=0); n=96
s=sim.Sim('m65.xml',n,th=2,seed=5,P=Q); s.reset(); u=(v-Q['v0'])/(Q['v1']-Q['v0'])
for i in range(n): sim.L.setcmd(i,v,Q['f0']+(Q['f1']-Q['f0'])*u,Q['duty0']+(Q['duty1']-Q['duty0'])*u); sim.L.setobst(i,ty,h)
a=np.zeros((n,18),'f'); viv=np.ones(n,bool); b=np.zeros(15); c=np.zeros(6); H=[[] for _ in range(n)]; K=np.zeros(130); m=[0,0]
for t in range(600):
    o,x,r,d=s.step(a,0); a=np.asarray(ppo.pij(p,S['no'],o))
    for i in range(n):
        if not viv[i]: continue
        sim.L.getobst(i,sim.f(b)); sim.L.getper(i,sim.f(c)); B=b.reshape(5,3); sb=s.st[i,0]; B=B[B[:,1]>sb-.45]; B=B[B[:,0].argsort()][0]; H[i].append((B[0]-sb,c[0],c[2],s.st[i,3]/640,s.st[i,4]/640,s.st[i,7],s.st[i,1]))
        if d[i]==1:
            viv[i]=False; sim.L.carte(i,sim.f(K)); h_=np.array(H[i][-75:]); w=(h_[:,0]>.1)&(h_[:,0]<2.5); e=np.abs(h_[w,1]-h_[w,0]); bon=(e<.15).mean() if w.any() else 9; m[int(bon>.9)]+=1
            k=np.argmax(h_[:,5]>.05) if (h_[:,5]>.05).any() else -1
            print(f"{i} t {t*.02:.1f} bonnes lectures {bon*100:.0f}% | 1er heurt à {h_[k,0]:+.2f} m, lat {h_[-1,6]:+.2f}, biais {np.degrees(K[129]):+.2f}° a {K[126]:+.3f} b {K[127]:+.4f}")
print('debout',viv.sum(),'chutes mal vues / bien vues',m)
