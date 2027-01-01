# export GLB (mètres, Y vers le haut) : python3 glb.py PALETTE SORTIE ; lit o.pkl
import sys,pickle,re,numpy as np,trimesh
from trimesh.visual.material import PBRMaterial
src=open('rendu.py').read(); PAL=eval(re.search(r'^PAL=(dict\(.*\))$',src,re.M)[1]); pal,out=sys.argv[1:3]; q=PAL[pal]
MAT=dict(S=(q['S'],.36,.25),D=((.022,.025,.033),.34,.3),N=((.012,.013,.017),.3,.2),K=((.007,.0075,.009),.38,.3),M=((.42,.42,.44),.25,.95),V=((.003,.0035,.0045),.06,0),G=(q['G'],.4,0),X=((.012,.013,.016),.35,.6),A=((.03,.032,.037),.35,.8),B=((.015,.017,.022),.5,0))
L={}
for c,v,t in pickle.load(open('o.pkl','rb')): L.setdefault(c,[]).append(trimesh.Trimesh(v*.001,t,process=False))
s=trimesh.Scene()
for c,ms in L.items():
    m=trimesh.util.concatenate(ms); m.merge_vertices(); b,r,me=MAT[c]; v=np.array(m.vertices)[:,[0,2,1]]*[1,1,-1]
    mt=PBRMaterial(name=c,baseColorFactor=[*b,1.],roughnessFactor=r,metallicFactor=me,emissiveFactor=list(b) if c=='G' else None)
    f=np.array(m.faces); n=trimesh.Trimesh(v,f,process=False); n.visual=trimesh.visual.TextureVisuals(material=mt); s.add_geometry(n,geom_name=c)
s.export(out); print(out,s.extents)
