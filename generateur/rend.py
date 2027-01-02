import sys,time,pickle,os,importlib
import lib; from lib import *
def resout(P):
    pr={'G':0,'V':1,'M':2,'S':3,'N':4,'D':4,'X':4.5,'B':4.6,'A':4.7,'K':5}; segs={}
    for p in P: segs.setdefault(p['seg'],[]).append(p)
    bb=lambda m:m.bounding_box(); hit=lambda a,b:all(a[i]<b[i+3] and b[i]<a[i+3] for i in range(3))
    for l in segs.values():
        l.sort(key=lambda p:pr[p['cls']]); done=[]
        for p in l:
            m=p['m']
            for q in done:
                if m.num_tri() and hit(bb(m),bb(q)):
                    m=m-q; m.num_tri()
                    if p['nom'] in('arete','pont_ar','facade','dos_main','coude_bloc','chape_t') or (p['seg'],p['nom']) in(('bassin','coeur'),('tibia','coeur')):
                        for d in ((.4,0,0),(-.4,0,0),(0,.4,0),(0,-.4,0),(0,0,.4),(0,0,-.4)): m=m-q.translate(d); m.num_tri()
            p['m']=m
            if m.num_tri(): done.append(m)
            if m.num_tri() and p['mir']: x=MX(m); x.num_tri(); done.append(x)
    for p in P:
        # éclats
        c=[x for x in p['m'].decompose() if x.volume()>60]; p['m']=Manifold.compose(c) if c else None
import trimesh,json
w=lambda q:np.array([q[0],q[1],q[2]])   # repère auteur (y avant)
from interne import AX,internes
JT={'taille':('bassin','torse',(-90,90)),'cou':('torse','cou,tete',(-90,90)),'tang_c':('cou,torse','tete',(-20,23)),
'epaule':('torse','epaule,delto,bras',(-186,44)),'roulis_e':('epaule,torse','delto,bras',(-16,74)),'rot_b':('delto,epaule,torse','bras',(-90,90)),'coude':('bras,delto','avbras',(-84,36)),'poignet':('avbras','main',(-90,90)),
'hanche':('bassin','hanche,pivot,cuisse',(-90,90)),'roulis_h':('hanche,bassin','pivot,cuisse',(-45,45)),'rot_h':('pivot,hanche,bassin','cuisse',(-45,45)),'genou':('cuisse','tibia',(0,86)),'cheville':('tibia','croix,pied',(-20,20)),'roulis_c':('croix,tibia','pied',(-9,9))}
CENTRE=('taille','cou','tang_c')
JT={k:(a.split(','),b.split(','),AX[k][0],AX[k][1],l) for k,(a,b,l) in JT.items()}
REL={'bras':{'moyeu':'epaule',**{n:'delto' for n in('ep_av','ep_avm','ep_avg','ep_ar','ep_arm','ep_arg','ep_axe')},**{n:'delto' for n in('pad_av','pad_ar','pad_bande','pad_petale','fil_pad'  ,'tete_ep')},**{n+'_h':'epaule' for n in('pad_av','pad_ar','pad_bande','pad_petale','fil_pad')}},
'avbras':{'coudiere':'bras'},'cuisse':{n:'hanche' for n in('moyeu','moyeu_m','arc')},'tete':{n:'cou' for n in('cou','verin0','verin1','tige0','tige1','gorge','cou_plaque','cou_plaque_ar','cable_cou','cable_cou2')}}
def relabel(P):
    for p in P:
        s,n=p['seg'],p['nom']; p['o']=s
        if n in REL.get(s,{}): p['seg']=REL[s][n]
        if s=='avbras' and (n in('poignet','poignet_m','paume','dos_main','dos_main_s') or n[0]=='d' and n[1:2].isdigit() or n.startswith('pouce')): p['seg']='main'
        if s=='bras' and n in('coude_e','coude_i','coude_me','coude_mi','coude_ge','coude_gi'): p['seg']='avbras'
        if s=='cuisse' and n in('genou_e','genou_i','genou_me','genou_mi','genou_ge','genou_gi'): p['seg']='tibia'
