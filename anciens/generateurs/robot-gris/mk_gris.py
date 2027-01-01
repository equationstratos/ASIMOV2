# construit gen_gris.py à partir de gen_v12.py : même structure, nouvel habillage
import re
t=open('/tmp/gen/gen_v12.py').read()
def r(a,b,n=1):
    global t
    assert a in t,a[:80]; t=t.replace(a,b,n)
r("RED=V.get('coque',RED)","RED='#92969e';SKIN='#1c1e22';BLK='#222429';ALU='#2b2d32';MOT='#34373d';STEEL='#c3c7cd';NOIR='#2c2f35';CYAN='#19d8ea'\nRED=V.get('coque',RED)")
# volumes
a=t.index(" thigh=F("); b=t.index(" helmet=F(")
t=t[:a]+""" thigh=F([[530,125,0,58,58,59],[640,129,-4,70,78,76],[775,132,-6,82,96,92],[880,127,0,62,66,69]],(.5,.4,.38,.6,1.1),(.3,.6,.35,.45,1.1)),
 shin=F([[128,125,5,47,42,43],[240,125,6,51,48,61],[352,125,8,58.5,56,78],[441,125,0,53.5,53,56]],(.42,.56,.25,.6,1.08),(.5,.4,.3,.5,1.06)),
 upper=F([[1168,214,0,44,46,46],[1222,214,0,52,55,54],[1318,214,0,47,50,50]],(.55,.3,.3,.55,1.08),(.4,.5,.45,.45,1.08)),
 fore=F([[905,214,-2,39,40,40],[1036,215,-3,58,60,68],[1080,214,0,43,46,48]],(.5,.35,.3,.5,1.08),(.35,.5,.25,.4,1.08)),
 pauldron=F([[1322,212,0,51,54,54],[1404,212,0,63,63,63],[1446,207,0,51,56,56],[1468,200,0,28,32,32]],(.5,.6,.6,.5,0),(.5,.62,.62,.5,0)),
 chest=F([[1225,0,-4,78,62,70],[1300,0,-5,124,88,96],[1392,0,-2,150,104,108],[1432,0,5,140,88,96],[1476,0,8,70,57,60]],(.3,.35,.45,.55,1.12),(.5,.3,.3,.5,1.04)),
 abdo=F([[1050,0,0,64,54,67],[1140,0,-2,60,52,65],[1240,0,-4,69,53,60]],(.4,.4,.45,.5,1.1)),
 belt=F([[991,0,8,108,72,94],[1016,0,7,120,82,100],[1062,0,4,112,82,92]],(.35,.4,.4,.5,1.08)),
"""+t[b:]
r("S['foot']=biseau(F([[9,125,-38,46,124,97],[32,125,-36,47,120,95],[62,125,-20,42,78,76],[87,125,0,33,42,45]],(.6,.62,.6,.65,0)))",
  "S['foot']=biseau(F([[14,125,-38,46,132,97],[34,125,-36,47,128,95],[64,125,-18,42,76,76],[87,125,0,33,42,45]],(.42,.62,.6,.6,1.03)))")
r("S['rot']=biseau(F([[444,125,-60,22,9,5],[482,125,-60,40,20,5],[526,125,-60,27,10,5]],(.45,.1,.3,.95,0)))",
  "S['rot']=biseau(F([[384,125,-62,13,9,12],[440,125,-62,31,18,12],[492,125,-61,37,21,6],[526,125,-60,25,11,5]],(.4,.1,.3,.95,1.2)))")
