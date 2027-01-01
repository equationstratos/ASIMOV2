cd /tmp/t; ulimit -v 14000000; timeout 1500 python3 -u rend.py tete,torse,bassin,jambe,pied,bras > r.txt 2>&1; cat r.txt
