import ctypes as ct,numpy as np,os
L=ct.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'env.so')); D=ct.c_double
NA,NO,NX,NR=18,73,13,23
L.setcmd.argtypes=[ct.c_int,D,D,D]; L.setphys.argtypes=[ct.c_int,D,D]; L.setobst.argtypes=[ct.c_int,ct.c_int,D]; L.setcourb.argtypes=[ct.c_int,D]; L.setpush.argtypes=[ct.c_int,D,D,ct.c_int]
JA="hanche_g roulis_h_g rot_h_g genou_g cheville_g roulis_c_g hanche_d roulis_h_d rot_h_d genou_d cheville_d roulis_c_d taille epaule_g coude_g epaule_d coude_d".split()
TERMES="vitesse lateral cap droit contact glisse hauteur_pied inclin_pied ecart couple saccade accel vit_moteur butee choc bras hanche_cote tangue hauteur vie thermique obstacle allure".split()
P0=dict(v0=.3,v1=1.2,duty0=.64,duty1=.6,f0=.75,f1=.95,push=0,noise=1,rand=1,hsw=.07,coude=-.2,roulis=.15,accel=0,obst=0,hobs=1,courb=0,rotb=0,allure=0,reel=0,Tmax=1000)
W0=dict(vitesse=2.5,lateral=.6,cap=.8,droit=.8,contact=1.2,glisse=.4,hauteur_pied=.5,inclin_pied=.5,ecart=.5,couple=.05,saccade=.02,accel=.1,vit_moteur=.5,butee=.3,choc=.5,bras=.4,hanche_cote=.8,tangue=.08,hauteur=.5,vie=.5,thermique=0,obstacle=0,allure=0)
f=lambda a:a.ctypes.data_as(ct.c_void_p)
class Sim:
    def __init__(s,xml,n,seed=0,nsub=10,th=4,P={},W={}):
        s.P=dict(P0,**P); s.W=dict(W0,**W); s.n=n; s.cfg(); r=L.init(xml.encode(),n,seed,th,nsub); assert r==0,r; s.cfg(); s.nsub=nsub
        s.o=np.zeros((n,NO),'f'); s.x=np.zeros((n,NX),'f'); s.r=np.zeros(n,'f'); s.d=np.zeros(n,'i'); s.T=np.zeros((n,NR),'f'); s.st=np.zeros((n,8),'f'); s.nj=L.njoints(); d=(ct.c_int*4)(); s.nq=L.dims(d)
    def cfg(s,P={},W={}):
        s.P.update(P); s.W.update(W); p=s.P
        c=np.array([p[k] for k in 'v0 v1 duty0 duty1 f0 f1 push noise rand hsw coude roulis accel obst hobs courb rotb allure reel'.split()]+[s.W[k] for k in TERMES]+[p['Tmax']],float); L.config(f(c))
    def reset(s): L.reset_all(f(s.o),f(s.x)); return s.o.copy(),s.x.copy()
    def step(s,a,auto=1): a=np.ascontiguousarray(a,'f'); L.step(f(a),f(s.o),f(s.x),f(s.r),f(s.d),f(s.T),f(s.st),auto); return s.o.copy(),s.x.copy(),s.r.copy(),s.d.copy()
    def logstep(s,i,a):
        l=np.zeros((s.nsub,s.nq+s.nj+14),'f'); o=np.zeros(NO,'f');x=np.zeros(NX,'f'); L.logstep(i,f(np.ascontiguousarray(a,'f')),f(l),f(o),f(x),f(s.r),f(s.d),f(s.T)); return o,x,l,int(s.d[0])
# miroir gauche/droite
_sw=[6,7,8,9,10,11,0,1,2,3,4,5,12,15,16,13,14]; _sg=np.ones(17); _sg[12]=-1
PO=np.r_[np.arange(15),15+np.array(_sw),32+np.array(_sw),49+np.array(_sw),np.arange(66,73)]; SO=np.r_[[1,-1,1, -1,1,-1, 1,-1,1, 1,1,1,-1, -1,-1],_sg,_sg,_sg,-1,np.ones(6)]; PAc=np.array(_sw+[17]); SAc=np.r_[_sg,1]
