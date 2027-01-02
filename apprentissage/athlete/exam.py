# examen : exam(politique, vitesse, type d'obstacle (-1 aucun, 0 haies, 1 plateformes, 2 planches), hauteur, courbure)
import sys,numpy as np,sim,ppo,jax.numpy as jnp,ctypes as ct
JN=None
def exam(f,v,ty=-1,h=0.,k=0.,n=96,sec=12,rand=1,push=0,ms=None,seed=5,th=2,verb=1,P={},nom=''):
    S=ppo.charge(f) if isinstance(f,str) else f; p=dict(a=[(jnp.array(w),jnp.array(b)) for w,b in S['p']['a']]); Q=dict(sim.P0,**S['cfg'].get('P',{})); Q.update(rand=rand,push=push,noise=max(rand,Q["reel"]>0),Tmax=10**6,obst=0,courb=0); Q.update(P); Q['accel']=max(Q['accel'],.3)
    s=sim.Sim('m65.xml',n,seed=seed,th=th,P=Q); s.reset(); u=np.clip((v-Q['v0'])/(Q['v1']-Q['v0']),0,1); F=Q['f0']+(Q['f1']-Q['f0'])*u; D=Q['duty0']+(Q['duty1']-Q['duty0'])*u
    for i in range(n):
        sim.L.setcmd(i,v,F,D); sim.L.setobst(i,ty,h); sim.L.setcourb(i,k)
        if ms: sim.L.setphys(i,ms/65,.8)
    o,x=np.zeros((n,sim.NO),'f'),None; viv=np.ones(n,bool); a=np.zeros((n,sim.NA),'f'); A=[];Fm=[];tr=[];La=[];ck=0; T2=np.zeros((n,s.nj)); b=np.zeros(2*s.nj,'f'); pk=np.zeros((n,s.nj)); s0=s1=None; pas=int(sec*50); cad=[]
    for t in range(pas):
        o,x,r,d=s.step(a,0); viv&=d!=1; a=np.asarray(ppo.pij(p,S['no'],o))
        if t==100: s0=s.st[:,0].copy()
        if t>=100:
            A.append((s.st[:,3]<5)&(s.st[:,4]<5)); Fm.append(s.st[:,5].copy()); tr.append(s.st[:,7].copy()); La.append(s.st[:,1].copy()); cad.append(a[:,17].clip(-2,2))
            for i in range(n): sim.L.tau2(i,sim.f(b)); T2[i]+=b[:s.nj]/(pas-100); pk[i]=b[s.nj:]
    w=viv if viv.any() else ~viv; vr=(s.st[:,0]-s0)/((pas-101)*.02); ef=np.sqrt(T2)[w].mean(0); pk=pk[w].mean(0); i=dict(hanche=0,roulis=1,rot=2,genou=3,chev=4)
    global JN
    if JN is None:
        import mujoco; m=mujoco.MjModel.from_xml_path('m65.xml'); JN=[m.joint(i).name for i in range(1,m.njnt)]
    tr=np.array(tr); g=lambda q:f"{max(ef[JN.index(q+'_g')],ef[JN.index(q+'_d')]):.0f}/{max(pk[JN.index(q+'_g')],pk[JN.index(q+'_d')]):.0f}"
    R=dict(debout=viv.mean(),vr=vr[w].mean(),vol=np.mean(np.array(A)[:,w]),choc=np.percentile(np.array(Fm)[:,w],99.5)/637.6,heurt=(tr[:,w]>.05).mean()*100,lat=np.abs(np.array(La)[:,w]).mean(),hanche=ef[JN.index('hanche_g')])
    if verb: print(f"{nom} v{v} ty{ty} h{h} k{k:.3f}: {R['vr']:.2f} m/s debout {viv.sum()}/{n} vol {100*R['vol']:.0f}% choc {R['choc']:.2f} heurts {R['heurt']:.1f}% écart {R['lat']:.2f} cad {np.mean(cad)*.2:+.2f} | "+' '.join(f'{q}:{g(q)}' for q in('hanche','roulis_h','rot_h','genou','cheville')),flush=True)
    return R
if __name__=='__main__':
    f=sys.argv[1]
    for c in sys.argv[2:]: v,ty,h,k=map(float,c.split(',')); exam(f,v,int(ty),h,k)