HOL={'chape_m','coudiere','garde_ar','genou_ar','coude_bloc','chape','dos_tibia','mollet_ar','arc','sacrum','pont_ar','crane_bas','machoire','talon','carter_bas','facade','moyeu_m','moyeu','cote','genou_arm','coque1','arete'}
def loge(P,ext):
    """internes : rognés par les coques (perte signalée), puis logés dans le noir"""
    G=[{'bassin'},{'hanche','pivot','cuisse'},{'tibia','man_a','man_b','biel_a','biel_b'},{'croix','pied','biel_a','biel_b'},{'torse'},{'epaule','delto','bras'},{'avbras','main'},{'cou','tete'},{'cuisse','tibia'},{'bras','avbras'},{'torse','cou'}]
    N=ext; ROND=('tourillon','roul','joue_genou','etrier','manivelle','bielle','croix','axe_')
    for p in N:   # paliers, roulements et biellettes restent entiers : ce sont les coques qui cèdent
        if not p['nom'].startswith(ROND): continue
        for g in G:
            if p['seg'] not in g: continue
            for q in P:
                if q['seg'] in g and q['cls']!='K' and q['m'] is not None and hit(bb(p['m']),bb(q['m'])) and (p['m']^q['m']).volume()>1:
                    v0=q['m'].volume()
                    for d in ((0,0,0),(.8,0,0),(-.8,0,0),(0,.8,0),(0,-.8,0),(0,0,.8),(0,0,-.8)): q['m']=q['m']-p['m'].translate(d); q['m'].num_tri()
                    print('  cede',q['seg'],q['nom'],'pour',p['nom'],round(v0-q['m'].volume()))
    for g in G:
        for p in N:
            if p['seg'] not in g: continue
            v0=p['m'].volume(); qui=[]
            for q in P:
                if q['seg'] in g and q['cls']!='K' and q['nom'] not in HOL and q['m'] is not None:
                    for mq in (q['m'],MX(q['m'])) if q['mir'] and not p['mir'] else (q['m'],):
                        if hit(bb(p['m']),bb(mq)):
                            x=(p['m']^mq).volume()
                            if x>5: qui.append((round(x/1000,1),q['nom'],[round(e) for e in (p['m']^mq).bounding_box()])); p['m']=p['m']-mq; p['m'].num_tri()
            v1=p['m'].volume()
            if p['cls']=='A':
                c=p['m'].decompose(); mx=max(x.volume() for x in c); p['m']=Manifold.compose([x for x in c if x.volume()>.04*mx])
            if v1<v0*.995: print('ROGNE %s/%s %.1f%%'%(p['seg'],p['nom'],100*(1-v1/v0)),sorted(qui,reverse=True)[:5])
        for q in P:
            if (q['cls']!='K' and q['nom'] not in HOL) or q['m'] is None or q['seg'] not in g: continue
            m=q['m']
            for p in N:
                if p['seg'] not in g: continue
                for mp in (p['m'],MX(p['m'])) if p['mir'] and not q['mir'] else (p['m'],):
                    if hit(bb(m),bb(mp)):
                        for d in ((0,0,0),(.8,0,0),(-.8,0,0),(0,.8,0),(0,-.8,0),(0,0,.8),(0,0,-.8)): m=m-mp.translate(d); m.num_tri()
            q['m']=m if m.num_tri() else None
            if q['m'] is None: print('noir disparu',q['seg'],q['nom'])
    for i,p in enumerate(N):
        for q in N[:i]:
            if hit(bb(p['m']),bb(q['m'])):
                x=(p['m']^q['m']).volume()
                if x>20: print('INTERNE',p['seg'],p['nom'],q['seg'],q['nom'],round(x)); 
                for d in ([(0,0,0)] if p['seg']==q['seg'] else [(0,0,0),(.4,0,0),(-.4,0,0),(0,.4,0),(0,-.4,0),(0,0,.4),(0,0,-.4)]): p['m']=p['m']-q['m'].translate(d); p['m'].num_tri()
