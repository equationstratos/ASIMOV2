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
    add(seg,nom,'X',tour(a,a+ax*L,[(0,r*.86),(3,r-1),(4,r),(L*.62,r),(L*.62+.1,r-1.6),(L*.7,r-1.6),(L*.7+.1,r),(L-7,r),(L-6.9,r*.72),(L,r*.72)]),0,mir)
bx=lambda x0,x1,y0,y1,z0,z1:hull([(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)])
def poutre(p,q,w,d): # section w(x) x d(y)
    return hull([(a[0]+i*w/2,a[1]+j*d/2,a[2]) for a in(p,q) for i in(-1,1) for j in(-1,1)])
PX=lambda x,z:x-163.37+152-61.7*(604.8-z)/477.1
def pen(m):
    k=1/477.1; dx,dy=-61.7,49.1; return m.transform(np.array([[1,0,-dx*k,-11.37+dx*k*604.8],[0,1,-dy*k,dy*k*604.8],[0,0,1,0]],float))
MA,MB,XA,XB=(163.,),(162.,),119.6,205.4
ANN=lambda p,d,ri,ro,b:cyl(A(p)-A(d)*b/2,A(p)+A(d)*b/2,ro,ch=.4)-cyl(A(p)-A(d)*b,A(p)+A(d)*b,ri,ch=.01)
def ROUL(seg,nom,L,d,di,do,b): add(seg,nom,'M',sum([ANN(p,d,di/2,do/2,b) for p in L],Manifold()),0,True)
def palier(sm,sc,nc,p,d,far,di=17,do=26,rd=20,td=3):
    """côté opposé à la sortie moteur : flasque et tourillon vissés au dos du moteur, roulement logé dans la joue ; p = centre de la face arrière, far = épaisseur jusqu'au bout de la joue"""
    p,d=A(p),A(d); q=[x for x in P if x['seg']==sc and x['nom']==nc][0]
    add(sm,'tourillon_'+sc,'A',cyl(p+d*.1,p+d*td,rd,ch=.3)+cyl(p+d*(td-.5),p+d*(far-.3),di/2-.03,ch=.4),0,True)
    q['m']=q['m']-cyl(p-d*5,p+d*(td+.6),rd+.8,ch=.01)-cyl(p,p+d*(td+.6+5),do/2,ch=.01)-cyl(p,p+d*60,di/2+1.5,ch=.01)
    ROUL(sc,'roul_'+nc,[p+d*(td+.6+2.5)],d,di,do,5)
for _n,_x,_z in(('a',XA,478),('b',XB,386)): AX['man_'+_n]=(A((_x,12,_z)),A((1,0,0))); AX['biel_'+_n]=(A((_x,42,_z)),A((1,0,0)))
def detache(seg,nom,zone,nouveau,jeu=(0,0,0)):
    """sépare une joue démontable du reste de la pièce (montage du moteur par le côté)"""
    q=[x for x in P if x['seg']==seg and x['nom']==nom][0]; a=q['m']^zone; q['m']=q['m']-zone; a.num_tri(); q['m'].num_tri(); add(seg,nouveau,'A',a.translate(jeu) if any(jeu) else a,0,True)
