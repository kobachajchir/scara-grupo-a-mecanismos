from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[3];B=ROOT/'Parte 7 - Gripper'
S=ROOT/'.agents/skills/fusion-technical-sheets/scripts';sys.path.insert(0,str(S))
from inventor_sheets import build_document
O=B/'Planos';O.mkdir(exist_ok=True)
model=str(B/'Modelo 3D/Gripper_GrupoA_Compacto.iam')
config={'project':'SCARA Grupo A','date':'10/11/2026','source':'Inventor 2027 - revisión compacta','page':{'format':'A4','orientation':'portrait'},'idw':str(O/'Prueba_Corte.idw'),'pdf':str(O/'Prueba_Corte.pdf'),'sheets':[{'code':'PR-01','title':'Corte de verificación','notes':['Corte nativo; resorte calculado a medida.'], 'views':[{'id':'Frente','model':model,'position_mm':[57,175],'scale':.4,'eye':[0,-100,0],'up':[0,0,1],'dimensions':['x','y']},{'id':'AA','section_of':'Frente','position_mm':[147,175],'scale':.4,'section_name':'A'}]}]}
d,audit=build_document(app,config);print(json.dumps(audit,ensure_ascii=False))
