from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'.agents/skills/fusion-technical-sheets/scripts'))
from inventor_sheets import build_document
O=ROOT/'gripper/Gripper_1M';M=O/'Modelo_3D/Gripper_1_millon_Refuerzo_Experimental.iam';P=O/'Planos'
cfg={'project':'SCARA - Gripper Grupo A','date':'11/11/2026','revision':'1M Nervios preliminar','source':'Inventor 2027 - 1L51090','projection':'Primer diedro','status':'PRELIMINAR - NO APTO PARA FABRICACION','page':{'format':'A4','orientation':'portrait','margin_mm':10,'footer_mm':30,'notes_mm':22},'idw':str(P/'Gripper_1M_Refuerzo_Corte_AA_Preliminar.idw'),'pdf':str(P/'Gripper_1M_Refuerzo_Corte_AA_Preliminar.pdf'),'sheets':[{'code':'1M-02','title':'Mecanismo corte A-A','views':[{'id':'Alzado','model':str(M),'position_mm':[58,180],'scale':0.32,'eye':[0,-100,0],'up':[0,0,1]},{'id':'Corte A-A','section_of':'Alzado','section_name':'A','position_mm':[148,180],'scale':0.32}],'notes':['Corte nativo del modelo; resorte representado como envolvente.','No demuestra presion neumática, esfuerzos ni tolerancias.']}]}
(P/'configuracion_corte_1M_refuerzo.json').write_text(json.dumps(cfg,indent=2,ensure_ascii=False),encoding='utf-8')
doc,audit=build_document(app,cfg);print('CORTE_1M',json.dumps(audit))

