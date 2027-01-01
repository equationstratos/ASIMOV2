# Banc de comparaison des têtes. Réutilise gen.py (v5) sans toucher au corps.
import os,glob,sys
HEADS=sys.argv[1]; os.makedirs(HEADS,exist_ok=True)
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'gen_v12.py')).read()
src=src.replace("R='/tmp/modele/project/'",f"R={HEADS!r}",1)
a_="def oval(s,o,g=0):\n"; assert a_ in src
src=src.replace(a_,a_+"    if LISSE[0]: return ovale(s,o,g)\n",1)
src=src.replace("def chain(name,sk,cutting=False):","""LISSE=[False];GALBE=[False]
def ovale(s,o,g):
    fin=s[11] if len(s)>11 else 0
    z,cx,cy,hw,hf,hb=s[:6]; n=2.35; p=[]
    for i in range(16):
        a=2*math.pi*(i+.5)/16; c,q=math.cos(a),math.sin(a); h=(hf if q<0 else hb)-g
        p.append(P(cx+(hw-g)*(1-fin*max(0,-q)**1.5)*math.copysign(abs(c)**(2/n),c)-o[0],cy+h*math.copysign(abs(q)**(2/n),q)-o[1]))
    return 'spline(['+', '.join(p)+'])'
def chain(name,sk,cutting=False):
    if LISSE[0] or GALBE[0]: return [f'  {name} = '+(f'cut(loft: [' if cutting else 'loft([')+', '.join(sk)+'])']""",1)
src=src.replace("for x,y in pts(s,g))+'])'","for x,y in pts(s,g))+']'+(f', corner: {ADOUCI[0]} mm' if ADOUCI[0] else '')+')'",1)
ADOUCI=[0]
a_="u[-1][0]+=gz; v[-1][0]+=(base+.3 if gz else 1)"; assert a_ in src
src=src.replace(a_,'''
    if LISSE[0] and gz:
        zt=s[-1][0]; h=lambda z:max(0,(z-1660)/(zt-1660))**.7
        for q in u: q[0]+=gz*h(q[0])
        for q in v: q[0]+=(base+.3)*h(q[0])
        w=list(u[-1]); w[0]+=.9; w[3:6]=[3-grow]*3; u.append(w)
    else: u[-1][0]+=gz; v[-1][0]+=(base+.3 if gz else 1)
    pass''',1)
exec(src)
def biseau(secs,d):
    """remplace chaque cassure horizontale par un petit biseau : deux contours voisins au lieu d'un"""
    out=[secs[0]]
    for p,q,r in zip(secs,secs[1:],secs[2:]):
        e=min(d,(q[0]-p[0])*.35,(r[0]-q[0])*.35); out+=[interp([p,q],q[0]-e),interp([q,r],q[0]+e)]
    return out+[secs[-1]]
ICE='#e6f7ff';GOLD='#2b2d32'
sym=lambda h:h+[(-x,z) for x,z in reversed(h) if abs(x)>1e-6]
mir=lambda h:[(-x,z) for x,z in reversed(h)]
AV=[(-300,1400),(-12,1400),(-12,1850),(-300,1850)]
cuts=[0]
def trou(polys,off=0,full=False):
    """découpe à travers la face avant seulement"""
    L=[]
    for p in polys:
        cuts[0]+=1;n=f'c{cuts[0]}'; q=poly(p,0,hx); q=f'offset({q}, {off} mm)' if off else q
        L+=[f'  sketch {n}_p on xz {{ o = {q} }}',f'  {n} = cut({n}_p, from: -200 mm, depth: 190 mm)']
    return L
