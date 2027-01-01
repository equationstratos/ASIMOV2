import sys,film,numpy as np,mujoco
L,s,d,F=film.rejoue(sys.argv[1],float(sys.argv[2]),sec=6); m=mujoco.MjModel.from_xml_path('m65.xml'); da=mujoco.MjData(m); G=L[:,s.nq+s.nj]/637.6
on=[i for i in range(1500,len(G)-60) if G[i]>0 and G[i-15:i].max()==0][:3]
b=m.body('pied_g').id; gs=[g for g in range(m.ngeom) if m.geom_bodyid[g]==b]
for i in on[:2]:
    print('impact',i,'F/poids tous les 2 ms:',G[i:i+40].round(1))
    H=[]
    for k in range(i-6,i+10):
        da.qpos[:]=L[k,:s.nq]; mujoco.mj_kinematics(m,da); H.append(np.r_[da.geom_xpos[gs][:,2]*1000-6, da.xpos[1][2]*1000])
    H=np.array(H); print('hauteurs mm talon(2) milieu(2) pointe(2) | vz bassin',np.round(np.diff(H[:,6])/2,2)); print(H[::2,:6].round(0)); print('vz pied m/s',np.round(np.diff(H[:,:6],axis=0).mean(1)/2,2))
