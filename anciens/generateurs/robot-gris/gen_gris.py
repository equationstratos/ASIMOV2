import re,math,json,os,glob
import sys
R=sys.argv[1]
for g in glob.glob(R+'*.part.txt'): os.remove(g)
f=lambda v:('%.2f'%v).rstrip('0').rstrip('.') if abs(v)>.004 else '0'
P=lambda *a:'['+', '.join(f(v)+(' mm' if abs(v)>.004 else '') for v in a)+']'
DARK='#7d0c13';SKIN='#1b1d21';STEEL='#8b9198';RED='#c2151f';BLK='#24262b';GLS='#0a0b0e';ALU='#2b2d32';MOT='#3a3d44'
# réglages d'une variante, par la variable d'environnement VARIANTE (JSON) ; sans elle, version de base
V=json.loads(os.environ.get('VARIANTE','{}'))
RED='#92969e';SKIN='#1c1e22';BLK='#222429';ALU='#2b2d32';MOT='#34373d';STEEL='#c3c7cd';NOIR='#2c2f35';CYAN='#19d8ea'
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
 thigh=F([[530,125,0,58,58,59],[640,129,-4,70,78,76],[775,132,-6,82,96,92],[880,127,0,62,66,69]],(.5,.4,.38,.6,1.1),(.3,.6,.35,.45,1.1)),
 shin=F([[128,125,5,47,42,43],[240,125,6,51,48,61],[352,125,8,58.5,56,78],[441,125,0,53.5,53,56]],(.42,.56,.25,.6,1.08),(.5,.4,.3,.5,1.06)),
 upper=F([[1168,214,0,44,46,46],[1222,214,0,52,55,54],[1318,214,0,47,50,50]],(.55,.3,.3,.55,1.08),(.4,.5,.45,.45,1.08)),
 fore=F([[905,214,-2,39,40,40],[1036,215,-3,58,60,68],[1080,214,0,43,46,48]],(.5,.35,.3,.5,1.08),(.35,.5,.25,.4,1.08)),
 pauldron=F([[1322,212,0,51,54,54],[1404,212,0,63,63,63],[1446,207,0,51,56,56],[1468,200,0,28,32,32]],(.5,.6,.6,.5,0),(.5,.62,.62,.5,0)),
 chest=F([[1225,0,-4,78,62,70],[1300,0,-5,124,88,96],[1392,0,-2,150,104,108],[1432,0,5,140,88,96],[1476,0,8,70,57,60]],(.3,.35,.45,.55,1.12),(.5,.3,.3,.5,1.04)),
 abdo=F([[1050,0,0,64,54,67],[1140,0,-2,60,52,65],[1240,0,-4,69,53,60]],(.4,.4,.45,.5,1.1)),
 belt=F([[991,0,8,108,72,94],[1016,0,7,120,82,100],[1062,0,4,112,82,92]],(.35,.4,.4,.5,1.08)),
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
AVANT={};PLQ={};PAIRS=('pl_cotes','pl_aile','pl_omoplate')
def cassees(fn): return ('profil',) if fn in('pl_epaule_av','pl_epaule_ar','pl_epaule_mid','t1_joue','pl_genou','pl_dessus','pl_talon','t1_dome') else ('face',) if 1 else ('face',) if fn in FACE else ('profil',) if fn in PROFIL else ('face','profil')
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
        if fn in PAIRS or fn in('pl_pectoral','pl_clavicule','pl_cotes','pl_omoplate','pl_flanc','pl_machoire','pl_tempe'):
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
S['foot']=biseau(F([[14,125,-38,46,132,97],[34,125,-36,47,128,95],[64,125,-18,42,76,76],[87,125,0,33,42,45]],(.42,.62,.6,.6,1.03)))
foot=S['foot']
_g=S['fore'][3][6:];S['gant']=biseau([s for s in S['fore'] if s[0]<1040]+[interp(S['fore'],1048),[1085,216,0,56,56,66]+_g,[1116,219,4,40,30,44]+_g],8)
S['rot']=biseau(F([[384,125,-62,13,9,12],[440,125,-62,31,18,12],[492,125,-61,37,21,6],[526,125,-60,25,11,5]],(.4,.1,.3,.95,1.2)))
S['cod']=biseau(F([[868,0,-62,18,13,14],[925,0,-58,44,26,22],[987,0,-52,70,31,26]],(.4,.1,.2,.8,1.25)))
MEMBRES={}