# plaques : du genou au pied
a=t.index("plaque('pl_genou'"); b=t.index("c=128\ndef moitie"); c=t.index("plaque('pl_cuisse_haut'"); d=t.index("# --- casque\n"); e=t.index("# --- pied\n"); g=t.index("shell('coque_cuisse'")
new=r'''
AVF=[(-300,0),(-10,0),(-10,1900),(-300,1900)];ARR=[(300,0),(10,0),(10,1900),(300,1900)]
sy=lambda h:h+[(-x,z) for x,z in reversed(h) if x]
mi=lambda h,c:[(2*c-x,z) for x,z in reversed(h)]
def pl(host,n,titre,key,jo,coque,g,front=None,side=None,c=RED,base=0,**k):
    plaque(n,titre,key,jo,coque,front,side,g,color=c,base=base,**k); PIECES.setdefault(host,[]).append(n)
def fil(host,n,titre,key,jo,coque,base,front=None,side=None,h=1.5): pl(host,n,titre,key,jo,coque,base+h,front,side,CYAN,base)
PIECES={}
# --- cuisse : grande coque extérieure, plaque intérieure, joint en diagonale
K=('thigh','hip','coque_cuisse')
pl('cuisse','pl_cuisse_ext','Coque de cuisse extérieure',*K,9,[(96,858),(300,866),(300,592),(176,560),(160,560),(146,650),(124,722),(86,776)],ar=1.4,vis=[('y',-1,150,836),('y',1,150,836),('y',-1,170,600)])
pl('cuisse','pl_cuisse_int','Plaque de cuisse intérieure',*K,6,[(76,770),(114,717),(136,648),(150,556),(126,544),(-50,570),(-50,800),(60,792)],ar=1.2,vis=[('y',-1,104,600),('y',1,104,600)])
pl('cuisse','ins_cuisse','Insert de cuisse',*K,10.4,[(150,400),(400,400),(400,1000),(150,1000)],[(-26,846),(20,846),(30,800),(10,742),(-16,770)],NOIR,9)
fil('cuisse','fil_cuisse','Ligne lumineuse de cuisse',*K,9,[(134,778),(141,782),(159,704),(155,690),(149,706)],AVF)
fil('cuisse','fil_hanche','Témoin de hanche',*K,10.4,[(150,400),(400,400),(400,1000),(150,1000)],[(-7,832),(6,832),(8,816),(0,808),(-8,816)])
# --- tibia : deux coques de mollet, fente noire centrale à deux lignes, manchette
K=('shin','knee','coque_tibia')
EXT=[(158,432),(300,432),(300,236),(150,216),(136,238),(141,300),(156,372)]
pl('tibia','pl_mollet_ext','Coque de mollet extérieure',*K,8,EXT,ar=1.4,vis=[('y',-1,150,262),('y',1,150,262)])
pl('tibia','pl_mollet_int','Coque de mollet intérieure',*K,6,mi(EXT,125),ar=1.2,vis=[('y',-1,100,262),('y',1,100,262)])
pl('tibia','pl_manchette','Manchette de cheville',*K,5,[(25,134),(125,146),(225,134),(225,226),(147,207),(125,184),(103,207),(25,226)],ar=1.2,vis=[('y',-1,125,166)])
L=[(131.5,342),(136,346),(133,252),(129,244)]
fil('tibia','fil_tibia_a','Ligne lumineuse de tibia',*K,0,L,AVF,2.4); fil('tibia','fil_tibia_b','Ligne lumineuse de tibia',*K,0,mi(L,125),AVF,2.4)
pl('tibia','ins_mollet','Insert de mollet',*K,9.4,[(140,100),(400,100),(400,500),(140,500)],[(-12,404),(22,410),(30,350),(12,268),(-4,262),(-16,330)],NOIR,8)
fil('tibia','fil_mollet','Ligne lumineuse de mollet',*K,9.4,[(140,100),(400,100),(400,500),(140,500)],[(0,372),(5,374),(9,300),(5,284),(1,300)])
pl('tibia','pl_genou','Genouillère','rot','knee','rotule',6,None,[(-300,300),(-61,300),(-61,700),(-300,700)],ar=1.2)
# --- bras
K=('upper','sh','coque_bras')
pl('bras','pl_bras_ext','Coque de bras',*K,7,[(208,1178),(300,1188),(300,1304),(204,1304),(196,1290),(202,1230)],ar=1.2,vis=[('y',-1,226,1204),('y',1,226,1204)])
pl('bras','pl_bras_int','Plaque de bras intérieure',*K,5,[(196,1230),(190,1290),(120,1280),(120,1200),(201,1182)],c=NOIR,ar=1)
# --- avant-bras
K=('fore','el','coque_avant_bras')
pl('avbras','pl_avbras_ext','Coque d\'avant-bras','gant','el','coque_avant_bras',8,[(206,1000),(200,1066),(212,1090),(400,1112),(400,918),(222,908),(213,940)],[(-200,800),(200,800),(200,1062),(-26,1062),(-60,1050),(-200,1050)],base=1,ar=.3,vis=[('y',-1,226,930),('y',1,226,930)])
pl('avbras','pl_avbras_int','Plaque d\'avant-bras intérieure',*K,5,[(198,996),(192,1052),(120,1044),(120,930),(205,916),(206,938)],ar=1.2,vis=[('y',-1,196,934)])
pl('avbras','ins_avbras','Insert d\'avant-bras','gant','el','coque_avant_bras',9.4,[(226,800),(400,800),(400,1200),(226,1200)],[(-10,1050),(20,1054),(24,1000),(8,934),(-4,932),(-14,1000)],NOIR,8)
fil('avbras','fil_avbras','Ligne lumineuse d\'avant-bras','gant','el','coque_avant_bras',9.4,[(226,800),(400,800),(400,1200),(226,1200)],[(2,1030),(7,1032),(9,978),(5,960),(1,978)])
# --- épaule : deux coques grises, bande noire centrale
K=('pauldron','sh','coque_epaule'); ex=[(186,1200),(400,1200),(400,1600),(186,1600)]
pl('bras','pl_epaule_av','Épaulière avant',*K,8,ex,[(-130,1356),(-22,1330),(-15,1346),(-15,1420),(-24,1500),(-130,1500)],gz=6,ar=1.4,vis=[('y',-1,224,1384)])
pl('bras','pl_epaule_ar','Épaulière arrière',*K,8,ex,[(130,1356),(22,1330),(15,1346),(15,1420),(24,1500),(130,1500)],gz=6,ar=1.4,vis=[('y',1,224,1384)])
pl('bras','pl_epaule_mid','Bande d\'épaule',*K,5,ex,[(-12,1338),(12,1338),(12,1420),(19,1500),(-19,1500),(-12,1420)],c=NOIR,gz=4)
fil('bras','fil_epaule','Ligne lumineuse d\'épaule',*K,5,[(240,1200),(400,1200),(400,1600),(240,1600)],[(-3,1356),(3,1356),(3,1392),(-3,1392)])
# --- torse : grand plastron en V, flancs noirs, côtes, sternum noir
K=('chest','waist','coque_torse'); AT=[(-300,1100),(-34,1100),(-34,1600),(-300,1600)]; DT=[(300,1100),(40,1100),(40,1600),(300,1600)]
TORSE=[];PAIRES=[];PB=['  // Dégagement du moteur d\'épaule','  sketch bras_plan on yz { rond = circle(d: 100 mm, center: [0, 355 mm]) }','  passage_bras = cut(bras_plan)']
def tc(n,*a,**k): pl('torse_c',n,*a,**k)
def tp(n,*a,**k): pl('torse_p',n,*a,**k)
tc('pl_plastron','Plastron en V',*K,14,sy([(0,1296),(48,1326),(104,1384),(118,1418),(84,1444),(48,1452),(30,1436),(0,1428)]),AT,ar=1.6,vis=[('y',-1,s*92,1424) for s in(1,-1)])
tp('pl_flanc_haut','Flanc de torse',*K,8,[(56,1324),(112,1382),(126,1418),(147,1410),(147,1334),(112,1312),(84,1310)],AT,c=NOIR,ar=1.2,extra=PB)
fil('torse_p','fil_torse','Ligne lumineuse de torse',*K,8,[(98,1330),(106,1334),(130,1372),(128,1384),(122,1380),(98,1344)],AT)
tp('pl_cotes','Plaque des côtes',*K,8,[(78,1303),(112,1304),(150,1326),(150,1274),(108,1252),(88,1262),(70,1288)],AT,ar=1.2,vis=[('y',-1,96,1282)])
tc('pl_sternum','Sternum',*K,8,sy([(0,1232),(44,1238),(78,1256),(62,1286),(70,1302),(52,1318),(0,1286)]),AT,c=NOIR,ar=1.2)
tc('fil_sternum','Ligne lumineuse de sternum',*K,9.6,sy([(0,1254),(26,1262),(46,1288),(41,1291),(24,1269),(0,1261)]),AT,CYAN,8)
tp('sangle','Sangle d\'épaule',*K,9,[(56,1456),(96,1452),(110,1500),(50,1500)],c=NOIR,gz=9,ar=1)
tc('pl_dos','Plaque dorsale',*K,26,sy([(0,1270),(46,1284),(80,1330),(80,1398),(52,1440),(0,1448)]),DT,ar=4,vis=[('y',1,s*56,1400) for s in(1,-1)])
tp('pl_omoplate','Flanc dorsal',*K,9,[(87,1328),(56,1280),(84,1244),(116,1252),(147,1306),(147,1406),(112,1440),(62,1446),(87,1401)],DT,c=NOIR,ar=1.2,extra=PB)
fil('torse_p','fil_dos','Ligne lumineuse de dos',*K,9,[(78,1286),(90,1276),(112,1328),(112,1348),(104,1346)],DT)
for n in PIECES['torse_p']: pass
# --- bassin
K=('belt','pel','coque_bassin')
pl('bassin_p','pl_aile','Aile de bassin',*K,8,[(34,1012),(64,1002),(170,1030),(170,1080),(96,1066),(52,1044)],gz=0,ar=1.4,vis=[('y',-1,72,1026),('y',1,72,1026)])
pl('bassin_c','pl_boucle','Boucle de ceinture',*K,6,sy([(0,994),(26,1002),(42,1046),(26,1056),(0,1050)]),AVF,NOIR,ar=1)
fil('bassin_c','fil_boucle','Témoin de ceinture',*K,6,sy([(0,1014),(9,1020),(12,1032),(0,1028)]),AVF)
pl('bassin_c','pl_avant_bassin','Écusson de bassin','cod','pel','coque_avant_bassin',6,sy([(0,876),(20,890),(58,962),(50,980),(0,980)]),[(-300,800),(-60,800),(-60,1100),(-300,1100)],ar=1.4)
def coques(*a,**k): pass
'''
pied=r'''# --- pied
K=('foot','ankle','pied')
pl('pied','pl_dessus','Dessus de pied',*K,6,None,[(-190,16),(-60,16),(-30,40),(-14,84),(-60,110),(-190,110)],ar=1.2)
pl('pied','pl_talon','Talon',*K,6,None,[(-22,17),(200,17),(200,70),(28,64),(-4,48)],c=NOIR,ar=1)
pl('pied','ins_pied','Insert de pied',*K,7.4,[(112,0),(138,0),(134,110),(116,110)],[(-140,30),(-50,30),(-50,100),(-140,100)],NOIR,6)
for q,n in((0,'a'),(1,'b')): fil('pied','fil_pied_'+n,'Ligne lumineuse de pied',*K,6,[(125-90*q,0),(215-90*q,0),(215-90*q,110),(125-90*q,110)],[(6,26),(12,26),(28,52),(21,52)])
'''
head=t[d:e]
t=t[:a]+"MEMBRES={}\n"+new+"lim=AT;NV=()\n"+pied+t[g:]
r("if fn in('pl_pectoral',","if fn in PAIRS or fn in('pl_pectoral',")
r("AVANT={};PLQ={}","AVANT={};PLQ={};PAIRS=('pl_cotes','pl_aile','pl_omoplate')")
r("def cassees(fn): return","def cassees(fn): return ('profil',) if fn in('pl_epaule_av','pl_epaule_ar','pl_epaule_mid','t1_joue','pl_genou','pl_dessus','pl_talon','t1_dome') else ('face',) if 1 else")
# ligne de coupe des coques vissées
r("part('rotule','Rotule',body('volume',S['rot'],J['knee'],'Socle de la genouillère')+[BASE],SKIN)","part('rotule','Rotule',body('volume',S['rot'],J['knee'],'Socle de la genouillère')+moins(S['shin'],J['knee'],.4)+[BASE],SKIN)")
# casque remplacé par un gabarit de tête (tete_gris)
a=t.index("vis='polygon("); b=t.index("# ---- black / structural parts"); t=t[:a]+"hz=J['neck']\n"+t[b:]
a=t.index("part('aileron'"); b=t.index("# stand\n"); t=t[:a]+t[b:]
open('/tmp/gen/_g0.py','w').write(t)
t=open('/tmp/gen/_g0.py').read()
r("PIECES.setdefault(host,[]).append(n)","PIECES.setdefault(host,[]).append(n)",1)
r("    plaque(n,titre,key,jo,coque,front,side,g,color=c,base=base,**k);","""    zz=[z for q in(front,side) if q for x,z in q if 450*(key!='foot')<0 or 20<z<1890]; zf=[[z for x,z in q] for q in(front,side) if q]
    lo=max(min(q) for q in zf); hi=min(max(q) for q in zf)
    if not k.get('gz') and hi-lo>20: k['zone']=(lo-24,hi+24)
    plaque(n,titre,key,jo,coque,front,side,g,color=c,base=base,**k);""")
