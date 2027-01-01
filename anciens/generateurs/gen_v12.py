import re,math,json,os,glob
R='/tmp/modele/project/'
for g in glob.glob(R+'*.part.txt'): os.remove(g)
f=lambda v:('%.2f'%v).rstrip('0').rstrip('.') if abs(v)>.004 else '0'
P=lambda *a:'['+', '.join(f(v)+(' mm' if abs(v)>.004 else '') for v in a)+']'
DARK='#7d0c13';SKIN='#1b1d21';STEEL='#8b9198';RED='#c2151f';BLK='#24262b';GLS='#0a0b0e';ALU='#2b2d32';MOT='#3a3d44'
# réglages d'une variante, par la variable d'environnement VARIANTE (JSON) ; sans elle, version de base
V=json.loads(os.environ.get('VARIANTE','{}'))
RED=V.get('coque',RED);SKIN=V.get('peau',SKIN);GLS=V.get('visiere',GLS);BLK=V.get('noir',BLK);BAS=V.get('bas',RED);ACC=V.get('accent',RED)
def shp(s):
    """demi-contour droit normalisé, de l'avant vers l'arrière : a largeur du plan avant, b hauteur de l'arête avant, c arête arrière, d plan arrière, r arête centrale"""
    a,b,c,d,r=s[6:11] if len(s)>6 else (.45,.45,.3,.55,0)
    h=([(0,-r)] if r else [])+[(a,-1),(1,-b),(1,c),(d,1)]
    return h
def pts(s,g=0):
    z,cx,cy,hw,hf,hb=s[:6]; h=shp(s)
    full=h+[(-x,y) for x,y in reversed(h) if abs(x)>1e-6]
    return [(cx+x*(hw-g),cy+y*((hf if y<0 else hb)-g)) for x,y in full]
def fondu(p,milieux=False,k=.32):
    """contour lisse : angles légèrement rabattus, reliés par une seule courbe"""
    n=len(p); q=[]
    for i in range(n):
        a,b,c=p[i-1],p[i],p[(i+1)%n]; e=k*min(math.dist(a,b),math.dist(b,c)); A,C=[(b[0]+(m[0]-b[0])*e/math.dist(m,b),b[1]+(m[1]-b[1])*e/math.dist(m,b)) for m in(a,c)]
        q+=[((A[0]+C[0]+2*b[0])/4,(A[1]+C[1]+2*b[1])/4)]+([((b[0]+c[0])/2,(b[1]+c[1])/2)] if milieux else [])
    return q
def courbe(q,m=24):
    """points de la courbe fermée qui passe par q (cubique périodique, paramètre = longueur des cordes)"""
    import numpy as np
    q=np.array(q,float); n=len(q); h=np.linalg.norm(np.roll(q,-1,0)-q,axis=1); M=np.zeros((n,n)); B=np.zeros((n,2))
    for i in range(n):
        a,b=h[i-1],h[i]; M[i,i-1]+=a; M[i,i]+=2*(a+b); M[i,(i+1)%n]+=b; B[i]=6*((q[(i+1)%n]-q[i])/b-(q[i]-q[i-1])/a)
    K=np.linalg.solve(M,B); out=[]
    for i in range(n):
        j=(i+1)%n
        for s in range(m):
            u=s/m; w=1-u; out.append(tuple(w*q[i]+u*q[j]+h[i]**2/6*((w**3-w)*K[i]+(u**3-u)*K[j])))
    return out
def oval(s,o,g=0):
    p=pts(s,g); d=len(s)>11 and s[11]>.5
    return ('spline(' if d else 'polygon(')+'['+', '.join(P(x-o[0],y-o[1]) for x,y in (fondu(p,s[11]>1.5) if d else p))+'])'
def interp(secs,z):
    if z<=secs[0][0]: a,b=secs[0],secs[1]
    elif z>=secs[-1][0]: a,b=secs[-2],secs[-1]
    else: a,b=next((a,b) for a,b in zip(secs,secs[1:]) if a[0]<=z<=b[0])
    t=(z-a[0])/(b[0]-a[0]); return [z]+[p+(q-p)*t for p,q in zip(a[1:],b[1:])]
def biseau(secs,d=20):
    """remplace chaque cassure horizontale par deux contours voisins, que le loft continu fond en courbe"""
    out=[secs[0]]
    for p,q,r in zip(secs,secs[1:],secs[2:]):
        e=min(d,(q[0]-p[0])*.35,(r[0]-q[0])*.35); out+=[interp([p,q],q[0]-e),interp([q,r],q[0]+e)]
    out.append(secs[-1]); fin=[out[0]]
    for p,q in zip(out,out[1:]):
        n=math.ceil((q[0]-p[0])/42)
        fin+=[interp([p,q],p[0]+(q[0]-p[0])*i/n) for i in range(1,n)]+[q]
    return fin
def chain(name,sk,cutting=False):
    """un seul loft continu : plis verticaux gardés, cassures horizontales fondues"""
    return [f'  {name} = '+('cut(loft: [' if cutting else 'loft([')+', '.join(sk)+'])']
def body(name,secs,o,why,grow=0):
    L=[f'  // {why}']
    for i,s in enumerate(secs): L.append(f'  sketch {name}_s{i} on xy({f(s[0]-o[2])} mm) {{ o = {oval(s,o,-grow)} }}')
    return L+chain(name,[f'{name}_s{i}' for i in range(len(secs))])
CR=[0]
def hollow(secs,o,wall=3,top=True,bottom=True,name='creux'):
    out=[]
    for i,s in enumerate(secs):
        a=secs[max(i-1,0)];b=secs[min(i+1,len(secs)-1)]
        sl=max(max(abs(q[k]-p[k])/(q[0]-p[0]) for k in(3,4,5)) for p,q in ((a,s),(s,b)) if q[0]>p[0]); out.append((list(s),min(1.12*wall*math.sqrt(1+sl*sl),wall*2.2)))
    if not top: out=[(s,g) for s,g in out if s[0]<secs[-1][0]-wall*2 and min(s[3:6])-g>10]
    if not bottom: out=[(s,g) for s,g in out if s[0]>secs[0][0]+wall*2]
    ext=[(s,g,s[0]) for s,g in out]
    if bottom: s,g,z=ext[0]; ext[0]=(s,g,z-1)
    if top: s,g,z=ext[-1]; ext[-1]=(s,g,z+1)
    L=['  // Vide intérieur : paroi régulière, place pour le moteur et les câbles']; sk=[]
    for i,(s,g,z) in enumerate(ext): L.append(f'  sketch {name}_s{i} on xy({f(z-o[2])} mm) {{ o = {oval(s,o,g)} }}'); sk.append(f'{name}_s{i}')
    CR[0]=[e[2]-o[2] for e in ext]
    return L+chain(name,sk,True)
def moins(secs,o,g):
    return ['  // Épouse la pièce noire derrière, avec un petit jeu']+[f'  sketch m{i} on xy({f(q[0]-o[2])} mm) {{ o = {oval(q,o,-g)} }}' for i,q in enumerate(secs)]+chain('appui',[f'm{i}' for i in range(len(secs))],True)
def part(fn,title,lines,color,mat='PETG',made='print(walls: 3, infill: 15)',alt='  or made by print(process: "SLS"), material "PA12"'):
    if made=='bought': alt=''
    open(R+fn+'.part.txt','w').write('\n'.join(['partdown 3',f'part "{title}" {{',f'  material "{mat}"' if '//' not in mat else '  material "'+mat.replace(' //',''),f'  color "{color}"',('  bought' if made=='bought' else f'  made by {made}'),alt,'']+lines+['}','']))
fr=lambda n,p,z=(0,0,1),x=(1,0,0):f'  frame {n} = place(origin: {P(*p)}, z: [{z[0]}, {z[1]}, {z[2]}], x: [{x[0]}, {x[1]}, {x[2]}])'
BASE=fr('base',(0,0,0));MIR=fr('miroir',(0,0,0),(0,0,1),(-1,0,0))
J=dict(hip=(125,0,920),knee=(125,0,490),ankle=(125,2,108),waist=(0,0,1045),sh=(208,0,1400),el=(214,0,1120),wr=(214,-2,892),neck=(0,4,1470),pel=(0,0,920))
def F(rows,*sh):
    """ajoute la forme du contour ; sh peut varier du premier au dernier contour"""
    n=len(rows)-1; A,B=sh[0],sh[-1]
    return [list(r[:6])+(list(r[6]) if len(r)>6 else [p+(q-p)*i/n for p,q in zip(A,B)]) for i,r in enumerate(rows)]
