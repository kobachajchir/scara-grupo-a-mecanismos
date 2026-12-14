from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[3];S=ROOT/'.agents/skills/fusion-technical-sheets/scripts';sys.path.insert(0,str(S))
from inventor_sheets import build_document
O=ROOT/'gripper/Gripper_1M';M=O/'Modelo_3D/Gripper_1_millon_Refuerzo_Experimental.iam';P=O/'Planos'
config={'project':'SCARA - Gripper Grupo A','date':'11/11/2026','revision':'1M Nervios preliminar','source':'Inventor 2027 - diseño 1L51090','projection':'Primer diedro','status':'PRELIMINAR - NO APTO PARA FABRICACION','page':{'format':'A4','orientation':'portrait','margin_mm':10,'footer_mm':30,'notes_mm':22},'idw':str(P/'Gripper_1M_Refuerzo_Planos_Preliminares.idw'),'pdf':str(P/'Gripper_1M_Refuerzo_Planos_Preliminares.pdf'),'sheets':[{'code':'1M-01','title':'Conjunto vistas generales','views':[{'id':'Alzado','model':str(M),'position_mm':[58,200],'scale':0.32,'eye':[0,-100,0],'up':[0,0,1],'dimensions':['x','y']},{'id':'Perfil','model':str(M),'position_mm':[148,200],'scale':0.32,'eye':[-100,0,0],'up':[0,0,1]},{'id':'Isometrica','model':str(M),'position_mm':[105,107],'scale':0.23,'eye':[42,-55,30],'up':[0,0,1],'style':32259}],'notes':['Carga Grupo A 3 kg y diametro 87,5 mm.','Resorte representado por envolvente; verificaciones y tolerancias pendientes.']}]}
(P/'configuracion_planos_1M_Refuerzo.json').write_text(json.dumps(config,indent=2,ensure_ascii=False),encoding='utf-8')
doc,audit=build_document(app,config)
print('PLANOS_1M',json.dumps(audit))