def tourne(m,o,ax,a):
    # +a dans le repère monde (y arrière) = -a dans le repère auteur
    a=-math.radians(a); k=A(ax); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); R=np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K; o=A(o)
    return m.transform(np.column_stack([R,o-R@o]))
bb=lambda m:m.bounding_box(); hit=lambda a,b:all(a[i]<b[i+3] and b[i]<a[i+3] for i in range(3))
def pieces(P,s,tout=True):
    l=[]
    for p in P:
        if p['seg'] in s and p['m'] is not None and p['m'].num_tri():
            l.append((p,p['m']))
            if p['mir'] and tout: l.append((p,MX(p['m'])))
    return l
def degage(P):
    c=lambda a,b,r:cyl(a,b,r,ch=.01,n=64)
    ep=H(0,1165,470); co=H(0,1136,752); ge=B(0,1135,554); X=lambda o,x0,x1,r:c((x0,o[1],o[2]),(x1,o[1],o[2]),r)
    N=H(0,1208,0); col=c((0,N[1],H(0,0,440)[2]),(0,N[1],H(0,0,322)[2]),64); anneau=c((0,N[1],H(0,0,460)[2]),(0,N[1],H(0,0,344)[2]),140)-c((0,N[1],H(0,0,470)[2]),(0,N[1],H(0,0,330)[2]),62.5)
    Zb=[X(ep,140,187.5,68.5)]; Z={'bras':Zb,'delto':Zb,'epaule':Zb,'avbras':[X(co,236,302,33.5),X(co,248,291,42)],'tibia':[X(ge,86,125,53.5),X(ge,120,206,50),X(ge,202,232,53.5)],'tete':[anneau]}
    for p in P:
        if p['m'] is None: continue
        L=Z.get(p['seg'],[]) if p['cls'] not in 'XAB' else []
        if p['seg']=='torse' and p['nom'] in('col','epaulette','plastron','dos','trapeze','coeur'): L=[col]
        for z in L: p['m']=p['m']-z; p['m'].num_tri()
        if not p['m'].num_tri(): p['m']=None; print('dégagé en entier',p['seg'],p['nom'])
def gros(m,g=.9):
    m=m.hull().simplify(.08); return Manifold.batch_boolean([m.translate(d) for d in((g,0,0),(-g,0,0),(0,g,0),(0,-g,0),(0,0,g),(0,0,-g))],m3.OpType.Add).hull().simplify(.08)
def neuf(m):
    x=m.to_mesh64(); r=Manifold(m3.Mesh64(np.array(x.vert_properties)[:,:3],np.array(x.tri_verts).astype(np.uint64))); return r if r.num_tri() and r.status()==m3.Error.NoError else m
def sauve(P,f):
    S_=[]
    for p in P:
        if p['m'] is None: continue
        me=p['m'].to_mesh64(); S_.append({**{k:p[k] for k in p if k!='m'},'mv':np.array(me.vert_properties)[:,:3],'mt':np.array(me.tri_verts)})
    pickle.dump(S_,open(f,'wb'))
