# Piste d'athlétisme, obstacles et course rapide

Suite de l'apprentissage décrit dans [`../README.md`](../README.md) : mêmes robots, même moteur physique MuJoCo, avec en plus les virages d'une piste de 400 m et des obstacles solides. Tout vient de la simulation, rien n'a été essayé sur un vrai robot.

## Résultats

96 robots, masses, sol et gains tirés au hasard, 12 secondes.

| Course rapide (génération 5400), dans un virage de 37 m de rayon à 4,2 m/s demandés | |
|---|---|
| Vitesse atteinte | 4,1 m/s (environ 15 km/h), contre 3,1 m/s avant |
| Robots debout | 96 sur 96 |
| Les deux pieds en l'air | 26 % du temps |
| Choc au sol | 3,5 fois le poids |

| Course avec obstacles (génération 15500), à 2,4 m/s | Robots debout |
|---|---|
| Haies de 15, 20 et 25 cm, tous les 8 m | 95, 93 et 77 sur 96 |
| Marches de 10 cm | 96 sur 96 |
| Planches de 5 cm | 96 sur 96 |

| Marche avec obstacles (génération 3300), à 1 m/s | Robots debout |
|---|---|
| Haies de 15 et 20 cm | 94 et 54 sur 96 |
| Marches de 10 cm | 77 sur 96 |
| Planches de 5 cm | 94 sur 96 |

En marchant, il ne tient de longs parcours (200 s) que jusqu'à 15 cm aux haies, 6 cm aux marches et 4 cm aux planches, entre 0,8 et 1,2 m/s. La page limite les réglages à ces valeurs. Sur le plat, la page garde la marche de la génération 1000.

Pièces réelles contrôlées sur 40 à 80 poses : pas de croisement de jambes. Il reste des frottements de 0,1 cm³ au plus, à la cheville et au genou, quand l'articulation arrive en butée.

## Limites

- **Moteurs** : à 4,2 m/s la hanche demande 123 N·m efficaces pour 72 en continu. C'est un sprint de quelques instants. L'échauffement n'est pas simulé.
- **Chocs** : l'atterrissage après une haie atteint 5 à 6,4 fois le poids. Par éléments finis, la contrainte maximale est de 163 MPa (tibia) pour une limite d'environ 276 MPa. La fatigue n'est pas calculée et plusieurs pics dépassent la limite usuelle d'environ 97 MPa.
- **Vision** : la politique reçoit la distance et la hauteur des deux prochains obstacles. Un vrai robot devrait les mesurer avec une caméra.
- Sol dur uniforme, semelle souple supposée et non dessinée.

## Ce qui a changé dans le simulateur

- Les deux jambes se touchent maintenant. Un premier entraînement sans ce contact donnait de très bons scores aux haies parce que les jambes se traversaient : avec des jambes solides, il tombait à 25 robots debout sur 96.
- La cuisse levée est tenue à l'écart du bassin.
- `midphase` est désactivé : sinon MuJoCo garde les anciennes dimensions des obstacles redimensionnés, et ils ne sont solides qu'en leur centre.

## Fichiers

`env.cpp`, `sim.py`, `ppo.py` : simulateur et apprentissage (73 entrées, 18 sorties). `exam.py` : examen, par exemple `python3 exam.py politiques/obstacles-gen15500.pkl 2.4,0,.20,0` (vitesse, type 0 haies 1 marches 2 planches, hauteur, courbure). `chocs2.py` : contacts entre vraies pièces, demande les dépendances de `generateur/`. `mk.py`, `web_export.py`, `tour.mjs` : données et essais de la page `../page/`. `resultats/` : mesures et commandes d'entraînement. Les étapes intermédiaires citées dans les commandes ne sont pas incluses.
