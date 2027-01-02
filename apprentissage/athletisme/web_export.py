# données de la page : modèle avec contacts de chute, maillages allégés, politiques
import sys,os,json,base64,numpy as np,pickle
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../web2/site')
def maille():
    import mujoco,trimesh,fast_simplification as fs
    x=open('m65.xml').read(); m=mujoco.MjModel.from_xml_string(x); d=mujoco.MjData(m); mujoco.mj_forward(m,d); pos={m.body(i).name:d.xpos[i].copy() for i in range(m.nbody)}
    # contacts de sécurité, seulement utiles quand le robot tombe
    sec=dict(tete=[(0,0,.02,.1)],torse=[(.0,0,0,.14)],bassin=[(0,0,0,.12)],tibia=[(0,0,0,.065)],cuisse=[(0,0,0,.08)],avbras=[(0,0,0,.05)],main=[(0,0,0,.045)],epaule=[(0,0,0,.08)])
    import re
    def aj(mo):
        b=mo.group(1); k=b[:-2] if b[-2:] in('_g','_d') else b; s=mo.group(0)
        return s+''.join(f'<geom name="s_{b}" type="sphere" size="{r}" pos="{a} {c} {e+(.12 if k=="torse" else 0)}" friction=".6 .01 .001" solref=".02 1"/>' for a,c,e,r in sec.get(k,[]))
    x=re.sub(r'<body name="(\w+)".*?<inertial[^>]*/>',aj,x); mujoco.MjModel.from_xml_string(x); open(W+'/robot.xml.json','w').write(json.dumps(dict(xml=x)))
    COL=dict(S=(.50,.52,.55),D=(.10,.105,.12),N=(.05,.055,.065),K=(.055,.058,.066),M=(.60,.60,.62),V=(.015,.017,.022),G=(.10,.85,.92),X=(.06,.062,.07),A=(.12,.125,.14))
    B={}
    for p in pickle.load(open(os.environ.get('GEN','../gen')+'/m.pkl','rb')):
        c=p['cls']
        if c in 'B' or (c=='A' and p['seg'] in('torse','bassin')): continue
        v,t=p['v'].astype('f'),p['t'].astype('i'); mm=trimesh.Trimesh(v,t,process=False); mm.merge_vertices(digits_vertex=2,merge_tex=True,merge_norm=True); v,t=np.array(mm.vertices,'f'),np.array(mm.faces,'i'); e=np.ptp(v,0).max()
        if c in 'KMXA' and e<22: continue
        cible=dict(S=.3,D=.1,G=.2,V=.5,N=.5).get(c,.05); n=max(24,int(len(t)*cible))
        if len(t)>n: v,t=fs.simplify(v,t,target_reduction=1-n/len(t),agg=8)
        seg=p['seg']; L=[(seg if seg in('bassin','torse','cou','tete') else seg+'_g',v,t)]
        if p['mir']: L.append((L[0][0] if L[0][0][-2:]!='_g' else seg+'_d',v*[-1,1,1],t[:,::-1]))
        for b,v_,t_ in L: B.setdefault(b,[]).append((v_*.001-pos[b],t_,COL[c],c))
    bins=[];meta=[];o=0;tot=0
    for b,l in B.items():
        T=np.concatenate([v[t] for v,t,_,_ in l]).reshape(-1,3); C=np.concatenate([np.repeat([[int(255*x) for x in c]+[255 if k=='G' else 0]],len(t),0) for v,t,c,k in l]).astype('u1')
        q=np.round(T*20000).clip(-32767,32767).astype('<i2'); meta.append(dict(b=b,n=len(C),o=o)); bins.append(q.tobytes()+C.tobytes()); o+=len(bins[-1]); tot+=len(C)
    json.dump(dict(pieces=meta,bin=base64.b64encode(b''.join(bins)).decode()),open(W+'/corps.json','w')); print('triangles',tot,os.path.getsize(W+'/corps.json')//1000,'ko')
def pol(f):
    S=pickle.load(open(f,'rb')); L=[np.asarray(x) for w in S['p']['a'] for x in w]
    z=np.concatenate([S['no']['m'],1/np.sqrt(S['no']['v']+1e-4)]+[x.ravel() for x in L]).astype('<f2'); P=S.get('cfg',{}).get('P',{})
    return dict(ni=len(S['no']['m']),na=L[-1].shape[0],it=int(S['it']),tot=int(S['tot']),P={k:float(P[k]) for k in P},w=base64.b64encode(z.tobytes()).decode())
if __name__=='__main__':
    if sys.argv[1]=='maille': maille()
