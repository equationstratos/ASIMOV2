# usage : b12.py image vues filtre_regex [move]
import json,subprocess,re,sys
cad=open('/tmp/cadpath').read().split()[-1]; D='/tmp/wg/project'
use=[l.split()[1] for l in open(D+'/main.asm.txt') if l.startswith('  use ')]
pic={'file':sys.argv[1],'views':sys.argv[2].split(',')}
if len(sys.argv)>3 and sys.argv[3]: pic['show']=[u for u in use if re.search(sys.argv[3],u)]
o=subprocess.run([cad,'model.build',D,json.dumps({'picture':pic})],capture_output=True,text=True); s=o.stdout+o.stderr
open('/tmp/bg.txt','w').write(s); L=[l[:260] for l in s.split('\n') if re.search(r'ERROR|OVERLAP|overlap|part:\d',l) and 'socle' not in l]
print(len(s),'\n'.join(dict.fromkeys(L[:40])))