EAR=['  // Logement des disques','  sketch disque_plan on yz { o = circle(d: 51 mm, center: [-2 mm, 152 mm]) }','  logement = cut(disque_plan)']
SM=[[1518,0,-16,44,62,58],[1536,0,-14,54,79,68],[1562,0,-12,62,83,78],[1595,0,-10,70,85,86],[1628,0,-8,74,85,94],[1654,0,-7,77,92,98],[1690,0,-5,76,88,100],[1722,0,-3,63,73,89],[1742,0,-1,44,51,66],[1752,0,0,22,27,35]]
FA=lambda rows,a,b:F(rows,a,b)
S['t1']=[r+[.4,.4,.3,.5,0] for r in SM]
S['t2']=FA([[1518,0,-18,46,68,60],[1548,0,-14,58,88,72],[1604,0,-9,74,90,90],[1662,0,-6,80,104,102],[1716,0,-2,64,76,96],[1752,0,6,30,34,50]],(.25,.45,.35,.5,1.12),(.45,.45,.4,.5,1.04))
S['t3']=FA([[1518,0,-17,52,70,60],[1556,0,-12,68,86,76],[1640,0,-8,79,94,96],[1712,0,-4,72,84,92],[1752,0,0,42,50,56]],(.38,.45,.35,.55,1.16),(.45,.45,.35,.5,1.1))
S['t4']=[[r[0],r[1],r[2],r[3]*(.97 if r[0]>1530 else 1.03),r[4]*(1.03 if r[0]<1600 else 1),r[5]]+[.4,.4,.3,.5,0] for r in SM]
T={}
def tete(k,nom,lisse,regions,cr=RED,extra_crane=[],top=[],lignes=[]):
    """regions : (nom, couleur, épaisseur, contours, fentes)"""
    LISSE[0]=lisse; key=f't{k}'; parts=[]
    if not lisse: S[key]=biseau(S[key],14); GALBE[0]=True
    part(f't{k}_peau',f'{nom}, peau noire',body('volume',S[key],J['neck'],'Crâne noir commun à toutes les plaques')+hollow(S[key],J['neck'],top=False)+EAR+[BASE],SKIN); parts.append((f't{k}_peau',0))
    allc=[]
    for n,c,g,p,fentes,sy in regions:
        plaque(f't{k}_{n}',f'{nom}, {n}',key,'neck','x',p,AV,g,color=c,gz=g,extra=trou(fentes),why='Plaque du visage'); parts.append((f't{k}_{n}',sy))
        if n!='yeux': allc.append(p); allc+= [mir(p)] if sy else []
    L=trou(allc,2.2)+trou(extra_crane,4)+trou(lignes)+EAR
    plaque(f't{k}_crane',f'{nom}, crâne',key,'neck','x',None,None,6,color=cr,gz=5,extra=L,why='Coque du crâne'); parts.append((f't{k}_crane',0))
    for a in top: plaque(f't{k}_{a[0]}',f'{nom}, {a[0]}',key,'neck','x',a[2],a[3],a[4],color=a[1],gz=a[4],base=a[6],why='Relief posé sur le crâne'); parts.append((f't{k}_{a[0]}',a[7]))
    LISSE[0]=False; GALBE[0]=False; T[k]=(nom,parts)
hx=J['neck'][2]
def bande(p,w=1.7):
    """ligne de séparation fine le long d'une suite de points"""
    out=[]
    for (x0,z0),(x1,z1) in zip(p,p[1:]):
        d=math.hypot(x1-x0,z1-z0); nx,nz=-(z1-z0)/d*w/2,(x1-x0)/d*w/2; ex,ez=(x1-x0)/d*w/2,(z1-z0)/d*w/2
        out.append([(x0+nx-ex,z0+nz-ez),(x1+nx+ex,z1+nz+ez),(x1-nx+ex,z1-nz+ez),(x0-nx-ex,z0-nz-ez)])
    return out