S=dict(
 thigh=F([[530,125,0,58,60,60],[765,131,-6,80,97,92],[880,127,0,62,64,67]],(.7,.2,.2,.7,0),(.28,.6,.35,.45,0)),
 shin=F([[128,125,5,47,42,43],[345,125,7,57.5,57,76],[441,125,0,53.5,53,56]],(.4,.6,.2,.62,0),(.6,.3,.3,.45,0)),
 upper=F([[1168,214,0,44,46,46],[1222,214,0,53,56,55],[1318,214,0,47,50,50]],(.7,.25,.3,.65,0),(.4,.55,.5,.45,0)),
 fore=F([[905,214,-2,39,40,40],[1040,215,-3,59,60,70],[1080,214,0,43,46,48]],(.7,.25,.3,.62,0),(.32,.55,.25,.35,0)),
 pauldron=F([[1322,212,0,51,54,54],[1396,210,0,59,61.5,61.5],[1442,209,0,50.5,52.5,52.5],[1466,206,0,28,32,32]],(.62,.72,.72,.62,0),(.62,.78,.78,.62,0)),
 chest=F([[1225,0,-6,100,74,78],[1318,0,-5,138,94,102],[1392,0,-1,150,102,108],[1430,0,5,142,86,96],[1476,0,8,70,57,60]],(.5,.35,.45,.6,1.0),(.72,.3,.25,.5,1.0)),
 abdo=F([[1050,0,0,82,68,66],[1105,0,-3,77,66,63],[1240,0,-6,87,71,64]],(.5,.4,.35,.6,0)),
 belt=F([[991,0,8,111,74,96],[1012,0,7,119,82,101],[1040,0,4,100,74,84]],(.5,.35,.4,.6,0)),
 helmet=F([[1518,0,-19,45,64,62],[1560,0,-13,68,86,78],[1668,0,-6,82,99,103],[1728,0,-3,63,72,85],[1752,0,2,34,38,46]],(.3,.5,.3,.6,1.06),(.55,.4,.4,.5,1.02)),
)
def surf(key,z,ax,sg,off,g=0):
    s_=interp(S[key],z); p=pts(s_,-g)
    if len(s_)>11 and s_[11]>.5: p=courbe(fondu(p,s_[11]>1.5))
    u,v=(1,0) if ax=='x' else (0,1); hit=[]
    for m,n in zip(p,p[1:]+p[:1]):
        if (m[u]-off)*(n[u]-off)<=0 and m[u]!=n[u]: hit.append(m[v]+(n[v]-m[v])*(off-m[u])/(n[u]-m[u]))
    return max(hit) if sg>0 else min(hit)
for _k in S:
    if len(S[_k])>2: S[_k]=biseau(S[_k])
VIS={}
def screw(key,jo,n,ax,sg,plate,off,z):
    """boss from chassis plate (joint coords) to the shell, M4 through, sunk head"""
    o=J[jo]; k=0 if ax=='x' else 1; outer=surf(key,z,ax,sg,off)-o[k]; pl={'x':'yz','y':'xz'}[ax]; q=1 if ax=='x' else -1
    c=P((off-(o[1] if ax=='x' else o[0])),z-o[2]); a,b=sorted((q*plate,q*(outer-sg*2)))
    g=lambda nm,d,lo,hi,op:[f'  sketch {nm}_p on {pl}({f(lo)} mm) {{ o = circle(d: {d} mm, center: {c}) }}',f'  {nm} = extrude({nm}_p, {f(hi-lo)} mm)' if op else f'  {nm} = cut({nm}_p, from: {f(lo-hi)} mm, depth: {f(hi-lo)} mm)']
    L=[f'  // Plot de fixation : vis M4 vers le châssis']+g(n+'_plot',12,a,b,1)
    lo,hi=sorted((q*(plate-sg*1),q*(outer+sg*12))); L+=g(n+'_trou',4.5,lo,hi,0)
    lo,hi=sorted((q*(outer-sg*6),q*(outer+sg*12))); L+=g(n+'_tete',8.6,lo,hi,0)
    VIS.setdefault(jo,[]).append((n,ax,sg,plate,c,q,pl)); return L
def taraud(jo,only=None):
    L=[]
    for n,ax,sg,plate,c,q,pl in VIS.get(jo,[]):
        if only and not n.startswith(only): continue
        lo,hi=sorted((q*(plate-sg*7.5),q*(plate+sg*1))); L+=[f'  // Taraudage M4 (avant-trou 3,3 mm)',f'  sketch {n}_t on {pl}({f(lo)} mm) {{ o = circle(d: 3.3 mm, center: {c}) }}',f'  {n}_m4 = cut({n}_t, from: {f(lo-hi)} mm, depth: {f(hi-lo)} mm)']
    return L
def poly(p,dx=0,dz=0): return 'polygon(['+', '.join(P(x-dx,z-dz) for x,z in p)+'])'
def edge(key,which,z,shift):
    s=interp(S[key],z); return s[2]-s[7]*s[4]+shift if which=='f' else s[2]+s[8]*s[5]+shift
def zs(key,z0,z1): return [z0]+[s[0] for s in S[key] if z0<s[0]<z1]+[z1]
def avant(key,shift=9):
    a,b=S[key][0][0]-60,S[key][-1][0]+60; l=zs(key,S[key][0][0],S[key][-1][0]); l=[a]+l+[b]
    return [(-400,a)]+[(edge(key,'f',min(max(z,l[1]),l[-2]),shift),z) for z in l]+[(-400,b)]
def arriere(key,shift=-9):
    a,b=S[key][0][0]-60,S[key][-1][0]+60; l=zs(key,S[key][0][0],S[key][-1][0]); l=[a]+l+[b]
    return [(400,a)]+[(edge(key,'b',min(max(z,l[1]),l[-2]),shift),z) for z in l]+[(400,b)]
def cote(key,z0,z1,v0,v1,fs=14,bs=-14):
    l=zs(key,z0,z1); m=lambda z:(edge(key,'f',z,fs)+edge(key,'b',z,bs))/2
    return [(m(z0),z0+v0)]+[(edge(key,'b',z,bs),z) for z in l]+[(m(z1),z1+v1)]+[(edge(key,'f',z,fs),z) for z in reversed(l)]
def chev(cx,w,z0,z1,v0,v1): return [(cx-w,z0),(cx,z0+v0),(cx+w,z0),(cx+w,z1),(cx,z1+v1),(cx-w,z1)]
AVANT={};PLQ={}
def cassees(fn): return ('face',) if fn in FACE else ('profil',) if fn in PROFIL else ('face','profil')
FACE=('pl_genou','pl_cuisse_haut','pl_cuisse_bas','pl_cuisse_dos','pl_tibia_haut','pl_tibia_bas','pl_mollet','pl_bras_av','pl_bras_ar','pl_avbras_av','pl_avbras_ar','relief_cuisse','relief_tibia','pl_plastron','pl_clavicule','pl_cotes','pl_omoplate','pl_lombaire')
PROFIL=('pl_cuisse_cote','pl_tibia_cote','pl_bras_cote','pl_gantelet','relief_epaule')
def plaque(fn,title,key,jo,host,front=None,side=None,grow=6,color=RED,gz=0,vis=[],base=0,extra=[],why='Plaque posée sur la peau noire',nid=2.6,zone=None,ar=0,fente=None):
    """tranche d'épaisseur régulière au-dessus de la peau, découpée de face puis de profil"""
    o=J[jo]; s=[list(q) for q in S[key]]
    if zone: lo,hi=max(zone[0],s[0][0]),min(zone[1],s[-1][0]); s=[interp(S[key],lo)]+[q for q in s if lo+8<q[0]<hi-8]+[interp(S[key],hi)]
    u=[list(q) for q in s]; v=[list(q) for q in s]; u[-1][0]+=gz; v[-1][0]+=(base+.3 if gz else 1); v[0][0]-=1
    L=body('volume',u,o,why,grow=grow)
    L+=['  // Dessous de la plaque : suit la peau avec un petit jeu']+[f'  sketch dessous_s{i} on xy({f(q[0]-o[2])} mm) {{ o = {oval(q,o,-base-.3)} }}' for i,q in enumerate(v)]+chain('dessous',[f'dessous_s{i}' for i in range(len(v))],True)
    if front: L+=['  // Contour de face, en chevron',f'  sketch face_plan on xz {{ o = {poly(front,o[0],o[2])} }}','  face = cut(face_plan, outside: true)']
    if side: L+=['  // Contour de profil',f'  sketch profil_plan on yz {{ o = {poly(side,o[1],o[2])} }}','  profil = cut(profil_plan, outside: true)']
    if fente: L+=['  // Ouïe d\'aération',f'  sketch ouie_plan on yz {{ o = {poly(fente,o[1],o[2])[:-1]}, corner: 2 mm) }}','  ouie = cut(ouie_plan)']
    if ar: L+=['  // Arêtes cassées : la lumière les souligne']+[f'  arete_{n} = chamfer(edges(volume, {n}), {ar} mm)' for n,q in(('face',front),('profil',side)) if q and n in cassees(fn)]
    L+=extra; fs=[]
    for i,(ax,sg,off,z) in enumerate(vis):
        k=0 if ax=='x' else 1; out=surf(key,z,ax,sg,off,grow)-o[k]; q=1 if ax=='x' else -1; pl={'x':'yz','y':'xz'}[ax]
        c=P(off-(o[1] if k==0 else o[0]),z-o[2])
        def tr(nm,d,a,b):
            lo,hi=sorted((q*a,q*b)); return [f'  sketch {nm}_p on {pl}({f(lo)} mm) {{ o = circle(d: {d} mm, center: {c}) }}',f'  {nm} = cut({nm}_p, from: {f(lo-hi)} mm, depth: {f(hi-lo)} mm)']
        L+=['  // Vis M3 apparente']+tr(f'v{i}_tete',7.6,out-sg*nid,out+sg*14)+tr(f'v{i}_trou',3.4,out-sg*(grow+5),out+sg*1)
        AVANT.setdefault(host,[]).extend(['  // Avant-trou M3 pour une plaque']+tr(f'{fn}_v{i}',2.6,out-sg*(grow+7),out+sg*1))
        if fn in('pl_pectoral','pl_clavicule','pl_cotes','pl_omoplate','pl_flanc','pl_machoire','pl_tempe'):
            if ax=='y': c=P(-off-o[0],z-o[2]); AVANT[host]+=tr(f'{fn}_v{i}m',2.6,out-sg*(grow+7),out+sg*1)
            else: AVANT[host]+=tr(f'{fn}_v{i}m',2.6,-(out-sg*(grow+7)),-(out+sg*1))
        p=[0,0,z-o[2]]; p[k]=out-sg*nid; p[1-k]=off-o[1-k]
        L.append(fr(f'vis{i}',p,(sg,0,0) if k==0 else (0,sg,0),(0,0,1))); fs.append(f'vis{i}')
    PLQ[fn]=fs; part(fn,title,L+[BASE,MIR],color)