def lit(f): return [{**{k:p[k] for k in p if k not in('mv','mt')},'m':Manifold(m3.Mesh64(p['mv'],p['mt'].astype(np.uint64)))} for p in pickle.load(open(f,'rb'))]
def jeux(P,pas=9):
    """creuse la mécanique noire là où passent les coques voisines, sur toute la course"""
    JS=os.environ.get('JSET'); HAUT=('taille','cou','tang_c','epaule','roulis_e','rot_b','coude','poignet')
    for j,(a,b,o,ax,(lo_,hi)) in JT.items():
        if JS and JS not in('haut','bas') and j not in JS.split(','): continue
        if JS=='haut' and j not in HAUT or JS=='bas' and j in HAUT and j!='taille': continue
        t1=time.time(); lat=j not in CENTRE; ps_=5 if j in('rot_h','roulis_e','roulis_h') else 4 if j in('tang_c','rot_h','roulis_h','roulis_e') else 8 if j=='rot_b' else 5 if j in('poignet','coude','genou','cheville','roulis_c') else 10 if j=='epaule' else 3 if j=='cou' else pas; ang=sorted(set(np.linspace(lo_,hi,int((hi-lo_)/ps_)+2).round(2).tolist()+[0]))
        def creuse(cibles,outils,sg,g):
            def pr_(q,mq):
                if q and q['cls'] in 'XA':
                    h_=mq.hull()
                    if mq.volume()>.93*h_.volume() or q['nom'] in('plaque',): return gros(mq,.7)
                return mq.simplify(.1) if mq.num_tri()>250 else mq
            outils=[(q,pr_(q,mq)) for q,mq in outils]
            for p in cibles:
                m=p['m']
                if m is None: continue
                for x in ang:
                    for q,mq in outils:
                        t=tourne(mq,o,ax,sg*x)
                        if not hit(bb(m),bb(t)): continue
                        for d in (g if x==0 or j in('roulis_c','cheville','rot_b','coude','genou','poignet','tang_c','epaule') else g[:1]): 
                            m=m-t.translate(d); m.num_tri()
                            if not m.num_tri(): break
                        if m.num_tri()>2500: m=m.simplify(.08); m.num_tri()
                        if not m.num_tri(): break
                    if not m.num_tri(): break
                if os.environ.get('T'): print('    ',p['seg'],p['nom'],m.num_tri(),round(time.time()-t1,1),flush=True)
                if m.num_tri(): p['m']=neuf(m.simplify(.02))
                else: p['m']=None; print('disparu',p['seg'],p['nom'])
        G6=[(0,0,0),(0,.8,0),(0,-.8,0),(0,0,.8),(0,0,-.8),(.8,0,0),(-.8,0,0)]
        A_=pieces(P,a); B_=pieces(P,b,not lat); fx=lambda p:p['cls']!='K' or p['nom'][:3]=='dh_'; dur=lambda l:[x for x in l if fx(x[0])]; mou=lambda l:list({id(x[0]):x[0] for x in l if not fx(x[0])}.values())
        if lat: A_=[(p,m) for p,m in A_ if bb(m)[3]>0]
        creuse(mou(B_),dur(A_),-1,G6[:3]+G6[5:]); creuse(mou(A_),dur(B_),1,G6[:3]+G6[5:])
        if j=='cou':
            tt=[x for x in pieces(P,['tete','cou']) if x[0]['cls']!='K']; creuse([p for p in P if p['m'] is not None and p['seg']=='torse' and p['nom'] in('trapeze','col','epaulette','coeur','plastron','dos')],[(None,tourne(m,AX['tang_c'][0],AX['tang_c'][1],x)) for q,m in tt if q['seg']=='tete' and q['nom'] in('menton','visiere','joue','machoire','coeur') for x in(-8,0,6,12,18,23)]+tt,1,G6[:1]+[(0,0,-1.5)])
        if j=='tang_c': creuse([p for p in P if p['seg']=='cou' and p['cls'] in 'DMK'],[x for x in pieces(P,['tete']) if x[0]['cls']!='K'],1,G6)
        if j=='rot_b': creuse([p for p in P if p['nom'][:4]=='pad_'],[x for x in B_ if x[0]['nom'][:4]=='cale'],1,G6[:1])
        if j=='poignet': creuse([p for p in P if p['seg']=='avbras' and p['cls']=='K'],[(p,m.hull()) for p,m in B_ if p['nom'] in('poignet','poignet_m')],1,G6)
        N_=lambda sg,*n:[p for p in P if p['m'] is not None and p['seg'] in sg and (not n or any(p['nom'].startswith(x) for x in n))]
        def perte(cib,outils,sg,g=G6[:1],fin=None):
            nonlocal ang
            v0={id(p):p['m'].volume() for p in cib}; a0=ang; ang=fin if fin is not None else np.arange(lo_,hi+.1,3).tolist()
            creuse(cib,outils,sg,g); ang=a0
            print('perte',j,[(p['seg'],p['nom'],round(100*(1-(p['m'].volume() if p['m'] else 0)/v0[id(p)]),1)) for p in cib if p['m'] is None or p['m'].volume()<v0[id(p)]*.999])
        Q=lambda l:[(p,m) for p in l for m in ([p['m']] if not p['mir'] else [p['m']])]
        if j=='roulis_e':
            # coques fixes de l'épaule : recoupées proprement dans retouche7.py
            perte([p for p in N_(['bras','delto']) if p['cls'] in 'SDG'],[(None,gros(m,.6) if q['nom']!='barre' else m) for q,m in Q(N_(['epaule'],'m_','liaison','barre','tambour')+N_(['torse'],'tambour'))],-1)
        # rot_b : idem, retouche7.py
        if j=='coude':
            perte([p for p in N_(['avbras']) if p['cls'] in 'SDG'],[(q,m) for q,m in Q(N_(['bras'],'coque','cale','coudiere','coude_bloc','chape','fil_bras'))],-1,G6[:3])
        if j=='genou': perte([p for p in N_(['tibia']) if p['cls'] in 'SDG' and p['nom'][:5]!='genou'],Q(N_(['cuisse'],'coque','facade','pont','genou_ar','chape','m_genou','traverse')),-1,G6[:3])
        if j=='cheville': perte([p for p in N_(['pied']) if p['cls'] in 'SDG'],Q(N_(['tibia'],'coque','garde','arete','chev','berceau','bielle')),-1,G6[:3])
        if j=='hanche': perte([p for p in N_(['bassin']) if p['cls'] in 'SDG' and p['nom'] not in('tambour_hm',)],Q(N_(['hanche','cuisse'],'coque','arc','facade','losange','boulon')),1)
        if j in('roulis_h','rot_h'):
            perte([p for p in N_(['hanche']) if p['cls'] in 'SDG'],[(None,gros(m,1.)) if q['nom']!='plaque' else (None,m.translate((0,0,1.))) for q,m in Q(N_(['pivot'])+N_(['cuisse'],'traverse'))],1)
            perte([p for p in N_(['cuisse']) if p['cls'] in 'SDG'],[(None,gros(m,1.)) for q,m in Q(N_(['hanche'],'moyeu','m_roul','liaison')+N_(['bassin'],'tambour_h','boucle_bas','dh_','m_hanche')+(N_(['pivot'],'m_rot') if j=='rot_h' else []))]+[(q,m) for q,m in Q(N_(['hanche'],'arc'))],-1)
        if j=='cou': pass
        if j=='poignet': creuse([p for p in P if p['seg']=='avbras' and p['nom'][:5]=='coque'],[x for x in B_ if x[0]['nom'] in('poignet','poignet_m')],1,G6)
        T=[] if j in('roulis_e','rot_b') else [(p,p['m']) for p in mou(A_) if p['m'] is not None]+([(p,MX(p['m'])) for p in mou(A_) if p['m'] is not None and p['mir']] if not lat else [])
        if j in('tang_c','poignet','roulis_c'): T=[(p,m.hull()) for p,m in T if p['seg'] in('cou','avbras','croix') and p['nom']!='coeur' or p['nom'][:5]=='chev_']
        creuse(mou(B_),T,-1,G6[:1] if j in('roulis_h','rot_h','tang_c','poignet','roulis_c') else G6); print('  jeu',j,round(time.time()-t1,1),flush=True)
