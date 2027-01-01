# Rendu studio : python3 studio.py modele.json sortie.png vue [largeur hauteur échantillons]
import bpy,json,sys,math,base64,numpy as np
from mathutils import Matrix,Vector
src,out,vue=sys.argv[1:4]; W,H,N=(list(map(int,sys.argv[4:7]))+[900,1500,48][len(sys.argv[4:7]):])
VUES={'34':((-1.9,-4.6,1.35),(0,0,.875),70),'face':((0,-5.2,1.0),(0,0,.875),70),'dos':((-1.9,-4.6,1.35),(0,0,.875),70),
'buste':((-.95,-2.1,1.72),(0,-.02,1.42),85),'tete':((-.75,-1.35,1.75),(0,-.02,1.6),100),'pied':((-1.3,-1.5,.55),(-.02,0,.16),75),'bras':((1.5,-1.7,1.35),(.2,0,1.17),85),'jambe':((1.55,-1.9,.75),(.13,0,.52),72)}
pos,cible,foc=VUES[vue]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
d=json.load(open(src)); b=lambda s,t:np.frombuffer(base64.b64decode(s),t)
lin=lambda h:[(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(1,3,5))]+[1]
mats={}
def mat(c,m,f):
    k=(c,'visiere' in f,'steel' in m.lower() or '6061' in m)
    if k in mats: return mats[k]
    x=bpy.data.materials.new(str(k)); x.use_nodes=True; p=x.node_tree.nodes['Principled BSDF']; r,g,bl,_=col=lin(c); p.inputs['Base Color'].default_value=col
    sat=max(r,g,bl)-min(r,g,bl)
    if c.lower()=='#19d8ea': p.inputs['Emission Color'].default_value=(.0,.42,.72,1); p.inputs['Emission Strength'].default_value=1.0
    elif c.lower()=='#92969e': p.inputs['Metallic'].default_value=.35; p.inputs['Roughness'].default_value=.36; p.inputs['Coat Weight'].default_value=.3; p.inputs['Coat Roughness'].default_value=.2
    elif k[1]: p.inputs['Base Color'].default_value=(.004,.004,.005,1); p.inputs['Roughness'].default_value=.06; p.inputs['Coat Weight'].default_value=1; p.inputs['Coat Roughness'].default_value=.03
    elif sat>.1 or max(r,g,bl)>.3: p.inputs['Roughness'].default_value=.33; p.inputs['Coat Weight'].default_value=.6; p.inputs['Coat Roughness'].default_value=.12
    elif k[2]: p.inputs['Metallic'].default_value=.9; p.inputs['Roughness'].default_value=.35
    else: p.inputs['Roughness'].default_value=.5
    mats[k]=x; return x
me={}
for o in d['bodies']:
    f=o['file']
    if f in('socle.part','mat.part'): continue
    s=d['shapes'][o['shape']]; key=(o['shape'],o['color'])
    if key not in me:
        v=b(s['positions'],'<f4').reshape(-1,3)*.001; n=b(s['normals'],'<f4').reshape(-1,3); t=b(s['indices'],'<u4').reshape(-1,3)
        m=bpy.data.meshes.new(f); m.from_pydata(v.tolist(),[],t.tolist()); m.shade_smooth(); m.normals_split_custom_set_from_vertices(n.tolist()); m.materials.append(mat(o['color'],o['material'],f)); me[key]=m
    ob=bpy.data.objects.new(o['id'],me[key]); M=np.array(o['matrix'],float).reshape(4,4)
    if abs(M[3,:3]).sum()>1e-9: M=M.T
    M[:3,3]*=.001; ob.matrix_world=(Matrix.Rotation(math.pi,4,'Z') if vue=='dos' else Matrix())@Matrix(M.tolist()); sc.collection.objects.link(ob)
# fond continu
prof=[(-8,0),(3,0)]+[(3+1.5*math.sin(a),1.5-1.5*math.cos(a)) for a in np.linspace(0,math.pi/2,12)]+[(4.5,9)]
sg=1 if pos[1]<0 else -1; V=[(x,sg*y,z) for y,z in prof for x in(-12,12)]; F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]
m=bpy.data.meshes.new('fond'); m.from_pydata(V,[],F); m.shade_smooth(); bg=bpy.data.materials.new('fond'); bg.use_nodes=True; p=bg.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(.42,.43,.45,1); p.inputs['Roughness'].default_value=.55; m.materials.append(bg); sc.collection.objects.link(bpy.data.objects.new('fond',m))
def lampe(p,c,t,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=t; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=(Vector(c)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
lampe((-3,-3*sg,3.4),(0,0,1),(1.6,2.6),170); lampe((3.4,-1.6*sg,1.8),(0,0,.9),(.7,3),75,(.9,.95,1)); lampe((1.6,2.4*sg,3),(0,0,1.2),(1.2,2),120); lampe((-2.8,1.8*sg,1.6),(0,0,1),(.4,2.6),70); lampe((0,-1*sg,4.6),(0,0,.8),(3,2),70)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.53,.58,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
c=bpy.data.cameras.new('c'); c.lens=foc; c.sensor_fit='VERTICAL'; c.sensor_height=30; o=bpy.data.objects.new('c',c); o.location=pos; o.rotation_euler=(Vector(cible)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o
sc.render.engine='CYCLES'; sc.cycles.samples=N; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.render.resolution_x,sc.render.resolution_y=W,H; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.filepath=out
bpy.ops.render.render(write_still=True)