def shell(fn,title,key,jo,why,extra=[],vis=[],cut=None,**k):
    L=body('volume',S[key],J[jo],why)+hollow(S[key],J[jo],**k)+extra
    for v in vis: L+=screw(key,jo,*v)
    if cut: L=['  param moitie: count = 0 in 0..1 "Moitié (0 ou 1)"']+L+['  // Coupe pour tenir sur un plateau de 256 mm',f'  coupe = split(by: {cut}, half: moitie)','  // Languette et rainure de collage','  languette = lip(coupe.floor, along: LIPS, width: 1.2 mm, height: [3 mm, 0][moitie])','  rainure = lip(coupe.floor, along: LIPS, width: 1.5 mm, height: [0, -3.4 mm][moitie])']
    if cut:
        zs=CR[0]; m=re.search(r'\((-?\d+)',cut)
        L=[l.replace('LIPS','creux') for l in L]
    ii=next((i for i,l in enumerate(L) if 'Coupe pour tenir' in l),len(L)); L[ii:ii]=AVANT.get(fn,[])
    part(fn,title,L+[BASE],SKIN)
S['foot']=biseau(F([[9,125,-38,46,124,97],[32,125,-36,47,120,95],[62,125,-20,42,78,76],[87,125,0,33,42,45]],(.6,.62,.6,.65,0)))
foot=S['foot']
_g=S['fore'][3][6:];S['gant']=biseau([s for s in S['fore'] if s[0]<1040]+[interp(S['fore'],1048),[1085,216,0,56,56,66]+_g,[1116,219,4,40,30,44]+_g],8)
S['rot']=biseau(F([[444,125,-60,22,9,5],[482,125,-60,40,20,5],[526,125,-60,27,10,5]],(.45,.1,.3,.95,0)))
S['cod']=biseau(F([[868,0,-62,18,13,14],[925,0,-58,44,26,22],[987,0,-52,70,31,26]],(.4,.1,.2,.8,1.25)))
plaque('pl_genou','Genouillère','rot','knee','rotule',[(112,450),(138,450),(154,470),(160,494),(148,524),(102,524),(90,494),(96,470)],[(-300,300),(-60.5,300),(-60.5,700),(-300,700)],6,color=ACC,ar=1.2)
plaque('pl_avant_bassin','Écusson de bassin','cod','pel','coque_avant_bassin',[(0,882),(20,908),(58,976),(0,950),(-58,976),(-20,908)],[(-300,800),(-60,800),(-60,1100),(-300,1100)],5)
# --- cuisse
c=128
def moitie(key,sg,e=.7):
    """demi-coque avant (sg=-1) ou arrière (sg=1) : joint droit et fin sur le côté"""
    a,b=S[key][0][0]-60,S[key][-1][0]+60; m=[(interp(S[key],min(max(z,S[key][0][0]),S[key][-1][0]))[2]+sg*e,z) for z in [a]+[s[0] for s in S[key]]+[b]]
    return [(sg*400,a)]+m+[(sg*400,b)]
def biais(x0,x1,b,h,xc): return [(x0,b[0])]+([(xc,b[2])] if len(b)>2 else [])+[(x1,b[1]),(x1,h[1])]+([(xc,h[2])] if len(h)>2 else [])+[(x0,h[0])]
def coques(nom,titre,key,jo,host,x,bas,joint,haut,g,vis):
    """membre habillé de surfaces lisses, cassées par une seule arête en diagonale"""
    x0,x1=x; e=2.5; style=V.get('joint','diagonale')
    if joint:
        m,q=sum(joint)/2,abs(joint[1]-joint[0])*.22
        if style=='inverse': joint=joint[::-1]
        if style=='bande': joint=(m,m); e=8
        if style=='fin': joint=(m,m); e=.5
        if style=='chevron': joint=(m-q,m-q,m+q)
    zones=[('haut',tuple(z+e for z in joint),haut),('bas',bas,tuple(z-e for z in joint))] if joint else [('',bas,haut)]
    for face,sg in(('av',-1),('ar',1)):
        for z,b,h in zones:
            n=f'pl_{nom}_{face}'+('_'+z if z else '')
            plaque(n,f'{titre}, {"avant" if sg<0 else "arrière"}'+(f', {z}' if z else ''),key,jo,host,biais(x0,x1,b,h,vis[0]),moitie(key,sg),g,color=BAS if z=='bas' else RED,zone=(min(b)-60,max(h)+60),vis=[('y',sg,vis[0],q) for q in vis[1][z]])
            MEMBRES.setdefault(host,[]).append(n)
