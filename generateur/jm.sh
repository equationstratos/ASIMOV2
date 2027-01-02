rm -f jf_*.pkl jf_*.txt
echo epaule taille hanche roulis_h cou tang_c roulis_e rot_b coude poignet rot_h genou cheville roulis_c | tr ' ' '\n' | xargs -P3 -I{} sh -c "timeout 700 python3 jeu_mini.py $1 {} $2 > jf_{}.txt 2>&1"
cat jf_*.txt | cut -c1-800
