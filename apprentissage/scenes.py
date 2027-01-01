import gens,sys
# dernier = politique de course retenue, son numéro de génération
RUN,GEN,V,VM=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
L=[('Génération 0','ck/gen0.pkl'),('Génération 100','ck/essai_001.pkl'),('Génération 200','ck/essai_002.pkl'),('Génération 300','ck/marche_001.pkl'),('Génération 500','ck/marche_003.pkl'),('Génération 800','ck/course_003.pkl'),('Génération '+GEN,RUN),('Génération 1000','ck/marche2_005.pkl')]
gens.ecrire(L,[dict(nom='Générations',robots=[0,1,2,3,7],v=1.2,vmin=.2,vmax=1.4,duree=12,note="Chaque robot vient d'une étape différente de l'apprentissage. Les plus entraînés vont plus loin. La marche retenue est la génération 1000."),
 dict(nom='Meilleur marcheur',robots=[7],v=1.2,vmin=0.2,vmax=1.5,note="Génération 1000. Il revient tout seul sur sa ligne. Une poussée dure un dixième de seconde."),
 dict(nom='Course',robots=[6],course=1,v=V,vmin=1.5,vmax=VM,note=f"Génération {GEN} : vraie course, les deux pieds quittent le sol (« vol » = part du temps en l'air)."),
 dict(nom='Épreuve',robots=[6]*6,v=V,vmin=1.5,vmax=VM,duree=20,chocs=250,force=300,note="Six copies du meilleur coureur, chacune bousculée au hasard (250 N pendant un dixième de seconde). On compte celles qui restent debout."),
 dict(nom='Départ groupé',robots=[2,7,5,6],v=2.3,vmin=.5,vmax=VM,duree=7,note=f"Générations 200, 1000, 800 et {GEN}, à qui l'on demande la même vitesse.")])
