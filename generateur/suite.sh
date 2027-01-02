set -e
for k in "retouche3.py 1" "retouche4.py" "retouche5.py" "retouche6.py" "retouche7.py" "retouche3.py 1" "retouche8.py" "retouche9.py"; do echo "== $k $(date +%T)"; python3 $k; done
python3 rend.py a b c > f1.txt 2>&1; echo FINI
