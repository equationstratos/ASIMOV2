# Contrôle de la version du 2 janvier 2027

Calculs sur le modèle numérique. Rien n'a été fabriqué.

## Contacts et jeux
- Chaque articulation balayée seule sur toute sa plage, entre les pièces qu'elle relie : aucun contact. Les contacts entre membres connus (bras pendant ramené vers le corps, main contre cuisse, jambe contre jambe) restent, comme sur le robot d'origine.
- Cheville sur ses deux axes à la fois : aucun contact.
- Poses combinées tirées au hasard : aucun contact pour la tête et les bras ; cuisse contre bassin quand la jambe est rentrée au-delà d'environ 13° (35 poses sur 150, contre 27 avant la nouvelle cuisse).
- Marche et course enregistrées, rejouées sur les nouvelles formes : aucun contact.
- Jeu entre pièces mobiles : 0,25 à 0,35 mm ou plus presque partout. Plus serré en bout de course : poignet à -90° (0,04 mm), genou à 0° (0,09 mm), tête à +23° (0,17 mm), coque d'épaule (0,19 mm). À ajuster au montage.

## Assemblage
- Retrait pièce par pièce, vis comprises : les 346 pièces des 12 groupes sortent, sans traverser les autres (`generateur/demontage.json`, ordre de démontage ; l'inverse donne l'ordre de montage). Ce contrôle précède les derniers élargissements de jeux, qui ont seulement retiré de la matière.

## Solidité (éléments finis, 6061-T6, limite élastique d'environ 276 MPa)

| Pièce | Marche (MPa) | Choc (MPa) |
|---|---|---|
| Pivot de hanche | 24 | 97 |
| Structure de hanche | 8 | 17 |
| Cuisse | 24 | 47 |
| Tibia | 109 | 263 |
| Croix de cheville | 3 | 7 |
| Pied | 26 | 35 |
| Étrier d'épaule | 25 | 72 |

Le tibia n'a presque pas de marge au choc. À la réception des haies (6,9 fois le poids), il dépasse la limite par endroits (291 MPa) : alliage 7075 ou épaisseurs plus fortes nécessaires. Structure de l'épaule et du torse, vis, soudures, roulements et fatigue : non calculés.

## Essai des mouvements dans 3D Builds
Toutes les poses sont atteintes. Pour l'inclinaison de la tête, la limite de couple du moteur virtuel a été relevée à 1 000 N·m : sous 120 N·m le moteur physique de la page bloquait la tête même avec les contacts coupés. Deux mesures géométriques séparées donnent 0,6 à 0,7 mm de jeu entre la tête et le cou à 8°. Le couple affiché pour cet axe n'a donc pas de sens physique.