def finitions(P):
    g=lambda s,n:[p for p in P if p['seg']==s and p['nom']==n and p['m'] is not None]
    def moins(cib,outils,j=None,ang=(0,),sg=1):
        for p in cib:
            m=p['m']
            for t in outils:
                for x in ang:
                    u=tourne(t,AX[j][0],AX[j][1],sg*x) if j else t
                    if hit(bb(m),bb(u)): m=m-u; m.num_tri()
            p['m']=neuf(m.simplify(.02))
    r=AX['roulis_e'][0]; y=lambda a,b,R:cyl((r[0],a,r[2]),(r[0],b,r[2]),R,ch=.01,n=64)
    moins(g('delto','pad_ar')+g('delto','pad_av')+g('delto','pad_bande'),[y(-130,-55,20.7),y(20.9,110,20.7)])
    moins([p for p in P if p['seg']=='epaule' and p['nom'][:4]=='pad_' and p['m'] is not None],[gros(q['m'],.9) for q in P if q['seg']=='delto' and q['nom'][:3]=='ep_' and q['m'] is not None]+[gros(x,.9) for q in g('delto','etrier_d') for x in q['m'].split_by_plane((0,1,0),20.)],'roulis_e',range(-16,76,4),1)
    moins([p for p in P if p['seg']=='epaule' and p['nom'][:4]=='pad_' and p['m'] is not None],[q['m'].translate((0,0,1.)) for q in g('delto','pad_bande')],'roulis_e',range(-16,76,3),1)
    ks=[p for p in P if p['seg']=='epaule' and p['cls']=='K' and p['m'] is not None]
    moins(ks,[gros(x,1) for q in g('delto','etrier_d') for x in q['m'].split_by_plane((0,1,0),20.)],'roulis_e',range(-16,76,3),1)
    moins([p for p in P if p['seg']=='cuisse' and p['cls']=='K' and p['m'] is not None],[gros(q['m'],1.6) for q in g('hanche','m_roulis_a')],'rot_h',np.arange(-45,45.1,3),-1)
    o,a=AX['roulis_c']; kp=[p for p in P if p['seg']=='pied' and p['cls'] in 'KD' and p['m'] is not None]
    moins(kp,[cyl(o-a*28,o+a*28,8.2,ch=.01)]+[gros(q['m'],1) for q in g('croix','noyau')],'roulis_c',range(-9,10,2),-1)
