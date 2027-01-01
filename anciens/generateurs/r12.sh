cd /tmp/gen; W=/tmp/w12; rm -rf $W; mkdir -p $W/corps $W/te/project $W/es; cp /tmp/corpsv5/{manifest.txt,design.json} $W/corps/; cp /tmp/tetes/project/{manifest.txt,design.json} $W/te/project/
sed "s#^R='.*'#R='$W/corps/'#" gen_v12.py > g_ref12.py; python3 g_ref12.py && python3 tetes_v8.py $W/te/project/ $W/corps $W/es
