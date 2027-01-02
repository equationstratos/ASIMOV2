rm -f etape_s.pkl etape.pkl
STOP=1 python3 rend.py tete,torse,bassin,jambe,pied,bras > st.txt 2>&1; ls -la etape_s.pkl || exit 1
bash tout.sh > tout.txt 2>&1; echo FIN_CHAINE
