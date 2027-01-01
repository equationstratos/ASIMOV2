from lib import *
# ---- axes (repère auteur : x latéral, y avant, z haut)
AX=dict(hanche=(A((85.8,7.8,974)),A((1,0,0))),roulis_h=(A((152,15,930)),A((0,1,0))),rot_h=(A((152,18,842)),A((0,0,1))),
 genou=(A(B(188,1135,554)),A((1,0,0))),cheville=(A(B(259,1062,1103)),A((1,0,0))),
 roulis_c=(A((225.07,-39.1,116)),A((math.sin(math.radians(8)),math.cos(math.radians(8)),0))),
 epaule=(A(H(210,1165,470)),A((1,0,0))),roulis_e=(A((208.3,-19.5,1417)),A((0,1,0))))
E_=A(H(345,1136,752)); W0=A((295,33.5,1092.5)); W1=A((331,118,935))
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
def internes():
    # BASSIN
    mot('bassin','m_hanche',(53,7.8,974),(1,0,0),106,72)
    mot('bassin','m_taille',(0,23.4,1096),(0,0,1),88,69,False)
    add('bassin','cadre','A',bx(-13,13,-30,60,926,1048)+bx(-62,62,-34,72,1050,1058),1)
    # HANCHE (suit le tangage)
    add('hanche','liaison','A',cyl((90,7.8,974),(150,7.8,974),24),1,True)
    mot('hanche','m_roulis_a',AX['roulis_h'][0]+A((0,3.5,0)),(0,1,0),88,69)
    add('hanche','noyau','K',cyl((98,7.8,974),(103,7.8,974),27)-cyl((90,7.8,974),(110,7.8,974),24.5),0,True)
    add('hanche','bras_r','A',hull([(152,-24,948),(152,-24,912),(152,-19,948),(152,-19,912),(191,-24,937),(191,-24,923),(191,-19.8,937),(191,-19.8,923)]),1,True)
    # PIVOT (roulis) : plaque avant, moteur de rotation, second moteur de roulis
    add('pivot','plaque','A',hull([(152+a,y,z) for y in(67,73) for a,z in((-14,956),(22,956),(-26,938),(28,938),(-28,732),(28,732))])+cyl((152,53.5,930),(152,69,930),22)+bx(122,182,-10,69,878.5,884),1,True)
    mot('pivot','m_rotation',(152,18,843),(0,0,-1),88,69)
    mot('pivot','m_roulis_b',(150,32,752),(0,-1,0),88,69)
    add('pivot','biellette_r','A',hull([(150,-8,762),(150,-8,742),(150,-3.5,762),(150,-3.5,742),(188,-8,759),(188,-8,745),(188,-3.5,759),(188,-3.5,745)])+hull([(187+i,y+j,z) for y,z in((-11.5,745),(-17,937)) for i in(-5,5) for j in(-2.5,2.5)]),0,True)
    add('pivot','noyau','K',bx(140,164,73,76,840,860),0,True)
    # CUISSE
    add('cuisse','traverse','A',cyl((152,18,800),(152,18,808),30)+hull([(x,y,z) for x in(92,205) for y in(4,32) for z in(799,805)])+poutre((94,18,805),(94,18,722),6,26)+poutre((94,18,728),(118,24,663),6,30)+poutre((203,18,805),(203,18,722),6,26)+poutre((203,18,728),(194,24,663),6,30)+bx(115,197,8,40,657,664)+bx(131,194,8,40,642,660),1,True)
    mot('cuisse','m_genou',(163,24.3,604.8),(1,0,0),88,69)
    # CROIX de cheville
    c=AX['cheville'][0]; r=AX['roulis_c']
    add('croix','axe_t','A',cyl(c-A((21,0,0)),c+A((21,0,0)),8)+hull([c+A((i,j,k)) for i in(-11,11) for j in(-11,11) for k in(8,-24)]),0,True)
    add('croix','axe_r','A',cyl(r[0]-r[1]*26,r[0]+r[1]*26,7),0,True)
    add('croix','noyau','K',tour(c+A((0,0,8)),c+A((0,0,14)),[(0,9),(6,6)]),0,True)
    # TIBIA
    for x0,x1,xb in((201,206,206),(119,124,124)):
        add('tibia','joue%d'%x0,'A',hull([(x,24.3+30*math.cos(a),604.8+30*math.sin(a)) for x in(x0,x1) for a in np.linspace(0,2*math.pi,16)]+[(x,y,540) for x in(x0,x1) for y in(-4,44)]),0,True)
    add('tibia','berceau','A',bx(119,206,-4,40,530,541)+hull([(x,y,z) for x in(165,205) for y in(-66,-60) for z in(345,520)])+hull([(x,y,z) for x in(150,206) for y in(-68,-4) for z in(526,532)])+hull([(180,-68,350),(236,-68,350),(180,-61,350),(236,-61,350),(206,-34,250),(243,-34,250),(206,-27,250),(243,-27,250)])+hull([(206,-34,250),(243,-34,250),(206,-27,250),(243,-27,250),(208,-50,176),(242,-50,176),(208,-28,176),(242,-28,176)]),1,True)
    for x in(207,243): add('tibia','fourche%d'%x,'A',hull([(x+i,-39.1+15*math.cos(a),127.7+15*math.sin(a)) for i in(-3,3) for a in np.linspace(0,2*math.pi,14)]+[(x+i,y,178) for i in(-3,3) for y in(-52,-28)]),0,True)
    mot('tibia','m_cheville_a',(182,-10,478),(-1,0,0),88,67.5)
    mot('tibia','m_cheville_b',(206,-14,386),(1,0,0),88,67.5)
    for n,x,yc,zc,xf in(('a',145,-10,478,208),('b',243,-14,386,232)):
        add('tibia','bielle_'+n,'M',hull([(x+i,yc+j,zc+k) for i in(-2.5,2.5) for j,k in((0,11),(0,-11),(33,6),(33,-6))])+cable([(x,yc+33,zc),(x+(xf-x)*(.55 if n=='a' else .75),(yc+33-6)/2+2,(zc+150)/2),(xf,-6,142)],4.5),0,True)
    # PIED
    add('pied','semelle_a','A',hull([r[0]+r[1]*s+A((i,0,k)) for s in(17,23) for i in(-15,15) for k in(10,-60)])+hull([r[0]-r[1]*s+A((i,0,k)) for s in(17,23) for i in(-15,15) for k in(10,-60)])+hull([r[0]+r[1]*s+A((i,0,k)) for s in(-23,120) for i in(-18,18) for k in(-66,-60)]),0,True)
    for n,x in(('a',208),('b',232)): add('pied','oreille_'+n,'A',cyl((x,-6,118),(x,-6,134),6)+hull([(x+i,-6+j,k) for i in(-6,6) for j in(-6,6) for k in(56,118)]),0,True)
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
    mot('delto','m_rotation',q(34+35),bd,56,69.5)
    add('delto','etrier_d','A',hull([(re[0]+i,y,re[2]+k) for y in(21.2,23.9) for i,k in((-16,14),(16,14),(-16,-14),(30,-40))])+hull([(re[0]+i,y,re[2]+k) for y in(-54.5,-50.5) for i,k in((-16,14),(16,14),(-16,-14),(30,-40))])+hull([(re[0]+i,y,re[2]+k) for y in(-54,25) for i,k in((-10,-31),(30,-36),(-10,-34),(30,-40))]),0,True)
    # BRAS
    add('bras','tube','A',cyl(q(104.5),q(109),21)+cyl(q(109),q(189),17)-cyl(q(109.5),q(195),13.5),0,True)
    mot('bras','m_coude',E_+A((0,0,0)),(1,0,0),56,69.5)
    # AVANT-BRAS
    for x0 in(304,229): add('avbras','joue%d'%x0,'A',hull([(x,E_[1]+20*math.cos(a),E_[2]+20*math.sin(a)) for x in(x0,x0+4.5) for a in np.linspace(0,2*math.pi,14)]+[(x,y,1172) for x in(x0,x0+4.5) for y in(-34,-6)])+hull([(x,y,z) for x in(x0,x0+4.5) for y,z in((-34,1176),(-6,1176),(-34,1172),(-6,1172))]+[(x+(4 if x0>250 else 14),y,1138) for x in(x0,x0+4.5) for y in(-24,8)]),0,True)
    w=AX['poignet'][1]
    mot('avbras','m_poignet',W0,w,60,59.5)
    add('avbras','cadre','A',hull([(x,y,z) for x in(245,312) for y in(-20,8) for z in(1136,1141)])+cyl(W0-w*37,W0-w*30.5,24),0,True)
    add('main','arbre','A',cyl(W0+w*30.5,W1+w*4,8),0,True)
