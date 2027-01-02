from lib import *
b=lambda w,s,y:B(w,s,y); F=B
bk=lambda X,Y:(abs(X-432)*.912/.869, 1250-(1800-.912*Y)/.869)   # vue de dos -> (w,y) bas
# ---------- cuisse
S='cuisse'
R=[(58,160,232,1078,1160),(130,134,248,1044,1204),(215,92,257,1018,1231),(270,82,255,1012,1250),(330,75,251,1018,1263),(400,94,240,1042,1257),(444,106,230,1068,1246),(480,117,222,1100,1232)]
Q=[(-1,-.45),(-1,.25),(-.52,.9),(.02,1),(.6,.72),(1,.12),(.96,-.5),(.45,-.95),(-.45,-.98)]
C=shell(F,R,5,Q)
front=[(204,284),(222,336),(232,500),(140,500),(150,420),(172,312)]
lat=[(1098,66),(1142,76),(1152,118),(1090,246),(1056,188),(1062,108)]
hole_b=[(164,322),(140,346),(133,520),(207,520),(189,427)]
S1=C-cutF(F,front,0,300)-cutS(F,lat,150,400)-cutF(F,hole_b,-400,40)
# ouverture supérieure intérieure (hanche)
S1-=cutF(F,[(150,40),(116,190),(66,246),(40,246),(40,40)],-400,400)
# rainures de panneaux
S1-=cutS(F,ligne([(1086,240),(1108,300),(1148,386),(1172,394),(1186,368),(1196,130)],3.2),165,400)
S1-=cutF(F,ligne([(150,150),(118,330),(150,480)],3.2),0,300)
S1-=cutF(F,ligne([bk(268,900),bk(268,1190)],3.5),-400,-20)
leaf=[(225,208),(215,214),(192,270),(198,284),(213,258)]
S1-=cutF(F,leaf,0,400,1.5)-hull([b(0,1100,0),b(0,1100,500),b(120,1100,0),b(120,1100,500),b(0,1300,0),b(0,1300,500),b(120,1300,0),b(120,1300,500)])
sm=[(226,84),(208,88),(207,106),(218,122),(226,108)]; S1-=cutF(F,sm,0,400)
for i,p in enumerate(sorted([x for x in S1.decompose() if x.volume()>300],key=lambda m:-m.volume())): add(S,'coque%d'%i,'S',p,1.5,True)
inn=lo(F,R,Q,5.5)-lo(F,R,Q,11); 
fd=lo(F,R,Q,3)-lo(F,R,Q,11)
add(S,'facade','D',(fd^cutF(F,front,0,300,-2.5))-cutF(F,ligne([(196,300),(178,372),(186,480)],4),0,300),1.4,True)
dl=fd^cutS(F,lat,150,400,-3); sl=ligne([(1080,150),(1100,96)],7); sl2=ligne([(1104,212),(1130,150)],6)
add(S,'losange','D',dl-cutS(F,sl2,150,400),1.4,True); add(S,'fil_losange','G',(lo(F,R,Q,5)-lo(F,R,Q,9))^cutS(F,ligne([(1105,210),(1129,152)],4),150,400),.4,True)
add(S,'boulon_l','M',cyl(b(232,1120,103),b(249,1120,103),9)-cyl(b(244,1120,103),b(256,1120,103),5),0,True)
add(S,'fil_cuisse','G',(lo(F,R,Q,1.5)-lo(F,R,Q,8))^cutF(F,leaf,0,400,-.5),.5,True)
add(S,'fil_hanche','G',(lo(F,R,Q,3)-lo(F,R,Q,8))^cutF(F,[(224,90),(212,92),(212,104),(218,114),(224,105)],0,400),.4,True)
add(S,'coeur','K',lo(F,[(60,164,228,1084,1154),(76,158,232,1078,1162),(130,142,240,1058,1192),(215,104,248,1032,1217),(270,95,245,1026,1236),(330,89,241,1032,1249),(400,108,230,1056,1243),(444,120,219,1082,1232),(462,126,212,1094,1224)],Q,2),2,True); CR[S]=lo(F,[(60,164,228,1084,1154),(76,158,232,1078,1162),(130,142,240,1058,1192),(215,104,248,1032,1217),(270,95,245,1026,1236),(330,89,241,1032,1249),(400,108,230,1056,1243),(444,120,219,1082,1232),(462,126,212,1094,1224)],Q,7)
# racine de cuisse : grand anneau noir
ax=b(168,1112,118)
K,M,G=disque(H(150,1200,1052),(1,0,0),58,20)
add(S,'moyeu','K',K,0,True); add(S,'moyeu_m','M',M,0,True)
add(S,'arc','D',tour(H(156,1200,1052),H(196,1200,1052),[(0,70),(3,73),(26,73),(29,70)],48)-tour(H(140,1200,1052),H(220,1200,1052),[(0,59),(90,59)],48),1,True)
# chape du genou
add(S,'chape','K',hull([b(150,1110,440),b(218,1110,440),b(150,1210,440),b(218,1210,440),b(158,1100,540),b(220,1100,540),b(158,1172,540),b(220,1172,540)]),2,True)
add(S,'pont','D',hull([b(168,1205,436),b(208,1205,436),b(172,1222,470),b(204,1222,470),b(172,1200,498),b(204,1200,498),b(168,1180,436),b(208,1180,436)]),1.8,True)
add(S,'genou_ar','D',hull([b(158,1098,526),b(218,1098,526),b(154,1085,545),b(222,1085,545),b(154,1085,563),b(222,1085,563),b(160,1098,582),b(216,1098,582),b(160,1130,522),b(216,1130,522),b(160,1130,586),b(216,1130,586)]),2.2,True)
add(S,'genou_arm','M',hull([b(174,1083.5,542),b(202,1083.5,542),b(174,1083.5,566),b(202,1083.5,566),b(174,1095,542),b(202,1095,542),b(174,1095,566),b(202,1095,566)]),.8,True)
add(S,'pont_ar','D',hull([b(166,1112,430),b(206,1112,430),b(170,1096,480),b(204,1096,480),b(172,1100,512),b(202,1100,512),b(170,1130,500),b(204,1130,500)]),1.8,True)
for w in(146,226): add(S,'verin%d'%w,'K',cyl(b(w,1150,430),b(w-(4 if w<200 else -2),1146,512),6),0,True)
g=b(188,1135,554)
add(S,'genou_axe','K',cyl(b(140,1135,554),b(236,1135,554),45),0,True)
for sg,w in((-1,142),(1,234)):
    K,M,G=disque(b(w,1135,554),(sg,0,0),50,25); n='e' if sg>0 else 'i'
    add(S,'genou_'+n,'K',K,0,True); add(S,'genou_m'+n,'M',M+tour(A(b(w,1135,554))+A((sg*6,0,0)),A(b(w,1135,554))+A((sg*12,0,0)),[(0,50.6),(1,51.5),(5,51.5),(6,50.6)],48)-tour(b(w-40,1135,554),b(w+40,1135,554),[(0,49.5),(70,49.5)],48)+M,0,True); add(S,'genou_g'+n,'G',G,0,True)
