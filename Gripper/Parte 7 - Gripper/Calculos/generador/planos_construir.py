from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[3];S=ROOT/'.agents/skills/fusion-technical-sheets/scripts';sys.path.insert(0,str(S))
from inventor_sheets import build_document
O=ROOT/'Parte 7 - Gripper/Planos'
for name in ['libro_conjunto.json','libro_piezas.json']:
    config=json.loads((O/name).read_text(encoding='utf-8'))
    if Path(config['idw']).exists():
        print('CONSERVADO',config['idw']);continue
    doc,audit=build_document(app,config)
    print(name,'HOJAS',len(audit['sheets']),'COTAS',sum(s['dimensions']for s in audit['sheets']))