MEMBRES={}
c=128
plaque('pl_cuisse_haut','Plaque de cuisse, haut','thigh','hip','coque_cuisse',chev(c,100,718,868,-46,-34),avant('thigh'),7,vis=[('y',-1,103,835),('y',-1,153,835),('y',-1,128,695)],ar=1.2)
plaque('pl_cuisse_bas','Plaque de cuisse, bas','thigh','hip','coque_cuisse',chev(c,100,546,710,26,-46),avant('thigh'),5,vis=[('y',-1,108,650),('y',-1,148,650)],ar=1.2)
plaque('pl_cuisse_cote','Plaque de cuisse, côté','thigh','hip','coque_cuisse',[(140,400),(300,400),(300,1000),(140,1000)],cote('thigh',628,850,-30,14),6,vis=[('x',1,-2,650),('x',1,-2,800)],ar=1.2,fente=[(-7,690),(1,686),(5,764),(-3,770)])
plaque('pl_cuisse_dos','Plaque de cuisse, arrière','thigh','hip','coque_cuisse',chev(c,100,600,838,-30,-24),arriere('thigh'),5,vis=[('y',1,128,640),('y',1,128,770)],ar=1.2)
MEMBRES['coque_cuisse']=['pl_cuisse_haut', 'pl_cuisse_bas', 'pl_cuisse_cote', 'pl_cuisse_dos']
plaque('pl_tibia_haut','Jambière, haut','shin','knee','coque_tibia',chev(125,100,262,436,-40,-40),avant('shin'),5,vis=[('y',-1,103,375),('y',-1,147,375)],ar=1.2)
plaque('pl_tibia_bas','Jambière, bas','shin','knee','coque_tibia',chev(125,100,142,254,24,-40),avant('shin'),4,vis=[('y',-1,125,190)],ar=1.2)
plaque('pl_tibia_cote','Jambière, côté','shin','knee','coque_tibia',[(135,100),(300,100),(300,500),(135,500)],cote('shin',196,408,-24,16),4,vis=[('x',1,6,250),('x',1,8,340)],ar=1.2,fente=[(3,272),(10,268),(12,318),(5,323)])
plaque('pl_mollet','Plaque de mollet','shin','knee','coque_tibia',chev(125,100,222,418,-32,-20),arriere('shin'),5,vis=[('y',1,125,250),('y',1,125,370)],ar=1.2)
MEMBRES['coque_tibia']=['pl_tibia_haut', 'pl_tibia_bas', 'pl_tibia_cote', 'pl_mollet']
plaque('pl_bras_av','Plaque de bras, avant','upper','sh','coque_bras',chev(214,90,1186,1296,20,-20),avant('upper'),5,vis=[('y',-1,214,1236)],ar=1.2)
plaque('pl_bras_cote','Plaque de bras, côté','upper','sh','coque_bras',[(222,1100),(400,1100),(400,1400),(222,1400)],cote('upper',1190,1300,-16,12),6,vis=[('x',1,0,1240)],ar=1.2)
plaque('pl_bras_ar','Plaque de bras, arrière','upper','sh','coque_bras',chev(214,90,1186,1296,20,-20),arriere('upper'),5,vis=[('y',1,214,1236)],ar=1.2)
MEMBRES['coque_bras']=['pl_bras_av', 'pl_bras_cote', 'pl_bras_ar']
plaque('pl_gantelet','Gantelet','gant','el','coque_avant_bras',[(228,800),(400,800),(400,1200),(228,1200)],[(edge('fore','f',922,6),922),(0,906),(edge('fore','b',922,-6),922),(48,1030),(42,1078),(10,1068),(-26,1064),(-44,1020)],8,vis=[('x',1,0,940),('x',1,0,1040)],base=1,ar=1.2,fente=[(-4,964),(3,960),(5,1014),(-2,1019)])
plaque('pl_avbras_av','Plaque d\'avant-bras, avant','fore','el','coque_avant_bras',chev(194,31,922,1058,18,-24),avant('fore',2),5,vis=[('y',-1,204,1000)],ar=1.2)
plaque('pl_avbras_ar','Plaque d\'avant-bras, arrière','fore','el','coque_avant_bras',chev(194,31,922,1062,18,-20),arriere('fore',2),5,vis=[('y',1,204,1000)],ar=1.2)
MEMBRES['coque_avant_bras']=['pl_gantelet', 'pl_avbras_av', 'pl_avbras_ar']
# --- tibia
# --- bras
# --- avant-bras : gantelet dont la pointe dépasse le coude
# --- épaule : deux étages
ex=[(183,1200),(400,1200),(400,1600),(183,1600)]
if V.get('epaule')=='deux':
    plaque('pl_epaule','Épaulière, étage haut','pauldron','sh','coque_epaule',ex,[(-130,1410),(0,1384),(130,1410),(130,1500),(-130,1500)],6,gz=5,vis=[('x',1,0,1412)])
    plaque('pl_epaule_bas','Épaulière, étage bas','pauldron','sh','coque_epaule',ex,[(-130,1403),(0,1377),(130,1403),(130,1350),(0,1330),(-130,1350)],4,color=BAS)
else: plaque('pl_epaule','Épaulière','pauldron','sh','coque_epaule',ex,[(-130,1352),(-30,1332),(30,1332),(130,1352),(130,1500),(-130,1500)],6,gz=5,vis=[('x',1,0,1418)],ar=1.2)
if V.get('epaule')=='lame': plaque('lame_epaule','Lame d\'épaule','pauldron','sh','coque_epaule',ex,[(-13,1396),(0,1386),(13,1396),(13,1346),(0,1338),(-13,1346)],8.5,color=ACC,base=6)
# --- torse
lim=[(-300,1100),(-44,1100),(-44,1600),(-300,1600)]
if V.get('torse_lisse'): S['chest']=[q+[2] for q in S['chest']]
torse=V.get('torse','plastron'); TORSE=[]; PAIRES=['pl_clavicule']
sym2=lambda h:h+[(-x,z) for x,z in reversed(h) if x]
def centre(h,vis,titre='Plastron',g=12): plaque('pl_plastron',titre,'chest','waist','coque_torse',sym2(h),lim,g,ar=1.2,vis=[('y',-1,s*x,z) for x,z in vis for s in(1,-1)]); TORSE.append('pl_plastron')
def paire(n,titre,h,vis,g,c=None): plaque(n,titre,'chest','waist','coque_torse',h,lim,g,color=c or RED,ar=1.2,vis=[('y',-1,x,z) for x,z in vis]); PAIRES.append(n)
COTES=[(4,1291),(52,1307),(108,1312),(126,1330),(104,1236),(62,1228),(22,1244),(4,1268)]
if torse=='plastron':
    centre([(0,1300),(50,1315),(104,1320),(121,1346),(121,1398),(84,1438),(44,1450),(28,1440),(0,1440)],[(92,1410)]); paire('pl_cotes','Plaque des côtes',COTES,[(74,1258)],8,BAS)
if torse=='cuirasse': centre([(0,1234),(66,1240),(100,1262),(121,1330),(121,1398),(84,1438),(44,1450),(0,1450)],[(92,1410),(70,1262)],'Cuirasse',10)
if torse=='pectoraux':
    paire('pl_pectoral','Plaque pectorale',[(5,1322),(96,1316),(122,1328),(122,1400),(84,1438),(44,1450),(5,1424)],[(92,1410),(24,1338)],11); paire('pl_cotes','Plaque des côtes',[(4,1312),(94,1306),(122,1316),(104,1236),(44,1228),(4,1240)],[(74,1258)],7,BAS)
if torse=='fente':
    paire('pl_pectoral','Demi-plastron',[(9,1300),(50,1315),(104,1320),(121,1346),(121,1398),(84,1438),(46,1450),(26,1400),(9,1372)],[(92,1410),(40,1336)],11); paire('pl_cotes','Plaque des côtes',[(9,1291),(52,1307),(108,1312),(126,1330),(104,1236),(62,1228),(26,1244),(9,1268)],[(74,1258)],8,BAS)
if torse=='bouclier':
    centre([(0,1236),(58,1296),(106,1372),(121,1398),(84,1438),(44,1450),(28,1440),(0,1440)],[(92,1412)],'Bouclier',12); paire('pl_cotes','Plaque latérale',[(32,1259),(64,1294),(110,1365),(127,1386),(127,1330),(104,1236),(50,1228)],[(88,1276)],7,BAS)
