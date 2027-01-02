# Apprentissage de la marche et de la course

1 024 robots simulés en parallèle essaient, tombent et recommencent (algorithme PPO, moteur physique MuJoCo). Une « génération » est une mise à jour de la politique commune à partir de tous ces essais. Tout vient de la simulation : rien n'a été essayé sur un vrai robot.

![Marche (haut) et course (bas)](../images/asimov2-marche-course-apprises.png)

**Suite : [piste d'athlétisme, obstacles et course à 4,1 m/s](athletisme/README.md).** Les résultats ci-dessous sont ceux de la première étape, sur sol plat.

## Résultats

| | Ancienne marche calculée | Marche apprise (génération 1000) | Course apprise (génération 4100) |
|---|---|---|---|
| Vitesse | 0,17 m/s | 0,2 à 1,5 m/s | 1,4 à 3,1 m/s |
| Les deux pieds en l'air | non | non | 16 à 22 % du temps |
| Robots debout après 12 s, masses, sol et gains tirés au hasard | | 100 sur 100 | 100 sur 100 |
| Poussée de 0,1 s, 8 directions, 57, 65 et 72 kg | tombe à 150 N (essai différent, latéral) | 200 N : 144 sur 144 ; 300 N : 134 ; 400 N : 104 | 400 N : 144 sur 144 |
| Écart de trajectoire maximal sur 60 s (64 robots) | | 0,35 m sur 71 m | 0,36 m sur 131 m |
| Force d'impact au sol | | environ 1,6 fois le poids à 1,2 m/s | 2,7 fois le poids à 2,5 m/s, 3 fois à 3,1 m/s |
| Contacts entre pièces, 40 poses | | 0 à 1,2 et 1,5 m/s | 0 à 2,5 et 3,1 m/s |

Poussées : marche à 1,2 m/s, course à 2,5 m/s. Détails dans `resultats/`.

### Moteurs pendant la course

Les couples maximaux, la baisse de couple avec la vitesse et la vitesse maximale à 48 V sont imposés dans le simulateur.

| Couple efficace, N·m | 2,0 m/s | 2,5 m/s | 3,1 m/s | Continu à l'arrêt (fiche) |
|---|---|---|---|---|
| Hanche avant-arrière | 67 | 78 | 92 | 72 |
| Hanche latérale | 50 | 53 | 59 | 72 |
| Genou | 41 | 40 | 41 | 44 |
| Cheville | 37 | 36 | 36 | 80 |

**La hanche dépasse son couple continu dès environ 2,5 m/s.** En mouvement le couple continu est encore plus bas (à 50 tr/min : 50 N·m pour la hanche, 30 N·m pour le genou), donc la course ne vaut que pour de courtes durées. L'échauffement n'est pas simulé. À 72 kg, la hanche atteint son maximum de 320 N·m par instants.

### Solidité avec les efforts de la course (éléments finis, aluminium 6061-T6, limite élastique d'environ 276 MPa)

Impact de 3 fois le poids et crêtes de couple prises ensemble : pivot 99, cuisse 104, tibia 155, croix de cheville 136, pied 49 MPa. La fatigue n'est pas calculée : plusieurs pics dépassent la limite usuelle d'environ 97 MPa pour un très grand nombre de cycles. La croix de cheville en acier reste conseillée.

## Hypothèses à connaître

- Semelle souple sous les pieds : le contact simulé est élastique. Elle n'est pas dessinée. Sans elle, les chocs calculés étaient bien plus forts.
- La politique reçoit la vitesse du bassin, qu'un vrai robot devrait estimer à partir de ses capteurs.
- Sol plat. Jeu des engrenages, échauffement, souplesse de la structure et biellettes de cheville non simulés.
- En course, la cheville dépasse d'environ 1,5° sa plage de 20° (butée souple du simulateur).

## Voir la simulation

`page/` contient une page où la physique tourne en direct : `cd page && python3 -m http.server`, puis ouvrir http://localhost:8000. Elle utilise MuJoCo (Apache 2.0) et three.js (MIT), licences dans `page/licences/`.

## Reprendre le calcul

Linux, g++, Python 3.13, `pip install -r requirements.txt`, puis `sh compile.sh`. Environ 14 000 pas de commande par seconde sur 4 cœurs, sans carte graphique.

| Fichier | Rôle |
|---|---|
| `modele.py` | construit `m65.xml` (apprentissage) et `complet.xml` (25 articulations) depuis le générateur |
| `env.cpp`, `sim.py` | simulateur multi-robots : moteurs, hasard, poussées, récompenses |
| `ppo.py` | apprentissage ; commandes utilisées dans `resultats/*.sh`, à lancer depuis ce dossier |
| `examen.py`, `masses.py`, `poussee.py`, `derive.py`, `chocs.py`, `impact.py` | contrôles |
| `selection.py` | compare cadence et temps d'appui sur 240 robots |
| `onglets.py` | onglets « Marche » et « Course » de 3D Builds |
| `gens.py`, `scenes.py`, `web_export.py`, `longue.mjs` | données et essai de la page |
| `politiques/` | politiques retenues (fichiers Python `.pkl` : n'ouvrez que ceux d'une source de confiance) |

Exemple : `python3 examen.py politiques/course-gen4100.pkl 2.5`. Les étapes intermédiaires citées dans `scenes.py` et `resultats/*.sh` ne sont pas incluses ; `page/generations.json` contient les politiques montrées dans la page. `chocs.py` demande aussi les dépendances de `generateur/`.
