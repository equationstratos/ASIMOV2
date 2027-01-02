AX=interne.AX
re=A(AX['roulis_e'][0]); b0,bd=AX['rot_b']; b0=A(b0); bd=A(bd); q=lambda t:b0+bd*t; E_=A(AX['coude'][0]); w=N(AX['poignet'][1])
W0=interne.W0
# épaule : entretoise entre flanc et moteur, barre des coques reprise sur la liaison
v=cyl((85.9,-19.5,1427.9),(104.25,-19.5,1427.9),38,ch=.01)-cyl((80,-19.5,1427.9),(110,-19.5,1427.9),29,ch=.01); ajoute('torse_flanc_a',v)
if 'epaule_barre' in B: ajoute('epaule_barre',bx(174,189,-32,-8,1445.6,1453)); boulon('epaule_barre','epaule_liaison',(179,-20,1453),(0,0,-1),4,16)
c=re+A((0,5,0)); cale('delto_etrier_d',c+A((0,34.75,0)),(0,1,0),19.5)
c=q(95); cale('delto_etrier_d',c-bd*34.75,-bd,23); cale('bras_tube',c+bd*34.75,bd,19.5)
for x in(205,220,234): boulon('delto_etrier_ar','delto_etrier_d',(x,-60,1380.3),(0,1,0),4,20)
cale('avbras_joue304',E_+A((34.75,0,0)),(1,0,0),19.5)
ajoute('avbras_joue304',bx(298,311.5,-18,7,1140.9,1150)); ajoute('avbras_joue229',bx(243,257,-18,7,1140.9,1150))
for i,x in(('avbras_joue304',305),('avbras_joue229',250)):
    for y in(-11,1): boulon('avbras_cadre_2',i,(x,y,1136.),(0,0,1),4,12)
cale('avbras_cadre',W0-w*29.75,-w,24)
ajoute('avbras_cadre',bx(277,299,-7,7,1113,1136)); 
for x in(282,294): boulon('avbras_cadre_2','avbras_cadre',(x,0,1141),(0,0,-1),4,16)
cale('main_arbre',W0+w*29.75,w,8)
for b in L:
    if b['cls'] in 'A': 
        cc=[z for z in b['m'].decompose()]; vt=sum(z.volume() for z in cc); k=[z for z in cc if z.volume()>.01*vt]
        if len(cc)>1: print('corps multiples',b['id'],[round(z.volume()) for z in cc]); b['m']=max(cc,key=lambda z:z.volume()); fini(b['id'])
G=collections.OrderedDict()
for x in W: G.setdefault((x['seg'],x['mir']),[]).append(x['m'])
V=[dict(seg=s,nom='vis_ch',cls='W',mir=mi,bev=0,id=f'{s}_vis_ch',vis=0,m=Manifold.compose(l)) for (s,mi),l in G.items()]
for b in L: b['nom0']=b['nom']; b['nom']=b['id'][len(b['seg'])+1:]
rend.sauve(L,'etape_f1.pkl'); rend.sauve(V,'vis_ch.pkl'); print(len(W),'boulons'); print('pièces imprimées entaillées',NOTE)
