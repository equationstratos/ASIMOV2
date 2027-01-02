# passe une politique 66 entrées / 17 sorties au nouveau format 73 / 18 (obstacles, virage, cadence)
import sys,ppo,numpy as np
def elargir(f,g):
    S=ppo.charge(f); a=S['p']['a']; w=lambda W,i,n:np.insert(W,[i]*n,0,axis=0)
    a[0]=(w(a[0][0],66,7),a[0][1]); a[-1]=(np.c_[a[-1][0],np.zeros(len(a[-1][0]),'f')],np.r_[a[-1][1],np.float32(0)])
    c=S['p']['c']; W=w(c[0][0],66,7); c[0]=(np.r_[W,np.zeros((2,W.shape[1]),'f')],c[0][1]); S['p']['ls']=np.r_[S['p']['ls'],S['p']['ls'].mean()].astype('f')
    me=np.array([0,1.,1.2,.3,1.5,1.7,.3],'f'); va=np.array([.1,.5,.5,.3,.5,.5,.3],'f')
    for q,ad in(('no',0),('nc',2)):
        n=S[q]; n['m']=np.r_[n['m'][:66],me,n['m'][66:],np.ones(ad)].astype('f'); n['v']=np.r_[n['v'][:66],va,n['v'][66:],np.ones(ad)].astype('f')
    ppo.sauve(g,S)
if __name__=='__main__': elargir(*sys.argv[1:3])
