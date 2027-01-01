import re,math,json,os,glob
R='/tmp/modele/project/'
for g in glob.glob(R+'*.part.txt'): os.remove(g)
f=lambda v:('%.2f'%v).rstrip('0').rstrip('.') if abs(v)>.004 else '0'
P=lambda *a:'['+', '.join(f(v)+(' mm' if abs(v)>.004 else '') for v in a)+']'
RED='#b3121b';BLK='#24262b';GLS='#0a0b0e';ALU='#2b2d32';MOT='#3a3d44'
def shp(s):
    """demi-contour droit normalisé, de l'avant vers l'arrière : a largeur du plan avant, b hauteur de l'arête avant, c arête arrière, d plan arrière, r arête centrale"""
    a,b,c,d,r=s[6:11] if len(s)>6 else (.45,.45,.3,.55,0)
    h=([(0,-r)] if r else [])+[(a,-1),(1,-b),(1,c),(d,1)]
    return h
def pts(s,g=0):
    z,cx,cy,hw,hf,hb=s[:6]; h=shp(s)
    full=h+[(-x,y) for x,y in reversed(h) if abs(x)>1e-6]
    return [(cx+x*(hw-g),cy+y*((hf if y<0 else hb)-g)) for x,y in full]
def oval(s,o,g=0): return 'polygon(['+', '.join(P(x-o[0],y-o[1]) for x,y in pts(s,g))+'])'
def interp(secs,z):
    if z<=secs[0][0]: a,b=secs[0],secs[1]
    elif z>=secs[-1][0]: a,b=secs[-2],secs[-1]
    else: a,b=next((a,b) for a,b in zip(secs,secs[1:]) if a[0]<=z<=b[0])
    t=(z-a[0])/(b[0]-a[0]); return [z]+[p+(q-p)*t for p,q in zip(a[1:],b[1:])]
def chain(name,sk,cutting=False):
    """un loft entre deux contours donne des plans tendus ; leur suite garde les arêtes vives"""
    return [f'  {name}_{i} = '+(f'cut(loft: [{a}, {b}])' if cutting else f'loft([{a}, {b}])') for i,(a,b) in enumerate(zip(sk,sk[1:]))]
def body(name,secs,o,why,grow=0):
    L=[f'  // {why}']
    for i,s in enumerate(secs): L.append(f'  sketch {name}_s{i} on xy({f(s[0]-o[2])} mm) {{ o = {oval(s,o,-grow)} }}')
    return L+chain(name,[f'{name}_s{i}' for i in range(len(secs))])
CR=[0]
def hollow(secs,o,wall=3,top=True,bottom=True,name='creux'):
    out=[]
    for i,s in enumerate(secs):
        a=secs[max(i-1,0)];b=secs[min(i+1,len(secs)-1)]
        sl=max(max(abs(q[k]-p[k])/(q[0]-p[0]) for k in(3,4,5)) for p,q in ((a,s),(s,b)) if q[0]>p[0]); out.append((list(s),min(1.12*wall*math.sqrt(1+sl*sl),wall*2.2)))
    if not top: out=[(s,g) for s,g in out if s[0]<secs[-1][0]-wall*2 and min(s[3:6])-g>10]
    if not bottom: out=[(s,g) for s,g in out if s[0]>secs[0][0]+wall*2]
    ext=[(s,g,s[0]) for s,g in out]
    if bottom: s,g,z=ext[0]; ext[0]=(s,g,z-1)
    if top: s,g,z=ext[-1]; ext[-1]=(s,g,z+1)
    L=['  // Vide intérieur : paroi régulière, place pour le moteur et les câbles']; sk=[]
    for i,(s,g,z) in enumerate(ext): L.append(f'  sketch {name}_s{i} on xy({f(z-o[2])} mm) {{ o = {oval(s,o,g)} }}'); sk.append(f'{name}_s{i}')
    CR[0]=[e[2]-o[2] for e in ext]
    return L+chain(name,sk,True)
def moins(secs,o,g):
    return ['  // Épouse la pièce noire derrière, avec un petit jeu']+[f'  sketch m{i} on xy({f(q[0]-o[2])} mm) {{ o = {oval(q,o,-g)} }}' for i,q in enumerate(secs)]+chain('appui',[f'm{i}' for i in range(len(secs))],True)
