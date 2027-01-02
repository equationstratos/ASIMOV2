rm -f jf_*.pkl
echo taille cou tang_c epaule roulis_e rot_b coude poignet hanche roulis_h rot_h genou cheville roulis_c | tr ' ' '\n' | xargs -P4 -I{} sh -c "python3 jeux_fin.py $1 {} $2 > jf_{}.txt 2>&1"
cat jf_*.txt | cut -c1-900
