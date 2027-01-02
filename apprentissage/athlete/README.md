# Allure d'athlète, caméra de tête et simulation plus réelle

Suite de [`../athletisme/`](../athletisme/README.md). Tout vient de la simulation, rien n'a été essayé sur un vrai robot.

## Résultats

96 robots, masses, sol, capteurs et moteurs tirés au hasard, 12 secondes. Obstacles vus par la caméra.

| Course (génération 18000) | Robots debout |
|---|---|
| Virage de 37 m de rayon, 3,8 m/s atteints pour 4,2 demandés | 95 sur 96 |
| Haies de 20 et 25 cm, à 2,4 m/s | 91 et 84 sur 96 |
| Marches de 10 cm | 96 sur 96 |

| Marche (génération 5100), à 1 m/s | Robots debout |
|---|---|
| À plat, à 1,2 m/s | 96 sur 96 |
| Haies de 15 cm | 86 sur 96 |
| Marches de 8 cm | 90 sur 96 |
| Planches de 5 cm | 96 sur 96 |

| Vu de face, distance du pied au milieu du corps | Avant | Maintenant |
|---|---|---|
| Marche | 12,6 cm | environ 8 cm |
| Course | 4 à 24 cm | 3 à 10 cm |

La course va moins vite que la génération 5400 de `../athletisme/` (4,1 m/s), qui courait sans capteurs imparfaits et avec une allure moins naturelle. Sur 200 s, la marche a tenu toutes les hauteurs essayées jusqu'à 12 cm aux haies, 8 cm aux marches et 4 cm aux planches, et la page limite les réglages à ces valeurs. En courant, des chutes restent possibles dès 20 cm.

Vraies pièces contrôlées sur 40 poses par allure : aucun contact en marche ni en sprint, deux frottements de moins de 0,1 cm³ au genou aux haies de 20 cm.

## Caméra de tête

Le robot ne reçoit plus la position des obstacles : il la calcule à partir d'une image de profondeur simulée (`cam.h`, et le même calcul dans `../page/oeil.js`).

| Réglage simulé | Valeur | Origine |
|---|---|---|
| Champ | 87° × 58° | tableau RealSense (module D430, celui de la D435i) |
| Cadence | 30 images/s | choix (la caméra monte à 90) |
| Retard | 60 à 120 ms | article Humanoid Parkour Learning, même caméra sur la tête |
| Distance minimale | 28 cm | même tableau |
| Erreur de profondeur | 0,0018 × distance², plus 1 % d'échelle | même tableau : moins de 2 % à 4 m |
| Points perdus | 2 % | choix |
| Inclinaison | 35° vers le bas | choix : voir le sol de 1 à 4 m devant |

L'image devient un relief du sol devant le robot (cases de 4 cm). Un obstacle est retenu s'il dépasse le sol sur deux images de suite. Le sol est remis à zéro à chaque image, sinon un tangage de 0,3° fait apparaître de faux obstacles.

La caméra occupe la place du capteur déjà dessiné dans la visière, l'apparence du robot ne change pas.

## Bases d'athlétisme reprises

- Pieds posés près de la ligne du milieu, genou et cheville dans le même plan.
- Montée du genou puis talon vers la fesse, selon des courbes de cuisse et de genou en course et en marche.
- Bras opposés aux jambes, coude fléchi, épaules qui tournent à l'inverse du bassin.
- Haies : genou en premier, réception sous le corps.

Adapté au robot : genou limité à 86°, pas d'orteils articulés, hanche limitée par le couple continu de son moteur.

## Ce qui rend la simulation plus réelle

Vitesse du corps estimée avec erreur, gyroscope et codeurs décalés, commandes en retard (jusqu'à 30 ms), moteurs plus forts ou plus faibles de 10 %, piste en pente jusqu'à 1,2 %. Dans la page, les moteurs chauffent et le robot ralentit au-dessus de 85 %.

## Limites

- Constante de chauffe de 60 s : estimation, le fabricant ne la publie pas.
- Les lignes du couloir ne sont pas lues dans l'image : leur position est donnée avec une erreur simulée.
- Réception des haies jusqu'à 6,9 fois le poids : au-dessus des 6,4 fois vérifiés en éléments finis, calcul à refaire.
- Hanche à 157 N·m efficaces en sprint pour 72 en continu : effort de quelques instants.
- Semelle souple supposée, non dessinée. Lumière, flou et reflets de la caméra non simulés.
- Page jamais essayée sur un vrai téléphone.

## Sources

- Comparatif RealSense : https://www.realsenseai.com/wp-content/uploads/2026/04/RealSense_D401_D415_D430_D457_Compare_Table.pdf
- Humanoid Parkour Learning : https://arxiv.org/abs/2406.10759
- Bruits de profondeur pour humanoïdes : https://arxiv.org/abs/2602.06382
- Technique des haies : https://coachesinsider.com/track-x-country/the-biomechanics-of-hurdling-article/

## Fichiers

`env.cpp`, `cam.h`, `sim.py`, `ppo.py` : simulateur et apprentissage. `exam.py` : examen. `face.py` : mesures vues de face. `percep.py` : précision de la caméra. `chute.py` : causes des chutes. `mk.py`, `web_export.py`, `tour.mjs` : données et essais de la page.
