import pickle,sys,os,struct,json,re,numpy as np,shutil,collections
from lib import H,B
pal,D,titre=sys.argv[1:4]
COL=dict(gris='#8f939b',blanc='#d9dbdf',noir='#2e2f34',orange='#dcdcde',vert='#5b6647',violet='#5a3a94')
GLO=dict(gris='#19d8ea',blanc='#19c8f0',noir='#ff2a22',orange='#ff7a1a',vert='#58ee1c',violet='#b02cff')
C={'S':COL[pal],'D':'#292c34' if pal!='noir' else '#1e1f23','N':'#17191e','K':'#141519','M':'#8b8e95','G':GLO[pal],'V':'#08090b'}
d=pickle.load(open('/tmp/s/m.pkl','rb')); os.makedirs(D,exist_ok=True)
for f in os.listdir(D):
    if re.search(r'\.(part\.txt|asm\.txt|stl)$|mesh\.txt$',f): os.remove(D+'/'+f)
NS={'tete':'tête','torse':'torse','bassin':'bassin','cuisse':'cuisse','tibia':'jambe','pied':'pied','bras':'bras','avbras':'avant-bras'}
NT=dict(coque0='Coque',coque1='Coque 2',joue='Joue et ailette',tempe='Tempe',menton='Mentonnière',nuque='Nuque',dome='Dôme',visiere='Visière',plastron='Plastron',epaulette='Épaulette',cote='Côte',dos='Dorsale',cote_dos='Côte arrière',crete='Crête de hanche',boucle='Avant du bassin',boucle_ar='Arrière du bassin',rotule='Genouillère',dessus='Dessus du pied',pad_av='Épaule avant',pad_ar='Épaule arrière',pad_petale='Épaule dessus',dos_main_s='Dos de main clair')
G=collections.OrderedDict()
for p in d:
    s,n,c=p['seg'],p['nom'],p['cls']; m='_c' if (not p['mir'] and s in('tete','torse','bassin')) else ''
    if c=='K': k=(s,'mecanique'+m,c)
    elif c=='M': k=(s,'metal'+m,c)
    elif c=='G': k=(s,'lumiere'+m,c)
    elif c=='D': k=(s,'sombre'+m,c)
    else: k=(s,n,c)
    G.setdefault(k,dict(mir=p['mir'],v=[],t=[],n=0)); g=G[k]; g['v'].append(p['v']); g['t'].append(p['t']+g['n']); g['n']+=len(p['v'])