def part(fn,title,lines,color,mat='PETG',made='print(walls: 3, infill: 15)',alt='  or made by print(process: "SLS"), material "PA12"'):
    if made=='bought': alt=''
    open(R+fn+'.part.txt','w').write('\n'.join(['partdown 3',f'part "{title}" {{',f'  material "{mat}"' if '//' not in mat else '  material "'+mat.replace(' //',''),f'  color "{color}"',('  bought' if made=='bought' else f'  made by {made}'),alt,'']+lines+['}','']))
fr=lambda n,p,z=(0,0,1),x=(1,0,0):f'  frame {n} = place(origin: {P(*p)}, z: [{z[0]}, {z[1]}, {z[2]}], x: [{x[0]}, {x[1]}, {x[2]}])'
BASE=fr('base',(0,0,0))
J=dict(hip=(125,0,920),knee=(125,0,490),ankle=(125,2,108),waist=(0,0,1045),sh=(208,0,1400),el=(214,0,1120),wr=(214,-2,892),neck=(0,4,1470),pel=(0,0,920))
def F(rows,*sh):
    """ajoute la forme du contour ; sh peut varier du premier au dernier contour"""
    n=len(rows)-1; A,B=sh[0],sh[-1]
    return [list(r[:6])+(list(r[6]) if len(r)>6 else [p+(q-p)*i/n for p,q in zip(A,B)]) for i,r in enumerate(rows)]
S=dict(
 thigh=F([[530,125,0,58,60,60],[765,131,-6,80,97,92],[880,127,0,62,64,67]],(.7,.2,.2,.7,0),(.28,.6,.35,.45,0)),
 shin=F([[128,125,5,50,42,47],[335,125,6,68,64,96],[441,125,0,54,56,57]],(.28,.6,.2,.62,0),(.66,.2,.2,.4,0)),
 upper=F([[1168,214,0,44,47,47],[1220,214,0,57,63,60],[1318,214,0,48,52,52]],(.7,.25,.3,.65,0),(.32,.55,.45,.45,0)),
 fore=F([[905,214,-2,39,40,40],[1040,215,-3,59,60,70],[1080,214,0,43,46,48]],(.7,.25,.3,.62,0),(.32,.55,.25,.35,0)),
 pauldron=F([[1322,215,0,52,58,58],[1368,221,0,67,80,80],[1444,214,0,62,71,71],[1474,208,0,34,42,42]],(.62,.45,.45,.62,0),(.45,.62,.62,.45,0)),
 chest=F([[1225,0,-8,100,80,78],[1338,0,-7,147,130,110],[1412,0,2,148,102,105],[1476,0,8,66,57,60]],(.22,.4,.45,.6,1.08),(.7,.3,.25,.5,1.03)),
 abdo=F([[1050,0,0,82,68,66],[1105,0,-3,77,66,63],[1222,0,-6,94,78,71]],(.5,.4,.35,.6,0)),
 belt=F([[991,0,8,111,74,96],[1012,0,7,119,82,101],[1040,0,4,100,74,84]],(.5,.35,.4,.6,0)),
 helmet=F([[1518,0,-19,45,64,62],[1560,0,-13,68,86,78],[1668,0,-6,82,99,103],[1728,0,-3,63,72,85],[1752,0,2,34,38,46]],(.3,.5,.3,.6,1.06),(.55,.4,.4,.5,1.02)),
)
def surf(key,z,ax,sg,off):
    p=pts(interp(S[key],z)); u,v=(1,0) if ax=='x' else (0,1); hit=[]
    for m,n in zip(p,p[1:]+p[:1]):
        if (m[u]-off)*(n[u]-off)<=0 and m[u]!=n[u]: hit.append(m[v]+(n[v]-m[v])*(off-m[u])/(n[u]-m[u]))
    return max(hit) if sg>0 else min(hit)
VIS={}
def screw(key,jo,n,ax,sg,plate,off,z):
    """boss from chassis plate (joint coords) to the shell, M4 through, sunk head"""
    o=J[jo]; k=0 if ax=='x' else 1; outer=surf(key,z,ax,sg,off)-o[k]; pl={'x':'yz','y':'xz'}[ax]; q=1 if ax=='x' else -1
    c=P((off-(o[1] if ax=='x' else o[0])),z-o[2]); a,b=sorted((q*plate,q*(outer-sg*2)))
    g=lambda nm,d,lo,hi,op:[f'  sketch {nm}_p on {pl}({f(lo)} mm) {{ o = circle(d: {d} mm, center: {c}) }}',f'  {nm} = extrude({nm}_p, {f(hi-lo)} mm)' if op else f'  {nm} = cut({nm}_p, from: {f(lo-hi)} mm, depth: {f(hi-lo)} mm)']
    L=[f'  // Plot de fixation : vis M4 vers le châssis']+g(n+'_plot',12,a,b,1)
    lo,hi=sorted((q*(plate-sg*1),q*(outer+sg*12))); L+=g(n+'_trou',4.5,lo,hi,0)
    lo,hi=sorted((q*(outer-sg*6),q*(outer+sg*12))); L+=g(n+'_tete',8.6,lo,hi,0)
    VIS.setdefault(jo,[]).append((n,ax,sg,plate,c,q,pl)); return L
