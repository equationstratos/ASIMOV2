import mujoco,trimesh,numpy as np,json,fast_simplification as fs
P='/tmp/src/g/sim-model/asimov_1_25dof/xml/asimov_1_25dof.xml'
m=mujoco.MjModel.from_xml_path(P);d=mujoco.MjData(m)
def j(n): return m.jnt_qposadr[mujoco.mj_name2id(m,mujoco.mjtObj.mjOBJ_JOINT,n)]
mesh={}
for g in range(m.ngeom):
  if m.geom_type[g]!=7: continue
  k=m.geom_dataid[g];a=m.mesh_vertadr[k];f0=m.mesh_faceadr[k]
  R=np.zeros(9);mujoco.mju_quat2Mat(R,m.geom_quat[g])
  v=m.mesh_vert[a:a+m.mesh_vertnum[k]]@R.reshape(3,3).T+m.geom_pos[g]
  t=trimesh.Trimesh(v,m.mesh_face[f0:f0+m.mesh_facenum[k]])
  if len(t.faces)>45000: t=trimesh.Trimesh(*fs.simplify(t.vertices.astype('f4'),t.faces,target_count=45000))
  mesh[m.body(m.geom_bodyid[g]).name]=dict(v=np.round(t.vertices,4).ravel().tolist(),f=t.faces.ravel().tolist())
def pose(**q):
  mujoco.mj_resetData(m,d)
  for s,sg in(('left',1),('right',-1)):
    for k,v in q.items():
      v=v[0 if s=='left' else 1] if isinstance(v,tuple) else v
      d.qpos[j(f'{s}_{k}_joint')]=sg*v
  mujoco.mj_forward(m,d)
  return {m.body(i).name:dict(p=d.xpos[i].tolist(),q=d.xquat[i].tolist()) for i in range(1,m.nbody)}
poses=dict(zero=pose(elbow=.785398),stand=pose(shoulder_roll=-.18,elbow=.25,hip_roll=0),
 action=pose(hip_pitch=(-.55,.15),knee=(.75,.35),ankle_pitch=(-.2,-.35),shoulder_pitch=(.45,-.6),shoulder_roll=-.35,elbow=(.9,.7)))
json.dump(dict(mesh=mesh,poses=poses),open('data.json','w'))
z=poses['zero']
for n in z: print(n,np.round(z[n]['p'],3),np.round(z[n]['q'],2))
print({n:np.round(poses['stand'][n]['p'],3).tolist() for n in('left_elbow_link','left_wrist_yaw_link')})
for n in ('left_elbow_link','left_wrist_yaw_link'):
  v=np.array(mesh[n]['v']).reshape(-1,3);print(n,v.min(0),v.max(0))
