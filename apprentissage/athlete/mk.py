# données de la page : mk.py coureur.pkl gén [marcheur.pkl gén]
import gens,sys
A,GA=sys.argv[1:3]; MA,GM=(sys.argv[3:5] if len(sys.argv)>4 else (None,None)); k='../rl/ck/'; k2='../rl2/ck/'
L=[('Génération 0',k+'gen0.pkl'),('Génération 100',k+'essai_001.pkl'),('Génération 200',k+'essai_002.pkl'),('Génération 300',k+'marche_001.pkl'),('Génération 800',k+'course_003.pkl'),('Génération 4100',k+'course5_017.pkl'),('Génération 1000',k+'marche2_005.pkl'),('Génération '+GA,A),('Génération 3300',k2+'marche4_005.pkl')]+([('Génération '+GM,MA)] if MA else [])
vu="Il ne connaît pas les obstacles : il les repère avec sa caméra de tête."
mp,mo=(9,9) if MA else (6,8)
S=[dict(nom='Course',robots=[7],course=1,v=3.,vObs=2.4,vmin=1.5,vmax=4.2,vmaxObs=3.,force=200,note=f"Génération {GA}, avec une technique d'athlète. Quand ses moteurs chauffent trop, il ralentit de lui-même.",noteObs=f"Génération {GA}. {vu}"),
 dict(nom='Marche',robots=[mp],robotsObs=[mo],v=1.2,vmin=.3,vmax=1.5,vObs=1.,vmaxObs=1.2,vminObs=.8,hauteurs=dict(haies=[.05,.12,.10],marches=[.03,.08,.06],planches=[.03,.04,.03]),note=f"Génération {GM}. Pieds sous le corps, bras opposés aux jambes." if MA else "Génération 1000. L'allure de marche est en cours de réapprentissage.",noteObs=f"Génération {GM}. {vu}" if MA else "Génération 3300. L'allure de marche est en cours de réapprentissage."),
 dict(nom='Épreuve',robots=[7]*6,chocs=250,force=300,duree=40,v=2.5,vObs=2.4,vmin=1.5,vmax=4.2,vmaxObs=3.,note="Six copies du coureur, bousculées au hasard (250 N pendant un dixième de seconde). On compte celles qui restent debout.",noteObs="Six copies bousculées au hasard, avec des obstacles en plus. On compte celles qui restent debout."),
 dict(nom='Groupe',robots=[2,4,5,7],v=3.,vObs=2.4,vmin=1.5,vmax=4.2,vmaxObs=3.,duree=14,note="Des générations différentes, à qui l'on demande la même vitesse. La dernière a appris la technique d'un athlète.",noteObs=f"Seule la génération {GA} a appris les obstacles."),
 dict(nom='Évolution',robots=[0,1,2,3,mp],v=1.2,vmin=.3,vmax=1.5,duree=14,note="Chaque robot vient d'une étape différente de l'apprentissage de la marche. Les plus entraînés vont plus loin.")]
gens.ecrire(L,S)