AVF=[(-300,0),(-10,0),(-10,1900),(-300,1900)];ARR=[(300,0),(10,0),(10,1900),(300,1900)]
sy=lambda h:h+[(-x,z) for x,z in reversed(h) if x]
mi=lambda h,c:[(2*c-x,z) for x,z in reversed(h)]
def pl(host,n,titre,key,jo,coque,g,front=None,side=None,c=RED,base=0,**k):
    zz=[z for q in(front,side) if q for x,z in q if 450*(key!='foot')<0 or 20<z<1890]; zf=[[z for x,z in q] for q in(front,side) if q]
    lo=max(min(q) for q in zf); hi=min(max(q) for q in zf)
    if not k.get('gz') and hi-lo>20: k['zone']=(lo-24,hi+24)
    plaque(n,titre,key,jo,coque,front,side,g,color=c,base=base,**k); PIECES.setdefault(host,[]).append(n)
def fil(host,n,titre,key,jo,coque,base,front=None,side=None,h=1.5): pl(host,n,titre,key,jo,coque,base+h,front,side,CYAN,base)
PIECES={}
# --- cuisse : grande coque extérieure, plaque intérieure, joint en diagonale
K=('thigh','hip','coque_cuisse')
pl('cuisse','pl_cuisse_ext','Coque de cuisse extérieure',*K,9,[(96,858),(300,866),(300,592),(176,560),(160,560),(146,650),(124,722),(86,776)],ar=1.4,vis=[('y',-1,150,836),('y',1,150,836),('y',-1,170,600)])
pl('cuisse','pl_cuisse_int','Plaque de cuisse intérieure',*K,6,[(76,770),(114,717),(136,648),(150,556),(126,544),(-50,570),(-50,800),(60,792)],ar=1.2,vis=[('y',-1,104,600),('y',1,104,600)])
pl('cuisse','ins_cuisse','Insert de cuisse',*K,10.4,[(150,400),(400,400),(400,1000),(150,1000)],[(-26,846),(20,846),(30,800),(10,742),(-16,770)],NOIR,9)
fil('cuisse','fil_cuisse','Ligne lumineuse de cuisse',*K,9,[(134,778),(141,782),(159,704),(155,690),(149,706)],AVF)
fil('cuisse','fil_hanche','Témoin de hanche',*K,10.4,[(150,400),(400,400),(400,1000),(150,1000)],[(-7,832),(6,832),(8,816),(0,808),(-8,816)])
# --- tibia : deux coques de mollet, fente noire centrale à deux lignes, manchette
K=('shin','knee','coque_tibia')
EXT=[(158,432),(300,432),(300,236),(150,216),(136,238),(141,300),(156,372)]
pl('tibia','pl_mollet_ext','Coque de mollet extérieure',*K,8,EXT,ar=1.4,vis=[('y',-1,150,262),('y',1,150,262)])
pl('tibia','pl_mollet_int','Coque de mollet intérieure',*K,6,mi(EXT,125),ar=1.2,vis=[('y',-1,100,262),('y',1,100,262)])
pl('tibia','pl_manchette','Manchette de cheville',*K,5,[(25,134),(125,146),(225,134),(225,226),(147,207),(125,184),(103,207),(25,226)],ar=1.2,vis=[('y',-1,125,166)])
L=[(131.5,342),(136,346),(133,252),(129,244)]
fil('tibia','fil_tibia_a','Ligne lumineuse de tibia',*K,0,L,AVF,2.4); fil('tibia','fil_tibia_b','Ligne lumineuse de tibia',*K,0,mi(L,125),AVF,2.4)
pl('tibia','ins_mollet','Insert de mollet',*K,9.4,[(140,100),(400,100),(400,500),(140,500)],[(-12,404),(22,410),(30,350),(12,268),(-4,262),(-16,330)],NOIR,8)
fil('tibia','fil_mollet','Ligne lumineuse de mollet',*K,9.4,[(140,100),(400,100),(400,500),(140,500)],[(0,372),(5,374),(9,300),(5,284),(1,300)])
pl('tibia','pl_genou','Genouillère','rot','knee','rotule',6,None,[(-300,300),(-61,300),(-61,700),(-300,700)],ar=1.2)
# --- bras
K=('upper','sh','coque_bras')
pl('bras','pl_bras_ext','Coque de bras',*K,7,[(208,1178),(300,1188),(300,1304),(204,1304),(196,1290),(202,1230)],ar=1.2,vis=[('y',-1,226,1204),('y',1,226,1204)])
pl('bras','pl_bras_int','Plaque de bras intérieure',*K,5,[(196,1230),(190,1290),(120,1280),(120,1200),(201,1182)],c=NOIR,ar=1)
# --- avant-bras
K=('fore','el','coque_avant_bras')
pl('avbras','pl_avbras_ext','Coque d\'avant-bras','gant','el','coque_avant_bras',8,[(206,1000),(200,1066),(212,1090),(400,1112),(400,918),(222,908),(213,940)],[(-200,800),(200,800),(200,1062),(-26,1062),(-60,1050),(-200,1050)],base=1,ar=.3,vis=[('y',-1,226,930),('y',1,226,930)])
pl('avbras','pl_avbras_int','Plaque d\'avant-bras intérieure',*K,5,[(198,996),(192,1052),(120,1044),(120,930),(205,916),(206,938)],ar=1.2,vis=[('y',-1,196,934)])
pl('avbras','ins_avbras','Insert d\'avant-bras','gant','el','coque_avant_bras',9.4,[(226,800),(400,800),(400,1200),(226,1200)],[(-10,1050),(20,1054),(24,1000),(8,934),(-4,932),(-14,1000)],NOIR,8)
fil('avbras','fil_avbras','Ligne lumineuse d\'avant-bras','gant','el','coque_avant_bras',9.4,[(226,800),(400,800),(400,1200),(226,1200)],[(2,1030),(7,1032),(9,978),(5,960),(1,978)])
# --- épaule : deux coques grises, bande noire centrale
K=('pauldron','sh','coque_epaule'); ex=[(186,1200),(400,1200),(400,1600),(186,1600)]
pl('bras','pl_epaule_av','Épaulière avant',*K,8,ex,[(-130,1356),(-22,1330),(-15,1346),(-15,1420),(-24,1500),(-130,1500)],gz=6,ar=1.4,vis=[('y',-1,224,1384)])
pl('bras','pl_epaule_ar','Épaulière arrière',*K,8,ex,[(130,1356),(22,1330),(15,1346),(15,1420),(24,1500),(130,1500)],gz=6,ar=1.4,vis=[('y',1,224,1384)])
pl('bras','pl_epaule_mid','Bande d\'épaule',*K,5,ex,[(-12,1338),(12,1338),(12,1420),(19,1500),(-19,1500),(-12,1420)],c=NOIR,gz=4)
fil('bras','fil_epaule','Ligne lumineuse d\'épaule',*K,5,[(240,1200),(400,1200),(400,1600),(240,1600)],[(-3,1356),(3,1356),(3,1392),(-3,1392)])
# --- torse : grand plastron en V, flancs noirs, côtes, sternum noir
K=('chest','waist','coque_torse'); AT=[(-300,1100),(-34,1100),(-34,1600),(-300,1600)]; DT=[(300,1100),(40,1100),(40,1600),(300,1600)]
TORSE=[];PAIRES=[];PB=['  // Dégagement du moteur d\'épaule','  sketch bras_plan on yz { rond = circle(d: 100 mm, center: [0, 355 mm]) }','  passage_bras = cut(bras_plan)']
def tc(n,*a,**k): pl('torse_c',n,*a,**k)
def tp(n,*a,**k): pl('torse_p',n,*a,**k)
tc('pl_plastron','Plastron en V',*K,14,sy([(0,1296),(48,1326),(104,1384),(118,1418),(84,1444),(48,1452),(30,1436),(0,1428)]),AT,ar=1.6,vis=[('y',-1,s*92,1424) for s in(1,-1)])
tp('pl_flanc_haut','Flanc de torse',*K,8,[(56,1324),(112,1382),(126,1418),(147,1410),(147,1334),(112,1312),(84,1310)],AT,c=NOIR,ar=1.2,extra=PB)
fil('torse_p','fil_torse','Ligne lumineuse de torse',*K,8,[(98,1330),(106,1334),(130,1372),(128,1384),(122,1380),(98,1344)],AT)
tp('pl_cotes','Plaque des côtes',*K,8,[(78,1303),(112,1304),(150,1326),(150,1274),(108,1252),(88,1262),(70,1288)],AT,ar=1.2,vis=[('y',-1,96,1282)])
tc('pl_sternum','Sternum',*K,8,sy([(0,1232),(44,1238),(78,1256),(62,1286),(70,1302),(52,1318),(0,1286)]),AT,c=NOIR,ar=1.2)
tc('fil_sternum','Ligne lumineuse de sternum',*K,9.6,sy([(0,1254),(26,1262),(46,1288),(41,1291),(24,1269),(0,1261)]),AT,CYAN,8)
tp('sangle','Sangle d\'épaule',*K,9,[(56,1456),(96,1452),(110,1500),(50,1500)],c=NOIR,gz=9,ar=1)
tc('pl_dos','Plaque dorsale',*K,26,sy([(0,1270),(46,1284),(80,1330),(80,1398),(52,1440),(0,1448)]),DT,ar=4,vis=[('y',1,s*56,1400) for s in(1,-1)])
tp('pl_omoplate','Flanc dorsal',*K,9,[(87,1328),(56,1280),(84,1244),(116,1252),(147,1306),(147,1406),(112,1440),(62,1446),(87,1401)],DT,c=NOIR,ar=1.2,extra=PB)
fil('torse_p','fil_dos','Ligne lumineuse de dos',*K,9,[(78,1286),(90,1276),(112,1328),(112,1348),(104,1346)],DT)
for n in PIECES['torse_p']: pass
# --- bassin
K=('belt','pel','coque_bassin')
pl('bassin_p','pl_aile','Aile de bassin',*K,8,[(34,1012),(64,1002),(170,1030),(170,1080),(96,1066),(52,1044)],gz=0,ar=1.4,vis=[('y',-1,72,1026),('y',1,72,1026)])
pl('bassin_c','pl_boucle','Boucle de ceinture',*K,6,sy([(0,994),(26,1002),(42,1046),(26,1056),(0,1050)]),AVF,NOIR,ar=1)
fil('bassin_c','fil_boucle','Témoin de ceinture',*K,6,sy([(0,1014),(9,1020),(12,1032),(0,1028)]),AVF)
pl('bassin_c','pl_avant_bassin','Écusson de bassin','cod','pel','coque_avant_bassin',6,sy([(0,876),(20,890),(58,962),(50,980),(0,980)]),[(-300,800),(-60,800),(-60,1100),(-300,1100)],ar=1.4)
def coques(*a,**k): pass
lim=AT;NV=()
# --- pied
K=('foot','ankle','pied')
pl('pied','pl_dessus','Dessus de pied',*K,6,None,[(-190,16),(-60,16),(-30,40),(-14,84),(-60,110),(-190,110)],ar=1.2)
pl('pied','pl_talon','Talon',*K,6,None,[(-22,17),(200,17),(200,70),(28,64),(-4,48)],c=NOIR,ar=1)
pl('pied','ins_pied','Insert de pied',*K,7.4,[(112,0),(138,0),(134,110),(116,110)],[(-140,30),(-50,30),(-50,100),(-140,100)],NOIR,6)
for q,n in((0,'a'),(1,'b')): fil('pied','fil_pied_'+n,'Ligne lumineuse de pied',*K,6,[(125-90*q,0),(215-90*q,0),(215-90*q,110),(125-90*q,110)],[(6,26),(12,26),(28,52),(21,52)])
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
part('rotule','Rotule',body('volume',S['rot'],J['knee'],'Socle de la genouillère')+moins(S['shin'],J['knee'],.4)+[BASE],SKIN)
sec=F([[1072,0,-60,26,16,12],[1140,0,-63,48,24,14],[1180,0,-68,40,17,14]],(.4,.1,.3,.9,1.2))
# helmet & visor
hz=J['neck']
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

