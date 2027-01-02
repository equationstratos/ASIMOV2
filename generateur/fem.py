# calcul de structure par éléments hexaédriques (voxels), aluminium 6061-T6
import numpy as np,pickle,trimesh,sys,scipy.sparse as sp,scipy.sparse.linalg as sl,os
import manifold3d as m3
from manifold3d import Manifold
E0,NU=68.9e3,.33
def ke(h):
    g=1/np.sqrt(3); C=E0/((1+NU)*(1-2*NU))*np.array([[1-NU,NU,NU,0,0,0],[NU,1-NU,NU,0,0,0],[NU,NU,1-NU,0,0,0]]+[[0]*(3+i)+[(1-2*NU)/2]+[0]*(2-i) for i in range(3)])
    N=np.array([[x,y,z] for z in(-1,1) for y in(-1,1) for x in(-1,1)],float); K=np.zeros((24,24))
    def B(p):
        d=np.array([[N[i,a]*np.prod([1+N[i,b]*p[b] for b in range(3) if b!=a])/8 for a in range(3)] for i in range(8)])*2/h; b=np.zeros((6,24))
        for i in range(8): x,y,z=d[i]; b[:,3*i:3*i+3]=[[x,0,0],[0,y,0],[0,0,z],[y,x,0],[0,z,y],[z,0,x]]
        return b
    for p in N*g: b=B(p); K+=b.T@C@b*(h/2)**3
    # modes incompatibles remplacés par intégration réduite sélective du cisaillement
    return K,B(np.zeros(3)),C,B
def charge(vox,pitch): pass
def resous(mesh,h,fixe,charges,nom,verb=True):
    """fixe(c)->masque des noeuds tenus ; charges = liste de (masque(c), F, M, point) ; N et N.mm"""
    lo,hi=mesh.bounds; n=np.ceil((hi-lo)/h).astype(int)+1; gr=[lo[i]+h*(np.arange(n[i])+.5)-.0 for i in range(3)]
    # remplissage par rayons selon z via manifold : coupes
    me=m3.Mesh64(mesh.vertices.astype(float),mesh.faces.astype(np.uint64)); M=Manifold(me); S=np.zeros(n,bool)
    import shapely,shapely.geometry as sg
    from shapely import contains_xy
    X,Y=np.meshgrid(gr[0],gr[1],indexing='ij')
    for k,z in enumerate(gr[2]):
        P=M.slice(float(z)).to_polygons(); A=np.zeros(X.shape,bool)
        for p in P:
            if len(p)>2: A^=contains_xy(sg.Polygon(p).buffer(0),X,Y)
        S[:,:,k]=A
    lab,nl=__import__('scipy.ndimage',fromlist=['label']).label(S); 
    if nl>1 and verb:
        for w_ in range(1,min(nl,4)+1): i_=np.argwhere(lab==w_); print('   bloc',len(i_),[ (round(gr[a][i_[:,a].min()]),round(gr[a][i_[:,a].max()])) for a in range(3)])
    if nl>1: c=np.bincount(lab.ravel())[1:]; S=lab==1+c.argmax(); 
    if verb and nl>1: print('   morceaux',sorted(c)[::-1][:4])
    I=np.argwhere(S); nid=-np.ones(n+1,int); off=np.array([[x,y,z] for z in(0,1) for y in(0,1) for x in(0,1)]); nd=(I[:,None]+off[None]); f=nd.reshape(-1,3); nid[f[:,0],f[:,1],f[:,2]]=0; u=np.argwhere(nid==0); nid[u[:,0],u[:,1],u[:,2]]=np.arange(len(u)); con=nid[nd[...,0],nd[...,1],nd[...,2]]; xyz=lo+h*u
    K,B0,C,B=ke(h); dof=(con[:,:,None]*3+np.arange(3)).reshape(len(con),24); i=np.repeat(dof,24,1).ravel(); j=np.tile(dof,(1,24)).ravel(); G=sp.csr_matrix((np.tile(K.ravel(),len(con)),(i,j)),shape=(3*len(u),)*2)
    fx=fixe(xyz); libre=np.ones(3*len(u),bool); libre[np.repeat(fx,3)]=False; out={}
    A=G[libre][:,libre]; import pyamg; X_=xyz-xyz.mean(0); B_=np.zeros((3*len(u),6)); [B_.__setitem__((slice(k_,None,3),k_),1) for k_ in range(3)]; B_[1::3,3]=-X_[:,2];B_[2::3,3]=X_[:,1];B_[0::3,4]=X_[:,2];B_[2::3,4]=-X_[:,0];B_[0::3,5]=-X_[:,1];B_[1::3,5]=X_[:,0]; D=pyamg.smoothed_aggregation_solver(A.tobsr((3,3)),B=B_[libre],strength=('symmetric',{'theta':0.})).aspreconditioner()
    for cas,l in charges.items():
        F=np.zeros((len(u),3))
        for ma,f0,m0,p in l:
            w=np.nonzero(ma(xyz))[0]; r=xyz[w]-xyz[w].mean(0); f0=np.array(f0,float); m0=np.array(m0,float)+np.cross(np.array(p,float)-xyz[w].mean(0),f0)
            F[w]+=f0/len(w); J=(np.einsum('ij,ij->i',r,r)[:,None,None]*np.eye(3)-np.einsum('ij,ik->ijk',r,r)).sum(0); F[w]+=np.cross(np.linalg.solve(J,m0),r)
        x,inf=sl.cg(A,F.ravel()[libre],M=D,rtol=1e-6,maxiter=3000); U=np.zeros(3*len(u)); U[libre]=x
        vm=0
        for co in ((a,b,c) for a in(-1,1) for b in(-1,1) for c in(-1,1)):
            s=(C@B(np.array(co,float))@U[dof].T).T; vm=np.maximum(vm,np.sqrt(.5*((s[:,0]-s[:,1])**2+(s[:,1]-s[:,2])**2+(s[:,2]-s[:,0])**2)+3*(s[:,3:]**2).sum(1))); ce=lo+h*(I+.5)
        d_=fixe(ce); q=np.sort(vm[~d_]); k=np.argmax(np.where(d_,0,vm)); out[cas]=(np.percentile(vm[~d_],99.8),q[-1],np.abs(U).max(),inf)
        if verb: print('   %-22s %d éléments, contrainte 99,8%% %.0f MPa, max %.0f MPa en %s, déplacement %.2f mm, conv %d'%(cas,len(I),out[cas][0],q[-1],ce[k].round(),np.abs(U).max(),inf),flush=True)
    return out
def struct(seg,noms=None,f=None):
    P=[p for p in pickle.load(open(f or os.environ.get('MP','m.pkl'),'rb')) if p['seg']==seg and p['cls']=='A' and (noms is None or p['nom'].startswith(noms))]; L=[]
    for p in P:
        x=m3.Mesh64(p['v'].astype(float),p['t'].astype(np.uint64)); x.merge(); L.append(Manifold(x))
    m=Manifold.batch_boolean(L,m3.OpType.Add).to_mesh64(); return trimesh.Trimesh(np.array(m.vert_properties)[:,:3],np.array(m.tri_verts),process=False)
if __name__=='__main__':
    b=trimesh.creation.box((10,10,100)); b.apply_translation((0,0,50))
    for h in(2.5,1.25):
        r=resous(b,h,lambda c:c[:,2]<1e-6,{'poutre':[(lambda c:c[:,2]>100-1e-6+(0 if h else 0),(100,0,0),(0,0,0),(0,0,100))]},'test')
    print('théorie : 60 MPa à la base, flèche',100*100**3/3/E0/(10**4/12))