# tête
tete=r'''
# --- tête : crâne sombre à facettes, visière noire, joues grises relevées, filets lumineux
S['tete']=biseau(F([[1530,0,-34,33,66,40],[1562,0,-22,54,86,62],[1612,0,-9,68,95,86],[1668,0,-5,71,97,98],[1712,0,-2,62,84,92],[1744,0,4,38,48,58]],(.42,.3,.35,.5,1.05),(.34,.5,.4,.5,1.06)),10)
PASSE=['  // Passage du cou','  sketch cou_p on xy(97 mm) { o = ellipse(97 mm, 106 mm, center: [0, -13 mm]) }','  passe_cou = cut(cou_p, depth: 70 mm)']
part('t1_peau','Crâne',body('volume',S['tete'],hz,'Crâne noir à facettes')+hollow(S['tete'],hz,top=False)+PASSE+[BASE],SKIN)
K=('tete','neck','x')
VF=sy([(0,1556),(22,1560),(33,1590),(57,1700),(36,1726),(0,1730)])
pl('cou_c','t1_visiere','Visière',*K,5,VF,[(-300,1400),(-20,1400),(-20,1900),(-300,1900)],GLS,ar=.8)
pl('cou_c','t1_menton','Menton',*K,7,sy([(0,1534),(24,1536),(44,1562),(40,1582),(27,1553),(0,1549)]),[(-300,1400),(-36,1400),(-36,1900),(-300,1900)],ar=1)
fil('cou_p','fil_tete','Filet de visière',*K,2,[(37.5,1594),(42,1594),(65,1697),(60.5,1699)],[(-300,1400),(-22,1400),(-22,1900),(-300,1900)],4)
pl('cou_p','t1_joue','Joue',*K,8,[(46,1400),(300,1400),(300,1720),(70.5,1720),(69,1697),(45,1588)],[(-66,1590),(-62,1566),(-34,1556),(6,1574),(16,1592),(34,1596),(66,1640),(74,1690),(44,1706),(10,1692),(-24,1700),(-46,1684),(-60,1650)],ar=1.2,extra=['  // Passage de la pastille','  sketch past on yz { o = circle(d: 53 mm, center: [-2 mm, 152 mm]) }','  logement = cut(past)'])
pl('cou_c','t1_dome','Calotte',*K,6,None,[(-60,1734),(-30,1708),(8,1702),(44,1715),(78,1700),(200,1690),(200,1900),(-60,1900)],NOIR,gz=5,ar=1.2)
pl('cou_c','t1_nuque','Plaque de nuque',*K,6,sy([(0,1604),(30,1604),(52,1640),(50,1684),(0,1684)]),[(40,1400),(300,1400),(300,1900),(40,1900)],NOIR,ar=1)
part('aile_tete','Ailette de tête',['  // Ailette courte à pointe arrondie, dans le prolongement de la joue','  sketch p on yz { o = polygon([[-28 mm, 231.6 mm], [6 mm, 223.6 mm], [40 mm, 237.6 mm], [70 mm, 222.6 mm], [86 mm, 236.6 mm], [112 mm, 272.6 mm], [106 mm, 275.6 mm], [44 mm, 256.6 mm]], corner: 1.5 mm) }','  lame = extrude(p, 6 mm)','  bord = chamfer(edges(lame.end, lame.sides), 1.2 mm)',BASE,MIR],RED)
part('oreille','Pastille de tempe',cyl('disque','x',(0,0,0),50,14)+['  bord = chamfer(edges(disque, circular), 2.5 mm)','  sketch creux_p on disque.right { o = circle(d: 36 mm) - circle(d: 27 mm) }','  creux = cut(creux_p, depth: 2 mm)',BASE],MOT)
part('halo','Anneau lumineux',['  sketch p on yz { o = circle(d: 35 mm) - circle(d: 28 mm) }','  halo = extrude(p, 1.5 mm)',BASE,MIR],CYAN)
def anneau(n,D,d): part(n,'Anneau de joint',['  // Bague claire posée sur le disque du joint',f'  sketch p on xy {{ o = circle(d: {D} mm) - circle(d: {d} mm) }}','  bague = extrude(p, 5 mm)','  bord = chamfer(edges(bague.top, circular), 1.2 mm)',BASE],STEEL,mat='6061-T6',made='turn',alt='  or made by print')
anneau('anneau_genou',62,34);anneau('anneau_coude',42,22);anneau('anneau_hanche',36,18)
def crans(n):
    return [l for i,y in enumerate(n) for l in(f'  sketch cr{i} on xy(-109 mm) {{ o = rect(200 mm, 9 mm, center: [0, {y} mm]) }}',f'  cran{i} = cut(cr{i}, from: -6 mm, depth: 6 mm)')]
'''
r("motor('gabarit_a9025'",tete+"motor('gabarit_a9025'")
# l'ancienne pastille, l'ancienne plaque de phalange
i=t.index("part('oreille','Pastille de casque'"); j=t.index('\n',i); t=t[:i]+t[j+1:]
r("part('phalange','Plaque de phalange'","part('phalange','Plaque de phalange'")
i=t.index("part('phalange'"); j=t.index('\n',i); t=t[:i]+t[i:j].replace(",RED)",",NOIR)")+t[j:]
# semelle crantée, plus épaisse
r("sole=F([[0,125,-38,47,124,98],[9,125,-38,48,126,99]],(.6,.62,.6,.65,0))","sole=F([[0,125,-38,50,137,101],[14,125,-38,50,137,101]],(.46,.62,.6,.6,1.02))")
r("semelle = extrude(plan, 9 mm)',BASE]","semelle = extrude(plan, 14 mm)']+crans((-130,-96,-62,28,60))+[BASE]")
# bouclier de hanche : seconde couche noire
i=t.index("part('pl_hanche'"); j=t.index('\n',i); t=t[:i]+t[i:j].replace(",RED)",",NOIR)")+t[j:]
# assemblage
i=t.index("for n in('casque','visiere'): use"); j=t.index("u('  frame rien")
t=t[:i]+'''for n in PIECES['torse_c']: pose('torse',n+'_',n)
for n in['t1_peau']+PIECES['cou_c']: pose('cou',n+'_',n)
for n in PIECES['bassin_c']: pose('bassin',n+'_',n)
for s,m in(('g',False),('d',True)):
    for h,hh in(('torse','torse_p'),('cou','cou_p'),('bassin','bassin_p')):
        for n in PIECES[hh]: pose(h,f'{n}_{s}',n,m)
    use('oreille_'+s,'oreille',m);fix('t1_peau_.oreille_'+s,f'oreille_{s}.base');use('halo_'+s,'halo',m);fix('t1_peau_.halo_'+s,f'halo_{s}.base')
    use('aile_tete_'+s,'aile_tete',m);fix('t1_peau_.aile_'+s,f'aile_tete_{s}.'+('miroir' if m else 'base'))
'''+t[j:]
i=t.index("pose('bassin','pl_ceinture_'"); j=t.index("u('  // Torse et tête')"); t=t[:i]+t[j:]
i=t.index("    for host,ps in(('cuisse',MEMBRES["); j=t.index("        for n in ps: pose(f'{host}_{s}'",i); t=t[:i]+"    for host,ps in((h,PIECES[h]+(['pl_hanche'] if h=='cuisse' else [])) for h in('cuisse','tibia','bras','avbras','pied')):\n"+t[j:]
r("use(f'bague_{n}_{s}','bague')","use(f'bague_{n}_{s}',n.replace('disque','anneau'))")
i=t.index("part('bague'"); j=t.index('\n',i); t=t[:i]+t[j+1:]
i=t.index("use('oreille_g','oreille')"); j=t.index("u('  pose repos"); t=t[:i]+t[j:]
i=t.index("p=R+'casque.part.txt'"); t=t[:i]+'''p=R+'t1_peau.part.txt';t=open(p).read();i=t.rindex('}')
open(p,'w').write(t[:i]+'\\n'.join(fr(f'{n}_{s}',(q*x,y,z)) for n,x,y,z in(('oreille',78,-2,152),('halo',90.2,-2,152),('aile',72,0,0)) for s,q in(('g',1),('d',-1)))+'\\n}\\n')
txt=open(R+'main.asm.txt').read()
for g in glob.glob(R+'*.part.txt'):
    if f'"{os.path.basename(g)[:-9]}.part"' not in txt: os.remove(g)
'''
r("Asimov2, corps fixe 1,75 m","Asimov2 gris et cyan, corps fixe 1,75 m") if "Asimov2, corps fixe 1,75 m" in t else 0
r("R='/tmp/modele/project/'","import sys\nR=sys.argv[1]")
r('{rg(-74,0)}','{rg(-62,0)}');r('{rg(-85,0)}','{rg(-82,0)}')
open('/tmp/gen/gen_gris.py','w').write(t)
