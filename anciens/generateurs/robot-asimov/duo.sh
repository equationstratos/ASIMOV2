# duo.sh PAL WxHxN vues... -> p.png
cd /tmp/t; python3 img.py $1 $2 ${@:3} >/dev/null 2>&1; python3 - "$@" <<'P'
import sys
from PIL import Image
im=[Image.open('/tmp/t/%s_%s.png'%(sys.argv[1],v)).convert('RGB') for v in sys.argv[3:]]
o=Image.new('RGB',(sum(i.width for i in im),im[0].height)); x=0
for i in im: o.paste(i,(x,0)); x+=i.width
o.save('/tmp/t/p.png')
P