# --- tête : crâne sombre à facettes, visière noire, joues grises relevées, filets lumineux
S['tete']=biseau(F([[1530,0,-34,33,66,40],[1562,0,-22,54,86,62],[1612,0,-9,68,95,86],[1668,0,-5,71,97,98],[1712,0,-2,62,84,92],[1744,0,4,38,48,58]],(.42,.3,.35,.5,1.05),(.34,.5,.4,.5,1.06)),10)
PASSE=['  // Passage du cou','  sketch cou_p on xy(97 mm) { o = ellipse(97 mm, 106 mm, center: [0, -13 mm]) }','  passe_cou = cut(cou_p, depth: 70 mm)']
part('t1_peau','Crâne',body('volume',S['tete'],hz,'Crâne noir à facettes')+hollow(S['tete'],hz,top=False)+PASSE+[BASE],SKIN)
K=('tete','neck','x')
VF=sy([(0,1556),(22,1560),(33,1590),(57,1700),(36,1726),(0,1730)])
pl('cou_c','t1_visiere','Visière',*K,5,VF,[(-300,1400),(-20,1400),(-20,1900),(-300,1900)],GLS,ar=.8)
pl('cou_c','t1_menton','Menton',*K,7,sy([(0,1534),(24,1536),(44,1562),(40,1582),(27,1553),(0,1549)]),[(-300,1400),(-36,1400),(-36,1900),(-300,1900)],ar=1)
fil('cou_p','fil_tete','Filet de visière',*K,2,[(37.5,1594),(42,1594),(65,1697),(60.5,1699)],[(-300,1400),(-22,1400),(-22,1900),(-300,1900)],4)
pl('cou_p','t1_joue','Joue',*K,8,[(46,1400),(300,1400),(300,1720),(70.5,1720),(69,1697),(45,1588)],[(-66,1590),(-62,1566),(-34,1556),(6,1574),(16,1592),(34,1596),(66,1640),(74,1690),(44,1706),(10,1692),(-24,1700),(-46,1684),(-60,1650)],ar=1.2,extra=['  // Passage de la pastille','  sketch past on yz { o = circle(d: 53 mm, center: [-2 mm, 152 mm]) }','  logement = cut(past)'])
pl('cou_c','t1_dome','Calotte',*K,6,None,[(-60,1734),(-30,1708),(8,1702),(44,1715),(78,1700),(200,1690),(200,1900),(-60,1900)],NOIR,gz=5,ar=1.2)
pl('cou_c','t1_nuque','Plaque de nuque',*K,6,sy([(0,1604),(30,1604),(52,1640),(50,1684),(0,1684)]),[(40,1400),(300,1400),(300,1900),(40,1900)],NOIR,ar=1)
part('aile_tete','Ailette de tête',['  // Ailette courte à pointe arrondie, dans le prolongement de la joue','  sketch p on yz { o = polygon([[-28 mm, 231.6 mm], [6 mm, 223.6 mm], [40 mm, 237.6 mm], [70 mm, 222.6 mm], [86 mm, 236.6 mm], [112 mm, 272.6 mm], [106 mm, 275.6 mm], [44 mm, 256.6 mm]], corner: 1.5 mm) }','  lame = extrude(p, 6 mm)','  bord = chamfer(edges(lame.end, lame.sides), 1.2 mm)',BASE,MIR],RED)
part('oreille','Pastille de tempe',cyl('disque','x',(0,0,0),50,14)+['  bord = chamfer(edges(disque, circular), 2.5 mm)','  sketch creux_p on disque.right { o = circle(d: 36 mm) - circle(d: 27 mm) }','  creux = cut(creux_p, depth: 2 mm)',BASE],MOT)
part('halo','Anneau lumineux',['  sketch p on yz { o = circle(d: 35 mm) - circle(d: 28 mm) }','  halo = extrude(p, 1.5 mm)',BASE,MIR],CYAN)
def anneau(n,D,d): part(n,'Anneau de joint',['  // Bague claire posée sur le disque du joint',f'  sketch p on xy {{ o = circle(d: {D} mm) - circle(d: {d} mm) }}','  bague = extrude(p, 5 mm)','  bord = chamfer(edges(bague.top, circular), 1.2 mm)',BASE],STEEL,mat='6061-T6',made='turn',alt='  or made by print')
anneau('anneau_genou',62,34);anneau('anneau_coude',42,22);anneau('anneau_hanche',36,18)
def crans(n):
    return [l for i,y in enumerate(n) for l in(f'  sketch cr{i} on xy(-109 mm) {{ o = rect(200 mm, 9 mm, center: [0, {y} mm]) }}',f'  cran{i} = cut(cr{i}, from: -6 mm, depth: 6 mm)')]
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
# foot
part('pied','Coque de pied',body('volume',foot,J['ankle'],'Volume à grands plans du pied')+AVANT.get('pied',[])+[BASE,fr('axe',(0,0,0),ax,up)],SKIN)
sole=F([[0,125,-38,50,137,101],[14,125,-38,50,137,101]],(.46,.62,.6,.6,1.02))
part('semelle','Semelle',['  // Semelle souple antidérapante',f'  sketch plan on xy(-108 mm) {{ o = {oval(sole[1],J["ankle"])} }}','  semelle = extrude(plan, 14 mm)']+crans((-130,-96,-62,28,60))+[BASE],BLK,mat='TPU')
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
part('phalange','Plaque de phalange',['  sketch p on xy { o = polygon([[-5.5 mm, -6 mm], [0, -9 mm], [5.5 mm, -6 mm], [5.5 mm, 9 mm], [0, 6 mm], [-5.5 mm, 9 mm]]) }','  plaque = extrude(p, 4 mm)',BASE],NOIR)
part('dos_main','Plaque de main',body('volume',[[-86,21,-4,5,26,24],[-60,22,-4,6,32,28],[-30,21,-2,5,24,22]],(0,0,0),'Plaque rouge sur le dos de la main')+moins([[z,*q] for z,*q in pl[:4]],(0,0,0),.3)+[BASE],RED)
HEX='[-50 mm, 26 mm], [-20 mm, 58 mm], [34 mm, 58 mm], [58 mm, 14 mm], [30 mm, -36 mm], [-26 mm, -36 mm]'
part('coque_hanche','Bouclier de hanche',['  // Plaque à six pans qui couvre le moteur de hanche','  sketch plan on yz(50.5 mm) { o = polygon(['+HEX+']) }','  plaque = extrude(plan, 9 mm)','  biseau = chamfer(edges(plaque.top, plaque.sides), 4 mm)',BASE],SKIN)
part('pl_hanche','Plaque de hanche',['  // Deuxième couche, évidée autour du disque','  sketch plan on yz(59.7 mm) { o = offset(polygon(['+HEX+']), -7 mm) - circle(d: 48 mm, center: [2 mm, 8 mm]) }','  plaque = extrude(plan, 7 mm)',BASE],NOIR)
DQ=lambda d:['  // Disque mécanique : gorge, couronne de vis et moyeu',f'  sketch p on xy {{ o = circle(d: {d} mm) }}','  disque = extrude(p, 9 mm)','  bord = chamfer(edges(disque.top, disque.sides), 2 mm)',f'  sketch g on disque.top {{ o = circle(d: {f(d*.74)} mm) - circle(d: {f(d*.5)} mm) }}','  gorge = cut(g, depth: 3 mm)',f'  vis = hole(disque.top, at: ring(center: [0, 0], d: {f(d*.87)} mm, count: 8), d: {f(max(2.5,d*.05))} mm, depth: 3 mm)',fr('moyeu',(0,0,9)),BASE]
part('disque_genou','Disque de genou',DQ(80),MOT); part('disque_coude','Disque de coude',DQ(54),MOT); part('disque_hanche','Disque de hanche',DQ(44),MOT)
part('vis_m3','Vis M3 à tête cylindrique',['  // Tête seule visible ; tige courte','  sketch t on xy { o = circle(d: 7 mm) }','  tete = extrude(t, 3 mm)','  sketch six on tete.top { o = ngon(6, across: 3 mm) }','  empreinte = cut(six, depth: 1.6 mm)','  sketch g on xy { o = circle(d: 2.6 mm) }','  tige = extrude(g, 6 mm, down: true)',BASE],BLK,mat='1018 steel',made='bought')
part('verin','Vérin de taille décoratif',['  // Corps et tige, deux diamètres','  corps = tube(along: [[0, 0, 0], [0, 0, 92 mm]], d: 17 mm)','  tige = tube(along: [[0, 0, 90 mm], [0, 0, 158 mm]], d: 9 mm)','  bague_b = tube(along: [[0, 0, 80 mm], [0, 0, 94 mm]], d: 21 mm)',BASE],STEEL)
part('tendon','Tendon de cou',['  corps = tube(along: [[0, 0, 0], [0, 0, 23 mm]], d: 11 mm)','  tige = tube(along: [[0, 0, 22 mm], [0, 0, 39 mm]], d: 6 mm)',BASE],STEEL)
# stand
part('socle','Socle',['  // Plaque large : le corps fixe ne doit pas tenir debout sans elle','  sketch p on xy { o = rect(620 mm, 600 mm, center: [0, 30 mm], corner: 60 mm) }','  plaque = extrude(p, 24 mm, down: true)',BASE,fr('mat',(0,185,0))],'#3a332c',mat='Birch plywood" (density: 680 kg/m3) //',made='cnc_router',alt='  or made by saw then drill')
part('mat','Mât du socle',['  // Tube acier 40 x 40 x 2','  sketch m on xy { o = rect(40 mm, 40 mm, corner: 3 mm) - rect(36 mm, 36 mm, corner: 1 mm) }','  tube = extrude(m, 975 mm)','  sketch pl on xy { o = rect(120 mm, 120 mm, corner: 8 mm) }','  platine = extrude(pl, 5 mm)','  vis = hole(platine.top, at: grid(center: [0, 0], count: [2, 2], step: [90 mm, 90 mm]), d: 9 mm)',BASE,fr('haut',(0,0,975))],BLK,mat='1018 steel',made='saw then weld',alt='  or made by laser then weld')
A=[];u=A.append
u('partdown 3');u('assembly "Asimov2 gris et cyan, corps fixe 1,75 m" {')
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
u('  // Torse et tête');use('torse','os_torse');u('  joint taille = revolute(bassin.taille, torse.axe, same_way: true, limit: -60..60 deg, at: 0 deg)')
for h in(0,1): use(f't_coque_{h}','coque_torse',False,h);fix('torse.base',f't_coque_{h}.base')
for n in('ventre',): use('t_'+n,n);fix('torse.base',f't_{n}.base')
for n in('tang_g','tang_d'): use('m_'+n,'gabarit_a6416');fix('torse.'+n,f'm_{n}.base')
use('cou','cou');u('  joint tete = revolute(torse.cou, cou.axe, same_way: true, limit: -70..70 deg, at: 0 deg)')
for n in PIECES['torse_c']: pose('torse',n+'_',n)
for n in['t1_peau']+PIECES['cou_c']: pose('cou',n+'_',n)
for n in PIECES['bassin_c']: pose('bassin',n+'_',n)
for s,m in(('g',False),('d',True)):
    for h,hh in(('torse','torse_p'),('cou','cou_p'),('bassin','bassin_p')):
        for n in PIECES[hh]: pose(h,f'{n}_{s}',n,m)
    use('oreille_'+s,'oreille',m);fix('t1_peau_.oreille_'+s,f'oreille_{s}.base');use('halo_'+s,'halo',m);fix('t1_peau_.halo_'+s,f'halo_{s}.base')
    use('aile_tete_'+s,'aile_tete',m);fix('t1_peau_.aile_'+s,f'aile_tete_{s}.'+('miroir' if m else 'base'))
