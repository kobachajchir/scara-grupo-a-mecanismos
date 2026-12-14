from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[3]
result={'version':app.SoftwareVersion.DisplayVersion,'documentos':app.Documents.Count,'activo':app.ActiveDocument.FullFileName if app.ActiveDocument else None}
print(json.dumps(result,ensure_ascii=False))
(ROOT/'gripper/Conexion_Inventor_Video.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
