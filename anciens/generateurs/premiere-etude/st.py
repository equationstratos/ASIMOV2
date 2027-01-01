import mujoco, numpy as np
P='/tmp/src/g/sim-model/asimov_1_25dof/xml/asimov_1_25dof.xml'
m=mujoco.MjModel.from_xml_path(P); d=mujoco.MjData(m)
def j(n): return m.jnt_qposadr[mujoco.mj_name2id(m,mujoco.mjtObj.mjOBJ_JOINT,n)]
def b(n): return mujoco.mj_name2id(m,mujoco.mjtObj.mjOBJ_BODY,n)
mujoco.mj_forward(m,d)
def extent():
  lo,hi=9,-9
  for g in range(m.ngeom):
    if m.geom_type[g]==7:
      k=m.geom_dataid[g];a=m.mesh_vertadr[k];v=m.mesh_vert[a:a+m.mesh_vertnum[k]]@d.geom_xmat[g].reshape(3,3).T+d.geom_xpos[g]
      lo=min(lo,v[:,2].min());hi=max(hi,v[:,2].max())
  return lo,hi
print('mass',m.body_subtreemass[1],'extent',extent())
for n in ['left_hip_pitch_link','left_knee_link','left_ankle_pitch_link','right_shoulder_pitch_link','right_elbow_link','right_wrist_yaw_link','neck_pitch_link']: print(n,d.xpos[b(n)])
# Static torque: knee flexed q, hip and ankle set so foot is flat and COM is above foot centre.
G=9.81
def pose(knee):
  best=None
  for ank in np.linspace(-.35,0,15):
   for h in np.linspace(-1.55,.3,186):
    base=-(h+knee+ank)
    if abs(base)>1.0: continue
    d.qpos[:]=0; d.qpos[2]=1
    for s,sg in(('left',1),('right',-1)):
      d.qpos[j(s+'_hip_pitch_joint')]=sg*h; d.qpos[j(s+'_knee_joint')]=sg*knee; d.qpos[j(s+'_ankle_pitch_joint')]=sg*ank
    d.qpos[3:7]=[np.cos(base/2),0,np.sin(base/2),0]
    mujoco.mj_kinematics(m,d); mujoco.mj_comPos(m,d)
    f=d.xpos[b('left_ankle_roll_link')]
    e=abs(d.subtree_com[1][0]-(f[0]+.0385)); c=e+.01*abs(base)
    if best is None or c<best[0]: best=(c,h,ank,base,d.qpos.copy(),e)
  return best[5],*best[1:5]
def torq(q,share):
  d.qpos[:]=q; mujoco.mj_forward(m,d)
  M=m.body_subtreemass[1]*G; com=d.subtree_com[1]; out={}
  # sagittal moment about joint = GRF at com x, minus weight of links below
  for jn,bn in(('hip_pitch','left_hip_pitch_link'),('knee','left_knee_link'),('ankle_pitch','left_ankle_pitch_link')):
    B=b(bn); x=d.xpos[B][0]; ms=m.body_subtreemass[B]; cx=d.subtree_com[B][0]
    out[jn]=share*M*(com[0]-x)-ms*G*(cx-x)
  B=b('left_hip_roll_link'); y=d.xpos[B][1]; foot=d.xpos[b('left_ankle_roll_link')][1]
  out['hip_roll_1leg']=M*abs(foot-y) if share<1 else (M-m.body_subtreemass[B]*G)*abs(y)
  return out
for k in (.3,.6,1.0,1.4):
  e,h,a,ba,q=pose(k)
  print('knee',k,'hip %.2f ank %.2f tronc %.2f err %.3f'%(h,a,ba,e),{s:{x:round(float(y),1) for x,y in torq(q,s).items()} for s in(.5,1.)})
# arm horizontal: shoulder pitch, with payload
A=b('left_shoulder_pitch_link'); ids=[i for i in range(m.nbody) if 'left_' in m.body(i).name and any(k in m.body(i).name for k in('shoulder','elbow','wrist'))]
print('arm mass',m.body_subtreemass[A], 'upper',np.linalg.norm(m.body_pos[b('left_shoulder_yaw_link')])+np.linalg.norm(m.body_pos[b('left_elbow_link')]),'fore',.106)
