import sys,examen,numpy as np
for f,v in((sys.argv[1],1.2),(sys.argv[2],2.3)):
    for k in(0,.3,.6):
        R=examen.examen(f,v,n=64,sec=60,verb=0,P=dict(accel=k),seed=9); w=R['debout']; print(f"{v} m/s, retour {k}: {R['vr'][w].mean()*58:.0f} m parcourus, écart moyen {R['lat'][w].mean():+.2f} m (vers la gauche si +), écart type {R['lat'][w].std():.2f}, max {abs(R['lat'][w]).max():.2f}, debout {w.sum()}/64",flush=True)
