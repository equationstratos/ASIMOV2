import os; os.environ['IDS']='1'
import col; C=col.Corps(); S={}
for a in range(-20,21,5):
    for b in(-9,-5,0,5,9):
        for x in C.choc(dict(cheville_g=float(a),roulis_c_g=float(b)),['tibia_g','croix_g'],['pied_g','croix_g'],vmin=3): S[x[1:]]=max(S.get(x[1:],0),round(x[0]))
print(S)
