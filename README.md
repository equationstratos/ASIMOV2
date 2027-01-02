# ASIMOV2

Robot humanoïde de **1,75 m** dérivé du projet open source [Asimov v1](https://github.com/asimovinc/asimov-1) (1,25 m), agrandi et entièrement redessiné.

![Les six coloris](images/asimov2-6-coloris.png)

> **État du projet : étude numérique.** Rien n'a été imprimé, usiné ni assemblé. Toutes les valeurs ci-dessous viennent de calculs ou de simulations. Un robot de ce poids peut blesser : faites vérifier la structure, les moteurs, la batterie et l'arrêt d'urgence par une personne qualifiée avant toute fabrication.

## En bref

| | Asimov2 |
|---|---|
| Taille | 1,750 m (mesurée sur le modèle) |
| Articulations | 25, dans le même ordre d'axes qu'Asimov v1 |
| Masse | environ 57 kg estimés ; simulation faite à 65 kg par prudence |
| Coloris | gris et cyan, Classic White, Stealth Black, Orange Race, Military Green, Purple Shadow |
| Batterie prévue | 13S5P 21700, environ 1 170 Wh |

![Vues](images/asimov2-vues.png)

### Version du 2 janvier 2027

Articulations rondes refaites, cuisse plus épaisse et mollet plus fin de profil, vrais roulements et biellettes de cheville, châssis boulonné, coques vissées.

![Articulations avant et après](images/asimov2-articulations-avant-apres.png)
![Profil avant et après](images/asimov2-profil-avant-apres.png)

Les projets 3D Builds ont un onglet « Affichage » qui montre ou cache le châssis, les moteurs et les pièces imprimées.

![Affichage par catégorie](images/asimov2-affichage.png)

### Angles (degrés)

| Articulation | Plage |
|---|---|
| Hanche avant-arrière / côté / rotation | ±90 / ±45 / ±45 |
| Genou | 0 à 86 |
| Cheville avant-arrière / côté | ±20 / ±9 |
| Taille, cou | ±90 |
| Tête (tangage) | -20 à +23 |
| Épaule avant-arrière | 180 vers l'avant, 50 vers l'arrière |
| Bras sur le côté, rotation du bras | jusqu'à 90, ±90 |
| Coude, poignet | 0 à 120, ±90 |

Ces plages reprennent celles des fichiers officiels d'Asimov v1.

### Collisions

Aucun contact pour chaque articulation seule, sauf trois cas : bras pendant ramené vers le corps, avant-bras fortement tourné quand le bras pend (main contre cuisse), et jambe ramenée vers l'intérieur au-delà d'environ 15° (jambe contre jambe). Le robot d'origine a les mêmes contacts. Contrôle de la version actuelle : `simulation/controle-2-janvier.md`.

### Marche et course apprises (MuJoCo)

Résultats obtenus avec les jambes d'avant le 2 janvier. Les mêmes mouvements rejoués sur les nouvelles formes ne créent aucun contact ; l'apprentissage reste à refaire avec les nouvelles masses.

![Marche et course](images/asimov2-marche-course-apprises.png)

1 024 robots simulés ont appris par essai et erreur. La marche retenue va de 0,2 à 1,5 m/s et la course, avec les deux pieds en l'air environ 20 % du temps, de 1,4 à 3,1 m/s. Dans les contrôles, 100 robots sur 100 restent debout et la course encaisse 400 N pendant un dixième de seconde dans huit directions.

Limites principales : en course, la hanche dépasse le couple continu de son moteur dès environ 2,5 m/s, donc seulement de courtes durées ; une semelle souple est supposée ; la fatigue n'est pas calculée. Résultats complets, code et page de simulation en direct : [`apprentissage/`](apprentissage/README.md).

L'ancienne marche calculée (0,17 m/s, tombe à 150 N de poussée latérale, 46 N·m efficaces au genou pour 44 en continu) reste dans `simulation/` et dans l'onglet « Ancienne marche » des projets 3D Builds.

### Solidité (éléments finis, aluminium 6061-T6, limite élastique d'environ 276 MPa)

| Pièce | Marche, pic (MPa) | Choc, pic (MPa) |
|---|---|---|
| Pivot de hanche | 24 | 97 |
| Cuisse | 24 | 47 |
| Tibia | 109 | 263 |
| Croix de cheville | 3 | 7 |
| Pied | 26 | 35 |
| Étrier d'épaule | 25 | 72 |

Ce sont des ordres de grandeur. Le « choc » correspond à 2,5 fois le poids. Le tibia n'a presque pas de marge au choc et dépasse la limite par endroits à la réception des haies : un alliage 7075 ou des épaisseurs plus fortes sont nécessaires pour sauter. La structure du torse et de l'épaule, la fatigue, les vis et les soudures ne sont pas calculées.

### Ce qui reste à faire avant de fabriquer

Perçage des brides de moteur (plan du fabricant à vérifier), câblage, refroidissement, arrêt d'urgence, jeu des engrenages, capteurs. Le berceau du tibia demande l'impression métal ou un usinage soudé. Voir `modeles/impression/LISEZMOI.md`.

## Contenu

- `modeles/glb/` : le robot complet, un fichier par coloris, lisible dans la plupart des visionneuses 3D.
- `modeles/stl/` : toutes les pièces en STL, en millimètres, communes aux six coloris.
- `modeles/impression/` : chaque pièce à imprimer séparément, avec le tableau `pieces.csv` et les notes de montage.
- `modeles/3d-builds/` : les projets 3D Builds. `commun/` contient ce que partagent les six coloris ; `./assembler.sh gris-cyan SORTIE` recompose un projet complet.
- `generateur/` : le code Python qui dessine le robot et fait les calculs (voir `generateur/README.md`).
- `apprentissage/` : marche et course apprises, code, politiques, page en direct.
- `simulation/` : résultats de l'ancienne marche, de poussée, de collision et de solidité.
- `images/` : rendus.
- `anciens/` : versions précédentes, modèles et générateurs, gardés comme historique. Ils ne suivent pas les corrections ci-dessus.

## Licences

- Matériel (modèles, formes, plans) : **CERN-OHL-S-2.0**, comme Asimov v1.
- Logiciel (générateur, simulation) : **GPL-2.0**, comme Asimov v1.

Voir `NOTICE.md` pour l'origine et les modifications. Projet indépendant, sans lien avec l'équipe d'Asimov ni approbation de sa part.
