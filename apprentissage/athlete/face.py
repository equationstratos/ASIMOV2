# allure vue de face : python face.py pol vitesse [pol vitesse ...]. Repère : x = gauche du robot, largeur des hanches 30,4 cm
import sys,numpy as np,mujoco,film
m=mujoco.MjModel.from_xml_path('m65.xml'); d=mujoco.MjData(m); bi=lambda n:m.body(n).id; q=lambda n:m.jnt_qposadr[m.joint(n).id]
def mes(f,v,**k):
    L,s,e,F=film.rejoue(f,v,**k); L=L[len(L)//2:][::5]; R=[]
    for l in L:
        d.qpos[:]=l[:m.nq]; mujoco.mj_kinematics(m,d); x=d.xpos; B=d.xmat[bi('bassin')].reshape(3,3); y=np.arctan2(B[1,0],B[0,0]); T=d.xmat[bi('torse')].reshape(3,3); lat=np.array([np.cos(y),np.sin(y),0]); c=x[bi('bassin')]
        g=lambda n:(x[bi(n)]-c)@lat*100
        R.append([g('cuisse_g'),g('tibia_g'),g('croix_g'),-g('cuisse_d'),-g('tibia_d'),-g('croix_d'),np.degrees(np.arcsin(B[2,0])),np.degrees(np.arcsin(T[2,0])),np.degrees(y),c[0]*100,c[2]*100]+[np.degrees(l[q(n)]) for n in('roulis_h_g','roulis_h_d','rot_h_g','rot_h_d','hanche_g','genou_g','epaule_g','coude_g','epaule_d','taille')]+[l[m.nq+s.nj],l[m.nq+s.nj+1]])
    R=np.array(R); a=R[:,-2]>60; b=R[:,-1]>60; p=lambda i,w=slice(None):f"{R[w,i].mean():.1f}[{R[w,i].min():.0f};{R[w,i].max():.0f}]"
    print(f,v,'fin',e,'f',round(float(F),2)); print('  appui G : hanche',p(0,a),'genou',p(1,a),'cheville',p(2,a),'| appui D :',p(3,b),p(4,b),p(5,b)); print('  vol G : genou',p(1,~a),'cheville',p(2,~a)); print('  bassin penché',p(6),'torse penché',p(7),'cap',p(8),'hauteur',p(10)); print('  ',' '.join(f'{n}:{p(11+i)}' for i,n in enumerate(['roulis_g','roulis_d','rot_g','rot_d','hanche','genou','epaule_g','coude','epaule_d','taille'])),flush=True)
    return R
if __name__=='__main__':
    for i in range(1,len(sys.argv),2): mes(sys.argv[i],float(sys.argv[i+1]))
