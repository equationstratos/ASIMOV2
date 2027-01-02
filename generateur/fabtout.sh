rm -f etape_f0_*.pkl demontage_*.json
for g in hanche,avbras bassin,cuisse,cou,epaule tibia,pied torse,bras,main,tete; do python3 -u fab.py $1 $g > fab_${g%%,*}.txt 2>&1 & done; wait
