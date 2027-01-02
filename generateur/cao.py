import pickle,sys,os,struct,json,re,numpy as np,shutil,collections
from lib import H,B
from interne import AX
CEN=('tete','torse','bassin','cou')
pal,D,titre=sys.argv[1:4]
COL=dict(gris='#8f939b',blanc='#d9dbdf',noir='#2e2f34',orange='#dcdcde',vert='#5b6647',violet='#5a3a94')
GLO=dict(gris='#19d8ea',blanc='#19c8f0',noir='#ff2a22',orange='#ff7a1a',vert='#58ee1c',violet='#b02cff')
C={'S':COL[pal],'D':'#292c34' if pal!='noir' else '#1e1f23','N':'#17191e','K':'#141519','M':'#8b8e95','G':GLO[pal],'V':'#08090b','X':'#1b1d22','A':'#33363d','B':'#23262d','W':'#3a3c42'}
d=pickle.load(open('m.pkl','rb')); os.makedirs(D,exist_ok=True)
for f in os.listdir(D):
    if re.search(r'\.(part\.txt|asm\.txt|stl)$|mesh\.txt$',f): os.remove(D+'/'+f)
NS={'tete':'tête','torse':'torse','bassin':'bassin','cuisse':'cuisse','tibia':'jambe','pied':'pied','bras':'bras','avbras':'avant-bras','hanche':'hanche','pivot':'pivot de hanche','croix':'croix de cheville','epaule':'épaule','delto':'deltoïde','main':'main','man_a':'manivelle haute','man_b':'manivelle basse','biel_a':'biellette longue','biel_b':'biellette courte','cou':'cou'}
NT=dict(pad_av_h='Épaule avant (fixe)',pad_ar_h='Épaule arrière (fixe)',pad_petale_h='Épaule dessus (fixe)',coque0='Coque',coque1='Coque 2',joue='Joue et ailette',tempe='Tempe',menton='Mentonnière',nuque='Nuque',dome='Dôme',visiere='Visière',plastron='Plastron',epaulette='Épaulette',cote='Côte',dos='Dorsale',cote_dos='Côte arrière',crete='Crête de hanche',boucle='Avant du bassin',boucle_ar='Arrière du bassin',rotule='Genouillère',dessus='Dessus du pied',pad_av='Épaule avant',pad_ar='Épaule arrière',pad_petale='Épaule dessus',dos_main_s='Dos de main clair')
G=collections.OrderedDict()
for p in d:
    s,n,c=p['seg'],p['nom'],p['cls']; m='_c' if (not p['mir'] and s in CEN) else ''
    if c=='K': k=(s,'mecanique'+m,c)
    elif c=='M' and n[:4]=='roul': k=(s,'roulements'+m,c)
    elif c=='M' and n[:6]=='bielle': k=(s,'structure',c)
    elif c=='M': k=(s,'metal'+m,c)
    elif c=='G': k=(s,'lumiere'+m,c)
    elif c=='D': k=(s,'sombre'+m,c)
    elif n=='calculateur': k=(s,n,c)
    elif c=='X': k=(s,'moteurs'+m,c)
    elif c=='A': k=(s,'structure'+m,c)
    elif c=='B': k=(s,'batterie',c)
    elif c=='W': k=(s,('boulons' if p['nom'][:6]=='vis_ch' else 'vis')+m,c)
    else: k=(s,n,c)
    G.setdefault(k,dict(mir=p['mir'],v=[],t=[],n=0)); g=G[k]; g['v'].append(p['v']); g['t'].append(p['t']+g['n']); g['n']+=len(p['v'])
def stl(f,v,t):
    q=v[t].astype('<f4'); nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12
    a=np.zeros(len(t),dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]); a['n']=nn; a['v']=q
    open(f,'wb').write(b'\0'*80+struct.pack('<I',len(t))+a.tobytes())
w=lambda q:(q[0],-q[1],q[2])
fx=lambda n,o,z,x:f'  frame {n} = place(origin: [{o[0]:.3f} mm, {o[1]:.3f} mm, {o[2]:.3f} mm], z: {z}, x: {x})\n'
JN=[('taille','taille','bassin','torse'),('cou_rotation','cou','torse','cou'),('tete_tangage','tang_c','cou','tete'),
('hanche_tangage','hanche','bassin','hanche'),('hanche_roulis','roulis_h','hanche','pivot'),('hanche_rotation','rot_h','pivot','cuisse'),('genou','genou','cuisse','tibia'),('cheville','cheville','tibia','croix'),('cheville_roulis','roulis_c','croix','pied'),
('epaule_tangage','epaule','torse','epaule'),('epaule_roulis','roulis_e','epaule','delto'),('bras_rotation','rot_b','delto','bras'),('coude','coude','bras','avbras'),('poignet','poignet','avbras','main')]+[z for n in 'ab' for z in((f'manivelle_{n}','man_'+n,'tibia','man_'+n),(f'bielle_{n}','biel_'+n,'man_'+n,'biel_'+n))]
FR={}
HO=lambda q:next(n for n,c in(('mecanique','K'),('structure','A'),('structure','M'),('metal','M')) if (q,n,c) in G)
for n,k,p,c in JN:
    o,z=AX[k]; o=np.array([o[0],-o[1],o[2]]); z=np.array([z[0],-z[1],z[2]]); x=np.array([0,0,1.]) if abs(z[2])<.3 else np.array([1.,0,0]); x=x-z*(x@z); x/=np.linalg.norm(x)
    v=lambda q:'['+', '.join('%.7g'%(e+0) for e in q)+']'; mi=np.array([-1,1,1])
    kp=(p,'mecanique_c' if p in CEN else HO(p)); kc=(c,'mecanique_c' if c in CEN else HO(c))
    if p in CEN and c not in CEN: FR[kp]=FR.get(kp,'')+fx(n+'_g',o,v(z),v(x))+fx(n+'_d',o*mi,v(z*mi),v(x*mi))
    else: FR[kp]=FR.get(kp,'')+fx('vers_'+n,o,v(z),v(x))
    FR[kc]=FR.get(kc,'')+fx('axe',o,v(z),v(x))
