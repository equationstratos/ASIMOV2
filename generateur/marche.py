# marche simulée (MuJoCo) : pendule inversé + cinématique inverse, couples limités à ceux des moteurs
import numpy as np,mujoco,json,sys,math
import masse; from interne import AX; from col import TREE,ORD,LIM
MT=float(sys.argv[1]) if len(sys.argv)>1 else 65.; LP=float(sys.argv[2]) if len(sys.argv)>2 else .25; TP=float(sys.argv[3]) if len(sys.argv)>3 else .75
import os
PA=dict(BAS=.03,L=.152,SW=.045,KX=1.6,KP=1.,KB=600.,DS=.22,AV=-.035,AX=.012,LIMZ=.07,KF=.8); PA.update(json.loads(os.environ.get('PA','{}'))); BAS=PA['BAS']
POUSSE=float(sys.argv[4]) if len(sys.argv)>4 else 0
CREDO=dict(taille=200,cou=36,tang_c=36,epaule=120,roulis_e=75,rot_b=75,coude=75,poignet=36,hanche=320,roulis_h=320,rot_h=200,genou=200,cheville=240,roulis_c=87)
NOM=dict(taille=44,cou=12,tang_c=12,epaule=40,roulis_e=25,rot_b=25,coude=25,poignet=12,hanche=72,roulis_h=72,rot_h=44,genou=44,cheville=80,roulis_c=29)
ARM=dict(hanche=.19,roulis_h=.19,rot_h=.1,genou=.1,taille=.1,cheville=.12,roulis_c=.03)
S=masse.segs(); k=MT/sum(x[0] for x in S.values())
axe=lambda c:(lambda j,z:(np.array([AX[j][0][0],-AX[j][0][1],AX[j][0][2]])*1e-3*([-1,1,1] if z=='d' else 1),np.array([AX[j][1][0],-AX[j][1][1],AX[j][1][2]])*([-1,1,1] if z=='d' else 1)*(-1 if z=='d' else 1)))(TREE[c][1],c[-1] if c[-2:] in('_g','_d') else '')
def xml():
    enf={}
    for c in ORD:
        if TREE[c]: enf.setdefault(TREE[c][0],[]).append(c)
    act=[]
    def bod(c,org,ind):
        m,cg,I=S[c]; o=axe(c)[0] if TREE[c] else np.zeros(3); p=o-org; I=I*k; cg=cg-o
        s=f'<body name="{c}" pos="{p[0]:.5f} {p[1]:.5f} {p[2]:.5f}">'
        if TREE[c] is None: s+='<freejoint name="libre"/>'
        else:
            j=TREE[c][1]; z=c[-2:] if c[-2:] in('_g','_d') else ''; a=axe(c)[1]; lo,hi=LIM[j]; n=j+z
            s+=f'<joint name="{n}" axis="{a[0]:.6f} {a[1]:.6f} {a[2]:.6f}" range="{lo} {hi}" armature="{ARM.get(j,.03)}" damping="1" frictionloss="1"/>'
            act.append(f'<motor name="{n}" joint="{n}" ctrlrange="-{CREDO[j]} {CREDO[j]}"/>')
        s+=f'<inertial pos="{cg[0]:.5f} {cg[1]:.5f} {cg[2]:.5f}" mass="{m*k:.4f}" fullinertia="{I[0,0]:.6f} {I[1,1]:.6f} {I[2,2]:.6f} {I[0,1]:.6f} {I[0,2]:.6f} {I[1,2]:.6f}"/>'
        if c[:4]=='pied':  # semelle : talon 74 mm derrière la cheville, pointe 212 mm devant, 98 mm de large
            x0=.152*(1 if c[-1]=='g' else -1)
            for i,(y,w) in enumerate(((.060,.036),(-.11,.046),(-.205,.030))):
                for sg in(-1,1): s+=f'<geom type="sphere" size="0.006" pos="{x0+sg*w-o[0]:.4f} {-.010+y-o[1]+0:.4f} {.0085-o[2]:.4f}" friction="0.8 .01 .001" condim="4" solref=".008 1"/>'
        for e in enf.get(c,[]): s+=bod(e,o,ind+1)
        return s+'</body>'
    b=bod('bassin',np.zeros(3),0)
    return f'<mujoco><compiler angle="degree"/><option timestep="0.001" integrator="implicitfast" iterations="50"/><worldbody><geom type="plane" size="20 20 .1" friction=".8"/>{b}</worldbody><actuator>{"".join(act)}</actuator></mujoco>'
