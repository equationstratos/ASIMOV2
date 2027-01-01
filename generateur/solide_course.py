# efforts de la course simulée : crêtes prises simultanément (prudent). python3 solide_course.py FPIC Mgenou Mhanche_roulis Mrotation Mcheville Mroulis_c PIECES
import sys
FP,MG,MR,MY,MC,MCR=map(float,sys.argv[1:7]); q=sys.argv[7].split(','); sys.argv=['x',__import__('os').environ.get('MAILLE','2'),'aucune']
exec(open('solide.py').read().split("if 'pivot' in q:")[0].replace("q=sys.argv[2]","q_=sys.argv[2]")); q=q
W=65*g; F=W*FP; H=.3*W
if 'pivot' in q: pl=boite(108,196,-70,30,849,856); cas('pivot',struct('pivot'),lambda p:(cyl_(1,(152,0,930),22,-70,-50)(p))|(cyl_(1,(152,0,930),14,15,30)(p)),{'course':[(pl,(0,H,F),(MG*N,0,MY*N),(152,-18,850))]})
if 'cuisse' in q: be=boite(105,192,-45,-5,640,666); cas('cuisse',struct('cuisse'),cyl_(2,(152,-18,0),30,776,790),{'course':[(be,(0,H,F),(MG*N,MR*N,MY*N),(152,-24,650))]})
if 'tibia' in q: fo=boite(125,180,-40,20,110,145); cas('tibia',struct('tibia',('berceau',)),lambda p:cyl_(0,(0,-24.3,604.8),24,100,200)(p),{'course':[(fo,(0,H,F),(MC*N,MCR*N,0),(152,-10,127.7))]})
if 'croix' in q: cas('croix',struct('croix'),lambda p:(abs(p[:,0]-152)>15.5)&(p[:,2]>115),{'course':[(lambda p:abs(p[:,1]+10)>17,(0,H,F),(MC*N,0,0),(152,-10,116))]})
if 'pied' in q: av=boite(130,175,-140,-100,20,70); cas('pied',struct('pied'),lambda p:(cyl_(1,(152,0,116),9.6,-60,40)(p)),{'course':[(av,(0,H,F*.8),(0,0,0),(152,-120,50))]})