def taraud(jo,only=None):
    L=[]
    for n,ax,sg,plate,c,q,pl in VIS.get(jo,[]):
        if only and not n.startswith(only): continue
        lo,hi=sorted((q*(plate-sg*7.5),q*(plate+sg*1))); L+=[f'  // Taraudage M4 (avant-trou 3,3 mm)',f'  sketch {n}_t on {pl}({f(lo)} mm) {{ o = circle(d: 3.3 mm, center: {c}) }}',f'  {n}_m4 = cut({n}_t, from: {f(lo-hi)} mm, depth: {f(hi-lo)} mm)']
    return L
def shell(fn,title,key,jo,why,extra=[],vis=[],cut=None,**k):
    L=body('volume',S[key],J[jo],why)+hollow(S[key],J[jo],**k)+extra
    for v in vis: L+=screw(key,jo,*v)
    if cut: L=['  param moitie: count = 0 in 0..1 "Moitié (0 ou 1)"']+L+['  // Coupe pour tenir sur un plateau de 256 mm',f'  coupe = split(by: {cut}, half: moitie)','  // Languette et rainure de collage','  languette = lip(coupe.floor, along: LIPS, width: 1.2 mm, height: [3 mm, 0][moitie])','  rainure = lip(coupe.floor, along: LIPS, width: 1.5 mm, height: [0, -3.4 mm][moitie])']
    if cut:
        zs=CR[0]; m=re.search(r'\((-?\d+)',cut)
        which=None if not m else next(f'creux_{i}' for i,(p,q) in enumerate(zip(zs,zs[1:])) if p<float(m[1])<q)
        L=[l.replace('LIPS',which) for l in L] if which else [x for l in L for x in ([l.replace('LIPS',f'creux_{i}').replace(' = ',f'_{i} = ',1) for i in range(0,len(zs)-1,2)] if 'LIPS' in l else [l])]
    part(fn,title,L+[BASE],RED)