def bielles(P):
    '''passage des biellettes et manivelles sur toute la course de cheville (parallélogramme)'''
    o,ax,_=JT['cheville'][2:]; B=[q['m'] for q in P if q['seg'][:5]=='biel_']; M=[q['m'] for q in P if q['seg'][:4]=='man_']; c={n:[p for p in P if p['seg']==n and p['m'] is not None and p['cls'] in 'KDSG'] for n in('tibia','pied')}
    V0={id(p):p['m'].volume() for l in c.values() for p in l}
    k=A(ax)
    for a in range(-20,21,4):
        t=-math.radians(a); K_=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); R=np.eye(3)+math.sin(t)*K_+(1-math.cos(t))*K_@K_; v=A((0,30,0)); d=R@v-v
        for dz in(-3.5,0,3.5):
            for b in B:
                for e in((0,0,0),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0)):
                    u=b.translate(tuple(d+A((0,0,dz))+A(e)))
                    for p in c['tibia']:
                        if hit(bb(p['m']),bb(u)): p['m']=p['m']-u; p['m'].num_tri()
                    u=tourne(u,o,ax,-a)
                    for p in c['pied']:
                        if hit(bb(p['m']),bb(u)): p['m']=p['m']-u; p['m'].num_tri()
    for a in range(-32,33,4):
        for m,z in zip(M,(478,386)):
            for e in((0,0,0),(1,0,0),(-1,0,0),(0,1,0)):
                u=tourne(m,(0,12,z),ax,a).translate(e)
                for p in c['tibia']:
                    if hit(bb(p['m']),bb(u)): p['m']=p['m']-u; p['m'].num_tri()
    for l in c.values():
        for p in l:
            p['m']=neuf(p['m'].simplify(.02)) if p['m'].num_tri() else None
            if p['m'] is None or p['m'].volume()<.999*V0[id(p)]: print('bielles',p['seg'],p['nom'],round(100-100*(p['m'].volume() if p['m'] else 0)/V0[id(p)],1),'%')
