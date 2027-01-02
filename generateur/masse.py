# masses par segment : moteurs, batterie = fiches ; reste = volume x densité x remplissage (estimation)
import pickle,numpy as np,trimesh,json
MOT={'m_hanche':1.84,'m_roulis_a':1.84,'m_taille':1.24,'m_genou':1.24,'m_cheville_a':.805,'m_cheville_b':.805,'m_epaule':.805,'m_coude':.485,'m_poignet':.414,'m_cou':.414,'m_tete':.414,'batterie':5.6,'calculateur':1.5}
def mm(p):
    n,s=p['nom'],p['seg']
    if n=='m_rotation': return 1.24 if s=='pivot' else .485
    if n=='m_roulis': return .485
    return MOT.get(n)
def segs(f=__import__('os').environ.get('MP','m.pkl')):
    S={}
    for p in pickle.load(open(f,'rb')):
        t=trimesh.Trimesh(p['v'],p['t'],process=False); V=abs(t.volume)*1e-9; m=mm(p)
        if m is None:
            # aluminium plein pour la structure ; coques PETG imprimées ; noyaux noirs creux
            m=V*{'W':7900,'A':2700,'M':2700*.5,'S':1270*.85,'D':1270*.6,'G':1200,'V':1200,'N':1270*.85}.get(p['cls'],1270*.3)
        m*=1.0; rho=m/V; t.density=rho
        for mir in ([0,1] if p['mir'] else [0]):
            c=p['seg']+('' if p['seg'] in('bassin','torse','cou','tete') else '_d' if mir else '_g')
            com=t.center_mass*[-1 if mir else 1,1,1]*1e-3; I=t.moment_inertia*1e-15
            if mir: I=I*np.array([[1,-1,-1],[-1,1,1],[-1,1,1]])
            S.setdefault(c,[]).append((m,com,I))
    o={}
    for c,l in S.items():
        M=sum(x[0] for x in l); cg=sum(x[0]*x[1] for x in l)/M; I=sum(x[2]+x[0]*((x[1]-cg)@(x[1]-cg)*np.eye(3)-np.outer(x[1]-cg,x[1]-cg)) for x in l); o[c]=[M,cg,I]
    return o
if __name__=='__main__':
    o=segs(); T=sum(x[0] for x in o.values()); print({k:round(v[0],2) for k,v in o.items() if k[-2:]!='_d'},'total',round(T,1)); print('CdM',sum(x[0]*x[1] for x in o.values())/T)