# ---------- tibia
HI=lambda e:lo(F,R,Q,e)   # volume libre dans la cuisse
_RQ=(R,Q); HI=(lambda R,Q:(lambda e:lo(F,R,Q,e)))(*_RQ)
S='tibia'
rot=b(162,1220,497)
v=[b(164,1226,494),b(212,1226,494),b(170,1258,514),b(206,1258,514),b(146,1236,552),b(230,1236,552),b(172,1262,574),b(204,1262,574),b(180,1200,692),b(196,1200,692),b(150,1206,610),b(226,1206,610)]
add(S,'rotule','S',plate(v,[(0,1,3,2),(2,3,7,6),(6,7,9,8),(0,2,6,4),(1,5,7,3),(4,6,8,10),(5,11,9,7)],6,b(188,1170,570)),1.6,True)
add(S,'rotule_int','K',hull([b(166,1212,512),b(210,1212,512),b(160,1216,552),b(216,1216,552),b(180,1190,676),b(196,1190,676),b(166,1192,600),b(210,1192,600)]),2,True)
R=[(612,120,254,1050,1170),(655,113,280,1012,1176),(725,117,314,1012,1176),(782,130,316,1012,1174),(850,154,311,1016,1170),(920,182,307,1034,1162),(990,203,297,1058,1157),(1042,205,302,1074,1159),(1092,230,286,1090,1138)]
MS=lambda l:[(1094+(a-1086)*.73,b_) for a,b_ in l]
Q=[(-1,-.35),(-1,.42),(-.7,.9),(-.1,1),(.55,.94),(.98,.56),(1,-.1),(.7,-.8),(.1,-1),(-.6,-.85)]
C=shell(F,R,5,Q)
fr=[(112,585),(148,632),(200,722),(204,762),(184,800),(212,905),(238,986),(284,986),(284,870),(252,800),(248,745),(258,640),(262,585)]
fr=[(148,600),(196,718),(205,755),(186,792),(214,905),(236,984),(288,984),(276,900),(256,790),(248,745),(254,640),(262,600)]
w1=MS([(1102,668),(1124,644),(1132,690),(1118,760),(1096,800),(1070,748),(1072,696)])
w2=MS([(1100,806),(1146,756),(1160,800),(1144,900),(1146,966),(1082,892),(1062,832)])
ar=[(960,820),(1003,820),(1062,832),(1060,826),(1000,812),(960,812)]
talon=[(950,935),(1044,938),(1062,968),(1086,1060),(1086,1110),(950,1110)]
S1=C-cutF(F,fr,0,400)-cutS(F,w1)-cutS(F,w2)-cutS(F,MS([(900,808),(1008,808),(1062,826),(1062,836),(1006,818),(900,818)]))-cutS(F,talon)
# échancrures avant et cheville
S1-=cutF(F,[(204,1052),(230,1042),(280,1042),(300,1052),(300,1110),(204,1110)],-20,400)
S1-=cutS(F,ligne([(1140,655),(1140,752)],4)); 
pan_=[bk(232,1360),bk(300,1360),bk(300,1480),bk(280,1500),bk(238,1500),bk(218,1470)]; S1-=cutF(F,pan_,-400,-30)
add(S,'panneau_ar','D',(lo(F,R,Q,1.6)-lo(F,R,Q,6))^cutF(F,pan_,-400,-30,-1.6),1.2,True)
S1-=cutF(F,[bk(232,1580),bk(265,1570),bk(262,1740),bk(218,1740)],-400,-30)
for i,p in enumerate(sorted([x for x in S1.decompose() if x.volume()>300],key=lambda m:-m.volume())): add(S,'coque%d'%i,'S',p,1.5,True)
fd=lo(F,R,Q,3)-lo(F,R,Q,7.5); fd2=lo(F,R,Q,4.5)-lo(F,R,Q,8.5)
gA=ligne([(262,800),(274,905)],7); gB=ligne([(196,797),(224,915)],8)
strip=fd^cutF(F,fr,0,400,-3)
bz=cutF(F,ligne([(257,770),(278,930)],17),0,400)+cutF(F,ligne([(191,776),(229,935)],18),0,400)
add(S,'arete','D',(strip-bz)-cutF(F,[(212,735),(240,735),(240,741),(212,741)],0,400),1.4,True)
add(S,'fil_tibia','G',(lo(F,R,Q,1.5)-lo(F,R,Q,5.5))^(cutF(F,gA,0,400)+cutF(F,gB,0,400)),.5,True)
add(S,'fenetre','K',(lo(F,R,Q,5.4)-lo(F,R,Q,9))^cutS(F,w1,grow=4),1,True)
add(S,'cote','D',(fd2^cutS(F,w2,grow=-4))-cutF(F,fr,0,400,2),1.3,True)
add(S,'fil_cote','G',(lo(F,R,Q,2.5)-lo(F,R,Q,6))^cutS(F,ligne(MS([(1147,800),(1132,905)]),5),200,400),.4,True)
add(S,'coeur','K',lo(F,[(628,146,236,1074,1156),(660,134,262,1029,1162),(725,136,296,1027,1162),(782,148,298,1027,1160),(850,174,290,1031,1156),(920,204,284,1048,1147),(990,222,278,1071,1141),(1050,230,282,1080,1142),(1085,236,280,1094,1130)],Q),2,True); CR[S]=lo(F,[(628,146,236,1074,1156),(660,134,262,1029,1162),(725,136,296,1027,1162),(782,148,298,1027,1160),(850,174,290,1031,1156),(920,204,284,1048,1147),(990,222,278,1071,1141),(1050,230,282,1080,1142),(1085,236,280,1094,1130)],Q,5)
add(S,'dos_tibia','D',hull([b(170,1070,596),b(206,1070,596),b(166,1056,640),b(212,1056,640),b(180,1040,690),b(210,1040,690),b(176,1100,600),b(204,1100,600),b(176,1100,680),b(204,1100,680)]),1.8,True)
add(S,'chape_t','K',hull([b(150,1090,600),b(228,1090,600),b(150,1180,604),b(228,1180,604),b(158,1100,640),b(236,1100,640),b(158,1180,690),b(240,1180,690)]),2,True)
add(S,'mollet_ar','D',hull([b(216,1012,862),b(250,1012,862),b(226,1036,960),b(262,1036,960),b(238,1058,1020),b(268,1058,1020),b(216,1034,862),b(250,1034,862),b(238,1082,1020),b(268,1082,1020)]),1.6,True)
for w in(222,284): add(S,'tendon%d'%w,'M',cyl(b(w-4,1062,930),b(w,1066,1060),4),0,True)
# cheville : deux disques et un garde-talon en U
for sg,w in((-1,228),(1,290)):
    K,M,G=disque(b(w,1062,1103),(sg,0,0),27,22); n='e' if sg>0 else 'i'
    add(S,'chev_'+n,'K',K,0,True); add(S,'chev_m'+n,'M',M,0,True); add(S,'chev_g'+n,'G',G,0,True)
