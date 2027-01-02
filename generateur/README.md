# Générateur

Python 3.13, `pip install -r requirements.txt`. Tous les scripts se lancent **depuis ce dossier**.

`etape.pkl` contient les formes finales, `m.pkl` leurs maillages allégés, `segments.json` les masses et inerties estimées.

| Étape | Commande |
|---|---|
| Mailler les formes finales | `sh mont.sh etape.pkl`, puis `cp m.pkl m_plein.pkl` et `python3 leger.py` |
| Export GLB | `python3 glb.py gris sortie.glb` |
| Images | `python3 img.py gris 500x900x16 34 profil` ; gros plans : `python3 gros.py o.pkl sortie.png` |
| Pièces à imprimer | `python3 impression.py DOSSIER` |
| Masses et inerties | `python3 masse.py` |
| Solidité | `python3 solide.py 2.5` |

Recalcul complet depuis les formes : `chaine.sh`, `tout.sh`, `fabtout.sh etape.pkl`, `chassis2.py`, `fabtout.sh etape_f1.pkl`, `vistout.sh`, `final.sh`, `reunit.py`, `jeuxfin.sh`, `jeux_combi.py`, `rotule.py`, `renfort.py`, `jeux_combi2.py`, `jm.sh` et `fusion_jeux.py`. L'enchaînement a aussi compris des retouches faites à la main et n'a pas été rejoué d'un seul tenant : pour repartir du robot exact, utilisez `etape.pkl`.

Palettes : `gris`, `blanc`, `noir`, `orange`, `vert`, `violet`.

- Formes : `tete`, `torse`, `bassin`, `bras`, `jambe`, `pied` ; axes, moteurs et structure : `interne.py` ; jeux et découpes : `rend.py` et `retouche*.py`.
- `complet.sh` recrée un projet 3D Builds. Il demande l'outil en ligne de commande de 3D Builds, à indiquer dans la variable `CAD3DB`.
- Les fichiers `.pkl` sont des données Python : n'ouvrez que ceux d'une source à laquelle vous faites confiance.
