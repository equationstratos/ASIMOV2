# Planche des cinq variantes, en pied puis en buste
from PIL import Image,ImageDraw,ImageFont,ImageChops
import glob
from variantes import VAR
fo=lambda s,b=True:ImageFont.truetype(next(p for p in sorted(glob.glob('/usr/share/fonts/**/*.ttf',recursive=True)) if ('Bold' if b else 'Regular') in p.replace('DejaVuSans.ttf','Regular') and 'Sans' in p and 'Mono' not in p and 'Oblique' not in p and 'Italic' not in p and 'Condensed' not in p),s)
T={1:'blanc et bleu glacier',2:'anthracite et rouge',3:'argent et bleu cobalt',4:'vert forêt et gris clair',5:'violet et blanc'}
def crop(p):
    im=Image.open(p).convert('RGB'); bg=Image.new('RGB',im.size,im.getpixel((2,2))); return im.crop(ImageChops.difference(im,bg).getbbox())
W=460; H1=880; H2=440; S=Image.new('RGB',(W*5,150+H1+H2+20),'#fafafa'); d=ImageDraw.Draw(S)
for k in VAR:
    x=(k-1)*W; c=VAR[k]['accent'] if k in(1,2,3) else VAR[k]['coque']
    d.text((x+W/2,20),f'{k}  {VAR[k]["nom"]}',font=fo(56),fill=c,anchor='mt'); d.text((x+W/2,92),T[k],font=fo(30,False),fill='#444',anchor='mt')
    for f,y,h in(('iso',150,H1),('buste',150+H1,H2)):
        im=crop(f'/tmp/var/{k}/{f}.png'); s=min((W-24)/im.width,(h-20)/im.height); im=im.resize((int(im.width*s),int(im.height*s)),3); S.paste(im,(x+(W-im.width)//2,y+(h-im.height)//2))
    if k>1: d.line([(x,20),(x,S.height-20)],fill='#ddd',width=2)
S.save('/tmp/var/planche.png'); print(S.size)
