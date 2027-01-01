# miettes isolées et petit trou de la cuisse
exec(open('trous.py').read().split("for p in P:\n    if p['cls'] in 'SD'")[0])
Q=[]
for p in P:
    c=p['m'].decompose(); mx=max(x.volume() for x in c)
    if p['cls'] in 'SD' and len(c)>1:
        g=[x for x in c if x.volume()>.02*mx]
        if len(g)<len(c): print('miettes',p['seg'],p['nom'],len(c)-len(g)); p['m']=rend.neuf(Manifold.compose(g))
    if (p['seg'],p['nom'])==('cuisse','genou_ar'): print('genou_ar retiré',round(mx)); continue
    if (p['seg'],p['nom'])==('cuisse','coque0'):
        for x in (B[('cuisse','coque0',p['cls'])]-p['m']).decompose():
            b=x.bounding_box()
            if x.volume()<60 and b[0]<80: p['m']=rend.neuf(p['m']+x.hull().scale((1,1,1))^B[('cuisse','coque0',p['cls'])]+p['m']); print('trou rebouché',round(x.volume()))
    Q.append(p)
rend.sauve(Q,'etape.pkl')