def stl(f,v,t):
    q=v[t].astype('<f4'); nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12
    a=np.zeros(len(t),dtype=[('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]); a['n']=nn; a['v']=q
    open(f,'wb').write(b'\0'*80+struct.pack('<I',len(t))+a.tobytes())
w=lambda q:(q[0],-q[1],q[2])
J={'taille':w(H(0,1220,838)),'cou':w(H(0,1208,372)),'epaule':w(H(210,1165,470)),'coude':w(H(345,1136,752)),'hanche':w(H(110,1200,1052)),'genou':w(B(188,1135,554)),'cheville':w(B(259,1062,1103))}
fx=lambda n,o,z,x:f'  frame {n} = place(origin: [{o[0]:.3f} mm, {o[1]:.3f} mm, {o[2]:.3f} mm], z: {z}, x: {x})\n'
def lat(n): o=J[n]; return fx(n+'_g',o,'[1, 0, 0]','[0, 0, 1]')+fx(n+'_d',(-o[0],o[1],o[2]),'[-1, 0, 0]','[0, 0, 1]')
FR={('torse','mecanique_c'):fx('axe',J['taille'],'[0, 0, 1]','[1, 0, 0]')+fx('cou',J['cou'],'[0, 0, 1]','[1, 0, 0]')+lat('epaule'),
('bassin','mecanique_c'):fx('taille',J['taille'],'[0, 0, 1]','[1, 0, 0]')+lat('hanche'),('tete','mecanique_c'):fx('axe',J['cou'],'[0, 0, 1]','[1, 0, 0]'),
('cuisse','mecanique'):fx('axe',J['hanche'],'[1, 0, 0]','[0, 0, 1]')+fx('genou',J['genou'],'[1, 0, 0]','[0, 0, 1]'),
('tibia','mecanique'):fx('axe',J['genou'],'[1, 0, 0]','[0, 0, 1]')+fx('cheville',J['cheville'],'[1, 0, 0]','[0, 0, 1]'),
('pied','mecanique'):fx('axe',J['cheville'],'[1, 0, 0]','[0, 0, 1]'),
('bras','mecanique'):fx('axe',J['epaule'],'[1, 0, 0]','[0, 0, 1]')+fx('coude',J['coude'],'[1, 0, 0]','[0, 0, 1]'),
('avbras','mecanique'):fx('axe',J['coude'],'[1, 0, 0]','[0, 0, 1]')}
for (s,n,c),g in G.items():
    f=f'{s}_{n}'; stl(f'{D}/{f}.stl',np.vstack(g['v']),np.vstack(g['t']))
    t={'mecanique':'Mécanique','mecanique_c':'Mécanique centrale','metal':'Bagues métal','metal_c':'Bagues métal centrales','lumiere':'Lignes lumineuses','lumiere_c':'Lignes lumineuses centrales','sombre':'Panneaux sombres','sombre_c':'Panneaux sombres centraux'}.get(n) or NT.get(n) or n.replace('_',' ').capitalize()
    mat={'M':'"6061 aluminum"','G':'"PETG"','V':'"PETG"'}.get(c,'"PETG"')
    open(f'{D}/{f}.part.txt','w').write(f'partdown 3\npart "{t}, {NS[s]}" {{\n  material {mat}\n  color "{C[c]}"\n'+('  made by print(walls: 3, infill: 15)\n' if c!='M' else '')+f'  corps = import("{f}.stl")\n'+fx('base',(0,0,0),'[0, 0, 1]','[1, 0, 0]')+fx('miroir',(0,0,0),'[0, 0, 1]','[-1, 0, 0]')+FR.get((s,n),'')+'}\n')
a=[f'partdown 3\nassembly "{titre}" {{']; k=0
main={'bassin':'bassin','torse':'torse','tete':'tete'}
u=lambda v,f,m=False:a.append(f'  use {v} = part("{f}.part"'+(', mirror: yz' if m else '')+')')
a.append('  // Corps'); u('bassin','bassin_mecanique_c'); u('torse','torse_mecanique_c'); u('tete','tete_mecanique_c')
a.append('  joint taille = revolute(bassin.taille, torse.axe, same_way: true, limit: LIM_T, at: 0 deg)\n  joint cou = revolute(torse.cou, tete.axe, same_way: true, limit: LIM_C, at: 0 deg)')
LIM=json.load(open('/tmp/s/lim.json')) if os.path.exists('/tmp/s/lim.json') else dict(taille=(-24,24),cou=(-45,45),hanche=(-60,20),genou=(0,70),cheville=(-15,15),epaule=(-120,40),coude=(-60,20))
LIM['coude']=(-40,15)
a[-1]=a[-1].replace('LIM_T','%d..%d deg'%tuple(LIM['taille'])).replace('LIM_C','%d..%d deg'%tuple(LIM['cou']))
for z in 'gd':
    m=z=='d'; a.append('  // Côté '+('droit' if m else 'gauche'))
    for s in('cuisse','tibia','pied','bras','avbras'): u(f'{s}_{z}',f'{s}_mecanique',m)
    for j,p,c in(('hanche',f'bassin.hanche_{z}','cuisse'),('genou',f'cuisse_{z}.genou','tibia'),('cheville',f'tibia_{z}.cheville','pied'),('epaule',f'torse.epaule_{z}','bras'),('coude',f'bras_{z}.coude','avbras')):
        lo_,hi=LIM[j]; lo_,hi=(-hi,-lo_) if m else (lo_,hi); a.append(f'  joint {j}_{z} = revolute({p}, {c}_{z}.axe, same_way: true, limit: {lo_}..{hi} deg, at: 0 deg)')
for (s,n,c),g in G.items():
    f=f'{s}_{n}'
    if s in('tete','torse','bassin'):
        if n=='mecanique_c': continue
        L=[(f+'_g' if g['mir'] else f+'_',s,False)]+([(f+'_d',s,True)] if g['mir'] else [])
    else:
        if n=='mecanique': continue
        L=[(f+'_g',s+'_g',False),(f+'_d',s+'_d',True)]
    for v,host,m in L:
        u(v,f,m); k+=1
        # côté droit : l'hôte est lui-même un miroir (membres) ou non (corps)
        a.append(f'  joint f{k} = fixed({host}.{"miroir" if m and s not in main else "base"}, {v}.{"miroir" if m else "base"}, same_way: true)')
a.append('}'); open(D+'/main.asm.txt','w').write('\n'.join(a)+'\n')
print(len(G),'fichiers',k+13,'pièces',sum(os.path.getsize(D+'/'+f) for f in os.listdir(D) if f.endswith('.stl'))//1024,'Ko')
