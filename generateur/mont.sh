rm -f m_?.pkl o_?.pkl
for k in 0 1 2 3; do PART=$k ET=$1 python3 rend.py a b c > f1_$k.txt 2>&1 & done; wait
python3 - <<'P'
import pickle
for x in 'mo': pickle.dump(sum([pickle.load(open(f'{x}_{k}.pkl','rb')) for k in range(4)],[]),open(f'{x}.pkl','wb'))
P
grep -h "SANS\|pièces" f1_?.txt
