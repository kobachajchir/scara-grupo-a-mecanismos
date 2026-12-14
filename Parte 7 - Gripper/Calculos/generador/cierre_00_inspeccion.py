from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[3];G=ROOT/'gripper';O=G/'Verificaciones';O.mkdir(exist_ok=True)
commands=[]
for c in app.CommandManager.ControlDefinitions:
    if any(k in (c.InternalName+' '+c.DisplayName).lower() for k in ['spring','resorte','compress','stress','tensión','tension','simulat']):
        commands.append({'interno':c.InternalName,'nombre':c.DisplayName,'habilitado':c.Enabled})
adds=[]
for a in app.ApplicationAddIns:
    if any(k in a.DisplayName.lower() for k in ['design','stress','análisis','simula']):
        adds.append({'nombre':a.DisplayName,'id':a.ClassIdString,'activo':a.Activated})
report={'version':app.SoftwareVersion.DisplayName,'hwnd':app.MainFrameHWND,'documentos':app.Documents.Count,'comandos':commands,'complementos':adds}
(O/'Inventor_Capacidades.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
sources=[p for p in (ROOT/'Parte 2 - Diseño').rglob('*') if p.is_file()]
(O/'Parte2_SHA256_Inicial.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
