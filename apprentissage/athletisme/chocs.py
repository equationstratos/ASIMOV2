# collisions entre pièces réelles sur un cycle de mouvement simulé : python3 chocs.py politique vitesse
import sys,os,numpy as np,pickle
from collections import Counter
def verifie(f,v,npose=40,**k):
    import film,mujoco
    L,s,d,F=film.rejoue(f,v,**k); m=mujoco.MjModel.from_xml_path(k.get('xml','m65.xml')); J=[(m.joint(i).name,m.jnt_qposadr[i]) for i in range(1,m.njnt)]
    cwd=os.getcwd(); os.chdir(os.environ.get('GEN','../gen')); sys.path.insert(0,os.getcwd()); sys.argv=['x']; import col; C=col.Corps(); base={x[:0]+str(x[1:3]+x[3:5]) if 0 else tuple(x[1:]) for x in C.choc({},vmin=5)}
    i0=(len(L)*2//5 if k.get('ty',-1)>=0 else len(L)-int(2/F/.002)) if d!=1 else 0; c=Counter(); mx={}
    for i in np.linspace(i0,len(L)-1,npose).astype(int):
        q={n:float(np.degrees(L[i,a])) for n,a in J}
        for v_,a,pa,b,pb in C.choc(q,vmin=15):
            if (a,pa,b,pb) in base: continue
            c[(a,pa,b,pb)]+=1; mx[(a,pa,b,pb)]=max(v_,mx.get((a,pa,b,pb),0))
    os.chdir(cwd); print('contacts de pièces sur',npose,'poses :',len(c)); [print('  ',n,k,mx[k],'mm3') for k,n in c.most_common(12)]; return c
if __name__=='__main__': a=sys.argv; verifie(a[1],float(a[2]),npose=int(a[3]),**(dict(ty=int(a[4]),h=float(a[5]),k=float(a[6])) if len(a)>4 else {}))
