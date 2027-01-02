# données de la page : mk.py obstacles.pkl gén course.pkl gén vmax [marche.pkl gén marche_sait_les_obstacles]
import gens,sys
O,GO,C,GC,VM=sys.argv[1:6]; VM=float(VM); M,GM,MO=(sys.argv[6:9] if len(sys.argv)>8 else ('../rl/ck/marche2_005.pkl','1000','')); k='../rl/ck/'; f=lambda v:str(v).replace('.',',')
L=[('Génération 0',k+'gen0.pkl'),('Génération 100',k+'essai_001.pkl'),('Génération 200',k+'essai_002.pkl'),('Génération 300',k+'marche_001.pkl'),('Génération 800',k+'course_003.pkl'),('Génération 4100',k+'course5_017.pkl'),('Génération '+GM,M),('Génération '+GC,C),('Génération '+GO,O)]
vu="Les obstacles sont solides. Aux haies de plus de 20 cm, il tombe encore parfois."
S=[dict(nom='Course',robots=[7],robotsObs=[8],course=1,v=min(3.,VM),vObs=2.4,vmin=1.5,vmax=VM,vmaxObs=2.8,force=200,note=f"Génération {GC}. Il court sur la piste de 400 m et prend les virages seul.",noteObs=f"Génération {GO}, entraînée aux obstacles. {vu}"),
 dict(nom='Marche',robots=[6],v=1.2,vmin=.3,vmax=1.5,vObs=1.,vmaxObs=1.5,note=f"Génération {GM}. Il revient tout seul au milieu de son couloir.",noteObs=f"Génération {GM}. {vu}" if MO else f"Génération {GM}. Ce marcheur n'a pas encore appris les obstacles, il peut tomber."),
 dict(nom='Épreuve',robots=[7]*6,robotsObs=[8]*6,chocs=250,force=300,duree=40,v=2.5,vObs=2.4,vmin=1.5,vmax=VM,vmaxObs=2.8,note="Six copies du meilleur coureur, bousculées au hasard (250 N pendant un dixième de seconde). On compte celles qui restent debout.",noteObs="Six copies bousculées au hasard, avec des obstacles en plus. On compte celles qui restent debout."),
 dict(nom='Groupe',robots=[2,4,5,7] if C!=k+'course5_017.pkl' else [2,6,4,7],robotsObs=[4,5,7,8],v=min(3.4,VM),vObs=2.4,vmin=1.5,vmax=VM,vmaxObs=2.8,duree=14,note="Des générations différentes, à qui l'on demande la même vitesse.",noteObs=f"Seule la génération {GO} a appris les obstacles."),
 dict(nom='Évolution',robots=[0,1,2,3,6],v=1.2,vmin=.2,vmax=1.5,duree=14,note="Chaque robot vient d'une étape différente de l'apprentissage de la marche. Les plus entraînés vont plus loin.")]
gens.ecrire(L,S)