ug=lambda e,t:[(225+e,1086-t,1034-t),(293-e,1086-t,1034-t),(231+e,1024+e,1030-t),(287-e,1024+e,1030-t),(229+e,1066-t,1066+t),(289-e,1066-t,1066+t),(234+e,1016+e,1062+t),(284-e,1016+e,1062+t),(238+e,1028+e,1084+t),(280-e,1028+e,1084+t),(229+e,1060,1072+t),(289-e,1060,1072+t)]
add(S,'garde_ar','D',hull([b(*q) for q in ug(0,0)])-hull([b(*q) for q in ug(5.2,0)]+[b(w,1140,y) for w in(232,286) for y in(1000,1120)]+[b(w,1030,y) for w in(240,278) for y in(1000,1120)]),1.6,True)

# ---------- alignement : genou et cheville sous l'axe de hanche (x=152)
KX,KZ,CZ=.869*188,604.8,127.7; DX=152-KX; AXO,AYO=.869*259,.869*(1062-1107); YC=10.
def penche(m,dx,dy): # cisaillement linéaire : 0 au genou, (dx,dy) à la cheville
    k=1/(KZ-CZ); return m.transform(np.array([[1,0,-dx*k,DX+dx*k*KZ],[0,1,-dy*k,dy*k*KZ],[0,0,1,0]],float))
