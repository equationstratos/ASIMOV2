# Générateur

Python 3.13, `pip install -r requirements.txt`. Tous les scripts se lancent **depuis ce dossier**.

| Étape | Commande | Durée |
|---|---|---|
| Repartir de l'état final fourni (`etape.pkl`) | `python3 rend.py a b c` | 20 s, recrée `m.pkl` et `o.pkl` |
| Tout recalculer depuis les formes | `sh go.sh`, puis `retouche.py`, `retouche2.py`, `retouche3.py 1`, `retouche4.py` à `retouche7.py`, `retouche3.py 1`, `retouche8.py`, `retouche9.py` | environ 20 min |
| Export GLB | `python3 glb.py gris sortie.glb` | |
| Images | `python3 vue.py o.pkl gris 34,face,profil,dos image` | |
| Collisions | `python3 col.py` ; `python3 combi.py` | |
| Marche à 65 kg | `PA='{"BAS": 0.011, "L": 0.111, "SW": 0.027, "KX": 2.62, "KP": 1.85, "KB": 770, "DS": 0.19, "AV": -0.018, "AX": 0.006, "KF": 1.17}' python3 marche.py 65 .19 .58 0 60` | |
| Solidité | `python3 solide.py` | |

Palettes : `gris`, `blanc`, `noir`, `orange`, `vert`, `violet`.

- Formes : `tete`, `torse`, `bassin`, `bras`, `jambe`, `pied` ; axes, moteurs et structure : `interne.py` ; jeux et découpes : `rend.py` et `retouche*.py`.
- `etape0.pkl` est l'état avant retouches, lu par `retouche9.py`. Après un recalcul complet, copiez `etape.pkl` vers `etape0.pkl` avant la première retouche.
- `monte.sh` recrée un projet 3D Builds. Il demande l'outil en ligne de commande de 3D Builds, à indiquer dans la variable `CAD3DB`.
- Les fichiers `.pkl` sont des données Python : n'ouvrez que ceux d'une source à laquelle vous faites confiance.
