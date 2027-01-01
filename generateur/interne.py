from lib import *
# ---- axes (repère auteur : x latéral, y avant, z haut)
AX=dict(hanche=(A((85.8,7.8,974)),A((1,0,0))),roulis_h=(A((152,18,930)),A((0,1,0))),rot_h=(A((152,18,842)),A((0,0,1))),
 genou=(A((152,24.3,604.8)),A((1,0,0))),cheville=(A((152,10,127.7)),A((1,0,0))),
 roulis_c=(A((152,10,116)),A((0,1,0))),
 epaule=(A(H(210,1165,470)),A((1,0,0))),roulis_e=(A((208.3,-19.5,1417)),A((0,1,0))))
E_=A(H(345,1162,752)); W0=A((295,33.5,1092.5)); W1=A((331,118,935))
u_=lambda v:v/np.linalg.norm(v)
AX['rot_b']=(A((208.3,-19.5,1417)),u_(E_-A((208.3,-19.5,1417)))); AX['coude']=(E_,A((1,0,0))); AX['poignet']=(W1,u_(W1-W0))
AX['taille']=(A(H(0,1220,838)),A((0,0,1))); AX['cou']=(A(H(0,1208,372)),A((0,0,1))); AX['tang_c']=(A(H(0,1222,195)),A((1,0,0)))
def mot(seg,nom,c,ax,D,L,mir=True,inv=False):
    """moteur : stator, gorge, flasque de sortie ; c = centre, ax = direction de la sortie"""
    ax=A(ax)*(-1 if inv else 1); c=A(c); a=c-ax*L/2; r=D/2
    add(seg,nom,'X',tour(a,a+ax*L,[(0,r*.86),(3,r-1),(4,r),(L*.62,r),(L*.62+.1,r-1.6),(L*.7,r-1.6),(L*.7+.1,r),(L-7,r),(L-6.9,r*.72),(L,r*.72)],48),0,mir)
bx=lambda x0,x1,y0,y1,z0,z1:hull([(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)])
def poutre(p,q,w,d): # section w(x) x d(y)
    return hull([(a[0]+i*w/2,a[1]+j*d/2,a[2]) for a in(p,q) for i in(-1,1) for j in(-1,1)])
PX=lambda x,z:x-163.37+152-61.7*(604.8-z)/477.1
def pen(m):
    k=1/477.1; dx,dy=-61.7,49.1; return m.transform(np.array([[1,0,-dx*k,-11.37+dx*k*604.8],[0,1,-dy*k,dy*k*604.8],[0,0,1,0]],float))
