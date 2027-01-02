"""chassis : raccords des moteurs sur la structure et boulons du châssis ; etape_f0.pkl -> etape_f1.pkl"""
import sys; sys.path.insert(0,'.')
import rend,lib,numpy as np,collections
from lib import *
import interne as I
bx=I.bx; bb=rend.bb
L=[b for b in rend.lit('etape_f0.pkl') if b['id']!='epaule_barre_2']; B={b['id']:b for b in L}; W=[]; NOTE=[]
CEN=('bassin','torse','cou','tete'); N=lambda v:np.array(v,float)/np.linalg.norm(v)
def fini(i): B[i]['m'].num_tri(); B[i]['m']=rend.neuf(B[i]['m'])
def degage(vol,seg,sauf=(),jeu=.35,mir=False):
    """les pièces imprimées du même segment laissent la place"""
    V=vol+MX(vol) if mir else vol; G=V
    for d in np.eye(3)*jeu: G=G.translate(tuple(d))+G.translate(tuple(-d))
    G.num_tri()
    for b in L:
        if b['seg']==seg and b['cls'] in 'SDKNGVM' and b['nom'][:4]!='roul' and b['id'] not in sauf and rend.hit(bb(G),bb(b['m'])):
            v=(b['m']^G).volume()
            if v>.5:
                f=v/b['m'].volume(); b['m']=b['m']-G; fini(b['id'])
                if f>.03 or b['cls'] in 'SD': NOTE.append((b['id'],f'{f:.1%}'))
def cale(i,p,d,r,gmax=9.,seg2=None):
    """disque coaxial au moteur entre sa face (p, normale d) et la pièce i"""
    p,d=A(p),N(d); q=B[i]; c=cyl(p,p+d*gmax,r,ch=.01); z=c^q['m']
    if z.is_empty(): print('CALE VIDE',i); return
    V=np.array(z.to_mesh64().vert_properties)[:,:3]; g=float(((V-p)@d).min())
    f=cyl(p,p+d*(g+.05),r,ch=.01)^q['m'].translate(tuple(-d*g)).__add__(q['m'].translate(tuple(-d*(g+.04)))) if g<2 else cyl(p,p+d*(g+1.2),r,ch=.01)
    q['m']=q['m']+f; fini(i); print('cale',i,'écart',round(g,2),'surface',round(f.volume()/(g+.05)))
    if g>1: degage(f,q['seg'])
def ajoute(i,v,mir=False,seg=None):
    for b in L:
        if b['cls'] in 'AX' and b['id']!=i and rend.hit(bb(v),bb(b['m'])):
            x=(v^b['m']).volume()
            if x>.5: print('  RECOUVRE',i,b['id'],round(x)); v=v-b['m']
    B[i]['m']=B[i]['m']+v; fini(i); degage(v,B[i]['seg'])
TETE={4:(3.5,4.),5:(4.25,5.)}   # tête cylindrique six pans creux ISO 4762 : rayon, hauteur
def boulon(a,b,p,d,M,Lg,noye=0.):
    """tête posée en p sur a, filetée dans b ; a percé, b taraudé"""
    p,d=A(p),N(d); rt,ht=TETE[M]; qa,qb=B[a],B[b]
    m2=qa['seg'] in CEN and qa['mir'] and not qb['mir']
    ann=(cyl(p,p+d*1.,rt,ch=.01)-cyl(p-d,p+d*2,M/2+.3,ch=.01)); fa=(ann^qa['m']).volume()/ann.volume()
    g=p; V=(cyl(p,p+d*Lg,.3,ch=.01)^qa['m']); e=V.volume()/(np.pi*.09)
    tar=cyl(p+d*e,p+d*Lg,M/2+1.2,ch=.01); tb=(tar^qb['m']).volume()/tar.volume()
    h=cyl(p-d*.1,p+d*(Lg+.5),M/2+.25,ch=.01); tt=cyl(p-d*max(noye,ht+1),p,rt+.4,ch=.01)
    qa['m']=qa['m']-h-(tt if noye else Manifold()); tap=cyl(p+d*(e-.5),p+d*(Lg+1.5),M*.42,ch=.01); qb['m']=qb['m']-tap-(MX(tap) if m2 else Manifold())
    for i in(a,b): fini(i)
    v=cyl(p-d*ht,p,rt,ch=.35)-cyl(p-d*(ht+5),p-d*(ht*.5),M*.43,n=6,ch=.01)+cyl(p-d*.1,p+d*Lg,M/2-.02,ch=.3)
    degage(cyl(p-d*(ht+.6),p,rt+.4,ch=.01),qa['seg'],mir=qa['mir'] and qa['seg'] in CEN)
    for c in L:
        if c['cls'] in 'AX' and c['id'] not in(a,b):
            x=(c['m']^v).volume()
            if x>1: print('  VIS DANS',c['id'],round(x))
    W.append(dict(seg=qa['seg'],mir=qa['mir'],m=v)); print('boulon',a,'->',b,f'M{M}x{Lg} serre {e:.1f} mm, appui {fa:.0%}, filet {tb:.0%} sur {Lg-e:.1f} mm',"" if fa>.9 and tb>.85 else '  <<<')
