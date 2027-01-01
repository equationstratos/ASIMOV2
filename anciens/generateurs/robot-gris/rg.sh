cd /tmp/gen; python3 mk_gris.py && { G=/tmp/wg/project; mkdir -p $G; cp /tmp/modele/project/{manifest.txt,design.json} $G/; python3 gen_gris.py $G/; }