def deux(l): return [q for p in l for q in (p,mir(p))]
SC=[(-300,1400),(300,1400),(300,1850),(-300,1850)]
# 1 Chevron : crâne ovoïde lisse, mâchoire dessinée, masque d'une pièce aux coins doux
TETE=[(1529,48,-72,2),(1537,55,-80,20),(1553,61.5,-88,42),(1577,69,-94,64),(1606,75,-97,80),(1640,77,-97,90)]+[(1672+84*q,76*e,2-96*e,2+90*e) for q in(0,.33,.58,.77,.9,.97,.995) for e in[math.sqrt(1-q*q)]]
TETE=[(1640+7+(z-1640)*.94,w*.94,-3+(a+3)*.94,-3+(b+3)*.94) for z,w,a,b in TETE]
S['t1']=[[z,0,(a+b)/2 if z<1610 else -5,w,(b-a)/2 if z<1610 else -5-a,(b-a)/2 if z<1610 else b+5]+[.4,.4,.3,.5,0,.42*max(0,min(1,(1650-z)/90))] for z,w,a,b in TETE]
PASSE=['  // Passage du cou','  sketch cou_p on xy(97 mm) { o = ellipse(97 mm, 106 mm, center: [0, -13 mm]) }','  passe_cou = cut(cou_p, depth: 70 mm)']
# grande visière bombée du menton au sommet, coque rouge qui l'encadre par une arête, panneau latéral détouré
EAR[:],_ear=PASSE,EAR[:]
_poly=poly; DOUX={}
def poly(p,dx=0,dz=0):
    return _poly(p,dx,dz)[:-1]+f', corner: {DOUX[id(p)]})' if id(p) in DOUX else _poly(p,dx,dz)
genre=V.get('tete','grande')
VUE,_c={'grande':([(-300,1553),(-62,1553),(-32,1666),(130,1762),(130,1900),(-300,1900)],'[0, 16 mm, 110 mm, 0, 0, 0]'),
 'face':([(-300,1555),(-62,1555),(-34,1640),(-40,1722),(-300,1728)],'[0, 16 mm, 90 mm, 26 mm, 0]'),
 'bandeau':([(-300,1600),(-46,1604),(12,1634),(4,1690),(-300,1694)],'[0, 40 mm, 18 mm, 18 mm, 0]')}['grande' if genre in('crete','casque') else genre]; DOUX[id(VUE)]=_c
FLANC=[(0,1590),(5,1678),(56,1690),(70,1640),(42,1582)]
if genre=='bandeau': FLANC=[(24,1590),(22,1652),(34,1686),(60,1684),(70,1640),(46,1588)]
DOUX[id(FLANC)]='9 mm' if genre=='bandeau' else '14 mm'
def retrait(n,p,j): return [f'  sketch {n}_p on yz {{ o = offset({poly(p,J["neck"][1],hx)}, {j} mm) }}',f'  {n} = cut({n}_p)']
LISSE[0]=True
part('t1_peau','Visière, peau noire',body('volume',S['t1'],J['neck'],'Crâne noir commun à toutes les plaques')+hollow(S['t1'],J['neck'],top=False)+EAR+[BASE],SKIN)
pcs=[('t1_peau',0),('t1_visiere',0),('t1_crane',0)]
if genre=='casque':
    def ovale_face(zb,zh,wh,wb,n=3.1,m=20):
        zc,hz=(zb+zh)/2,(zh-zb)/2; o=[]
        for i in range(m):
            a=2*math.pi*(i+.5)/m; c,q=math.cos(a),math.sin(a); v=math.copysign(abs(q)**(2/n),q)
            o.append((((wh+wb)/2+(wh-wb)/2*v)*math.copysign(abs(c)**(2/n),c),zc+hz*v))
        return o
    OV=ovale_face(1556,1713,70,38); AVC=[(-19,1690),(19,1690),(28,1712),(28,1760),(-28,1760),(-28,1712)]; _p2=poly
    def poly(p,dx=0,dz=0): return _poly(p,dx,dz).replace('polygon','spline',1)+' - '+_poly(AVC,dx,dz)[:-1]+', corner: 5 mm)' if p is OV else _p2(p,dx,dz)
    plaque('t1_visiere','Visière','t1','neck','x',OV,AV,5,color=GLS,gz=5,why='Visière')
    plaque('t1_crane','Casque','t1','neck','x',None,None,6,color=RED,gz=5,extra=trou([OV],2)+retrait('logement',FLANC,2.4)+EAR,why='Casque')
else:
    plaque('t1_visiere','Visière','t1','neck','x',None,VUE,5,color=GLS,gz=5,why='Visière bombée')
    plaque('t1_crane','Coque de tête','t1','neck','x',None,None,7,color=RED,gz=6,extra=retrait('ouverture',VUE,1.8)+retrait('logement',FLANC,2.4)+EAR,why='Coque qui encadre la visière')
