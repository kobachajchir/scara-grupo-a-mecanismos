from pathlib import Path
import shutil,zipfile,datetime,hashlib
ROOT=Path(__file__).resolve().parents[3]
source=ROOT/'.agents/skills/fusion-technical-sheets';target=Path(r'D:\MCPs y Skills\fusion-technical-sheets')
assert target.resolve()==Path(r'D:\MCPs y Skills\fusion-technical-sheets').resolve()
existing=sorted(target.parent.glob('fusion-technical-sheets_previo_Inventor_*.zip'))
backup=existing[0]if existing else target.parent/('fusion-technical-sheets_previo_Inventor_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.zip')
if not existing:
    with zipfile.ZipFile(backup,'w',zipfile.ZIP_DEFLATED)as z:
        for f in target.rglob('*'):
            if f.is_file()and'__pycache__'not in f.parts:z.write(f,f.relative_to(target.parent))
count=0
for f in source.rglob('*'):
    if f.is_file()and'__pycache__'not in f.parts and f.suffix!='.pyc':
        dest=target/f.relative_to(source);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dest)
        assert hashlib.sha256(f.read_bytes()).digest()==hashlib.sha256(dest.read_bytes()).digest();count+=1
print('SKILL ACTUALIZADA',target,'ARCHIVOS',count,'RESPALDO',backup)