plaque('pl_clavicule','Plaque de clavicule','chest','waist','coque_torse',[(50,1458),(89,1445),(128,1402),(128,1352),(147,1366),(147,1412),(118,1446),(76,1466),(54,1466)],lim,8,vis=[('y',-1,112,1434)])
lar=[(300,1100),(47,1100),(47,1600),(300,1600)]
plaque('pl_omoplate','Plaque dorsale','chest','waist','coque_torse',[(62,1330),(118,1306),(143,1346),(143,1404),(108,1440),(66,1462),(62,1440)],lar,8,vis=[('y',1,92,1420),('y',1,92,1345)],ar=1.2)
plaque('pl_lombaire','Plaque lombaire','chest','waist','coque_torse',[(0,1246),(60,1230),(100,1234),(116,1294),(62,1318),(-62,1318),(-116,1294),(-100,1234),(-60,1230)],lar,5,vis=[('y',1,80,1262),('y',1,-80,1262)],ar=1.2)
# --- ventre : trois chevrons empilés
NV={'un':((1106,46),),'trois':((1072,34),(1112,42),(1152,52)),'nu':()}[V.get('ventre','un')]
for i,(z0,w) in enumerate(NV): plaque(f'abdo_{i+1}',f'Chevron de ventre {i+1}','abdo','waist','ventre',[(-w+8,z0),(0,z0-14),(w-8,z0),(w,z0+31),(0,z0+17),(-w,z0+31)],[(-300,900),(-20,900),(-20,1300),(-300,1300)],7+i*1.5,color=ACC)
# --- bassin
plaque('pl_ceinture','Boucle de ceinture','belt','pel','coque_bassin',[(-58,1036),(-40,994),(0,984),(40,994),(58,1036),(0,1018)],[(-300,900),(-30,900),(-30,1100),(-300,1100)],7,vis=[('y',-1,34,1014),('y',-1,-34,1014)])
plaque('pl_flanc','Plaque de flanc','belt','pel','coque_bassin',[(78,900),(300,900),(300,1100),(78,1100)],[(-34,993),(40,993),(62,1037),(0,1022),(-52,1037)],6,vis=[('x',1,2,1008)])
# --- casque
hx=J['neck'][2]
plaque('pl_crete','Crête de casque','helmet','neck','casque',[(0,1660),(13,1674),(25,1800),(-25,1800),(-13,1674)],None,6,gz=5)
plaque('pl_machoire','Mâchoire','helmet','neck','casque',[(30,1500),(200,1500),(200,1700),(30,1700)],[(-86,1586),(-34,1578),(2,1588),(24,1582),(14,1546),(-26,1524),(-76,1530)],5,vis=[('x',1,-6,1560)])
plaque('pl_tempe','Tempe','helmet','neck','casque',[(30,1500),(200,1500),(200,1735),(30,1735)],[(-60,1700),(-52,1664),(-30,1650),(30,1652),(70,1684),(84,1722),(20,1712)],5)
plaque('regard','Ligne de regard','helmet','neck','casque',[(0,1616),(44,1636),(47,1642),(0,1622),(-47,1642),(-44,1636)],[(-300,1500),(-45,1500),(-45,1700),(-300,1700)],1.4,color='#e6f7ff',base=-.9)
plaque('pl_menton','Menton','helmet','neck','casque',[(-34,1543),(0,1532),(34,1543),(24,1519),(-24,1519)],[(-300,1500),(-30,1500),(-30,1600),(-300,1600)],7)
# --- pied
plaque('pl_orteil','Coque d\'orteil','foot','ankle','pied',[(60,0),(190,0),(190,60),(60,60)],[(-300,12),(-66,12),(-92,34),(-78,80),(-300,80)],5)
plaque('pl_dessus','Dessus de pied','foot','ankle','pied',None,[(-72,80),(-86,36),(-58,12),(-18,12),(-34,40),(-22,84),(-60,100)],5)
plaque('pl_talon','Talon','foot','ankle','pied',None,[(4,12),(300,12),(300,62),(34,62)],5)
shell('coque_cuisse','Coque de cuisse','thigh','hip','Volume à grands plans de la cuisse',vis=[('v1','x',1,50,0,825),('v2','x',-1,-50,0,825),('v3','x',1,50,0,620),('v4','x',-1,-50,0,620)],cut='xy(-213 mm)')
shell('coque_tibia','Coque de tibia','shin','knee','Volume à grands plans du mollet',vis=[('v1','x',1,41,4,400),('v2','x',-1,-41,4,400),('v3','x',1,41,4,170),('v4','x',-1,-41,4,170)],cut='xy(-205 mm)')
shell('coque_bras','Coque de bras','upper','sh','Volume à grands plans du bras',vis=[('bv1','y',1,41,213,1270),('bv2','y',-1,-41,213,1270)])
shell('coque_avant_bras','Coque d\'avant-bras','fore','el','Volume à grands plans de l\'avant-bras',vis=[('v1','x',1,33,0,1030)])
shell('coque_epaule','Coque d\'épaule','pauldron','sh','Dôme lisse de l\'épaule',top=False,extra=['  // Passage du moyeu d\'épaule','  sketch moyeu_plan on yz { o = circle(d: 54 mm) }','  passage = cut(moyeu_plan, depth: 120 mm)'],vis=[('pv1','y',1,41,213,1390),('pv2','y',-1,-41,213,1390)])
sx=[f'  // Passage des moteurs d\'épaule de chaque côté','  sketch bras_plan on yz { rond = circle(d: 100 mm, center: [0, 355 mm]) }','  passage_bras = cut(bras_plan)']
shell('coque_torse','Plastron et dos','chest','waist','Volume à grands plans du torse',extra=sx,vis=[('v1','y',1,76,50,1402),('v2','y',1,76,-50,1402)],cut='yz')
shell('coque_bassin','Ceinture de bassin','belt','pel','Volume à grands plans du bassin',vis=[('v1','y',1,61,40,1007),('v2','y',1,61,-40,1007)])
# codpiece
part('coque_avant_bassin','Plaque avant de bassin',body('volume',S['cod'],J['pel'],'Pièce noire qui descend entre les cuisses')+[BASE],SKIN)
# kneecap, abs plate
part('rotule','Rotule',body('volume',S['rot'],J['knee'],'Socle de la genouillère')+[BASE],SKIN)
sec=F([[1072,0,-60,26,16,12],[1140,0,-63,48,24,14],[1180,0,-68,40,17,14]],(.4,.1,.3,.9,1.2))
# helmet & visor
vis='polygon([[-54 mm, 212 mm], [0, 190 mm], [54 mm, 212 mm], [68 mm, 182 mm], [58 mm, 116 mm], [24 mm, 76 mm], [-24 mm, 76 mm], [-58 mm, 116 mm], [-68 mm, 182 mm]], corner: 1.5 mm)'
hz=J['neck']
part('casque','Casque',body('volume',S['helmet'],hz,'Volume à grands plans du casque')+hollow(S['helmet'],hz,top=False)+[
 '  // Ouverture de la visière',f'  sketch visiere_plan on xz {{ contour = {vis} }}','  ouverture = cut(visiere_plan, depth: -200 mm)' if 0 else '  ouverture = cut(visiere_plan, from: -140 mm, depth: 140 mm)','  // Logement des pastilles','  sketch pastille_plan on yz { o = circle(d: 50.6 mm, center: [-2 mm, 152 mm]) }','  logement = cut(pastille_plan)',*AVANT.get('casque',[]),BASE],RED)
part('visiere','Visière',body('volume',S['helmet'],hz,'Même galbe que le casque, 1 mm en retrait',grow=-1)+hollow([s[:3]+[v-1 for v in s[3:6]]+s[6:] for s in S['helmet']],hz,wall=2.5,top=False)+[
 '  // Ne garde que l\'avant, au contour de l\'ouverture moins un jeu',f'  sketch contour_plan on xz {{ contour = offset({vis}, -0.4 mm) }}','  contour_net = cut(contour_plan, outside: true)','  avant = cut(above: xz(-0.1 mm))' if 0 else '  sketch arriere_plan on xz { tout = rect(400 mm, 700 mm) }\n  arriere = cut(arriere_plan, depth: 300 mm)',BASE],GLS,mat='PETG')
# ---- black / structural parts
def cyl(n,ax,c,d,L,ch=2):
    pl={'x':('yz',c[0],f'{f(c[1])} mm, {f(c[2])} mm'),'y':('xz',-c[1],f'{f(c[0])} mm, {f(c[2])} mm'),'z':('xy',c[2],f'{f(c[0])} mm, {f(c[1])} mm')}[ax]
    return [f'  sketch {n}_p on {pl[0]}({f(pl[1])} mm) {{ o = circle(d: {f(d)} mm, center: [{pl[2]}]) }}',f'  {n} = extrude({n}_p, {f(L)} mm, both: true)']
def bar(n,ax,c,w,h,L,r=3):
    pl={'x':('yz',c[0],c[1],c[2]),'y':('xz',-c[1],c[0],c[2]),'z':('xy',c[2],c[0],c[1])}[ax]
    return [f'  sketch {n}_p on {pl[0]}({f(pl[1])} mm) {{ o = rect({f(w)} mm, {f(h)} mm, center: {P(pl[2],pl[3])}, corner: {r} mm) }}',f'  {n} = extrude({n}_p, {f(L)} mm, both: true)']
def motor(fn,ref,d,L,note=''):
    part(fn,f'Gabarit {ref}',([f'  // rough: {note}'] if note else [])+[f'  param d = {d} mm "Diamètre du moteur"',f'  param l = {L} mm "Longueur du moteur"',
     '  // Encombrement du futur moteur','  sketch corps_p on xy { o = circle(d: d) }','  corps = extrude(corps_p, l, both: true)','  arrondi = chamfer(edges(corps, circular), 2 mm)',
     '  // Flasque de sortie visible','  sketch gorge_p on corps.top { o = circle(d: d * 0.78) - circle(d: d * 0.7) }','  gorge = cut(gorge_p, depth: 1.5 mm)',
     '  // Passage de la vis de blocage M10','  axe = hole(corps.top, at: [0, 0], d: 10.4 mm)',
     f'  vis = hole(corps.top, at: ring(center: [0, 0], d: d * 0.56, count: 8), d: 4.2 mm, depth: 10 mm)',BASE],MOT)
