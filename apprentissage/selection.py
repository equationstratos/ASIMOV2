# sélection : des centaines de robots identiques essaient chacun une cadence et un appui différents, on garde les meilleurs et on recommence autour
import sys,json,numpy as np,examen,ppo
def note(R,course): # plus haut = mieux. Chute éliminatoire, puis chocs, chauffe des moteurs, vitesse tenue, envol exigé en course
    N=examen.NOM; ch=sum(np.maximum(R['ef'][j+'_g'],R['ef'][j+'_d'])**2/N[j]**2 for j in('hanche','roulis_h','genou','cheville')); c=R['choc']/637.6
    s=-1.0*ch-1.2*np.maximum(0,c-(2.2 if course else 1.3))-8*np.abs(R['vr']-R['v'])-20*(~R['debout'])-.3*np.abs(R['lat'])
    return s-(40*np.maximum(0,.15-R['air']) if course else 0)
def select(f,v,course,n=240,gen=3,seed=0):
    r=np.random.default_rng(seed); S=ppo.charge(f); P=S['cfg']['P']; F=r.uniform(P['f0']-.1,P['f1']+.1,n); D=r.uniform(P['duty1']-.03,P['duty0']+.03,n); H=[]
    for g in range(gen):
        R=examen.examen(S,v,n=n,sec=7,freq=F,duty=D,rand=1,th=2,verb=0,seed=seed+g); s=note(R,course); i=np.argsort(-s); e=i[:n//8]; H.append((g,float(np.median(s)),float(s[i[0]]),int(R['debout'].sum())))
        mF,mD=F[e].mean(),D[e].mean(); print(f"v {v} tour {g}: note médiane {np.median(s):.2f}, meilleure {s[i[0]]:.2f}, debout {R['debout'].sum()}/{n}, cadence {mF:.3f}±{F[e].std():.3f}, appui {mD:.3f}±{D[e].std():.3f}",flush=True)
        q=r.choice(e,n); F=np.clip(F[q]+r.normal(0,.03,n),P['f0']-.12,P['f1']+.12); D=np.clip(D[q]+r.normal(0,.008,n),P['duty1']-.04,P['duty0']+.04)
    return float(mF),float(mD),H
if __name__=='__main__':
    o={}; 
    for v in map(float,sys.argv[2].split(',')): o[v]=select(sys.argv[1],v,sys.argv[3]=='course')
    json.dump(o,open(sys.argv[1].replace('.pkl','.sel.json'),'w'))