m=mujoco.MjModel.from_xml_string(xml()); d=mujoco.MjData(m); dk=mujoco.MjData(m)
JN=[m.joint(i).name for i in range(1,m.njnt)]; qa=lambda n:m.joint(n).qposadr[0]; va=lambda n:m.joint(n).dofadr[0]
g=9.81
LEG=['hanche','roulis_h','rot_h','genou','cheville','roulis_c']
mujoco.mj_forward(m,d); 
# point de référence de semelle : sous la cheville
FL={z:np.array([(PA['L'] if z=='g' else -PA['L']),-.010,0.]) for z in'gd'}; off={z:np.array([0,0,-.116]) for z in'gd'}
def ik(com,F,q,yaw=0,n=12):
    """com : centre de masse voulu ; F[z] = position de semelle ; bassin et pieds gardés d'aplomb"""
    for it in range(n):
        dk.qpos[:]=q; mujoco.mj_kinematics(m,dk); mujoco.mj_comPos(m,dk); E=[];J=[]
        jc=np.zeros((3,m.nv)); mujoco.mj_jacSubtreeCom(m,dk,jc,1); E.append(com-dk.subtree_com[1]); J.append(jc)
        w=np.zeros(3); mujoco.mju_quat2Vel(w,dk.qpos[3:7],1.); jr=np.zeros((3,m.nv)); jp=np.zeros((3,m.nv)); mujoco.mj_jacBody(m,dk,jp,jr,1); E.append(-dk.xmat[1].reshape(3,3)@w*1.); J.append(jr.copy())
        for z in'gd':
            b=m.body('pied_'+z).id; R=dk.xmat[b].reshape(3,3); p=dk.xpos[b]+R@off[z]; mujoco.mj_jac(m,dk,jp,jr,p,b); E.append(F[z]-p); J.append(jp.copy())
            qq=np.zeros(4); mujoco.mju_mat2Quat(qq,dk.xmat[b]); mujoco.mju_quat2Vel(w,qq,1.); E.append(-w.copy()); J.append(jr.copy())
        E=np.concatenate(E); J=np.vstack(J); fr=list(range(6))+[va(j+'_'+z) for z in'gd' for j in LEG]
        if np.abs(E).max()<1e-5: break
        Jf=J[:,fr]; dx=Jf.T@np.linalg.solve(Jf@Jf.T+1e-6*np.eye(len(E)),E); dx*=min(1,.15/np.abs(dx).max()); dv=np.zeros(m.nv); dv[fr]=dx; mujoco.mj_integratePos(m,q,dv,1.)
    return q,np.abs(E).max()
