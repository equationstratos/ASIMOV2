# bande d'images en bâtons : python3 film.py politique vitesse sortie.png
import sys,numpy as np,sim,ppo,mujoco,jax.numpy as jnp
from PIL import Image,ImageDraw
def rejoue(f,v,sec=8,xml='m65.xml',nsub=10,freq=None,duty=None,push=None,ms=1.,fr=.8,ty=-1,h=0.,k=0.):
    S=ppo.charge(f); p=dict(a=[(jnp.array(w),jnp.array(b)) for w,b in S['p']['a']]); Q=dict(S['cfg'].get('P',{})); B=dict(sim.P0,**Q); Q.update(v0=B['v0'],v1=B['v1'],rand=0,noise=0,push=0,Tmax=10**6,obst=0,courb=0)
    s=sim.Sim(xml,1,nsub=nsub,th=1,P=Q); o,x=s.reset(); u=np.clip((v-B['v0'])/(B['v1']-B['v0']),0,1); F=freq or B['f0']+(B['f1']-B['f0'])*u; D=duty or B['duty0']+(B['duty1']-B['duty0'])*u; sim.L.setphys(0,ms,fr); sim.L.setcmd(0,v,F,D); sim.L.setobst(0,ty,h); sim.L.setcourb(0,k); o[:,9]=v;o[:,11]=F;o[:,10]=(D-.5)*5; o=o[0]; L=[]
    for hh in range(int(sec*50)):
        if push and hh==int(push[0]*50): sim.L.setpush(0,push[1],push[2],5)
        o,x,l,d=s.logstep(0,np.asarray(ppo.pij(p,S['no'],o[None]))[0]); L.append(l)
        if d==1: break
    return np.concatenate(L),s,d,F
if __name__=='__main__':
    L,s,d,F=rejoue(sys.argv[1],float(sys.argv[2])); m=mujoco.MjModel.from_xml_path('m65.xml'); da=mujoco.MjData(m); n=12; T=int(1/F/.002); i0=max(0,len(L)-T-200) ; W=Image.new('RGB',(n*120,2*270),'white'); g=ImageDraw.Draw(W)
    for k in range(n):
        r=L[min(len(L)-1,i0+k*T//n)]; da.qpos[:]=r[:s.nq]; mujoco.mj_kinematics(m,da); X=lambda b:da.xpos[m.body(b).id]; c0=da.xpos[1].copy()
        for row,(ax,sg) in enumerate(((1,-1),(0,1))):
            P=lambda q:(60+k*120+sg*(q[ax]-c0[ax])*130,(row+1)*270-15-q[2]*130)
            for z,col in(('d','#999'),('g','#c00')):
                pt=[X('hanche_'+z),X('tibia_'+z),X('croix_'+z)]; R=da.xmat[m.body('pied_'+z).id].reshape(3,3); a=X('pied_'+z); pt2=[a,a+R@[0,-.2,-.1],a+R@[0,.06,-.1],a]; g.line([P(q) for q in pt],fill=col,width=4); g.line([P(q) for q in pt2],fill=col,width=3)
                g.line([P(q) for q in(X('epaule_'+z),X('avbras_'+z),X('main_'+z))],fill=col,width=3)
            g.line([P(X('bassin')),P(X('torse')),P(X('tete'))],fill='black',width=4); g.line([(k*120,(row+1)*270-15),((k+1)*120,(row+1)*270-15)],fill='black'); 
        g.text((k*120+5,5),f"G{r[s.nq+s.nj]:.0f} D{r[s.nq+s.nj+1]:.0f}",fill='blue')
    W.save(sys.argv[3]); print('fin',d,'durée',len(L)*.002,'avance',-(L[-1,1]-L[0,1]))
