# Modèle physique MuJoCo d'Asimov2 pour l'apprentissage : mêmes axes, masses et semelles que marche.py
# python3 modele.py sortie.xml [masse] [pas de temps] [complet]
import sys,os,numpy as np
G=os.environ.get('GEN',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
def construire(MT=65.,dt=.002,complet=False,solref='.024 .35'):
    cwd=os.getcwd(); av=sys.argv; sys.argv=['x']; os.chdir(G); sys.path.insert(0,os.getcwd())
    import masse; from interne import AX; from col import TREE,ORD,LIM
    S=masse.segs(); os.chdir(cwd); sys.argv=av; k=MT/sum(x[0] for x in S.values())
    # inertie ramenée à la sortie : rotor x rapport² (fiches ENCOS Gen 2 : 76 et 182,5 kg.mm²), autres estimées
    ARM=dict(hanche=.102,roulis_h=.102,rot_h=.037,genou=.037,taille=.037,cheville=.06,roulis_c=.01)
    def axe(c):
        j=TREE[c][1]; s=-1 if c[-2:]=='_d' else 1; a=AX[j]
        return np.array([a[0][0]*s,-a[0][1],a[0][2]])*1e-3, np.array([a[1][0]*s,-a[1][1],a[1][2]])*s
    enf={}
    for c in ORD:
        if TREE[c]: enf.setdefault(TREE[c][0],[]).append(c)
    R0=np.array([0,-.0078,.974])
    def bod(c,org):
        m,cg,I=S[c]; I=I*k; o=axe(c)[0] if TREE[c] else R0; p=o-org; cg=cg-o
        s=f'<body name="{c}" pos="{p[0]:.5f} {p[1]:.5f} {p[2]:.5f}">'
        if TREE[c] is None: s+='<freejoint name="libre"/>'
        else:
            j=TREE[c][1]; n=j+(c[-2:] if c[-2:] in('_g','_d') else ''); a=axe(c)[1]; lo,hi=LIM[j]
            if complet or j not in('cou','tang_c','poignet'): s+=f'<joint name="{n}" axis="{a[0]:.6f} {a[1]:.6f} {a[2]:.6f}" range="{lo} {hi}" armature="{ARM.get(j,.03)}" damping="1"/>'
        s+=f'<inertial pos="{cg[0]:.5f} {cg[1]:.5f} {cg[2]:.5f}" mass="{m*k:.4f}" fullinertia="{I[0,0]:.6f} {I[1,1]:.6f} {I[2,2]:.6f} {I[0,1]:.6f} {I[0,2]:.6f} {I[1,2]:.6f}"/>'
        if c[:4]=='pied':
            x0=.152*(1 if c[-1]=='g' else -1)
            for (y,w) in ((.060,.036),(-.11,.046),(-.205,.030)):
                for sg in(-1,1): s+=f'<geom type="sphere" size="0.006" pos="{x0+sg*w-o[0]:.4f} {-.010+y-o[1]:.4f} {.0085-o[2]:.4f}"/>'
        for e in enf.get(c,[]): s+=bod(e,o)
        return s+'</body>'
    return (f'<mujoco><compiler angle="degree"/><option timestep="{dt}" integrator="implicitfast" iterations="10" ls_iterations="10"/>'
      f'<default><geom friction=".8 .01 .001" condim="3" solref="{solref}" contype="1" conaffinity="2"/></default>'
      f'<worldbody><geom name="sol" type="plane" size="0 0 .1" contype="2" conaffinity="1"/>{bod("bassin",np.zeros(3))}</worldbody></mujoco>')
if __name__=='__main__':
    a=sys.argv; open(a[1],'w').write(construire(float(a[2]) if len(a)>2 else 65.,float(a[3]) if len(a)>3 else .002,len(a)>4))