def course(P):
    """première rencontre de part et d'autre du repos, pièces visibles comprises"""
    R={}
    for j,(a,b,o,ax,(lo_,hi)) in JT.items():
        A_=pieces(P,a+(['bassin','hanche','cuisse'] if j in('epaule','roulis_e','rot_b') else [])); av={'epaule':['avbras','main'],'roulis_e':['avbras','main'],'rot_b':['avbras','main'],'coude':['main']}.get(j,[]); B_=pieces(P,b+av,j in CENTRE); R[j]=[lo_,hi]
        def choc(x):
            n=[]
            for q,mq in B_:
                t=tourne(mq,o,ax,x)
                for p,mp in A_:
                    if hit(bb(mp),bb(t)):
                        v=(mp^t).volume()
                        if v>10: n.append((round(v),p['nom'],q['nom']))
            return sorted(n,reverse=True)
        z=choc(0); 
        if z: print('REPOS',j,z[:5])
        for k,end in ((0,lo_),(1,hi)):
            x=0; st=3 if end>0 else -3
            while abs(x+st)<=abs(end):
                c=choc(x+st)
                if c and not z: print(j,x+st,c[:4]); break
                x+=st
            R[j][k]=x
    json.dump(R,open('lim.json','w')); print(R)
def propre(p):
    """chanfreins ; le maillage rendu est toujours fermé (imprimable), quitte à réduire le chanfrein"""
    ms=p['m'].simplify(.02)
    if not ms.num_tri(): ms=p['m']
    vr=ms.volume()
    for k in ((1,.8,.6,.45,.3,.2) if p['bev'] else (0,)):
        for q in (ms,p['m'],p['m'].simplify(.05),p['m'].simplify(.1)):
            try: v,t=bvl(q,p['bev']*k)
            except Exception: continue
            m=trimesh.Trimesh(v,t,process=False); m.merge_vertices(digits_vertex=4); m.update_faces(m.nondegenerate_faces(height=1e-6)); m.update_faces(m.unique_faces())
            if not(m.is_watertight and m.is_winding_consistent and .85<m.volume/vr<1.03): continue
            z=Manifold(m3.Mesh64(np.array(m.vertices).astype(float),np.array(m.faces).astype(np.uint64)))
            if z.status()!=m3.Error.NoError: continue
            if k<.45 and p['bev']: print('biseau',k,p['seg'],p['nom'],p['cls'])
            return np.array(m.vertices),np.array(m.faces)
    me=ms.to_mesh64(); 
    if p['bev']: print('SANS CHANFREIN',p['seg'],p['nom'],p['cls'])
    return np.array(me.vert_properties)[:,:3],np.array(me.tri_verts).astype(int)
def morceaux(v,t):
    m=trimesh.Trimesh(v,t,process=False); c=m.split(only_watertight=False,repair=False)
    if len(c)<2: return v,t
    g=[x for x in c if x.volume>40]
    if len(g)==len(c) or not g: return v,t
    x=trimesh.util.concatenate(g); return np.array(x.vertices),np.array(x.faces)
def monde(P):
    o=[]
    for p in P:
        if p['m'] is None or not p['m'].num_tri(): p['m']=None; print('vide',p['seg'],p['nom']); continue
        v,t=propre(p); v,t=morceaux(v,t); v=v*[1,-1,1]; t=t[:,::-1]; p['v'],p['t']=v,t; o.append((p['cls'],v,t))
        if p['mir']: o.append((p['cls'],v*[-1,1,1],t[:,::-1]))
    return o