motor('gabarit_a9025','moteur EC-A9025',106,87); motor('gabarit_a7225','moteur EC-A7225',88,81); motor('gabarit_a6416','moteur EC-A6416',88,67.5)
motor('gabarit_a43','moteur EC-A4315 / A4310',56,62,'dimensions du A4315 et du A4310 à confirmer avec le fournisseur')
def rel(k,p): o=J[k]; return tuple(a-b for a,b in zip(p,o))
def mf(n,k,p,ax): return fr(n,rel(k,p),{'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[ax],{'x':(0,1,0),'y':(1,0,0),'z':(1,0,0)}[ax])
T='  // Tube aluminium carré 30 x 30, provisoire tant que les moteurs manquent'
JO=dict(os_bassin='pel',os_cuisse='hip',os_tibia='knee',os_torse='waist',os_bras='sh',os_avant_bras='el')
def frame(fn,title,lines): part(fn,title,lines+taraud(JO[fn]),ALU,mat='6061-T6',made='saw then drill',alt='  or made by machine')
ax=(1,0,0);up=(0,0,1)
C=lambda c:c  # joint-local coordinates below
PL='  // Deux flasques latéraux : les moteurs se logent entre eux'
def box(n,x0,x1,y0,y1,z0,z1): return bar(n,'z',((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),x1-x0,y1-y0,z1-z0,r=min(3,(x1-x0)/3,(y1-y0)/3))
frame('os_bassin','Châssis de bassin',['  // Plaque haute, prolongée jusqu\'au mât du socle']+box('plaque',-75,75,-22,150,55,67)+box('queue',-30,30,140,205,55,67)+['  // Plaque arrière qui tient les moteurs de hanche']+box('dos',-165,165,54,61,-35,62)+box('dos_haut',-60,60,54,61,50,100)+
 [BASE,fr('hanche_g',(125,0,0),ax,up),fr('hanche_d',(-125,0,0),(-1,0,0),up),fr('taille',(0,0,125)),fr('mat',(0,185,55)),mf('roulis_g','pel',(58,106,920),'y'),mf('roulis_d','pel',(-58,106,920),'y'),mf('tangage_g','pel',(125,0,920),'x'),mf('tangage_d','pel',(-125,0,920),'x'),mf('lacet','pel',(0,0,1030),'z')])
frame('os_cuisse','Châssis de cuisse',[PL]+box('flasque_e',45,50,-24,24,-470,40)+box('flasque_i',-50,-45,-24,24,-470,40)+box('entretoise_h',-46,46,-20,20,-190,-172)+box('entretoise_b',-46,46,-20,20,-345,-327)+
 [BASE,fr('axe',(0,0,0),ax,up),fr('disque_genou',(50.2,0,-430),ax,up),fr('disque_hanche',(59.7,2,8),ax,up),fr('genou',(0,0,-430),ax,up),mf('lacet','hip',(125,0,805),'z'),mf('m_genou','hip',(125,0,490),'x')])
frame('os_tibia','Châssis de tibia',[PL]+box('flasque_e',35.5,41,-16,16,-396,-55)+box('flasque_i',-41,-35.5,-16,16,-396,-55)+box('entretoise_h',-37,37,-16,16,-68,-55)+box('entretoise_b',-37,37,-14,18,-318,-303)+
 [BASE,fr('axe',(0,0,0),ax,up),fr('cheville',(0,2,-382),ax,up),mf('cheville_a','knee',(125,12,372),'x'),mf('cheville_b','knee',(125,12,276),'x')])
frame('os_torse','Colonne et épaules',['  // Colonne et barre d\'épaules en tube 30 x 30, derrière les moteurs']+box('pied',-40,40,-36,52,27,33)+box('colonne',-15,15,20,50,30,362)+box('barre',-66,66,46,76,340,370)+box('flasque_g',61,67,-30,74,315,395)+box('flasque_d',-67,-61,-30,74,315,395)+box('montant',-15,15,40,56,360,394)+box('tablette',-30,30,-30,56,386,394)+
 [BASE,fr('axe',(0,0,0)),fr('verin_g',(97,-26,18),(.05,-.03,.998),(0,1,0)),fr('verin_d',(-97,-26,18),(-.05,-.03,.998),(0,1,0)),fr('cou',(0,4,425)),fr('ep_g',(208,0,355),(.99619,0,.08716),(-.08716,0,.99619)),fr('ep_d',(-208,0,355),(-.99619,0,.08716),(.08716,0,.99619)),mf('tang_g','waist',(103,0,1400),'x'),mf('tang_d','waist',(-103,0,1400),'x')])
frame('os_bras','Châssis de bras',['  // Moyeu fixé à la sortie du moteur d\'épaule']+cyl('moyeu','x',(-56,0,0),44,20)+box('dos_moyeu',-49,-44.5,-36,36,-20,20)+[PL]+box('flasque_a',-46,22,-41,-35,-20,20)+box('flasque_r',-46,22,35,41,-20,20)+box('jambe_a',-12,22,-41,-35,-160,10)+box('jambe_r',-12,22,35,41,-160,10)+box('entretoise',-12,22,-40,40,-160,-150)+box('tube',-6,18,-12,12,-238,-152)+box('fourche',-31,43,-14,14,-246,-236)+box('joue_e',38,43,-16,16,-300,-238)+box('joue_i',-31,-26,-16,16,-300,-238)+
 [BASE,fr('axe',(0,0,0),ax,up),fr('disque_coude',(43.2,0,-280),ax,up),fr('coude',(6,0,-280),ax,up),mf('roulis','sh',(208,0,1400),'y'),mf('lacet','sh',(214,0,1290),'z'),mf('m_coude','sh',(214,0,1120),'x')])
frame('os_avant_bras','Châssis d\'avant-bras',['  // Rail entre le coude et le poignet, à côté du moteur de poignet']+box('tete',-14,34,-9,9,-60,-29)+box('rail',28.5,33,-9,9,-200,-30)+box('pied',-12,33,-9,9,-222,-190)+[BASE,fr('axe',(0,0,0),ax,up),fr('main',(0,-2,-228)),mf('poignet','el',(214,0,962),'z')])
# black skins
part('ventre','Gaine de ventre',body('volume',S['abdo'],J['waist'],'Gaine noire entre le torse et le bassin')+hollow(S['abdo'],J['waist'])+
 ['  // Nervures horizontales']+[l for i,z in enumerate((30,55,80,105,130)) for l in (f'  sketch r{i}_p on xy({z} mm) {{ o = circle(d: 300 mm) - offset({oval(interp(S["abdo"],1045+z),J["waist"])}, -1.4 mm) }}',f'  r{i} = cut(r{i}_p, depth: 5 mm)')]+[BASE],BLK)
neck=[[1440,0,6,46,43,44],[1477,0,4,45,41,43],[1505,0,-2,46,43,44],[1556,0,-12,42,39,40]]
part('cou','Gaine de cou',body('volume',neck,J['neck'],'Cou noir')+['  // Nervures du cou']+[l for i,z in enumerate((-8,8,24)) for l in (f'  sketch r{i}_p on xy({z} mm) {{ o = circle(d: 200 mm) - offset({oval(interp(neck,1470+z),J["neck"])}, -2 mm) }}',f'  r{i} = cut(r{i}_p, depth: 5 mm)')]+[fr('axe',(0,0,0)),fr('tendon_g',(34,-51,7.6),(-.05,-.12,.991),(0,1,0)),fr('tendon_d',(-34,-51,7.6),(.05,-.12,.991),(0,1,0)),BASE],BLK)
part('oreille','Pastille de casque',cyl('disque','x',(0,0,0),50,14)+['  bord = chamfer(edges(disque, circular), 2.5 mm)','  sketch creux_p on disque.right { o = circle(d: 32 mm) - circle(d: 16 mm) }','  creux = cut(creux_p, depth: 2 mm)',BASE],BLK)
# foot
part('pied','Coque de pied',body('volume',foot,J['ankle'],'Volume à grands plans du pied')+AVANT.get('pied',[])+[BASE,fr('axe',(0,0,0),ax,up)],SKIN)
sole=F([[0,125,-38,47,124,98],[9,125,-38,48,126,99]],(.6,.62,.6,.65,0))
part('semelle','Semelle',['  // Semelle souple antidérapante',f'  sketch plan on xy(-108 mm) {{ o = {oval(sole[1],J["ankle"])} }}','  semelle = extrude(plan, 9 mm)',BASE],BLK,mat='TPU')
part('rot_cheville','Rotule de cheville',cyl('corps','x',(0,0,0),34,68)+cyl('cou','z',(0,0,-13.6),46,14)+[BASE],BLK)
# hand: palm + 4 fingers + thumb, slightly curled, printed fixed
def limb(n,pts,d): return [f'  {n} = tube(along: [{", ".join(P(*p) for p in pts)}], d: {d} mm, bend: {d*.7:.1f} mm)']
pl=[[-98,0,-6,17,36,34],[-70,0,-6,18,42,38],[-40,0,-3,17,36,34],[-14,0,0,18,24,24],[6,0,0,20,22,22]]
hand=body('paume',[[z,*r] for z,*r in pl],(0,0,0),'Paume lisse')
DG=[(-34,66),(-12,76),(10,72),(30,58)]
def rb(n,x,y,z,tx,wy): return f'  sketch {n} on xy({f(z)} mm) {{ o = polygon(['+', '.join(P(x+a*tx/2,y+b*wy/2) for a,b in((-1,-.6),(-.6,-1),(.6,-1),(1,-.6),(1,.6),(.6,1),(-.6,1),(-1,.6)))+']) }'
for i,(y,L) in enumerate(DG):
    p=[(0,-84),(1,-98-L*.36),(-6,-98-L*.72),(-20,-98-L)]; hand.append('  // Doigt : trois phalanges taillées et leurs articulations')
    for k in range(3):
        (x0,z0),(x1,z1)=p[k],p[k+1]; w=16-1.5*k; d=(z0-z1); e=3/d
        hand+=[rb(f'd{i}{k}a',x0+(x1-x0)*e,y,z0-3,w-1,w),rb(f'd{i}{k}b',x1+(x0-x1)*e,y,z1+3,w-3.5,w-2),f'  ph{i}{k} = loft([d{i}{k}a, d{i}{k}b])']
        if k<2: hand+=cyl(f'art{i}{k}','y',(x1,y,z1),10.5,w-3)
hand+=limb('pouce',[(0,-28,-40),(-6,-54,-62),(-12,-60,-92)],16)
part('main_fixe','Main fixe à cinq doigts',hand+[BASE]+[fr(f'dos{i}',(-2.5+.963*7,y,-98-L*.54-.27*7),(.963,0,-.27),(0,1,0)) for i,(y,L) in enumerate(DG)],BLK)
part('phalange','Plaque de phalange',['  sketch p on xy { o = polygon([[-5.5 mm, -6 mm], [0, -9 mm], [5.5 mm, -6 mm], [5.5 mm, 9 mm], [0, 6 mm], [-5.5 mm, 9 mm]]) }','  plaque = extrude(p, 4 mm)',BASE],RED)
part('dos_main','Plaque de main',body('volume',[[-86,21,-4,5,26,24],[-60,22,-4,6,32,28],[-30,21,-2,5,24,22]],(0,0,0),'Plaque rouge sur le dos de la main')+moins([[z,*q] for z,*q in pl[:4]],(0,0,0),.3)+[BASE],RED)
HEX='[-50 mm, 26 mm], [-20 mm, 58 mm], [34 mm, 58 mm], [58 mm, 14 mm], [30 mm, -36 mm], [-26 mm, -36 mm]'
part('coque_hanche','Bouclier de hanche',['  // Plaque à six pans qui couvre le moteur de hanche','  sketch plan on yz(50.5 mm) { o = polygon(['+HEX+']) }','  plaque = extrude(plan, 9 mm)','  biseau = chamfer(edges(plaque.top, plaque.sides), 4 mm)',BASE],SKIN)
part('pl_hanche','Plaque de hanche',['  // Deuxième couche, évidée autour du disque','  sketch plan on yz(59.7 mm) { o = offset(polygon(['+HEX+']), -7 mm) - circle(d: 48 mm, center: [2 mm, 8 mm]) }','  plaque = extrude(plan, 7 mm)',BASE],RED)
DQ=lambda d:['  // Disque mécanique : gorge, couronne de vis et moyeu',f'  sketch p on xy {{ o = circle(d: {d} mm) }}','  disque = extrude(p, 9 mm)','  bord = chamfer(edges(disque.top, disque.sides), 2 mm)',f'  sketch g on disque.top {{ o = circle(d: {f(d*.74)} mm) - circle(d: {f(d*.5)} mm) }}','  gorge = cut(g, depth: 3 mm)',f'  vis = hole(disque.top, at: ring(center: [0, 0], d: {f(d*.87)} mm, count: 8), d: {f(max(2.5,d*.05))} mm, depth: 3 mm)',fr('moyeu',(0,0,9)),BASE]
part('disque_genou','Disque de genou',DQ(80),MOT); part('disque_coude','Disque de coude',DQ(54),MOT); part('disque_hanche','Disque de hanche',DQ(44),MOT)
part('bague','Bague de moyeu',['  // Six pans, rappel de la hanche','  sketch p on xy { o = ngon(6, across: 16 mm) - circle(d: 7 mm) }','  bague = extrude(p, 3 mm)','  bord = chamfer(edges(bague.top, bague.sides), 1 mm)',BASE],BLK)
part('vis_m3','Vis M3 à tête cylindrique',['  // Tête seule visible ; tige courte','  sketch t on xy { o = circle(d: 7 mm) }','  tete = extrude(t, 3 mm)','  sketch six on tete.top { o = ngon(6, across: 3 mm) }','  empreinte = cut(six, depth: 1.6 mm)','  sketch g on xy { o = circle(d: 2.6 mm) }','  tige = extrude(g, 6 mm, down: true)',BASE],BLK,mat='1018 steel',made='bought')
part('verin','Vérin de taille décoratif',['  // Corps et tige, deux diamètres','  corps = tube(along: [[0, 0, 0], [0, 0, 92 mm]], d: 17 mm)','  tige = tube(along: [[0, 0, 90 mm], [0, 0, 158 mm]], d: 9 mm)','  bague_b = tube(along: [[0, 0, 80 mm], [0, 0, 94 mm]], d: 21 mm)',BASE],STEEL)
part('tendon','Tendon de cou',['  corps = tube(along: [[0, 0, 0], [0, 0, 23 mm]], d: 11 mm)','  tige = tube(along: [[0, 0, 22 mm], [0, 0, 39 mm]], d: 6 mm)',BASE],STEEL)
part('aileron','Aileron de casque',['  // Lame biseautée qui part du disque vers l\'arrière','  sketch p on yz { o = polygon([[-12 mm, 4 mm], [8 mm, -14 mm], [66 mm, 30 mm], [84 mm, 62 mm], [40 mm, 36 mm]]) - circle(d: 31 mm) }','  lame = extrude(p, 5 mm)',BASE,MIR],RED)
part('bloc_dos','Bloc dorsal',['  // Volume réservé à la batterie, entre les plaques dorsales','  sketch p on xz { o = polygon([[-52 mm, 296 mm], [-40 mm, 412 mm], [40 mm, 412 mm], [52 mm, 296 mm], [30 mm, 280 mm], [-30 mm, 280 mm]]) }','  bloc = extrude(p, 46 mm, from: -146 mm)','  biseau = chamfer(edges(bloc.bottom, bloc.sides), 9 mm)']+[l for i in range(5) for l in (f'  sketch a{i} on xz(-160 mm) {{ o = polygon([[-26 mm, {378-i*16} mm], [0, {368-i*16} mm], [26 mm, {378-i*16} mm], [26 mm, {385-i*16} mm], [0, {375-i*16} mm], [-26 mm, {385-i*16} mm]]) }}',f'  aeration{i} = cut(a{i}, from: -30 mm, depth: 50 mm)')]+moins(S['chest'],J['waist'],.3)+[BASE],SKIN)
part('ailette_dos','Ailette dorsale',['  // Lame rouge appuyée contre le bloc dorsal','  sketch p on yz(37 mm) { o = polygon([[106 mm, 330 mm], [138 mm, 322 mm], [152 mm, 384 mm], [146 mm, 462 mm], [126 mm, 478 mm], [112 mm, 420 mm]], corner: 4 mm) }','  lame = extrude(p, 21 mm)','  // Creux à la forme du bloc','  sketch b on xz { o = offset(polygon([[-52 mm, 296 mm], [-40 mm, 412 mm], [40 mm, 412 mm], [52 mm, 296 mm], [30 mm, 280 mm], [-30 mm, 280 mm]]), 0.3 mm) }','  appui_bloc = cut(b)']+[BASE,MIR],ACC)
COL=[[1458,0,8,84,66,68],[1482,0,6,74,60,62],[1512,0,3,66,56,58]]
COL=[q+[.5,.4,.45,.55,0,1] for q in COL]
part('col','Col',['  // Col ouvert en V devant, dégagé autour du cou']+body('volume',COL,J['waist'],'Anneau évasé')+[f'  sketch in{i} on xy({f(q[0]-J["waist"][2]+d)} mm) {{ o = {oval(q,J["waist"],4)} }}' for i,(q,d) in enumerate(zip(COL,(-1,0,1)))]+['  vide = cut(loft: [in0, in1, in2])','  sketch v on xz { o = polygon([[0, 424 mm], [44 mm, 480 mm], [-44 mm, 480 mm]]) }','  encolure = cut(v, from: -200 mm, depth: 200 mm)']+moins(S['chest'],J['waist'],.4)+[BASE],ACC)
# stand
part('socle','Socle',['  // Plaque large : le corps fixe ne doit pas tenir debout sans elle','  sketch p on xy { o = rect(620 mm, 600 mm, center: [0, 30 mm], corner: 60 mm) }','  plaque = extrude(p, 24 mm, down: true)',BASE,fr('mat',(0,185,0))],'#3a332c',mat='Birch plywood" (density: 680 kg/m3) //',made='cnc_router',alt='  or made by saw then drill')
part('mat','Mât du socle',['  // Tube acier 40 x 40 x 2','  sketch m on xy { o = rect(40 mm, 40 mm, corner: 3 mm) - rect(36 mm, 36 mm, corner: 1 mm) }','  tube = extrude(m, 975 mm)','  sketch pl on xy { o = rect(120 mm, 120 mm, corner: 8 mm) }','  platine = extrude(pl, 5 mm)','  vis = hole(platine.top, at: grid(center: [0, 0], count: [2, 2], step: [90 mm, 90 mm]), d: 9 mm)',BASE,fr('haut',(0,0,975))],BLK,mat='1018 steel',made='saw then weld',alt='  or made by laser then weld')
A=[];u=A.append
u('partdown 3');u('assembly "Asimov2, corps fixe 1,75 m" {')
parts=sorted(os.path.basename(p)[:-9] for p in glob.glob(R+'*.part.txt'))
def visser(inst,fn):
    for v in PLQ.get(fn,[]): use(f'{inst}_{v}','vis_m3'); fix(f'{inst}.{v}',f'{inst}_{v}.base')
def pose(host,inst,fn,m=False): use(inst,fn,m); fix(host+'.base',inst+('.miroir' if m and '_' not in host else '.base')); visser(inst,fn)
def use(n,fn,mir=False,h=None): u(f'  use {n} = part("{fn}.part"'+(', mirror: yz' if mir else '')+(f', moitie: {h}' if h is not None else '')+')')
CUT=('coque_cuisse','coque_tibia','coque_torse')
jn=[0]
def fix(a,b): jn[0]+=1; u(f'  joint f{jn[0]} = fixed({a}, {b}, same_way: true)')
use('socle','socle');use('mat','mat');use('bassin','os_bassin');fix('socle.mat','mat.base');fix('mat.haut','bassin.mat')
u('  // Bassin')
for n in('coque_bassin','coque_avant_bassin'): use('c_'+n[6:],n);fix('bassin.base','c_'+n[6:]+'.base')
for n,fn in(('roulis_g','a9025'),('roulis_d','a9025'),('tangage_g','a9025'),('tangage_d','a9025'),('lacet','a7225')): use('m_'+n,'gabarit_'+fn);fix('bassin.'+n,f'm_{n}.base')
pose('bassin','pl_ceinture_','pl_ceinture');pose('bassin','pl_avant_bassin_','pl_avant_bassin')
for s,m in(('g',False),('d',True)): pose('bassin','pl_flanc_'+s,'pl_flanc',m)
u('  // Torse et tête');use('torse','os_torse');u('  joint taille = revolute(bassin.taille, torse.axe, same_way: true, limit: -60..60 deg, at: 0 deg)')
for h in(0,1): use(f't_coque_{h}','coque_torse',False,h);fix('torse.base',f't_coque_{h}.base')
for n in('ventre',): use('t_'+n,n);fix('torse.base',f't_{n}.base')
for n in('tang_g','tang_d'): use('m_'+n,'gabarit_a6416');fix('torse.'+n,f'm_{n}.base')
use('cou','cou');u('  joint tete = revolute(torse.cou, cou.axe, same_way: true, limit: -70..70 deg, at: 0 deg)')
for n in('casque','visiere'): use(n+'_',n);fix('cou.base',n+'_.base')
for n in TORSE+(['col'] if V.get('col',1) else [])+['pl_lombaire']+[f'abdo_{i+1}' for i in range(len(NV))]+['bloc_dos']: pose('torse',n+'_',n)
for n in('pl_crete','pl_menton','regard'): pose('cou',n+'_',n)
for s,m in(('g',False),('d',True)):
    for n in PAIRES+['pl_omoplate']+(['ailette_dos'] if V.get('ailettes',1) else []): pose('torse',f'{n}_{s}',n,m)
    for n in('pl_machoire','pl_tempe'): pose('cou',f'{n}_{s}',n,m)
    pass
    use('aileron_'+s,'aileron',m);fix(f'casque_.aileron_{s}',f'aileron_{s}.'+('miroir' if m else 'base'))
u('  frame rien = place(origin: [0, 0, 0], z: [0, 0, 1])') if 0 else None
for s,m in(('g',False),('d',True)):
    u(f'  // Côté {"gauche" if s=="g" else "droit"}'); q=-1 if m else 1; rg=lambda a,b:f'{min(a*q,b*q)}..{max(a*q,b*q)} deg'
    for n,fn in(('cuisse','os_cuisse'),('tibia','os_tibia'),('pied','pied'),('bras','os_bras'),('avbras','os_avant_bras')): use(f'{n}_{s}',fn,m)
    u(f'  joint hanche_{s} = revolute(bassin.hanche_{s}, cuisse_{s}.axe, same_way: true, limit: {rg(-74,0)}, at: 0 deg)')
    u(f'  joint genou_{s} = revolute(cuisse_{s}.genou, tibia_{s}.axe, same_way: true, limit: {rg(0,70)}, at: 0 deg)')
    u(f'  joint cheville_{s} = revolute(tibia_{s}.cheville, pied_{s}.axe, same_way: true, limit: {rg(-20,20)}, at: 0 deg)')
    u(f'  joint epaule_{s} = revolute(torse.ep_{s}, bras_{s}.axe, same_way: true, limit: {rg(-150,50)}, at: {-6*q} deg)')
    u(f'  joint coude_{s} = revolute(bras_{s}.coude, avbras_{s}.axe, same_way: true, limit: {rg(-85,0)}, at: {-20*q} deg)')
    for host,ps in(('cuisse',['coque_cuisse','coque_hanche']),('tibia',['coque_tibia','rotule']),('pied',['semelle','rot_cheville']),('bras',['coque_epaule','coque_bras']),('avbras',['coque_avant_bras'])):
        for n in ps:
            for h in ((0,1) if n in CUT else (None,)): v=f'{n}_{s}'+('' if h is None else f'_{h}'); use(v,n,m,h);fix(f'{host}_{s}.base',v+'.base')
    for host,ps in(('cuisse',MEMBRES['coque_cuisse']+['pl_hanche']),('tibia',MEMBRES['coque_tibia']+['pl_genou']),('bras',MEMBRES['coque_bras']+['pl_epaule']+[n for n in('pl_epaule_bas','lame_epaule','relief_epaule') if os.path.exists(R+n+'.part.txt')]),('avbras',MEMBRES['coque_avant_bras']),('pied',['pl_orteil','pl_dessus','pl_talon'])):
        for n in ps: pose(f'{host}_{s}',f'{n}_{s}',n,m)
    for host,n in(('cuisse','disque_hanche'),('cuisse','disque_genou'),('bras','disque_coude')):
        use(f'{n}_{s}',n);fix(f'{host}_{s}.{n}',f'{n}_{s}.base');use(f'bague_{n}_{s}','bague');fix(f'{n}_{s}.moyeu',f'bague_{n}_{s}.base')
    for n in('main','dos_main'): use(f'{n}_{s}',{'main':'main_fixe'}.get(n,n),m);fix(f'avbras_{s}.main',f'{n}_{s}.base')
    for i in range(4): use(f'phalange{i}_{s}','phalange');fix(f'main_{s}.dos{i}',f'phalange{i}_{s}.base')
    for host,mo in(('cuisse',[('lacet','a7225'),('m_genou','a9025')]),('tibia',[('cheville_a','a6416'),('cheville_b','a6416')]),('bras',[('roulis','a6416'),('lacet','a43'),('m_coude','a43')]),('avbras',[('poignet','a43')])):
        for n,fn in mo: v=f'm_{host}_{n}_{s}';use(v,'gabarit_'+fn,m);fix(f'{host}_{s}.{n}',v+'.base')
use('oreille_g','oreille');use('oreille_d','oreille',True)
u('  joint o1 = fixed(casque_.oreille_g, oreille_g.base, same_way: true)');u('  joint o2 = fixed(casque_.oreille_d, oreille_d.base, same_way: true)')
u('  pose repos = [epaule_g: -6 deg, epaule_d: 6 deg, coude_g: -20 deg, coude_d: 20 deg]')
u('  pose marche = [hanche_g: -28 deg, genou_g: 34 deg, hanche_d: 5 deg, genou_d: -10 deg, epaule_g: 25 deg, epaule_d: 35 deg, coude_g: -45 deg, coude_d: 60 deg]')
u('}')
open(R+'main.asm.txt','w').write('\n'.join(A)+'\n')
p=R+'casque.part.txt';t=open(p).read();i=t.rindex('}');open(p,'w').write(t[:i]+fr('oreille_g',(80,-2,152))+'\n'+fr('oreille_d',(-80,-2,152),(0,0,1),(1,0,0))+'\n'+fr('aileron_g',(87.2,-2,152))+'\n'+fr('aileron_d',(-87.2,-2,152))+'\n}\n')
