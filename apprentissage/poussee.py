# poussées de 0,1 s sur le torse, dans 8 directions, à des instants répartis dans le pas ; 57, 65 et 72 kg
import sys,numpy as np,sim,ppo,jax.numpy as jnp
def teste(f,v,N=(100,150,200,300,400),th=3):
    S=ppo.charge(f); p=dict(a=[(jnp.array(w),jnp.array(b)) for w,b in S['p']['a']]); B=dict(sim.P0,**S['cfg']['P']); n=8*6*3; out={}
    for A in N:
        s=sim.Sim('m65.xml',n,nsub=10,th=th,P=dict(S['cfg']['P'],v0=B['v0'],v1=B['v1'],rand=0,noise=0,push=0,Tmax=10**6)); o,x=s.reset(); u=np.clip((v-B['v0'])/(B['v1']-B['v0']),0,1); F=B['f0']+(B['f1']-B['f0'])*u; D=B['duty0']+(B['duty1']-B['duty0'])*u; viv=np.ones(n,bool); dr=np.arange(n)%8; ph=(np.arange(n)//8)%6; ms=np.array([57,65,72])[np.arange(n)//48]/65
        for i in range(n): sim.L.setphys(i,ms[i],.8); sim.L.setcmd(i,v,F,D)
        o[:,9]=v;o[:,11]=F;o[:,10]=(D-.5)*5
        for h in range(450):
            for i in np.nonzero(200+(ph/6/F*50).astype(int)==h)[0]: a=dr[i]*np.pi/4; sim.L.setpush(int(i),A*np.cos(a),A*np.sin(a),5)
            o,x,r,d=s.step(np.asarray(ppo.pij(p,S['no'],o)),0); viv&=d!=1
        out[A]=viv.reshape(3,48).sum(1); print(f"{v} m/s poussée {A} N : debout {viv.sum()}/{n} (57/65/72 kg : {out[A]} sur 48) ; directions faibles {[int(45*k) for k in range(8) if not viv[dr==k].all()]}",flush=True)
    return out
if __name__=='__main__': teste(sys.argv[1],float(sys.argv[2]))