shell('coque_cuisse','Coque de cuisse','thigh','hip','Volume à grands plans de la cuisse',vis=[('v1','x',1,50,0,825),('v2','x',-1,-50,0,825),('v3','x',1,50,0,620),('v4','x',-1,-50,0,620)],cut='xy(-213 mm)')
shell('coque_tibia','Coque de tibia','shin','knee','Volume à grands plans du mollet',vis=[('v1','x',1,41,4,400),('v2','x',-1,-41,4,400),('v3','x',1,41,4,170),('v4','x',-1,-41,4,170)],cut='xy(-205 mm)')
shell('coque_bras','Coque de bras','upper','sh','Volume à grands plans du bras',vis=[('bv1','y',1,41,213,1270),('bv2','y',-1,-41,213,1270)])
shell('coque_avant_bras','Coque d\'avant-bras','fore','el','Volume à grands plans de l\'avant-bras',vis=[('v1','x',1,33,0,1030)])
shell('coque_epaule','Coque d\'épaule','pauldron','sh','Dôme lisse de l\'épaule',top=False,extra=['  // Passage du moyeu d\'épaule','  sketch moyeu_plan on yz { o = circle(d: 54 mm) }','  passage = cut(moyeu_plan, depth: 120 mm)'],vis=[('pv1','y',1,41,213,1390),('pv2','y',-1,-41,213,1390)])
sx=[f'  // Passage des moteurs d\'épaule de chaque côté','  sketch bras_plan on yz { rond = circle(d: 100 mm, center: [0, 355 mm]) }','  passage_bras = cut(bras_plan)']
shell('coque_torse','Plastron et dos','chest','waist','Volume à grands plans du torse',extra=sx,vis=[('v1','y',1,76,50,1402),('v2','y',1,76,-50,1402)],cut='yz')
shell('coque_bassin','Ceinture de bassin','belt','pel','Volume à grands plans du bassin',vis=[('v1','y',1,61,40,1007),('v2','y',1,61,-40,1007)])
# codpiece
sec=F([[868,0,-62,18,15,14],[925,0,-58,44,28,22],[987,0,-52,70,34,26]],(.4,.1,.2,.8,1.25))
part('coque_avant_bassin','Plaque avant de bassin',body('volume',sec,J['pel'],'Plaque à grands plans qui descend entre les cuisses')+[BASE],RED)
# kneecap, abs plate
sec=F([[446,125,-60,24,9,5],[478,125,-60,39,21,5],[522,125,-60,28,10,5]],(.45,.1,.3,.95,0))
part('rotule','Rotule',body('volume',sec,J['knee'],'Plaque à grands plans devant le genou')+[BASE],RED)
sec=F([[1072,0,-60,26,16,12],[1140,0,-63,48,24,14],[1180,0,-68,40,17,14]],(.4,.1,.3,.9,1.2))
part('plaque_ventre','Plaque de ventre',body('volume',sec,J['waist'],'Plaque à grands plans sur l\'abdomen')+moins(S['abdo'],J['waist'],.4)+[BASE],RED)
# helmet & visor
vis='polygon([[-46 mm, 226 mm], [46 mm, 226 mm], [66 mm, 196 mm], [60 mm, 122 mm], [24 mm, 78 mm], [-24 mm, 78 mm], [-60 mm, 122 mm], [-66 mm, 196 mm]], corner: 3 mm)'
hz=J['neck']
part('casque','Casque',body('volume',S['helmet'],hz,'Volume à grands plans du casque')+hollow(S['helmet'],hz,top=False)+[
 '  // Ouverture de la visière',f'  sketch visiere_plan on xz {{ contour = {vis} }}','  ouverture = cut(visiere_plan, depth: -200 mm)' if 0 else '  ouverture = cut(visiere_plan, from: -140 mm, depth: 140 mm)','  // Logement des pastilles','  sketch pastille_plan on yz { o = circle(d: 50.6 mm, center: [-2 mm, 152 mm]) }','  logement = cut(pastille_plan)',BASE],RED)
part('visiere','Visière',body('volume',S['helmet'],hz,'Même galbe que le casque, 1 mm en retrait',grow=-1)+hollow([s[:3]+[v-1 for v in s[3:6]]+s[6:] for s in S['helmet']],hz,wall=2.5,top=False)+[
 '  // Ne garde que l\'avant, au contour de l\'ouverture moins un jeu',f'  sketch contour_plan on xz {{ contour = offset({vis}, -0.4 mm) }}','  contour_net = cut(contour_plan, outside: true)','  avant = cut(above: xz(-0.1 mm))' if 0 else '  sketch arriere_plan on xz { tout = rect(400 mm, 700 mm) }\n  arriere = cut(arriere_plan, depth: 300 mm)',BASE],GLS,mat='PETG')
# ---- black / structural parts
def cyl(n,ax,c,d,L,ch=2):
    pl={'x':('yz',c[0],f'{f(c[1])} mm, {f(c[2])} mm'),'y':('xz',-c[1],f'{f(c[0])} mm, {f(c[2])} mm'),'z':('xy',c[2],f'{f(c[0])} mm, {f(c[1])} mm')}[ax]
    return [f'  sketch {n}_p on {pl[0]}({f(pl[1])} mm) {{ o = circle(d: {f(d)} mm, center: [{pl[2]}]) }}',f'  {n} = extrude({n}_p, {f(L)} mm, both: true)']
def bar(n,ax,c,w,h,L,r=3):
    pl={'x':('yz',c[0],c[1],c[2]),'y':('xz',-c[1],c[0],c[2]),'z':('xy',c[2],c[0],c[1])}[ax]
    return [f'  sketch {n}_p on {pl[0]}({f(pl[1])} mm) {{ o = rect({f(w)} mm, {f(h)} mm, center: {P(pl[2],pl[3])}, corner: {r} mm) }}',f'  {n} = extrude({n}_p, {f(L)} mm, both: true)']
