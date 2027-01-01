import lib,importlib,rend,numpy as np
from lib import *
for m in 'tete,torse,bassin,jambe,pied,bras'.split(','): importlib.import_module(m)
rend.resout(lib.P); B={(p['seg'],p['nom'],p['cls']):p['m'] for p in lib.P if p['m'] is not None}
P=rend.lit('etape.pkl')
for p in P:
    if p['cls'] in 'SD' and p['seg'] in('cuisse','hanche','tibia','bras','avbras','delto','epaule','torse','bassin','tete'):
        b=B.get((p['seg'],p['nom'],p['cls']))
        if b is None: continue
        d=(b-p['m']).decompose(); L=[(round(x.volume()),[round(v) for v in x.bounding_box()]) for x in d if x.volume()>15]
        frag=[round(x.volume()) for x in p['m'].decompose()]
        if L: print(p['seg'],p['nom'],'ôté',sorted(L,key=lambda x:x[0])[:7],'morceaux',frag[:6])
