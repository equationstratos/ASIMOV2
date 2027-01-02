set -e; M=tete,torse,bassin,jambe,pied,bras

(bash haut.sh > rh.txt 2>&1 &); bash bas.sh > rb.txt 2>&1; while ! grep -q FINI rh.txt; do sleep 2; done
cp finir.sh f_.sh; sed -i 's/f_.sh//' f_.sh; bash f_.sh > fin.txt 2>&1; echo TOUT