def motor(fn,ref,d,L,note=''):
    part(fn,f'Gabarit {ref}',([f'  // rough: {note}'] if note else [])+[f'  param d = {d} mm "Diamètre du moteur"',f'  param l = {L} mm "Longueur du moteur"',
     '  // Encombrement du futur moteur','  sketch corps_p on xy { o = circle(d: d) }','  corps = extrude(corps_p, l, both: true)','  arrondi = chamfer(edges(corps, circular), 2 mm)',
     '  // Flasque de sortie visible','  sketch gorge_p on corps.top { o = circle(d: d * 0.78) - circle(d: d * 0.7) }','  gorge = cut(gorge_p, depth: 1.5 mm)',
     '  // Passage de la vis de blocage M10','  axe = hole(corps.top, at: [0, 0], d: 10.4 mm)',
     f'  vis = hole(corps.top, at: ring(center: [0, 0], d: d * 0.56, count: 8), d: 4.2 mm, depth: 10 mm)',BASE],MOT)
motor('gabarit_a9025','moteur EC-A9025',106,87); motor('gabarit_a7225','moteur EC-A7225',88,81); motor('gabarit_a6416','moteur EC-A6416',88,67.5)
motor('gabarit_a43','moteur EC-A4315 / A4310',56,62,'dimensions du A4315 et du A4310 à confirmer avec le fournisseur')
def rel(k,p): o=J[k]; return tuple(a-b for a,b in zip(p,o))
def mf(n,k,p,ax): return fr(n,rel(k,p),{'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[ax],{'x':(0,1,0),'y':(1,0,0),'z':(1,0,0)}[ax])
T='  // Tube aluminium carré 30 x 30, provisoire tant que les moteurs manquent'
JO=dict(os_bassin='pel',os_cuisse='hip',os_tibia='knee',os_torse='waist',os_bras='sh',os_avant_bras='el')
def frame(fn,title,lines): part(fn,title,lines+taraud(JO[fn]),ALU,mat='6061-T6',made='saw then drill',alt='  or made by machine')
ax=(1,0,0);up=(0,0,1)
C=lambda c:c  # joint-local coordinates below
PL='  // Deux flasques latéraux : les moteurs se logent entre eux'
def box(n,x0,x1,y0,y1,z0,z1): return bar(n,'z',((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),x1-x0,y1-y0,z1-z0,r=min(3,(x1-x0)/3,(y1-y0)/3))
frame('os_bassin','Châssis de bassin',['  // Plaque haute, prolongée jusqu\'au mât du socle']+box('plaque',-75,75,-22,150,55,67)+box('queue',-30,30,140,205,55,67)+['  // Plaque arrière qui tient les moteurs de hanche']+box('dos',-165,165,54,61,-35,62)+box('dos_haut',-60,60,54,61,50,100)+
 [BASE,fr('hanche_g',(125,0,0),ax,up),fr('hanche_d',(-125,0,0),(-1,0,0),up),fr('taille',(0,0,125)),fr('mat',(0,185,55)),mf('roulis_g','pel',(58,106,920),'y'),mf('roulis_d','pel',(-58,106,920),'y'),mf('tangage_g','pel',(125,0,920),'x'),mf('tangage_d','pel',(-125,0,920),'x'),mf('lacet','pel',(0,0,1030),'z')])
frame('os_cuisse','Châssis de cuisse',[PL]+box('flasque_e',45,50,-24,24,-470,40)+box('flasque_i',-50,-45,-24,24,-470,40)+box('entretoise_h',-46,46,-20,20,-190,-172)+box('entretoise_b',-46,46,-20,20,-345,-327)+
 [BASE,fr('axe',(0,0,0),ax,up),fr('genou',(0,0,-430),ax,up),mf('lacet','hip',(125,0,805),'z'),mf('m_genou','hip',(125,0,490),'x')])
frame('os_tibia','Châssis de tibia',[PL]+box('flasque_e',35.5,41,-16,16,-396,-55)+box('flasque_i',-41,-35.5,-16,16,-396,-55)+box('entretoise_h',-37,37,-16,16,-68,-55)+box('entretoise_b',-37,37,-14,18,-318,-303)+
 [BASE,fr('axe',(0,0,0),ax,up),fr('cheville',(0,2,-382),ax,up),mf('cheville_a','knee',(125,12,372),'x'),mf('cheville_b','knee',(125,12,276),'x')])
frame('os_torse','Colonne et épaules',['  // Colonne et barre d\'épaules en tube 30 x 30, derrière les moteurs']+box('pied',-40,40,-36,52,27,33)+box('colonne',-15,15,20,50,30,362)+box('barre',-66,66,46,76,340,370)+box('flasque_g',61,67,-30,74,315,395)+box('flasque_d',-67,-61,-30,74,315,395)+box('montant',-15,15,40,56,360,394)+box('tablette',-30,30,-30,56,386,394)+
 [BASE,fr('axe',(0,0,0)),fr('cou',(0,4,425)),fr('ep_g',(208,0,355),(.99619,0,.08716),(-.08716,0,.99619)),fr('ep_d',(-208,0,355),(-.99619,0,.08716),(.08716,0,.99619)),mf('tang_g','waist',(103,0,1400),'x'),mf('tang_d','waist',(-103,0,1400),'x')])
frame('os_bras','Châssis de bras',['  // Moyeu fixé à la sortie du moteur d\'épaule']+cyl('moyeu','x',(-56,0,0),44,20)+box('dos_moyeu',-49,-44.5,-38,38,-20,20)+[PL]+box('flasque_a',-46,22,-41,-35,-20,20)+box('flasque_r',-46,22,35,41,-20,20)+box('jambe_a',-12,22,-41,-35,-160,10)+box('jambe_r',-12,22,35,41,-160,10)+box('entretoise',-12,22,-40,40,-160,-150)+box('tube',-6,18,-12,12,-238,-152)+box('fourche',-31,43,-14,14,-246,-236)+box('joue_e',38,43,-16,16,-300,-238)+box('joue_i',-31,-26,-16,16,-300,-238)+
 [BASE,fr('axe',(0,0,0),ax,up),fr('coude',(6,0,-280),ax,up),mf('roulis','sh',(208,0,1400),'y'),mf('lacet','sh',(214,0,1290),'z'),mf('m_coude','sh',(214,0,1120),'x')])
frame('os_avant_bras','Châssis d\'avant-bras',['  // Rail entre le coude et le poignet, à côté du moteur de poignet']+box('tete',-14,34,-9,9,-60,-29)+box('rail',28.5,33,-9,9,-200,-30)+box('pied',-12,33,-9,9,-222,-190)+[BASE,fr('axe',(0,0,0),ax,up),fr('main',(0,-2,-228)),mf('poignet','el',(214,0,962),'z')])
# black skins
part('ventre','Gaine de ventre',body('volume',S['abdo'],J['waist'],'Gaine noire entre le torse et le bassin')+hollow(S['abdo'],J['waist'])+
 ['  // Nervures horizontales']+[l for i,z in enumerate((30,55,80,105,130)) for l in (f'  sketch r{i}_p on xy({z} mm) {{ o = circle(d: 300 mm) - offset({oval(interp(S["abdo"],1045+z),J["waist"])}, -1.4 mm) }}',f'  r{i} = cut(r{i}_p, depth: 5 mm)')]+[BASE],BLK)
neck=[[1440,0,8,46,44,44],[1475,0,3,41,40,40],[1505,0,-4,38,37,38],[1532,0,-9,37,37,38]]
part('cou','Gaine de cou',body('volume',neck,J['neck'],'Cou noir')+['  // Nervures du cou']+[l for i,z in enumerate((-8,8,24)) for l in (f'  sketch r{i}_p on xy({z} mm) {{ o = circle(d: 200 mm) - offset({oval(interp(neck,1470+z),J["neck"])}, -2 mm) }}',f'  r{i} = cut(r{i}_p, depth: 5 mm)')]+[fr('axe',(0,0,0)),BASE],BLK)
part('oreille','Pastille de casque',cyl('disque','x',(0,0,0),50,14)+['  bord = chamfer(edges(disque, circular), 2.5 mm)','  sketch creux_p on disque.right { o = circle(d: 30 mm) }','  creux = cut(creux_p, depth: 2 mm)',BASE],BLK)
# foot
foot=F([[9,125,-38,46,124,97],[32,125,-36,47,120,95],[62,125,-20,42,78,76],[87,125,0,33,42,45]],(.6,.62,.6,.65,0))
part('pied','Coque de pied',body('volume',foot,J['ankle'],'Volume à grands plans du pied')+cyl('dégagement'.replace('é','e'),'x',(0,0,0),1,1)[:0]+[BASE,fr('axe',(0,0,0),ax,up)],RED)
sole=F([[0,125,-38,47,124,98],[9,125,-38,48,126,99]],(.6,.62,.6,.65,0))
part('semelle','Semelle',['  // Semelle souple antidérapante',f'  sketch plan on xy(-108 mm) {{ o = {oval(sole[1],J["ankle"])} }}','  semelle = extrude(plan, 9 mm)',BASE],BLK,mat='TPU')
part('rot_cheville','Rotule de cheville',cyl('corps','x',(0,0,0),34,68)+cyl('cou','z',(0,0,-13.6),46,14)+[BASE],BLK)
# hand: palm + 4 fingers + thumb, slightly curled, printed fixed
def limb(n,pts,d): return [f'  {n} = tube(along: [{", ".join(P(*p) for p in pts)}], d: {d} mm, bend: {d*.7:.1f} mm)']
pl=[[-98,0,-6,17,36,34],[-70,0,-6,18,42,38],[-40,0,-3,17,36,34],[-14,0,0,18,24,24],[6,0,0,20,22,22]]
hand=body('paume',[[z,*r] for z,*r in pl],(0,0,0),'Paume lisse')
for i,(y,L) in enumerate([(-34,66),(-12,76),(10,72),(30,58)]):
    hand+=limb(f'doigt{i}',[(0,y,-88),(1,y,-98-L*.36),(-6,y,-98-L*.72),(-20,y,-98-L)],15)
hand+=limb('pouce',[(0,-28,-40),(-6,-54,-62),(-12,-60,-92)],16)
part('main_fixe','Main fixe à cinq doigts',hand+[BASE],BLK)
part('dos_main','Plaque de main',body('volume',[[-86,21,-4,5,26,24],[-60,22,-4,6,32,28],[-30,21,-2,5,24,22]],(0,0,0),'Plaque rouge sur le dos de la main')+moins([[z,*q] for z,*q in pl[:4]],(0,0,0),.3)+[BASE],RED)
part('coque_hanche','Bouclier de hanche',['  // Plaque à six pans qui couvre le moteur de hanche','  sketch plan on yz(50.5 mm) { o = polygon([[-50 mm, 26 mm], [-20 mm, 58 mm], [34 mm, 58 mm], [58 mm, 14 mm], [34 mm, -36 mm], [-30 mm, -36 mm]]) }','  plaque = extrude(plan, 16 mm)','  biseau = chamfer(edges(plaque.top, plaque.sides), 9 mm)',BASE],RED)
# stand
part('socle','Socle',['  // Plaque large : le corps fixe ne doit pas tenir debout sans elle','  sketch p on xy { o = rect(620 mm, 600 mm, center: [0, 30 mm], corner: 60 mm) }','  plaque = extrude(p, 24 mm, down: true)',BASE,fr('mat',(0,185,0))],'#3a332c',mat='Birch plywood" (density: 680 kg/m3) //',made='cnc_router',alt='  or made by saw then drill')
part('mat','Mât du socle',['  // Tube acier 40 x 40 x 2','  sketch m on xy { o = rect(40 mm, 40 mm, corner: 3 mm) - rect(36 mm, 36 mm, corner: 1 mm) }','  tube = extrude(m, 975 mm)','  sketch pl on xy { o = rect(120 mm, 120 mm, corner: 8 mm) }','  platine = extrude(pl, 5 mm)','  vis = hole(platine.top, at: grid(center: [0, 0], count: [2, 2], step: [90 mm, 90 mm]), d: 9 mm)',BASE,fr('haut',(0,0,975))],BLK,mat='1018 steel',made='saw then weld',alt='  or made by laser then weld')
A=[];u=A.append
u('partdown 3');u('assembly "Asimov2, corps fixe 1,75 m" {')
parts=sorted(os.path.basename(p)[:-9] for p in glob.glob(R+'*.part.txt'))
def use(n,fn,mir=False,h=None): u(f'  use {n} = part("{fn}.part"'+(', mirror: yz' if mir else '')+(f', moitie: {h}' if h is not None else '')+')')
CUT=('coque_cuisse','coque_tibia','coque_torse')
jn=[0]
def fix(a,b): jn[0]+=1; u(f'  joint f{jn[0]} = fixed({a}, {b}, same_way: true)')
use('socle','socle');use('mat','mat');use('bassin','os_bassin');fix('socle.mat','mat.base');fix('mat.haut','bassin.mat')
u('  // Bassin')
for n in('coque_bassin','coque_avant_bassin'): use('c_'+n[6:],n);fix('bassin.base','c_'+n[6:]+'.base')
for n,fn in(('roulis_g','a9025'),('roulis_d','a9025'),('tangage_g','a9025'),('tangage_d','a9025'),('lacet','a7225')): use('m_'+n,'gabarit_'+fn);fix('bassin.'+n,f'm_{n}.base')
u('  // Torse et tête');use('torse','os_torse');u('  joint taille = revolute(bassin.taille, torse.axe, same_way: true, limit: -60..60 deg, at: 0 deg)')
for h in(0,1): use(f't_coque_{h}','coque_torse',False,h);fix('torse.base',f't_coque_{h}.base')
for n in('ventre','plaque_ventre'): use('t_'+n,n);fix('torse.base',f't_{n}.base')
for n in('tang_g','tang_d'): use('m_'+n,'gabarit_a6416');fix('torse.'+n,f'm_{n}.base')
use('cou','cou');u('  joint tete = revolute(torse.cou, cou.axe, same_way: true, limit: -70..70 deg, at: 0 deg)')
for n in('casque','visiere'): use(n+'_',n);fix('cou.base',n+'_.base')
u('  frame rien = place(origin: [0, 0, 0], z: [0, 0, 1])') if 0 else None
for s,m in(('g',False),('d',True)):
    u(f'  // Côté {"gauche" if s=="g" else "droit"}'); q=-1 if m else 1; rg=lambda a,b:f'{min(a*q,b*q)}..{max(a*q,b*q)} deg'
    for n,fn in(('cuisse','os_cuisse'),('tibia','os_tibia'),('pied','pied'),('bras','os_bras'),('avbras','os_avant_bras')): use(f'{n}_{s}',fn,m)
    u(f'  joint hanche_{s} = revolute(bassin.hanche_{s}, cuisse_{s}.axe, same_way: true, limit: {rg(-80,0)}, at: 0 deg)')
    u(f'  joint genou_{s} = revolute(cuisse_{s}.genou, tibia_{s}.axe, same_way: true, limit: {rg(0,72)}, at: 0 deg)')
    u(f'  joint cheville_{s} = revolute(tibia_{s}.cheville, pied_{s}.axe, same_way: true, limit: {rg(-20,20)}, at: 0 deg)')
    u(f'  joint epaule_{s} = revolute(torse.ep_{s}, bras_{s}.axe, same_way: true, limit: {rg(-150,50)}, at: {-6*q} deg)')
    u(f'  joint coude_{s} = revolute(bras_{s}.coude, avbras_{s}.axe, same_way: true, limit: {rg(-85,0)}, at: {-20*q} deg)')
    for host,ps in(('cuisse',['coque_cuisse','coque_hanche']),('tibia',['coque_tibia','rotule']),('pied',['semelle','rot_cheville']),('bras',['coque_epaule','coque_bras']),('avbras',['coque_avant_bras'])):
        for n in ps:
            for h in ((0,1) if n in CUT else (None,)): v=f'{n}_{s}'+('' if h is None else f'_{h}'); use(v,n,m,h);fix(f'{host}_{s}.base',v+'.base')
    for n in('main','dos_main'): use(f'{n}_{s}',{'main':'main_fixe'}.get(n,n),m);fix(f'avbras_{s}.main',f'{n}_{s}.base')
    for host,mo in(('cuisse',[('lacet','a7225'),('m_genou','a9025')]),('tibia',[('cheville_a','a6416'),('cheville_b','a6416')]),('bras',[('roulis','a6416'),('lacet','a43'),('m_coude','a43')]),('avbras',[('poignet','a43')])):
        for n,fn in mo: v=f'm_{host}_{n}_{s}';use(v,'gabarit_'+fn,m);fix(f'{host}_{s}.{n}',v+'.base')
use('oreille_g','oreille');use('oreille_d','oreille',True)
u('  joint o1 = fixed(casque_.oreille_g, oreille_g.base, same_way: true)');u('  joint o2 = fixed(casque_.oreille_d, oreille_d.base, same_way: true)')
u('  pose repos = [epaule_g: -6 deg, epaule_d: 6 deg, coude_g: -20 deg, coude_d: 20 deg]')
u('  pose marche = [hanche_g: -28 deg, genou_g: 34 deg, hanche_d: 5 deg, genou_d: -10 deg, epaule_g: 25 deg, epaule_d: 35 deg, coude_g: -45 deg, coude_d: 60 deg]')
u('}')
open(R+'main.asm.txt','w').write('\n'.join(A)+'\n')
p=R+'casque.part.txt';t=open(p).read();i=t.rindex('}');open(p,'w').write(t[:i]+fr('oreille_g',(80,-2,152))+'\n'+fr('oreille_d',(-80,-2,152),(0,0,1),(1,0,0))+'\n}\n')