plaque('t1_flanc','Panneau latéral','t1','neck','x',[(25,1400),(300,1400),(300,1850),(25,1850)],FLANC,6 if genre=='casque' else 7,color=V.get('flanc',RED),gz=6,why='Panneau amovible, jour tout autour'); pcs.append(('t1_flanc',1))
if genre=='crete': plaque('t1_crete','Bande de crâne','t1','neck','x',[(-8,1400),(8,1400),(13,1900),(-13,1900)],[(-300,1668),(-40,1668),(60,1727),(60,1900),(-300,1900)],9,color=ACC,gz=8.5,base=5.7,why='Bande posée sur la visière'); pcs.append(('t1_crete',0))
LISSE[0]=False; T[1]=('Visière',pcs)
poly=_poly; EAR[:]=_ear
# 2 Faucon : bec, yeux très inclinés, bas du visage noir, facettes
oe=[(10,1612),(56,1638),(60,1651),(48,1648),(12,1625)]
tete(2,'Faucon',False,[
 ('sourcil',GOLD,8,sym([(0,1588),(9,1628),(46,1652),(67,1657),(70,1690),(38,1680),(0,1704)]),[],0),
 ('joue',GOLD,5,[(13,1606),(62,1634),(66,1600),(46,1552),(30,1546),(24,1580)],bande([(44,1622),(36,1574)]),1),
 ('menton',RED,8,sym([(0,1556),(20,1544),(26,1512),(0,1512)]),[],0),
 ('yeux',ICE,2.5,oe,[],1)],extra_crane=deux([oe]),
 top=[('crete',DARK,[(0,1716),(9,1730),(12,1850),(-12,1850),(-9,1730)],None,13,12,6,0)])
# 3 Sentinelle : masque en deux moitiés, fente horizontale unique
oe=sym([(0,1622),(56,1631),(57,1637),(0,1628)])
tete(3,'Sentinelle',False,[
 ('front',GOLD,6,sym([(0,1642),(66,1652),(66,1688),(46,1716),(14,1722),(0,1704)]),bande([(0,1700),(0,1646)],2),0),
 ('demi_masque',GOLD,6,[(2.2,1534),(26,1530),(52,1552),(67,1590),(67,1622),(2.2,1612)],bande([(18,1592),(18,1552)],3.4)+bande([(30,1594),(30,1558)],3.4)+bande([(42,1596),(42,1566)],3.4),1),
 ('regard',ICE,2.5,oe,[],0)],extra_crane=[oe,sym([(0,1534),(4,1534),(4,1700),(0,1700)])])
# 4 Nocturne : crâne noir mat, masque rouge, liserés dorés
oe=[(16,1618),(52,1639),(57,1650),(44,1644),(18,1628)]
tete(4,'Nocturne',True,[
 ('masque',RED,5,sym([(0,1668),(13,1700),(44,1722),(66,1690),(66,1630),(56,1580),(36,1549),(0,1534)]),deux([oe]+bande([(65,1622),(46,1606),(34,1550)]))+deux(bande([(9,1572),(9,1548)],2.6)+bande([(18,1576),(18,1554)],2.6)),0),
 ('yeux',ICE,2,oe,[],1)],cr='#2a2d33',
 top=[('chevron_a',GOLD,sym([(0,1682),(14,1716),(9,1720),(0,1698)]),AV,9.5,0,6.4,0),('chevron_b',GOLD,sym([(0,1702),(9,1724),(4,1728),(0,1716)]),AV,9.5,0,6.4,0)])
# ---- socles et assemblage
def chiffre(n):
    part(f'socle_{n}',f'Socle {n}',['  // Petit socle numéroté','  sketch p on xy(-60 mm) { o = rect(150 mm, 150 mm, corner: 14 mm) }','  plaque = extrude(p, 30 mm)','  sketch q on xy(-31 mm) { o = circle(d: 70 mm) }','  colonne = extrude(q, 12 mm)',f'  sketch t on plaque.front {{ o = text("{n}", height: 22 mm, at: [0, -56 mm], align: center) }}','  numero = cut(t, depth: 2 mm)',BASE,fr('cou',(0,0,11))],'#3a332c')
