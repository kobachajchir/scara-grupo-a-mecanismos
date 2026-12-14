import os,sys,runpy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(Path(os.environ['TEMP'])/'codex-skill-yaml'))
sys.path.insert(0,str(Path.home()/'AppData/Local/Temp/codex-skill-yaml'))
script=Path.home()/'.codex/skills/.system/skill-creator/scripts/quick_validate.py'
sys.argv=[str(script),str(ROOT/'.agents/skills/fusion-technical-sheets')]
runpy.run_path(str(script),run_name='__main__')