SX=152-DX-AXO; SY=YC-AYO
for q in P:
    s,n=q['seg'],q['nom']
    if s=='cuisse' and (n[:5]=='genou' or n in('chape','pont','pont_ar') or n[:5]=='verin'): q['m']=q['m'].translate((DX,0,0))
    if s=='tibia':
        if n[:6]=='rotule': q['m']=q['m'].translate((DX,-28,13))
        elif n[:5]=='chev_' or n[:5]=='garde': q['m']=q['m'].translate((152-AXO,SY,0))
        elif n[:6]=='tendon_': q['m']=penche(q['m'],SX,SY)
        else: q['m']=penche(q['m'],SX,0).translate((0,14,0))
CR['tibia']=penche(CR['tibia'],SX,0).translate((0,14,0))

rt=[q['m'] for q in P if q['nom']=='rotule'][0].hull()
for q in P:
    if q['seg']=='cuisse' and q['nom'] in('pont','chape'): q['m']=q['m']-Manifold.batch_boolean([rt.translate((i,j,k)) for i in(-3,3) for j in(-3,3) for k in(-3,3)],m3.OpType.Add).hull()
# ---------- calotte de hanche : coupe sphérique, la calotte suit le tangage, la cuisse le reste
HC=(152,18,930)
def boule(r,n=96): return Manifold.sphere(r,n).translate(HC)
haut=cs([(-400,-400),(400,-400),(400,400),(-400,400)]).extrude(600).translate((0,0,930))
plus=[]
for q in P:
    if q['seg']!='cuisse' or q['nom'] not in('coque0','coque1','facade','losange','fil_losange','boulon_l','fil_cuisse','fil_hanche','coeur'): continue
    m=q['m']
    if q['nom']=='coeur': m=m-CR['cuisse']
    a=m^(boule(99)+haut); b=(m-boule(101.5))-haut.translate((0,0,-2))
    a=Manifold.compose([x for x in a.decompose() if x.volume()>80]) if a.volume()>80 else None
    b=Manifold.compose([x for x in b.decompose() if x.volume()>80]) if b.volume()>80 else None
    if a and b: plus.append({**q,'seg':'hanche','m':a}); q['m']=b
    elif a: q['seg']='hanche'
