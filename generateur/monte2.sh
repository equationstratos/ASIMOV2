# monte2.sh PAL TITRE PROJET : projet 3D Builds complet (onglets Marche et Course conservés depuis /tmp/autre)
D=$3; mkdir -p $D; cp --update=none gabarit/{manifest.txt,design.json} $D/; rm -f $D/*.stl.txt $D/*.part.txt; python3 cao.py $1 $D "$2"
rm -rf stl_$1; mkdir -p stl_$1; mv $D/*.stl stl_$1/; $CAD3DB imports.add $D "{\"files\":[\"stl_$1/*.stl\"]}" > i_$1.txt 2>&1; grep -i error i_$1.txt | head
timeout 200 $CAD3DB model.build $D "{\"minutes\":4,\"picture\":{\"file\":\"cad_$1.png\",\"views\":[\"iso\",\"front\"]}}" > b_$1.txt 2>&1; grep "^ERROR\|^OVERL\|^TOTAL\|inside out" b_$1.txt | cut -c1-260 | head -40
