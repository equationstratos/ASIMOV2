import bpy,math,numpy as np,sys
from mathutils import Matrix,Vector
PAL=dict(gris=dict(S=(.23,.235,.25),G=(0,.42,.56)),blanc=dict(S=(.62,.63,.65),G=(0,.42,.56)),noir=dict(S=(.045,.045,.05),G=(1,.02,.015)),orange=dict(S=(.62,.62,.63),G=(1,.2,.0)),vert=dict(S=(.13,.155,.085),G=(.12,1,.02)),violet=dict(S=(.12,.035,.26),G=(.45,.02,1)))
VUES={'entre':((-.75,-1.3,.80),(.10,0,.84),95),'dos2':((1.2,2.2,1.1),(0,0,.95),60),'cote2':((3,-.01,.9),(0,-.02,.88),60),'34':((-2.1,-4.4,1.25),(0,0,.875),76),'face':((0,-9,.95),(0,0,.875),136),'profil':((9,-.01,.95),(0,-.03,.875),136),'dos':((0,9,.95),(0,0,.875),136),
'tete':((-.75,-1.2,1.78),(0,-.05,1.62),105),'buste':((-1.0,-2.1,1.62),(0,-.02,1.35),80),'bustef':((0,-3.4,1.4),(0,0,1.33),110),'busted':((.9,2.1,1.6),(0,0,1.33),80),'jambes':((-1.3,-2.6,.75),(0,0,.5),80),'jambesd':((1.3,2.6,.75),(0,0,.5),80),'pied':((-1.1,-1.0,.45),(-.25,-.05,.12),80),'bras':((-1.5,-1.4,1.2),(-.28,-.03,1.13),85),'main':((-1.0,-.9,.95),(-.31,-.12,.86),110)}
def mats(pal):
    o={}
    def mk(k,c,r,met=0,coat=0,em=0):
        x=bpy.data.materials.new(k); x.use_nodes=True; p=x.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=r; p.inputs['Metallic'].default_value=met; p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.12
        if em: p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=em
        o[k]=x
    q=PAL[pal]; mk('S',q['S'],.36,.25,.25); mk('D',(.022,.025,.033) if pal!='noir' else (.02,.02,.023),.34,.3,.2); mk('N',(.012,.013,.017),.3,.2,.4); mk('K',(.007,.0075,.009),.38,.3); mk('M',(.42,.42,.44),.25,.95); mk('V',(.003,.0035,.0045),.06,0,1); mk('G',q['G'],.4,0,0,1.5); mk('X',(.012,.013,.016),.35,.6); mk('A',(.03,.032,.037),.35,.8); mk('B',(.015,.017,.022),.5); mk('W',(.05,.052,.058),.3,.9); return o
def scene(objs,pal,vue,out,W,H,N):
    """objs: (cls, verts mm monde, tris)"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; mt=mats(pal)
    for c,v,t in objs:
        m=bpy.data.meshes.new('m'); m.from_pydata((v*.001).tolist(),[],t.tolist()); m.materials.append(mt[c]); sc.collection.objects.link(bpy.data.objects.new('o',m))
    pos,cible,foc=VUES[vue]; d=Vector(pos)-Vector(cible); a=math.atan2(d.x,-d.y)
    R=Matrix.Rotation(a,4,'Z')
    prof=[(-14,0),(3,0)]+[(3+1.5*math.sin(u),1.5-1.5*math.cos(u)) for u in np.linspace(0,math.pi/2,12)]+[(4.5,9)]
    V=[R@Vector((x,y,z)) for y,z in prof for x in(-14,14)]; F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]
    m=bpy.data.meshes.new('f'); m.from_pydata(V,[],F); m.shade_smooth(); b=bpy.data.materials.new('f'); b.use_nodes=True; p=b.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(.46,.46,.48,1); p.inputs['Roughness'].default_value=.45; m.materials.append(b); sc.collection.objects.link(bpy.data.objects.new('f',m))
    def L(p,c,t,e,col=(1,1,1)):
        l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=t; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); p=R@Vector(p); o.location=p; o.rotation_euler=(Vector(c)-p).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
    L((-2.6,-2.6,3.4),(0,0,1.1),(1.4,2.4),190); L((3.2,-1.4,1.9),(0,0,.9),(.6,3),90,(.92,.95,1)); L((1.8,2.4,2.8),(0,0,1.2),(1,2),170); L((-2.8,1.6,1.7),(0,0,1),(.4,2.6),110); L((0,-.8,4.6),(0,0,.8),(2.5,1.6),90)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.57,.62,1); w.node_tree.nodes['Background'].inputs[1].default_value=.45
    c=bpy.data.cameras.new('c'); c.lens=foc; c.sensor_fit='VERTICAL'; c.sensor_height=30; o=bpy.data.objects.new('c',c); o.location=pos; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o
    sc.render.engine='CYCLES'; sc.cycles.samples=N; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.render.resolution_x,sc.render.resolution_y=W,H; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.filepath=out
    bpy.ops.render.render(write_still=True)