P+=plus

# ---------- nettoyage : pièces parasites retirées, découpes franches
SUP=('genou_ar','genou_arm','pont_ar','chape','dos_tibia','chape_t','tendon222','tendon284')
P[:]=[q for q in P if not(q['seg'] in('cuisse','tibia') and q['nom'] in SUP)]
GC=(152,24.3,604.8)
# dessus du mollet : arc net autour du genou, puis plan incliné à l'arrière (passage de la cuisse, genou plié)
arcg=cyl((0,24.3,604.8),(300,24.3,604.8),55.5,ch=.01); t_=math.radians(35)
plan=hull([(x,24.3-a*math.cos(t_)+c*math.sin(t_),604.8-a*math.sin(t_)-c*math.cos(t_)) for x in(0,300) for a,c in((0,0),(300,0),(300,-300),(0,-300))])
TI=penche(lo(F,[(560,)+R[0][1:]]+R,Q,6.6),SX,0).translate((0,14,0))   # volume libre dans la jambe
for q in P:
    if q['seg']=='tibia' and q['nom'] in('coque0','coque1','coque2','coque3','arete','cote','fenetre','coeur','fil_tibia','fil_cote'): q['m']=q['m']-arcg-plan
# calotte de hanche : fenêtre nette balayée par le moteur de rotation (axe avant-arrière)
sec_=lambda y0,y1,am,r=150:hull([(152,y,930) for y in(y0,y1)]+[(152+r*math.sin(a),y,930-r*math.cos(a)) for y in(y0,y1) for a in np.radians(np.linspace(-am,am,25))])
def mr(a,dr=0): # moteur de rotation incliné de a autour de l'axe de roulis
    a=math.radians(a); R_=np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]]); o=A((152,18,930))
    return [tuple(o+R_@A((45.5*math.cos(t),45.5*math.sin(t),z))) for z in(-77.5,-150) for t in np.linspace(0,2*math.pi,96,endpoint=False)]
fen=sec_(-30,64.5,75.5)
fenk=sec_(-36,70,76); fen.num_tri(); fenk.num_tri(); import rend as _r
for q in P: q['m'].num_tri(); q['m']=_r.neuf(q['m'])
for q in P:
    if q['seg']=='cuisse' and q['nom']=='coeur': q['m']=q['m']-hull([(x,y,z) for x in(40,260) for y in(-36,70) for z in(792,1000)])
    if q['seg']=='hanche' and q['nom']=='coeur': q['m']=q['m']-hull([(x,y,z) for x in(40,260) for y in(-200,200) for z in(700,914)])
    if q['seg']=='cuisse' and q['nom'][:5]=='coque': q['m']=q['m']-hull([(x,y,z) for x in(0,300) for y,z in((-120,600),(-120,746),(60,682),(60,600))]); q['m'].num_tri(); q['m']=_r.neuf(q['m'])
    if q['seg']=='cuisse' and q['nom']=='coeur': q['m']=q['m']-hull([(x,y,z) for x in(0,300) for y,z in((-120,600),(-120,756),(60,692),(60,600))]); q['m'].num_tri(); q['m']=_r.neuf(q['m'])
    if q['seg']=='cuisse' and q['nom']=='facade': q['m']=q['m']-hull([(x,y,z) for x in(0,300) for y,z in((-120,600),(-120,746),(24,694),(24,600))]); q['m'].num_tri(); q['m']=_r.neuf(q['m'])
    if q['seg']=='hanche' and q['cls'] in 'SDGK' and q['nom'] not in('moyeu','moyeu_m','arc'): 
        m=q['m']-(fenk if q['cls']=='K' else fen); m.num_tri(); m=_r.neuf(m); c=[x for x in m.decompose() if x.volume()>300]; q['m']=_r.neuf(Manifold.compose(c)) if c else q['m']
P[:]=[q for q in P if q['m'].volume()>1]
