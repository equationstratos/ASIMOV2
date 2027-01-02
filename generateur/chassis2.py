from chassis import *
# --- bassin
ajoute('bassin_cadre',bx(-13,13,-30,60,1047.9,1050))
cale('bassin_cadre_2',(0,23.4,1061.5),(0,0,-1),36)
for x in(-7.5,7.5):
    for y in(-20,50): boulon('bassin_cadre_2','bassin_cadre',(x,y,1053.5),(0,0,-1),5,25,noye=12)
cale('bassin_cadre',(17,7.8,974),(-1,0,0),44); B['bassin_cadre']['m']=B['bassin_cadre']['m']+MX(B['bassin_cadre']['m']); fini('bassin_cadre')
# --- torse
cale('torse_colonne_a',(0,23.4,1130.5),(0,0,1),31); B['torse_colonne_a']['m']=B['torse_colonne_a']['m']-cyl((0,23.4,1120),(0,23.4,1306),19,ch=.01); fini('torse_colonne_a')
ajoute('torse_flanc_a',bx(80,86,-66,60,1314.95,1317)+bx(77,80.1,-66,60,1314.95,1327))
for y in(-56,-22,16,50): boulon('torse_colonne_a','torse_flanc_a',(81.5,y,1308),(0,0,1),4,20)
for a in [w for w in W if w['seg']=='torse']: a['mir']=True
m=B['torse_colonne_a']; 
for y in(-56,-22,16,50): m['m']=m['m']-cyl((-81.5,y,1300),(-81.5,y,1320),2.25,ch=.01)
fini('torse_colonne_a')
for y0,y1 in((-62,-42),(34,54)):
    ajoute('torse_flanc_a',bx(80,86,y0,y1,1443,1453)); v=bx(69,80,y0,y1,1442.9,1453); ajoute('torse_plateau',v+MX(v))
    for y in(y0+5,y1-5): boulon('torse_flanc_a','torse_plateau',(86,y,1448),(-1,0,0),4,16)
v=bx(78,80,-66,60,1438,1443); B['torse_plateau']['m']=B['torse_plateau']['m']+v+MX(v); fini('torse_plateau')
cale('torse_flanc_a',(104.25,-19.5,1427.9),(-1,0,0),37)
cale('torse_plateau',(0,14,1443.5),(0,0,-1),25)
cale('epaule_liaison',(171.75,-19.5,1427.9),(1,0,0),31)
# --- cou
cale('cou_mat',(0,14,1502.5),(0,0,1),21)
t=A(I.AX['tang_c'][0]); ajoute('cou_mat',bx(-20,14,9,38,1608,1622)); cale('tete_support_t',t+A((29.75,0,0)),(1,0,0),21)
# --- jambes
cale('hanche_liaison',(89,7.8,974),(1,0,0),37)
cale('pivot_plaque',(152,54,930),(0,1,0),37)
cale('pivot_plaque',(152,18,850.1),(0,0,1),37); cale('pivot_plaque_ar',(152,18,850.1),(0,0,1),37)
v=bx(114,190,-18.85,-6,856.5,862); ajoute('pivot_plaque',v); ajoute('pivot_plaque_ar',bx(114,190,-28.5,-18.85,856.5,862))
for x in(120,141,163,184): boulon('pivot_plaque_ar','pivot_plaque',(x,-28.5,856.3),(0,1,0),4,20)
cale('cuisse_traverse',(152,18,781.1),(0,0,-1),31)
cale('tibia_berceau',(186.5,24.3,604.8),(1,0,0),31)
cale('tibia_berceau',(163+33.75,12,478),(1,0,0),37); cale('tibia_berceau',(162-33.75,12,386),(-1,0,0),37)
cale('man_a_manivelle_a',(163-33.75,12,478),(-1,0,0),31); cale('man_b_manivelle_b',(162+33.75,12,386),(1,0,0),31)
for y in(-14,15,44): boulon('tibia_berceau','tibia_joue_genou',(113.5,y,529),(0,0,1),5,30)
# --- bras
import interne
exec(open('repere_bras.py').read())
