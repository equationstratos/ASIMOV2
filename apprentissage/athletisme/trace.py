import sys,numpy as np,sim,ppo,mujoco,jax.numpy as jnp
f,v,ty,h,seed=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]); S=ppo.charge(f); p=dict(a=[(jnp.array(w),jnp.array(b)) for w,b in S['p']['a']]); Q=dict(sim.P0,**S['cfg']['P']); Q.update(rand=0,noise=0,push=0,Tmax=10**6,obst=0,courb=0)
s=sim.Sim('m65.xml',1,seed=seed,th=1,P=Q); s.reset(); u=(v-Q['v0'])/(Q['v1']-Q['v0']); sim.L.setcmd(0,v,Q['f0']+(Q['f1']-Q['f0'])*u,Q['duty0']+(Q['duty1']-Q['duty0'])*u); sim.L.setobst(0,ty,h)
m=mujoco.MjModel.from_xml_path('m65.xml'); d=mujoco.MjData(m); pid=[m.body('pied_g').id,m.body('pied_d').id]; o=np.zeros(73,'f'); rows=[]; b=np.zeros(15)
for t in range(600):
    a=np.asarray(ppo.pij(p,S['no'],o[None]))[0] if t else np.zeros(18,'f'); o,x,l,e=s.logstep(0,a); sim.L.getobst(0,sim.f(b)); B=b.reshape(5,3).copy(); d.qpos[:]=l[-1][:m.nq]; mujoco.mj_kinematics(m,d); r=[-l[-1][1]]
    for q in pid:
        g=[i for i in range(m.ngeom) if m.geom_bodyid[i]==q and m.geom_type[i]==2]; P=d.geom_xpos[g]; r+=[-P[:,1].min(),-P[:,1].max(),P[:,2].min()-.006]
    F=l[:,m.nq+s.nj:m.nq+s.nj+2].max(0)/637; rows.append((t,r,F,B,l[-1][2]))
    if e==1: break
print('fin',t); fin=len(rows)-1 if e==1 else len(rows)-1; B=rows[fin][3]; sb=rows[fin][1][0]; c=B[:,0][B[:,0]<sb+.1]; fr=c.max() if len(c) else B[:,0].min()
for t,r,F,_,z in rows[max(0,fin-70):fin+1]: print(t,f"bassin {r[0]-fr:+.2f} h {z:.2f} | G pointe {r[1]-fr:+.2f} talon {r[2]-fr:+.2f} z {r[3]*100:5.1f} F {F[0]:4.1f} | D pointe {r[4]-fr:+.2f} talon {r[5]-fr:+.2f} z {r[6]*100:5.1f} F {F[1]:4.1f}")