for (s,n,c),g in G.items():
    f=f'{s}_{n}'; stl(f'{D}/{f}.stl',np.vstack(g['v']),np.vstack(g['t']))
    t={'roulements':'Roulements','vis':'Vis des coques','boulons':'Boulons du châssis','boulons_c':'Boulons du châssis, centre','vis_c':'Vis centrales','mecanique':'Mécanique','mecanique_c':'Mécanique centrale','metal':'Bagues métal','metal_c':'Bagues métal centrales','lumiere':'Lignes lumineuses','lumiere_c':'Lignes lumineuses centrales','sombre':'Panneaux sombres','sombre_c':'Panneaux sombres centraux','moteurs':'Moteurs','moteurs_c':'Moteur central','structure':'Structure','structure_c':'Structure centrale','batterie':'Batterie 13S5P','calculateur':'Calculateurs'}.get(n) or NT.get(n) or n.replace('_',' ').capitalize()
    mat={'M':'"304 stainless"' if n[:4]=='roul' else '"PETG"','X':'"6061 aluminum"','A':'"6061 aluminum"','W':'"304 stainless"','G':'"PETG"','V':'"PETG"'}.get(c,'"PETG"')
    open(f'{D}/{f}.part.txt','w').write(f'partdown 3\npart "{t}, {NS[s]}" {{\n  material {mat}\n  color "{C[c]}"\n'+('  bought\n' if c in 'XWB' or n[:4]=='roul' else '  made by machine\n' if c=='A' else '  made by print(walls: 3, infill: 15)\n')+f'  corps = import("{f}.stl")\n'+fx('base',(0,0,0),'[0, 0, 1]','[1, 0, 0]')+fx('miroir',(0,0,0),'[0, 0, 1]','[-1, 0, 0]')+FR.get((s,n),'')+'}\n')
a=[f'partdown 3\nassembly "{titre}" {{']; k=0
main=CEN
u=lambda v,f,m=False:a.append(f'  use {v} = part("{f}.part"'+(', mirror: yz' if m else '')+')')
from col import LIM
a.append('  // Corps')
for q in CEN: u(q,q+'_mecanique_c')
for n,k_,p,c in JN:
    if k_ not in LIM: continue
    lo_,hi=LIM[k_]
    if c in CEN: a.append(f'  joint {n} = revolute({p}.vers_{n}, {c}.axe, same_way: true, limit: {lo_}..{hi} deg, at: 0 deg)')
for z in 'gd':
    m=z=='d'; a.append('  // Côté '+('droit' if m else 'gauche'))
    L_=[q for q in JN if q[3] not in CEN]
    for n,k_,p,c in L_: u(f'{c}_{z}',c+'_'+HO(c),m)
    for n,k_,p,c in L_:
        if k_ not in LIM: a.append(f'  joint {n}_{z} = revolute({p}_{z}.vers_{n}, {c}_{z}.axe, same_way: true, follows: cheville_{z}, ratio: {1 if k_[:3]=="man" else -1})'); continue
        lo_,hi=LIM[k_]; lo_,hi=(-hi,-lo_) if m else (lo_,hi)
        a.append(f'  joint {n}_{z} = revolute('+(f'{p}.{n}_{z}' if p in CEN else f'{p}_{z}.vers_{n}')+f', {c}_{z}.axe, same_way: true, limit: {lo_}..{hi} deg, at: 0 deg)')
for (s,n,c),g in G.items():
    f=f'{s}_{n}'
    if s in CEN:
        if n=='mecanique_c': continue
        L=[(f+'_g' if g['mir'] else f+'_',s,False)]+([(f+'_d',s,True)] if g['mir'] else [])
    else:
        if n==HO(s): continue
        L=[(f+'_g',s+'_g',False),(f+'_d',s+'_d',True)]
    for v,host,m in L:
        u(v,f,m); k+=1
        # côté droit : l'hôte est lui-même un miroir (membres) ou non (corps)
        a.append(f'  joint f{k} = fixed({host}.{"miroir" if m and s not in main else "base"}, {v}.{"miroir" if m else "base"}, same_way: true)')
a.append('}'); open(D+'/main.asm.txt','w').write('\n'.join(a)+'\n')
print(len(G),'fichiers',k+26,'pièces',sum(os.path.getsize(D+'/'+f) for f in os.listdir(D) if f.endswith('.stl'))//1024,'Ko')
