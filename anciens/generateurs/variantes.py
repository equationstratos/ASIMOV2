# Cinq variantes de couleurs et de style : python3 variantes.py [numéro...] -> /tmp/var/<n>/es/corps1
import json,os,subprocess,sys,shutil
D=os.path.dirname(os.path.abspath(__file__))
VAR={
1:dict(nom='Arctique',coque='#eceff3',bas='#eceff3',accent='#5aa9dc',peau='#2b2f36',joint='fin',torse='cuirasse',ventre='nu',ailettes=0,tete='grande'),
2:dict(nom='Nocturne',coque='#434952',bas='#434952',accent='#d3121d',peau='#141519',flanc='#d3121d',joint='chevron',torse='pectoraux',ventre='trois',epaule='lame',tete='casque'),
3:dict(nom='Titane',coque='#aab1b9',bas='#1f56b5',accent='#1f56b5',peau='#1d2026',joint='bande',torse='fente',ventre='un',ailettes=0,tete='bandeau'),
4:dict(nom='Forêt',coque='#1d6143',bas='#d3d9d3',accent='#d3d9d3',peau='#1b1e1c',joint='inverse',torse='plastron',epaule='deux',ventre='un',tete='face'),
5:dict(nom='Améthyste',coque='#5e2f9b',bas='#e6e3ee',accent='#e6e3ee',peau='#1b1a21',joint='chevron',torse='bouclier',ventre='trois',ailettes=1,tete='crete')}
if __name__=='__main__':
    for k in map(int,sys.argv[1:] or VAR):
        W=f'/tmp/var/{k}'; shutil.rmtree(W,ignore_errors=True)
        for d in('corps','te/project','es'): os.makedirs(f'{W}/{d}')
        for f in('manifest.txt','design.json'): shutil.copy(f'/tmp/corpsv5/{f}',f'{W}/corps'); shutil.copy(f'/tmp/tetes/project/{f}',f'{W}/te/project')
        e=dict(os.environ,VARIANTE=json.dumps(VAR[k])); s=open(f'{D}/gen_v11.py').read().split('\n')
        i=next(i for i,l in enumerate(s) if l.startswith('R=')); s[i]=f"R='{W}/corps/'"
        open(f'{W}/g.py','w').write('\n'.join(s))
        subprocess.run(['python3',f'{W}/g.py'],env=e,check=True); subprocess.run(['python3',f'{D}/tetes_v7.py',f'{W}/te/project/',f'{W}/corps',f'{W}/es'],env=e,check=True)