def plan(N,zc,Lp,T,Td,sw):
    """pas : ZMP puis centre de masse par commande à aperçu (Kajita)"""
    dt=.005; pieds=[]; y=0.
    F0={z:FL[z].copy() for z in'gd'}; ph=[('ds',None,1.0,dict(F0))]; cur={z:F0[z].copy() for z in'gd'}; z='d'
    for i in range(N):
        Ls=Lp*(.5 if i in(0,) else 1.); new=dict(cur); 
        if i==N-1: new[z]=np.array([cur[z][0],cur['g' if z=='d' else 'd'][1],0])
        else: new[z]=np.array([cur[z][0],cur['g' if z=='d' else 'd'][1]-Ls,0])
        ph.append(('ss',z,T-Td,{k:v.copy() for k,v in cur.items()},{k:v.copy() for k,v in new.items()})); ph.append(('ds',z,Td,{k:v.copy() for k,v in new.items()})); cur=new; z='g' if z=='d' else 'd'
    ph.append(('ds',None,1.5,{k:v.copy() for k,v in cur.items()}))
    Z=[];FT=[];C=[]; A0=np.array([0,-.065,0])  # ZMP visé : milieu du pied
    AV=np.array([0,PA['AV'],0.])
    for i,p in enumerate(ph):
        n=int(round(p[2]/dt))
        for s in range(n):
            u=s/n
            if p[0]=='ss':
                z=p[1]; o='g' if z=='d' else 'd'; su=u*u*u*(10-15*u+6*u*u); f={o:p[3][o].copy(),z:p[3][z]+(p[4][z]-p[3][z])*su}; f[z][2]=sw*(math.sin(math.pi*u)**2); Z.append(p[3][o]+AV+np.array([-PA['AX']*np.sign(p[3][o][0]),0,0])); FT.append(f); C.append(o)
            else:
                f={k:v.copy() for k,v in p[3].items()}; mi=(f['g']+f['d'])/2+AV
                nx=next((q for q in ph[i+1:] if q[0]=='ss'),None); pv=next((q for q in ph[:i][::-1] if q[0]=='ss'),None)
                cible=lambda zz:f['g' if zz=='d' else 'd']+AV+np.array([-PA['AX']*np.sign(f['g' if zz=='d' else 'd'][0]),0,0])
                a=cible(pv[1]) if pv else mi; b=cible(nx[1]) if nx else mi
                uu=min(1,max(0,(u*p[2]-(p[2]-.35))/.35)) if not pv else (min(1,u*p[2]/.35) if not nx else u)
                Z.append(a+(b-a)*uu); FT.append(f); C.append('gd')
    Z=np.array(Z); w2=g/zc
    A=np.array([[1,dt,dt*dt/2],[0,1,dt],[0,0,1]]); B=np.array([dt**3/6,dt*dt/2,dt])[:,None]; Cc=np.array([[1,0,-zc/g]]); Np=320
    At=np.block([[np.ones((1,1)),Cc@A],[np.zeros((3,1)),A]]); Bt=np.vstack([Cc@B,B]); Q=np.zeros((4,4)); Q[0,0]=1; R=1e-6
    from scipy.linalg import solve_discrete_are
    P=solve_discrete_are(At,Bt,Q,np.array([[R]])); den=R+(Bt.T@P@Bt)[0,0]; K=(Bt.T@P@At)/den; Ac=At-Bt@K; X=-Ac.T@P[:,[0]]; G=[-K[0,0]]
    for _ in range(Np-1): G.append((Bt.T@X)[0,0]/den); X=Ac.T@X
    G=np.array(G); out=[]
    for a in(0,1):
        z=np.r_[Z[:,a],np.full(Np+1,Z[-1,a])]; x=np.array([Z[0,a],0,0]); e=0; o=[]
        for i in range(len(Z)):
            o.append(x.copy()); e+=(Cc@x)[0]-z[i]; u=-K[0,0]*e-(K[0,1:]@x)-G@z[i+1:i+1+Np]; x=A@x+B[:,0]*u
        out.append(np.array(o))
    return dt,Z,FT,C,np.stack(out,1)   # [i,axe,(p,v,a)]