def internes():
    # BASSIN
    mot('bassin','m_hanche',(53,7.8,974),(1,0,0),106,72)
    mot('bassin','m_taille',(0,23.4,1096),(0,0,1),88,69,False)
    add('bassin','cadre','A',bx(-13,13,-30,60,926,1048)+bx(-62,62,-34,72,1050,1058),1)
    # HANCHE (suit le tangage) : moteur de roulis au centre de la calotte
    add('hanche','liaison','A',cyl((89.6,7.8,974),(112,7.8,974),23.4)+hull([(x,y,z) for x in(97.5,103.5) for y in(-18,34) for z in(950,992)])+hull([(x,y,z) for x in(97.5,196) for y in(-8,44) for z in(978,993)]),1,True)
    mot('hanche','m_roulis_a',(152,18,930),(0,1,0),106,72)
    # PIVOT (roulis) : étrier avant et arrière, moteur de rotation suspendu dessous
    add('pivot','plaque','A',hull([(152+a,y,z) for y in(54.6,61.6) for a,z in((-20,950),(20,950),(-24,938),(24,938),(-27,851),(27,851))])+hull([(152+a,y,z) for y in(-25.6,-18.6) for a,z in((-16,944),(16,944),(-20,930),(20,930),(-26,851),(26,851))])+bx(114,190,-25.6,61.6,850.6,857),1,True)
    mot('pivot','m_rotation',(152,18,815.6),(0,0,-1),88,69)
    # CUISSE
    ca=lambda x0,x1,y0,y1,X0,X1,Y0,Y1,z0,z1:hull([(x,y,z1) for x in(x0,x1) for y in(y0,y1)]+[(x,y,z0) for x in(X0,X1) for y in(Y0,Y1)])
    gen=lambda r,x0,x1:cyl((x0,24.3,604.8),(x1,24.3,604.8),r,ch=.01,n=72)
    add('cuisse','traverse','A',cyl((152,18,770.6),(152,18,780.6),40)+(ca(108,196,-16,52,112,184,-12,58,640,776)-ca(112.5,191.5,-11.5,47.5,116.5,179.5,-7.5,53.5,655,770))+(gen(51,120,184)^bx(100,200,-40,90,603,660))-gen(44.15,100,210),1,True)
    mot('cuisse','m_genou',(152,24.3,604.8),(1,0,0),88,69)
    # CROIX de cheville
    c=AX['cheville'][0]; r=AX['roulis_c']
    add('croix','axe_t','A',cyl(c-A((24,0,0)),c+A((24,0,0)),10)+hull([c+A((i,j,k)) for i in(-13.5,13.5) for j in(-14,14) for k in(10,-24)]),0,True)
    add('croix','axe_r','A',cyl(r[0]-r[1]*26,r[0]+r[1]*26,9),0,True)
    add('croix','noyau','K',tour(c+A((0,0,10)),c+A((0,0,16)),[(0,9),(6,6)]),0,True)
    # TIBIA
    dos=lambda e,z0,z1:ca(128+e,202-e,-66+e,-43-e,128+e,202-e,-66+e,-43-e,z0,z1)
    bas=lambda e,z0,z1:None
    c1=ca(128,202,-66,-43,126,186,-30,20,272,345)+ca(126,186,-30,20,128,176,-13,31,176,272.5)
    c2=ca(132,198,-62,-47,130,182,-26,16,272,345.5)+ca(130,182,-26,16,132,172,-9,27,190,272.5)
    br=Manifold()
    for x0,x1 in((190.5,199),(105,113.5)):
        br+=hull([(x,24.3+30*math.cos(a),604.8+30*math.sin(a)) for x in(x0,x1) for a in np.linspace(0,2*math.pi,24)]+[(x,y,540) for x in(x0,x1) for y in(-16,48)])
    br+=hull([(x,y,z) for x,z in((181,530),(199,530),(190.5,562),(199,562)) for y in(-16,48)]) if False else Manifold()
    for a_,b_ in((105,113.5),(190.5,199)):
        s_=1 if a_<150 else -1; i_=b_ if s_>0 else a_; br+=hull([(x,y,z) for x,z in((a_,541),(b_,541),(a_,566),(b_,566)) for y in(-22,54)]+[(x,y,z) for x,z in((i_+s_*9,541),(i_+s_*9,530)) for y in(-22,48)])
    br+=bx(105,199,-66,48,529,541)+(dos(0,344,535)-dos(4,345,530))+(c1-c2)
    for sg in(-1,1): br+=hull([(152+sg*x,10+16*math.cos(a),127.7+16*math.sin(a)) for x in(15.2,24) for a in np.linspace(0,2*math.pi,24)]+[(152+sg*x,y,180) for x in(15.2,24) for y in(-10,30)])
    add('tibia','berceau','A',br,1,True)
    n0=len(P)
    mot('tibia','m_cheville_a',(PX(182,478),6,478),(-1,0,0),88,67.5)
    mot('tibia','m_cheville_b',(PX(206,386),4,386),(1,0,0),88,67.5)
    n1=len(P)
    for n,x,yc,zc,xf in(('a',145,-10,478,208),('b',243,-14,386,232)):
        add('tibia','bielle_'+n,'M',hull([(x+i,yc+j,zc+k) for i in(-2.5,2.5) for j,k in((0,11),(0,-11),(33,6),(33,-6))])+cable([(x,yc+33,zc),(x+(xf-x)*(.55 if n=='a' else .75),(yc+33-6)/2+2,(zc+150)/2),(xf,-6,158)],4.5),0,True)
    for q in P[n1:]: q['m']=pen(q['m'])
    # PIED
    o=r[0]; y0=o[1]
    add('pied','semelle_a','A',sum([hull([(152+i,y0+sg*d,116+k) for d in(17,26) for i,k in((-13,11),(13,11),(-20,-52),(20,-52))]) for sg in(1,-1)],Manifold())+hull([(152+i,y,z) for i in(-28,28) for y,z in((y0-26,46),(y0-26,66),(y0+30,46),(y0+30,66),(y0+125,27),(y0+125,41))]),0,True)
    for n,x in(('a',135),('b',159)): add('pied','oreille_'+n,'A',cyl((x,43,118),(x,43,134),6)+hull([(x+i,43+j,k) for i in(-6,6) for j in(-6,6) for k in(56,118)]),0,True)
    # TORSE
    mot('torse','m_epaule',(138,-19.5,1427.9),(1,0,0),88,67.5)
    add('torse','colonne_a','A',cyl((0,23.4,1138),(0,23.4,1310),24)-cyl((0,23.4,1130),(0,23.4,1306),19)+bx(-86,86,-66,84,1308,1315),0)
    add('torse','flanc_a','A',bx(80,86,-66,60,1315.5,1444)+bx(84,103,-56,16,1392,1398),0,True)
    add('torse','plateau','A',bx(-79.4,79.4,-66,60,1438,1443),0)
    add('torse','batterie','B',bx(-75,75,-78,106,1317,1435),2.5)
    add('torse','calculateur','X',bx(-55,55,-102,-82,1336,1430),1)
    mot('torse','m_cou',(0,14,1473),(0,0,1),60,59,False)
    # COU / TETE
    t=AX['tang_c'][0]
    mot('cou','m_tete',t,(1,0,0),60,59.5,False)
    add('cou','mat','A',cyl((0,14,1503.5),(0,17,1600),16)+bx(-22,22,8,34,1596,1611),0)
    add('tete','support_t','A',hull([(x,t[1]+18*math.cos(a),t[2]+18*math.sin(a)) for x in(31,35) for a in np.linspace(0,2*math.pi,16)]+[(x,y,t[2]+44) for x in(31,35) for y in(6,44)]),0,True)
    # EPAULE
    re=AX['roulis_e'][0]
    add('epaule','liaison','A',cyl((172.5,-19.5,1427.9),(184,-19.5,1427.9),24),0,True)
    mot('epaule','m_roulis',re+A((0,5,0)),(0,1,0),56,69.5)
    b0,bd=AX['rot_b']; q=lambda t:b0+bd*t
    # DELTOIDE
    mot('delto','m_rotation',q(60+35),bd,56,69.5)
    add('delto','etrier_d','A',sum([hull([(re[0]+i,y,re[2]+k) for y in yy for i,k in((-17,14),(17,14),(-19,-10),(-12,-42),(34,-42),(22,-6))]) for yy in((21.2,29.5),(-60,-50.6))],Manifold())+hull([(re[0]+i,y,re[2]+k) for y in(-60,29.5) for i,k in((-10,-31.5),(32,-31.5),(-10,-42),(34,-42))]),0,True)
    add('delto','patte','A',hull([(re[0]+x,y,re[2]+z) for y in(-38,2) for x,z in((26,-40),(26,-36),(77,-31),(77,-27))]),0,True)
    add('delto','berceau_r','A',hull([(re[0]+i,y,re[2]-k) for y in(-50,20) for i,k in((-6,31),(28,31),(-6,36),(30,38))])+cyl(q(40),q(59.5),22),0,True)
    add('epaule','barre','A',bx(187,191.5,-95,39,1446.5,1453)+bx(187,240,35.5,38.8,1450,1462)+bx(187,240,-95,-91.5,1450,1462),0,True)
    # BRAS
    add('bras','tube','A',cyl(q(130.5),q(135),21)+cyl(q(135),q(188),17)-cyl(q(135.5),q(195),13.5),0,True)
    mot('bras','m_coude',E_+A((0,0,0)),(1,0,0),56,69.5)
    # AVANT-BRAS
    for x0 in(304,229): add('avbras','joue%d'%x0,'A',hull([(x,E_[1]+20*math.cos(a),E_[2]+20*math.sin(a)) for x in(x0,x0+4.5) for a in np.linspace(0,2*math.pi,14)]+[(x,y,1172) for x in(x0,x0+4.5) for y in(-34,-6)])+hull([(x,y,z) for x in(x0,x0+4.5) for y,z in((-34,1176),(-6,1176),(-34,1172),(-6,1172))]+[(x+(4 if x0>250 else 14),y,1138) for x in(x0,x0+4.5) for y in(-24,8)]),0,True)
    w=AX['poignet'][1]
    mot('avbras','m_poignet',W0,w,60,59.5)
    add('avbras','cadre','A',hull([(x,y,z) for x in(245,312) for y in(-20,8) for z in(1136,1141)])+cyl(W0-w*37,W0-w*30.5,24),0,True)
    add('main','arbre','A',cyl(W0+w*30.5,W1+w*4,8),0,True)
