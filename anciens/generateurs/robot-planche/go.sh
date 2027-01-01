cd /tmp/s; ulimit -v 12000000; timeout 280 python3 -u rend.py tete,torse,bassin,jambe,pied,bras > r.txt 2>&1; cat r.txt
