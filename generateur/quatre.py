# quatre vues d'affichage
import pickle,rendu,sys
from PIL import Image,ImageDraw,ImageFont
M=pickle.load(open('m_plein.pkl','rb'))
def o(f):
    L=[]
    for p in M:
        if f(p):
            L.append((p['cls'],p['v'],p['t']))
            if p['mir']: L.append((p['cls'],p['v']*[-1,1,1],p['t'][:,::-1]))
    return L
ch=lambda p:p['cls']=='A' or p['nom'][:4]=='roul' or p['nom'][:6]=='vis_ch'; mo=lambda p:p['cls'] in 'XB'
rendu.VUES['q']=((-2.6,-3.6,1.25),(0,0,.89),62); T=[('Tout',lambda p:1),('Châssis',ch),('Moteurs',mo),('Pièces imprimées',lambda p:not ch(p) and not mo(p))]
W=Image.new('RGB',(3000,1300),'white'); d=ImageDraw.Draw(W); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',44)
for i,(n,f) in enumerate(T):
    rendu.scene(o(f),'gris','q','q%d.png'%i,750,1200,24); W.paste(Image.open('q%d.png'%i).convert('RGB'),(750*i,100)); d.text((750*i+375,50),n,fill='black',font=F,anchor='mm')
W.save('affichage.png')
