# complet.sh PAL DOSSIER(lettre)
D=sortie/$2; mkdir -p $D; cp gabarit/design.json $D/; cp gabarit/manifest.txt $D/; T=$(python3 -c "import json;print(json.load(open('$D/design.json'))['title'])"); C=$CAD3DB; cp onglets/{course,marche,marche_ancienne}.t* $D/
bash monte2.sh $1 "$T" $D | grep -v OVERL; python3 essai.py $D; python3 affichage.py $D
for t in marche course marche_ancienne; do $C tab.packTables $D "{\"tab\":\"$t\",\"file\":\"t_$t.json\"}" 2>&1 | grep ERROR; done
echo '{"title":"Articulations, jambes, affichage","reason":"Articulations rondes refaites, cuisses plus fortes et mollets plus fins, châssis raccordé et vissé, onglet Affichage."}' > $D/change.json
for t in affichage marche; do timeout 90 $C tab.draw $D "{\"tab\":\"$t\",\"picture\":\"tab_$1_$t.png\"}" > td_$1_$t.txt 2>&1; grep "ERROR\|out of date" td_$1_$t.txt | cut -c1-300; done
echo "fini $1 $(ls $D | wc -l) fichiers $(du -sh $D | cut -f1)"