u('  frame rien = place(origin: [0, 0, 0], z: [0, 0, 1])') if 0 else None
for s,m in(('g',False),('d',True)):
    u(f'  // Côté {"gauche" if s=="g" else "droit"}'); q=-1 if m else 1; rg=lambda a,b:f'{min(a*q,b*q)}..{max(a*q,b*q)} deg'
    for n,fn in(('cuisse','os_cuisse'),('tibia','os_tibia'),('pied','pied'),('bras','os_bras'),('avbras','os_avant_bras')): use(f'{n}_{s}',fn,m)
    u(f'  joint hanche_{s} = revolute(bassin.hanche_{s}, cuisse_{s}.axe, same_way: true, limit: {rg(-62,0)}, at: 0 deg)')
    u(f'  joint genou_{s} = revolute(cuisse_{s}.genou, tibia_{s}.axe, same_way: true, limit: {rg(0,70)}, at: 0 deg)')
    u(f'  joint cheville_{s} = revolute(tibia_{s}.cheville, pied_{s}.axe, same_way: true, limit: {rg(-20,20)}, at: 0 deg)')
    u(f'  joint epaule_{s} = revolute(torse.ep_{s}, bras_{s}.axe, same_way: true, limit: {rg(-150,50)}, at: {-6*q} deg)')
    u(f'  joint coude_{s} = revolute(bras_{s}.coude, avbras_{s}.axe, same_way: true, limit: {rg(-82,0)}, at: {-20*q} deg)')
    for host,ps in(('cuisse',['coque_cuisse','coque_hanche']),('tibia',['coque_tibia','rotule']),('pied',['semelle','rot_cheville']),('bras',['coque_epaule','coque_bras']),('avbras',['coque_avant_bras'])):
        for n in ps:
            for h in ((0,1) if n in CUT else (None,)): v=f'{n}_{s}'+('' if h is None else f'_{h}'); use(v,n,m,h);fix(f'{host}_{s}.base',v+'.base')
    for host,ps in((h,PIECES[h]+(['pl_hanche'] if h=='cuisse' else [])) for h in('cuisse','tibia','bras','avbras','pied')):
        for n in ps: pose(f'{host}_{s}',f'{n}_{s}',n,m)
    for host,n in(('cuisse','disque_hanche'),('cuisse','disque_genou'),('bras','disque_coude')):
        use(f'{n}_{s}',n);fix(f'{host}_{s}.{n}',f'{n}_{s}.base');use(f'bague_{n}_{s}',n.replace('disque','anneau'));fix(f'{n}_{s}.moyeu',f'bague_{n}_{s}.base')
    for n in('main','dos_main'): use(f'{n}_{s}',{'main':'main_fixe'}.get(n,n),m);fix(f'avbras_{s}.main',f'{n}_{s}.base')
    for i in range(4): use(f'phalange{i}_{s}','phalange');fix(f'main_{s}.dos{i}',f'phalange{i}_{s}.base')
    for host,mo in(('cuisse',[('lacet','a7225'),('m_genou','a9025')]),('tibia',[('cheville_a','a6416'),('cheville_b','a6416')]),('bras',[('roulis','a6416'),('lacet','a43'),('m_coude','a43')]),('avbras',[('poignet','a43')])):
        for n,fn in mo: v=f'm_{host}_{n}_{s}';use(v,'gabarit_'+fn,m);fix(f'{host}_{s}.{n}',v+'.base')
u('  pose repos = [epaule_g: -6 deg, epaule_d: 6 deg, coude_g: -20 deg, coude_d: 20 deg]')
u('  pose marche = [hanche_g: -28 deg, genou_g: 34 deg, hanche_d: 5 deg, genou_d: -10 deg, epaule_g: 25 deg, epaule_d: 35 deg, coude_g: -45 deg, coude_d: 60 deg]')
u('}')
open(R+'main.asm.txt','w').write('\n'.join(A)+'\n')
p=R+'t1_peau.part.txt';t=open(p).read();i=t.rindex('}')
open(p,'w').write(t[:i]+'\n'.join(fr(f'{n}_{s}',(q*x,y,z)) for n,x,y,z in(('oreille',78,-2,152),('halo',90.2,-2,152),('aile',72,0,0)) for s,q in(('g',1),('d',-1)))+'\n}\n')
txt=open(R+'main.asm.txt').read()
for g in glob.glob(R+'*.part.txt'):
    if f'"{os.path.basename(g)[:-9]}.part"' not in txt: os.remove(g)
