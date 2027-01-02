import numpy as np,sys
from fem import *
h=float(sys.argv[1]) if len(sys.argv)>1 else 2.
g=9.81; N=1000.
cyl_=lambda ax,c,r,lo,hi:(lambda p:(np.delete(p-np.array(c,float),ax,1)**2).sum(1)**.5<=r) if 0 else (lambda p:((np.delete(p-np.array(c,float),ax,1)**2).sum(1)**.5<=r)&(p[:,ax]>=lo)&(p[:,ax]<=hi))
boite=lambda x0,x1,y0,y1,z0,z1:(lambda p:(p[:,0]>=x0)&(p[:,0]<=x1)&(p[:,1]>=y0)&(p[:,1]<=y1)&(p[:,2]>=z0)&(p[:,2]<=z1))
# repère monde (y vers l'arrière). Marche : crêtes simulées ; Choc : couple crête des moteurs, 2,5 fois le poids
R={}
def cas(nom,mesh,fixe,ch): print(nom,mesh.bounds.round().tolist()); R[nom]=resous(mesh,h,fixe,ch,nom)
Fm,Fc=65*g*1.25,65*g*2.5
q=sys.argv[2].split(',') if len(sys.argv)>2 else ['pivot','hanche','cuisse','tibia','croix','pied','delto','epaule','torse']
if 'pivot' in q:   # étrier de roulis : moyeux tenus, charge au plateau du moteur de rotation
    pl=boite(108,196,-70,30,849,856)
    cas('pivot',struct('pivot'),lambda p:(cyl_(1,(152,0,930),22,-70,-50)(p))|(cyl_(1,(152,0,930),14,15,30)(p)),{'marche':[(pl,(0,0,Fm),(100*N,0,37*N),(152,-18,850)),],'choc':[(pl,(0,0,Fc),(200*N,0,200*N),(152,-18,850))]})
if 'hanche' in q:
    sel=boite(104,200,-50,12,976,995)
    cas('hanche',struct('hanche'),lambda p:p[:,0]<98.5,{'marche':[(sel,(0,0,Fm),(0,Fm*40,0),(152,-18,980))],'choc':[(sel,(0,0,Fc),(0,Fc*40,0),(152,-18,980))]})
if 'cuisse' in q:
    be=boite(105,192,-45,-5,640,666)
    cas('cuisse',struct('cuisse'),cyl_(2,(152,-18,0),30,776,790),{'marche':[(be,(0,0,Fm),(105*N,60*N,37*N),(152,-24,650))],'choc':[(be,(0,0,Fc),(200*N,120*N,100*N),(152,-24,650))]})
if 'tibia' in q:   # la cheville est un parallélogramme : poussée des biellettes reprise par les platines moteur, réaction sur les oreilles
    fo=boite(125,180,-30,15,110,145); pa=boite(197,203,-45,20,445,515); pb=boite(122,128.5,-45,20,350,420)
    def chg(F,T,dR): 
        Fa,Fb=T/.03+dR,T/.03-dR
        return [(fo,(0,0,F+Fa+Fb),(0,0,0),(152,-10,127.7)),(pa,(0,0,-Fa),(T*N,0,0),(127,-12,478)),(pb,(0,0,-Fb),(T*N,0,0),(198,-12,386))]
    cas('tibia',struct('tibia',('berceau',)),lambda p:cyl_(0,(0,-24.3,604.8),24,180,200)(p)|(boite(100,125,-60,20,538,546)(p)),{'marche':chg(Fm,45,312),'choc':chg(Fc,100,1087),'haie':chg(65*g*6.9,100,1087)})
if 'croix' in q:
    cas('croix',struct('croix',('croix_c',)),cyl_(0,(0,-10,127.7),7.6,120,190),{'marche':[(cyl_(1,(152,0,116),6.6,-40,20),(0,0,Fm),(0,0,0),(152,-10,116))],'choc':[(cyl_(1,(152,0,116),6.6,-40,20),(0,0,Fc),(0,0,0),(152,-10,116))]})
if 'pied' in q:
    av=boite(130,175,-140,-100,20,70)
    cas('pied',struct('pied'),lambda p:(cyl_(1,(152,0,116),9.6,-60,40)(p)),{'marche':[(av,(0,0,Fm*.75),(0,0,0),(152,-120,50))],'choc':[(av,(0,0,Fc*.5),(0,0,0),(152,-120,50))]})
if 'delto' in q:
    cas('delto',struct('delto',('etrier','berceau')),lambda p:cyl_(1,(208.3,0,1417),12,-40,70)(p),{'bras tendu + 2 kg':[(boite(205,245,-20,50,1355,1386),(0,0,-60),(0,26*N,10*N),(225,20,1370))],'choc':[(boite(205,245,-20,50,1355,1386),(0,0,-150),(0,75*N,40*N),(225,20,1370))]})
if 'bras' in q:
    pass