if __name__=='__main__':
    q=d.qpos.copy()
    for z in'gd':
        for j,v_ in(('genou',.35),('hanche',-.17),('cheville',-.18)): q[qa(j+'_'+z)]=v_
    mujoco.mj_comPos(m,d); c0=d.subtree_com[1].copy(); zc=c0[2]-BAS; print('masse',round(m.body_subtreemass[1],1),'CdM',c0.round(3))
    N=int(sys.argv[5]) if len(sys.argv)>5 else 10
    dt,Z,FT,CT,X=plan(N,zc,LP,TP,PA['DS']*TP,PA['SW'])
    Qr=[]; err=0
    for i in range(len(Z)):
        h=c0[2]-BAS
        # bras balancés
        q,e=ik(np.array([X[i,0,0],X[i,1,0],h]),FT[i],q,n=90 if i==0 else 12); err=max(err,e)
        ph=(FT[i]['g'][1]-FT[i]['d'][1])
        for z,sg in(('g',1),('d',-1)): q[qa('epaule_'+z)]=-sg*ph*.9; q[qa('roulis_e_'+z)]=.10
        Qr.append(q.copy())
    Qr=np.array(Qr); print('IK erreur max',err); 
    ex={j:(round(float(np.degrees(Qr[:,qa(j)].min())),1),round(float(np.degrees(Qr[:,qa(j)].max())),1)) for j in JN if abs(Qr[:,qa(j)]).max()>.01}; print(ex)
    V=np.zeros((len(Qr),m.nv)); 
    for i in range(1,len(Qr)-1): mujoco.mj_differentiatePos(m,V[i],2*dt,Qr[i-1],Qr[i+1])
    AC=np.gradient(V,dt,axis=0)
    # simulation
    d.qpos[:]=Qr[0]; d.qpos[2]+=.001; d.qvel[:]=0; n=int(dt/m.opt.timestep); om=math.sqrt(g/zc)
    KP=np.zeros(m.nv); KD=np.zeros(m.nv)
    for j in JN:
        b=j.split('_g')[0].split('_d')[0]; kp={'hanche':2500,'roulis_h':3500,'rot_h':1500,'genou':2500,'cheville':1400,'roulis_c':900,'taille':1200}.get(b,250); kp*=PA['KP']; KP[va(j)]=kp; KD[va(j)]=2*.45*math.sqrt(kp*.35)
    TA=[];LOG=[]; ok=True; zs=[]; mfeet={z:m.body('pied_'+z).id for z in'gd'}; Mt=m.body_subtreemass[1]; poses=[]; tomb=None
    di=mujoco.MjData(m); cp=np.zeros(3)
    O={z:np.zeros(2) for z in'gd'}; qi=Qr[0].copy(); qv=Qr[0].copy(); HC=c0[2]-BAS; EF=np.zeros(2); QP=[]; CP=Z[0,:2].copy(); nsat=0
    jp=np.zeros((3,m.nv)); jr=jp.copy(); jr6=jp.copy(); JI={z:[va(j+'_'+z) for j in LEG] for z in'gd'}; ACT=np.array([va(m.actuator(k).name) for k in range(m.nu)])
    for i in range(len(Qr)):
        ct=CT[i]; st=ct if ct!='gd' else None
        if ct=='gd':
            pg,pd_=FT[i]['g'][0]*1,FT[i]['d'][0]; al=float(np.clip((Z[i,0]-pd_)/(pg-pd_),0,1)); 
        else: al=1. if ct=='g' else 0.
        # repère d'appui : position et cap réels des pieds
        ya=0;pa=np.zeros(2);pr=np.zeros(2)
        for z,l in(('g',al),('d',1-al)):
            bb_=mfeet[z]; R=d.xmat[bb_].reshape(3,3); p=d.xpos[bb_]+R@off[z]; pa+=l*p[:2]; pr+=l*(FT[i][z][:2]+O[z]); ya+=l*math.atan2(R[1,0],R[0,0])
        cy,sy=math.cos(ya),math.sin(ya); Ry=np.array([[cy,-sy],[sy,cy]])
        om_=al*O['g']+(1-al)*O['d']
        # pose de référence : pied en l'air déplacé selon l'écart d'équilibre
        mujoco.mj_subtreeVel(m,d); c=d.subtree_com[1]; v=d.subtree_linvel[1]; xi=Ry.T@(c[:2]+v[:2]/om-pa)+pr; xr=X[i,:,0]+X[i,:,1]/om+om_; EF+=.15*((xi-xr)-EF)
        if ct!='gd':
            sw='d' if ct=='g' else 'g'; De=np.clip(PA['KF']*EF,[-.06,-.15],[.06,.15]); De[0]=max(De[0],-.02) if sw=='g' else min(De[0],.02)
            reste=next((k for k in range(i,len(CT)) if CT[k]=='gd'),len(CT))-i
            if reste>12: O[sw]+=np.clip((O[ct]+De-O[sw])/max(reste-10,8),-.006,.006)
        F={z:FT[i][z]+np.r_[O[z],0] for z in'gd'}
        qo=qi.copy(); qi,e=ik(np.array([X[i,0,0]+om_[0],X[i,1,0]+om_[1],HC]),F,qi.copy(),n=4); ph=(F['g'][1]-F['d'][1])
        for z,sg in(('g',1),('d',-1)): qi[qa('epaule_'+z)]=-sg*ph*.9; qi[qa('roulis_e_'+z)]=.10
        vr=np.zeros(m.nv); mujoco.mj_differentiatePos(m,vr,dt,qo,qi) if i else None
        QP.append(qi.copy())
        for s in range(n):
            a=s/n; 
            qr=qo.copy(); mujoco.mj_integratePos(m,qr,vr,a*dt)
            mujoco.mj_subtreeVel(m,d); c=d.subtree_com[1]; v=d.subtree_linvel[1]
            xi=Ry.T@(c[:2]+v[:2]/om-pa)+pr; dz=np.clip((1.+PA['KX'])*(xi-xr),-PA['LIMZ'],PA['LIMZ'])
            zd=Z[i,:2]+om_+dz; cl=Ry.T@(c[:2]-pa)+pr; acc=np.clip(om**2*(cl-zd),-3,3); f=Mt*np.r_[Ry@acc,g]
            lam={'g':al,'d':1-al} if ct=='gd' else {ct:1.}
            if ct=='gd': al2=float(np.clip((zd[0]-F['d'][0])/(F['g'][0]-F['d'][0]),0,1)); lam={'g':al2,'d':1-al2}
            tau=d.qfrc_bias.copy(); tot=sum(lam[z]*F[z][:2] for z in lam)
            for z,l in lam.items():
                if l<=0: continue
                b=mfeet[z]; Rf=d.xmat[b].reshape(3,3); p=d.xpos[b]+Rf@off[z]; cop=p+Rf@np.r_[np.clip(zd-tot,[-.036,-.19],[.036,.055]),0]
                mujoco.mj_jac(m,d,jp,jr,cop,b); tau-=jp.T@(f*l)
            dq=np.zeros(m.nv); mujoco.mj_differentiatePos(m,dq,1.,d.qpos,qr); u=tau+KP*dq+KD*(vr-d.qvel)
            w=np.zeros(3); mujoco.mju_quat2Vel(w,d.qpos[3:7],1.); w=d.xmat[1].reshape(3,3)@w; w[2]=0; om3=d.xmat[1].reshape(3,3)@d.qvel[3:6]
            for z,l in lam.items():
                if l>.1:
                    for j in('hanche','roulis_h'): ax=d.xaxis[m.joint(j+'_'+z).id]; u[va(j+'_'+z)]+=l*(PA['KB']*(ax@w)+PA['KB']/15*(ax@om3))
            d.ctrl[:]=u[ACT]; d.xfrc_applied[1,:3]=[POUSSE,0,0] if POUSSE and 4.0<i*dt<4.1 else 0
            mujoco.mj_step(m,d); TA.append(np.clip(d.ctrl,m.actuator_ctrlrange[:,0],m.actuator_ctrlrange[:,1]).copy())
        poses.append(d.qpos.copy()); LOG.append((i*dt,*d.subtree_com[1],*(xi-xr),d.xmat[1][8]))
        if d.xmat[1][8]<.8 or d.qpos[2]<-.25: tomb=i*dt; break
    print('temps',d.time,d.ncon,d.qfrc_actuator[-12:].round(1),d.ctrl[-12:].round(1),d.qfrc_constraint[-12:].round(1),d.qfrc_bias[-12:].round(1),np.degrees(d.qpos[-12:]).round(1), d.ne,d.nf,d.nl)
    TA=np.array(TA); LOG=np.array(LOG); print('SCORE',(tomb or 99),round(-(LOG[-1,2]-LOG[0,2]),2))
    print('CHUTE à %.2f s sur %.2f'%(tomb,len(Qr)*dt) if tomb else 'tient debout %.1f s'%(len(Qr)*dt),'avance %.2f m'%(-(LOG[-1,2]-LOG[0,2])),'écart DCM max',np.abs(LOG[:,4:6]).max(0).round(3),'inclinaison max %.1f°'%math.degrees(math.acos(min(1,LOG[:,6].min()))))
    i0=int(1.0/m.opt.timestep); i1=len(TA)-int(1.5/m.opt.timestep) if not tomb else len(TA)
    for k in range(m.nu):
        nm=m.actuator(k).name
        if nm.endswith('_d'): continue
        b=nm.replace('_g',''); x=TA[i0:i1,k]; x2=TA[i0:i1,m.actuator(nm[:-1]+'d').id] if nm.endswith('_g') else x
        print('%-10s crête %6.1f / %d   efficace %5.1f / %d'%(b,max(abs(x).max(),abs(x2).max()),CREDO[b],max(np.sqrt((x**2).mean()),np.sqrt((x2**2).mean())),NOM[b]))
    PP=np.degrees(np.array(poses)[200:]); print('angles réels',{j:(round(float(PP[:,qa(j)].min()),1),round(float(PP[:,qa(j)].max()),1)) for j in JN if j.split('_g')[0] in LEG})
    pf='marche_%d.npz'%MT; np.savez(pf,q=np.array(poses)[::4],jn=JN,ref=Qr,t=TA[::5],z=Z)
    if '-v' in sys.argv:
        for i in range(0,len(LOG),40): print(LOG[i].round(3),poses[i][:3].round(3),TA[min(i*n,len(TA)-1)][-12:].round(0))