A=[];jn[0]=0;u=A.append
u('partdown 3');u('assembly "Asimov2, choix de la tête" {')
order=[0,1,2,3,4]
for i,k in enumerate(order):
    chiffre(k); use(f's{k}',f'socle_{k}')
    if i: u(f'  joint p{k} = fixed(s0.place{k}, s{k}.base, same_way: true)')
    use(f'cou_{k}','cou'); fix(f's{k}.cou',f'cou_{k}.base')
    def pz(n,fn,m=0): use(n,fn,bool(m)); fix(f'cou_{k}.base',n+('.miroir' if m else '.base'))
    if k==0:
        for fn in('casque','visiere','pl_crete','pl_menton','regard'): pz('h0_'+fn,fn)
        for v in(): pass
        for s,m in(('g',0),('d',1)):
            for fn in('pl_machoire','pl_tempe'): pz(f'h0_{fn}_{s}',fn,m); [ (use(f'h0_{fn}_{s}_{v}','vis_m3'),fix(f'h0_{fn}_{s}.{v}',f'h0_{fn}_{s}_{v}.base')) for v in PLQ[fn]]
            use(f'ail_{s}','aileron',bool(m)); fix(f'h0_casque.aileron_{s}',f'ail_{s}.'+('miroir' if m else 'base'))
            use(f'or0_{s}','oreille'); fix(f'h0_casque.oreille_{s}',f'or0_{s}.base')
    else:
        for fn,sy in T[k][1]:
            pz(fn+'_',fn)
            if sy: pz(fn+'_d',fn,1)
        for s,x in(() if k==1 else (('g',1),('d',-1))):
            use(f'or{k}_{s}','oreille',s=='d'); fix(f't{k}_peau_.oreille_{s}',f'or{k}_{s}.'+('base'))
u('}')
open(R+'main.asm.txt','w').write('\n'.join(A)+'\n')
def addfr(fn,l):
    p=R+fn+'.part.txt';t=open(p).read();i=t.rindex('}');open(p,'w').write(t[:i]+'\n'.join(l)+'\n}\n')
addfr('socle_0',[fr(f'place{k}',(240*i,0,0)) for i,k in enumerate(order) if i])
for k in T: addfr(f't{k}_peau',[fr('oreille_g',(78 if k==1 else 82,-2,152)),fr('oreille_d',(-78 if k==1 else -82,-2,152))])
txt=open(R+'main.asm.txt').read()
for g in glob.glob(R+'*.part.txt'):
    if f'"{os.path.basename(g)[:-9]}.part"' not in txt: os.remove(g)
# ---- montage sur le corps complet, pour essai : tetes.py SORTIE CORPS DOSSIER_ESSAIS
if len(sys.argv)>3:
    import shutil,re as _r
    for k in T:
        d=f'{sys.argv[3]}/corps{k}/'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(sys.argv[2],d)
        for g in glob.glob(d+'*.tab.txt')+glob.glob(d+'*mesh*')+glob.glob(d+'change.json'): os.remove(g)
        for g in glob.glob(f'{R}t{k}_*.part.txt'): shutil.copy(g,d)
        L=[l for l in open(d+'main.asm.txt').read().split('\n') if not _r.search(r'casque_|visiere_|pl_crete|pl_menton|regard|pl_machoire|pl_tempe|aileron|oreille',l)]
        A=[];u=A.append; jn[0]=5000
        for fn,sy in T[k][1]:
            use(fn+'_',fn); fix('cou.base',fn+'_.base')
            if sy: use(fn+'_d',fn,True); fix('cou.base',fn+'_d.miroir')
        for s in ('' if k==1 else 'gd'): use(f'or_{s}','oreille',s=='d'); fix(f't{k}_peau_.oreille_{s}',f'or_{s}.base')
        i=next(i for i,l in enumerate(L) if l.strip().startswith('pose repos')); L[i:i]=A
        open(d+'main.asm.txt','w').write('\n'.join(L))