def internes():
    # BASSIN
    mot('bassin','m_hanche',(53,7.8,974),(1,0,0),106,72)
    mot('bassin','m_taille',(0,23.4,1096),(0,0,1),88,69,False)
    add('bassin','cadre','A',bx(-13,13,-30,60,926,1048)+bx(-62,62,-34,72,1050,1058),1)
    # HANCHE (suit le tangage) : moteur de roulis au centre de la calotte
    add('hanche','liaison','A',cyl((89.6,7.8,974),(112,7.8,974),23.4)+hull([(x,y,z) for x in(97.5,103.5) for y in(-18,34) for z in(950,992)])+hull([(x,y,z) for x in(97.5,196) for y in(-8,44) for z in(978,993)]),1,True)
    mot('hanche','m_roulis_a',(152,18,930),(0,1,0),106,72)
    # PIVOT (roulis) : étrier avant et arrière, moteur de rotation suspendu dessous
    add('pivot','plaque','A',hull([(152+a,y,z) for y in(54.6,61.6) for a,z in((-20,950),(20,950),(-24,938),(24,938),(-27,851),(27,851))])+hull([(152+a,y,z) for y in(-28.5,-18.9) for a,z in((-14,950),(14,950),(-22,938),(22,938),(-22,922),(22,922),(-26,851),(26,851))])+bx(114,190,-28.5,61.6,850.6,857),1,True)
    mot('pivot','m_rotation',(152,18,815.6),(0,0,-1),88,69)
    add('pivot','selle','K',hull([(x,y,z) for x in(126,178) for y in(-17.5,53.8) for z in(857.2,900)])-cyl((152,-60,930),(152,90,930),54.4,ch=.01),1,True)
    palier('hanche','pivot','plaque',(152,-18,930),(0,-1,0),10.5)
    detache('pivot','plaque',bx(60,260,-60,-18.85,800,1000),'plaque_ar')
    # CUISSE
    ca=lambda x0,x1,y0,y1,X0,X1,Y0,Y1,z0,z1:hull([(x,y,z1) for x in(x0,x1) for y in(y0,y1)]+[(x,y,z0) for x in(X0,X1) for y in(Y0,Y1)])
    gen=lambda r,x0,x1:cyl((x0,24.3,604.8),(x1,24.3,604.8),r,ch=.01,n=72)
    import jambe; clip=lambda m,e:m-((m^bx(0,300,-200,200,692,800))-jambe.HI(e))
    add('cuisse','traverse','A',cyl((152,18,770.6),(152,18,780.6),40)+(clip(ca(109,192.5,-14,52,112.5,184,-10,58,640,776),6.6)-clip(ca(113.5,188,-9.5,47.5,117,179.5,-5.5,53.5,655,770),11.2))+(gen(51,120,184)^bx(100,200,-40,90,603,660))-gen(44.15,100,210),1,True)
    mot('cuisse','m_genou',(152,24.3,604.8),(1,0,0),88,69)
    # CROIX de cheville
    c=AX['cheville'][0]; r=AX['roulis_c']
    t0,r0=c,r[0]; bl=hull([c+A((i,j,k)) for i in(-13.5,13.5) for j in(-14,14) for k in(8,-20)]+[c+A((i,j,k)) for i in(-9,9) for j in(-14,14) for k in(10.5,-24)])
    add('croix','croix_c','A',bl-cyl(c-A((30,0,0)),c+A((30,0,0)),6,ch=.01)-cyl(r0-r[1]*40,r0+r[1]*40,5,ch=.01),0,True)
    add('croix','axe_t','A',cyl(c-A((25,0,0)),c+A((25,0,0)),5.97,ch=.5),0,True); add('croix','axe_r','A',cyl(r0-r[1]*27,r0+r[1]*27,4.97,ch=.5),0,True)
    ROUL('tibia','roul_t',[c+A((sg*19,0,0)) for sg in(1,-1)],(1,0,0),12,21,5); ROUL('pied','roul_r',[r0+r[1]*21.5*sg for sg in(1,-1)],(0,1,0),10,19,5)
    # TIBIA
    Y0,Y1=-56,-34.5; PO=lambda e:[(131+e,Y1-e),(201-e,Y1-e),(201-e,-44+.4*e),(183-.4*e,Y0+e),(149+.4*e,Y0+e),(131+e,-44+.4*e)]; dos=lambda e,z0,z1:hull([(x,y,z) for x,y in PO(e) for z in(z0,z1)])
    bas=lambda e,z0,z1:None
    c1=hull([(x,y,345) for x,y in PO(0)]+[(x,y,272) for x in(126,186) for y in(-30,20)])+ca(126,186,-30,20,128,176,-13,31,176,272.5)
    c2=hull([(x,y,345.5) for x,y in PO(5)]+[(x,y,272) for x in(130.5,181.5) for y in(-25.5,15.5)])+ca(130,182,-26,16,132,172,-9,27,190,272.5)
    br=Manifold()
    for x0,x1 in((190.5,199),(105,113.5)):
        br+=hull([(x,24.3+30*math.cos(a),604.8+30*math.sin(a)) for x in(x0,x1) for a in np.linspace(0,2*math.pi,72)]+[(x,y,540) for x in(x0,x1) for y in(-16,48)])
    br+=hull([(x,y,z) for x,z in((181,530),(199,530),(190.5,562),(199,562)) for y in(-16,48)]) if False else Manifold()
    for a_,b_ in((105,113.5),(190.5,199)):
        s_=1 if a_<150 else -1; i_=b_ if s_>0 else a_; br+=hull([(x,y,z) for x,z in((a_,541),(b_,541),(a_,566),(b_,566)) for y in(-22,54)]+[(x,y,z) for x,z in((i_+s_*9,541),(i_+s_*9,530)) for y in(-22,48)])
    br+=bx(105,199,Y0,48,529,541)+(dos(0,312,535)-dos(5,311,529.5))+(c1-c2)
    for sg in(-1,1): br+=hull([(152+sg*x,10+16*math.cos(a),127.7+16*math.sin(a)) for x in(15.2,24) for a in np.linspace(0,2*math.pi,72)]+[(152+sg*x,y,206) for x in(15.2,24) for y in(-13,30)])
    br+=bx(128.5,175.5,-12.5,30,177,184)
    # platines : chaque moteur de cheville est vissé par sa face arrière
    br+=hull([(x,12+28*math.cos(a),478+28*math.sin(a)) for x in(197.2,206) for a in np.linspace(0,2*math.pi,72)]+[(x,y,z) for x in(197.2,206) for y in(Y0,Y1) for z in(408,516)]+[(x,y,530) for x in(197.2,206) for y in(-50,47)])
    br+=(hull([(x,12+28*math.cos(a),386+28*math.sin(a)) for x in(121,128) for a in np.linspace(0,2*math.pi,72)]+[(x,y,z) for x in(121,128) for y in(Y0,Y1) for z in(348,452)]+[(x,y,332) for x in(121,128) for y in(-50,28)])^bx(100,140,-90,32,300,450))+bx(121,136,-50,-34.6,334,422)+hull([(x,y,z) for z in(332,339) for x,y in((121,28),(187.5,24),(190,-45),(121,-45))])
    for x0,x1 in((126.5,133),(181,187.5)): br+=hull([(x,y,z) for x in(x0,x1) for y,z in((-36,339),(24,339),(24,325),(19,268),(-20,268),(-36,330))])   # goussets sous la tablette
    br+=bx(185,206,-49,-34.6,404,531)+bx(121,140,-49,-34.6,332,456)
    import jambe; hz=bx(0,300,-200,200,556,800)+bx(0,300,-200,200,0,172); br.num_tri(); x_=br-hz; x_.num_tri(); x_=x_-jambe.TI; x_.num_tri(); br=br-x_; br.num_tri();    # reste dans la coque
    c=AX['cheville'][0]; br-=cyl(c-A((40,0,0)),c+A((40,0,0)),7.5,ch=.01)+sum([cyl(c+A((sg*16.5,0,0)),c+A((sg*10,0,0)),10.5,ch=.01)+cyl(c+A((sg*16.5,0,0)),c+A((sg*21.5,0,0)),10.5,ch=.01) for sg in(1,-1)],Manifold())
    br+=cyl((186.8,24.3,604.8),(191,24.3,604.8),25,ch=.3); br.num_tri(); import rend;  br=rend.neuf(br); c_=br.decompose(); print('berceau morceaux',[round(x.volume()) for x in c_]); br=rend.neuf(max(c_,key=lambda x:x.volume())) if len(c_)>1 else br
    add('tibia','berceau','A',br,1,True)
    mot('tibia','m_cheville_a',(*MA[:1],12,478),(-1,0,0),88,67.5)
    mot('tibia','m_cheville_b',(*MB[:1],12,386),(1,0,0),88,67.5)
    # manivelles et biellettes : parallélogramme, bras de levier 30 mm, rotules aux deux bouts
    for n,cx,cz,sg,xp,xf in(('a',MA[0],478,-1,XA,132.),('b',MB[0],386,1,XB,172.)):
        f=cx+sg*34; g=f+sg*5
        add('man_'+n,'manivelle_'+n,'A',hull([(x,12+17*math.cos(a),cz+17*math.sin(a)) for x in(f,g) for a in np.linspace(0,2*math.pi,72)]+[(x,42+7*math.cos(a),cz+7*math.sin(a)) for x in(f,g) for a in np.linspace(0,2*math.pi,48)])+cyl((g-sg,42,cz),(xp+sg*4.6,42,cz),3,ch=.3),0,True)
        p0,p1=A((xp,42,cz)),A((xf,40,127.7)); d=u_(p1-p0)
        rod=cyl(p0+d*6,p1-d*6,4,ch=.01)+Manifold.sphere(7,64).translate(tuple(p0))+Manifold.sphere(7,64).translate(tuple(p1))
        rod=rod-(cyl(p0-A((9,0,0)),p0+A((9,0,0)),3.2,ch=.01)+cyl(p1-A((9,0,0)),p1+A((9,0,0)),3.2,ch=.01)+bx(p0[0]-9,p0[0]-4,30,54,cz-9,cz+9)+bx(p0[0]+4,p0[0]+9,30,54,cz-9,cz+9)+bx(p1[0]-9,p1[0]-4,28,52,118,137)+bx(p1[0]+4,p1[0]+9,28,52,118,137))
        add('biel_'+n,'bielle_'+n,'M',rod,0,True)
    palier('cuisse','tibia','berceau',(117.5,24.3,604.8),(-1,0,0),12.5)
    detache('tibia','berceau',bx(95,125,-40,70,541.02,700),'joue_genou')
    # PIED
    o=r[0]; y0=o[1]
    add('pied','semelle_a','A',sum([hull([(152+i,y0+sg*d,116+k) for d in(17,26) for i,k in((-13,11),(13,11),(-20,-52),(20,-52))]) for sg in(1,-1)],Manifold())+hull([(152+i,y,z) for i in(-28,28) for y,z in((y0-26,46),(y0-26,66),(y0+30,46),(y0+30,66),(y0+125,27),(y0+125,41))]),0,True)
    sa=P[-1]; sa['m']=sa['m']-cyl(o-r[1]*40,o+r[1]*40,7,ch=.01)-sum([cyl(o+r[1]*16*sg,o+r[1]*24*sg,9.5,ch=.01) for sg in(1,-1)],Manifold())
    for n,x,sg in(('a',132.,1),('b',172.,-1)): # chape de biellette : joue côté intérieur et axe de 6
        x0,x1=sorted((x+sg*5,x+sg*10)); sa['m']=sa['m']+(hull([(a,40+8*math.cos(t),127.7+8*math.sin(t)) for a in(x0,x1) for t in np.linspace(0,2*math.pi,48)]+[(a,y,56) for a in(x0,x1) for y in(30,52)])+cyl((x-sg*4.6,40,127.7),(x+sg*6,40,127.7),3,ch=.3))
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
    add('tete','support_t','A',hull([(x,t[1]+18*math.cos(a),t[2]+18*math.sin(a)) for x in(31,35) for a in np.linspace(0,2*math.pi,56)]+[(x,y,t[2]+44) for x in(31,35) for y in(6,44)]),0,True)
    # EPAULE
    re=AX['roulis_e'][0]
    add('epaule','liaison','A',cyl((172.5,-19.5,1427.9),(184,-19.5,1427.9),24),0,True)
    mot('epaule','m_roulis',re+A((0,5,0)),(0,1,0),56,69.5)
    b0,bd=AX['rot_b']; q=lambda t:b0+bd*t
    # DELTOIDE
    mot('delto','m_rotation',q(60+35),bd,56,69.5)
    add('delto','etrier_d','A',sum([hull([(re[0]+i,y,re[2]+k) for y in yy for i,k in((-17,14),(17,14),(-19,-10),(-12,-42),(34,-42),(22,-6))]) for yy in((21.2,29.5),(-60,-50.6))],Manifold())+hull([(re[0]+i,y,re[2]+k) for y in(-60,29.5) for i,k in((-10,-31.5),(32,-31.5),(-10,-42),(34,-42))]),0,True)
    palier('epaule','delto','etrier_d',re+A((0,5-34.75,0)),(0,-1,0),10.7,rd=17)
    detache('delto','etrier_d',bx(150,300,-90,-50.5,1300,1500),'etrier_ar')
    et=[x for x in P if x['nom']=='etrier_d'][0]; et['m']=et['m']+hull([(re[0]+x,y,re[2]+z) for y in(-38,2) for x,z in((26,-40),(26,-36),(77,-31),(77,-27))])
    et['m']=et['m']+hull([(re[0]+i,y,re[2]-k) for y in(-50,20) for i,k in((-6,31),(28,31),(-6,36),(30,38))])+cyl(q(40),q(59.5),22)
    add('epaule','barre','A',bx(187,191.5,-95,39,1446.5,1453)+bx(187,240,35.5,38.8,1450,1462)+bx(187,240,-95,-91.5,1450,1462),0,True)
    # BRAS
    add('bras','tube','A',cyl(q(130.5),q(135),21)+cyl(q(135),q(188),17)-cyl(q(135.5),q(195),13.5),0,True)
    mot('bras','m_coude',E_+A((0,0,0)),(1,0,0),56,69.5)
    # AVANT-BRAS
    for x0 in(304,229): add('avbras','joue%d'%x0,'A',hull([(x,E_[1]+20*math.cos(a),E_[2]+20*math.sin(a)) for x in(x0,x0+4.5) for a in np.linspace(0,2*math.pi,56)]+[(x,y,1172) for x in(x0,x0+4.5) for y in(-34,-6)])+hull([(x,y,z) for x in(x0,x0+4.5) for y,z in((-34,1176),(-6,1176),(-34,1172),(-6,1172))]+[(x+(4 if x0>250 else 14),y,1138) for x in(x0,x0+4.5) for y in(-24,8)]),0,True)
    q_=[x for x in P if x['nom']=='joue229'][0]; q_['m']=q_['m']+cyl((226.5,E_[1],E_[2]),(233.5,E_[1],E_[2]),20,ch=.5); palier('bras','avbras','joue229',E_-A((34.75,0,0)),(-1,0,0),7.9,12,21,14,2)
    w=AX['poignet'][1]
    mot('avbras','m_poignet',W0,w,60,59.5)
    add('avbras','cadre','A',hull([(x,y,z) for x in(245,312) for y in(-20,8) for z in(1136,1141)])+cyl(W0-w*37,W0-w*30.5,24),0,True)
    add('main','arbre','A',cyl(W0+w*30.5,W1+w*4,8),0,True)
