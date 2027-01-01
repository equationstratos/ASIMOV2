# monte.sh PAL "TITRE" DOSSIER
D=$3/project; mkdir -p $D; cp --update=none gabarit/{manifest.txt,design.json} $D/; rm -f $D/*.stl.txt $D/*.part.txt; python3 cao.py $1 $D "$2"; rm -rf stl_$1; mkdir -p stl_$1; mv $D/*.stl stl_$1/; $CAD3DB imports.add $D "{\"files\":[\"stl_$1/*.stl\"]}" > i_$1.txt 2>&1; grep -i error i_$1.txt | head
timeout 115 $CAD3DB model.build $D "{\"minutes\":4,\"picture\":{\"file\":\"cad_$1.png\",\"views\":[\"iso\",\"front\"]}}" > b_$1.txt 2>&1; grep "^ERROR\|^OVERL\|^TOTAL\|inside out" b_$1.txt | cut -c1-260 | head -40
python3 essai.py $D; python3 onglet.py $D
python3 - "$D" "$2" "$4" <<'P'
import json,sys
D,t,r=sys.argv[1:]; j=json.load(open(D+'/design.json')); j['title']=t; json.dump(j,open(D+'/design.json','w'),ensure_ascii=False); json.dump({"title":"Jambes droites, angles Asimov, marche","reason":r},open(D+'/change.json','w'),ensure_ascii=False)
P
