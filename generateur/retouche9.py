# col et trapèzes : découpe nette (surface de révolution) pour le passage du menton, à la place du balayage par pas
import rend,lib,numpy as np,manifold3d as m3
from lib import *; from interne import AX
V=''
P=rend.lit(V+'etape.pkl'); A={(p['seg'],p['nom']):p for p in rend.lit(V+'etape0.pkl')}; N=('trapeze','col','epaulette','coeur','plastron')
cy=AX['cou'][0][1]; pts=[]
for p in P:
    if p['seg']=='tete' and p['nom'] in('menton','visiere','joue','machoire'):
        for x in np.linspace(-20,23,20):
            m=rend.tourne(p['m'],AX['tang_c'][0],AX['tang_c'][1],x).refine_to_length(1.5)
            v=np.array(m.to_mesh().vert_properties)[:,:3]; v=v[v[:,2]<1570]
            if len(v): pts.append(np.c_[np.hypot(v[:,0],v[:,1]-cy),v[:,2]])
q=np.vstack(pts); zs=np.arange(np.floor(q[:,1].min()),1566,2.); r=np.array([q[abs(q[:,1]-z)<=1.1][:,0].max() for z in zs])
h=m3.CrossSection([[*map(tuple,np.c_[np.r_[0,r+1.,0],np.r_[zs[0]-1.,zs-.5,zs[-1]]])]]).hull()
R=m3.Manifold.revolve(h,240).translate((0,cy,0)); 
R=R.split_by_plane((0,1,0),cy-52.)[0]  # l'avant est vers +y ; menton large de 96 mm en butée à 90 degrés
for p in P:
    if p['seg']=='torse' and p['nom'] in N:
        a=A[('torse',p['nom'])]['m']; v=p['m'].volume(); m=a-R; c=[x for x in m.decompose() if x.volume()>60]; p['m']=rend.neuf(Manifold.compose(c).simplify(.01))
        print(p['nom'],round(a.volume()),'pas :',round(v),'net :',round(p['m'].volume()),p['m'].num_tri(),len(c))
rend.sauve(P,V+'etape.pkl')
