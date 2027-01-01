# monte.sh PAL "TITRE" DOSSIER
D=$3/project; mkdir -p $D; cp --update=none /tmp/g/project/{manifest.txt,design.json} $D/; rm -f $D/*.stl.txt $D/*.part.txt; cd /tmp/t; python3 cao.py $1 $D "$2"; rm -rf /tmp/t/stl_$1; mkdir -p /tmp/t/stl_$1; mv $D/*.stl /tmp/t/stl_$1/; $(cat /tmp/cadpath) imports.add $D "{\"files\":[\"/tmp/t/stl_$1/*.stl\"]}" > /tmp/t/i_$1.txt 2>&1; grep -i error /tmp/t/i_$1.txt | head
timeout 115 $(cat /tmp/cadpath) model.build $D "{\"minutes\":4,\"picture\":{\"file\":\"/tmp/t/cad_$1.png\",\"views\":[\"iso\",\"front\"]}}" > /tmp/t/b_$1.txt 2>&1; grep "^ERROR\|^OVERL\|^TOTAL\|inside out" /tmp/t/b_$1.txt | cut -c1-260 | head -40
python3 /tmp/t/essai.py $D
python3 - "$D" "$2" "$4" <<'P'
import json,sys
D,t,r=sys.argv[1:]; j=json.load(open(D+'/design.json')); j['title']=t; json.dump(j,open(D+'/design.json','w'),ensure_ascii=False); json.dump({"title":"Mécanique Asimov, pieds réduits","reason":r},open(D+'/change.json','w'),ensure_ascii=False)
P