if __name__=='__main__':
    t0=time.time()
    if os.environ.get('JIN'):
        lib.P[:]=lit(os.environ['JIN']); jeux(lib.P); sauve(lib.P,os.environ['JOUT']); sys.exit()
    if len(sys.argv)<3:
        for m in sys.argv[1].split(','): importlib.import_module(m)
    if len(sys.argv)<3:
        resout(lib.P); print('resout',round(time.time()-t0,1)); degage(lib.P); t1=time.time()
        for p in lib.P:
            if p['nom']=='coeur' and p['m'] is not None and p['seg'] not in('cuisse','hanche'):
                if p['seg'] in lib.CR: c=lib.CR[p['seg']]
                elif p['seg'] in('bassin','tete'):
                    x=p['m'].bounding_box(); c0=[(x[i]+x[i+3])/2 for i in range(3)]; k=[1-12/(x[i+3]-x[i]) for i in range(3)]; c=p['m'].translate([-v for v in c0]).scale(k).translate(c0)
                else: continue
                if p['seg']=='cuisse': c=c.split_by_plane((0,0,-1),-1006.)[0]
                p['m']=p['m']-c; p['m'].num_tri()
        for p in lib.P:
            if p['seg'] in('cuisse','hanche') and p['nom'][:5]=='coque': p['m']=p['m']-(cyl((92,7.8,974),(140,7.8,974),33)+cyl((92,7.8,962),(140,7.8,962),33)+hull([(x,7.8+33*i,z) for x in(92,140) for i in(-1,1) for z in(962,974)])); p['m'].num_tri()
        for p in lib.P:
            if p['seg']=='cuisse' and p['nom']=='facade': p['m']=p['m'].split_by_plane((0,1,0),32.)[0]
        for p in lib.P:
            if p['seg']=='torse' and p['nom'] in('taille_av','taille_ar','colonne','lombaire','vt0','vt1','vt2','vt3','vtm0','vtm1','vtm2','vtm3','cable_t','cable_t2') and p['m'] is not None:
                p['m']=p['m']-(hull([(x,y,z) for x in(-300,300) for y in(-300,300) for z in(1000,1163.5)])-cyl((0,23.4,990),(0,23.4,1170),51,ch=.01)); p['m'].num_tri()
        relabel(lib.P); o_,d_=AX['rot_b']; 
        for p in lib.P:
            if p['cls']=='K' and p['m'] is not None and p['seg'] in('delto','bras') and p['nom'] in('tete_ep','coeur'):
                p['m']=p['m'].split_by_plane(tuple(d_),float(np.dot(o_,d_)+(46 if p['seg']=='delto' else 54)))[1 if p['seg']=='delto' else 0]; p['m'].num_tri()
        vis=list(lib.P); n0=len(vis); internes(); loge(vis,lib.P[n0:]); print('logement',round(time.time()-t1,1),flush=True); (sauve(lib.P,'etape_s.pkl'),sys.exit()) if os.environ.get('STOP') else 0; jeux(lib.P)
        sauve(lib.P,'jeux%s.pkl'%os.environ.get('JSET',''))
        if os.environ.get('JSET'): sys.exit()
    if len(sys.argv)<4:
        lib.P[:]=lit('jeux.pkl')
        for p in lib.P:
            if p['m'] is not None:
                c=[x for x in p['m'].decompose() if x.volume()>60]; p['m']=Manifold.compose(c) if c else None
        finitions(lib.P); bielles(lib.P); lib.P[:]=[p for p in lib.P if p['m'] is not None]
        if os.environ.get('COURSE'): course(lib.P)
        print('course',round(time.time()-t0,1))
        sauve(lib.P,'etape.pkl')
    lib.P[:]=lit(os.environ.get('ET','etape.pkl'))
    K_=os.environ.get('PART'); lib.P[:]=sorted(lib.P,key=lambda p:-p['m'].num_tri())[int(K_)::4] if K_ else lib.P
    o=monde(lib.P); print(len(lib.P),'pièces',sum(len(t) for _,_,t in o),'tri',round(time.time()-t0,1),'s')
    pickle.dump([{k:p[k] for k in('seg','nom','cls','mir','v','t','id','vis') if k in p} for p in lib.P if p['m'] is not None],open('m%s.pkl'%('_'+K_ if K_ else ''),'wb')); pickle.dump(o,open('o%s.pkl'%('_'+K_ if K_ else ''),'wb'))
