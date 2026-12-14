from pathlib import Path
S=Path(__file__).resolve().parents[3]/'.agents/skills/fusion-technical-sheets'
p=S/'scripts/componer.py'
source=p.read_text(encoding='utf-8')
prefix=source.split('def footer(')[0]
tail='''from sheet_layout import compose_configurable
def compose(book,out):
 return compose_configurable(book,out,globals())
if __name__=='__main__':
 book=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'));compose(book,Path(sys.argv[2]))
'''
p.write_text(prefix+tail,encoding='utf-8')
