from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'.agents/skills/fusion-technical-sheets/scripts'))
from inventor_sheets import build_document
O=ROOT/'Parte 7 - Gripper/Revision/Skill';model=str(ROOT/'Parte 7 - Gripper/Modelo 3D/Compacto/Guia_Resorte_Corta.ipt')
cfg={'project':'Verificación del adaptador','date':'11/11/2026','idw':str(O/'Formatos_Nativos.idw'),'pdf':str(O/'Formatos_Nativos.pdf'),'sheets':[]}
for code,page in [('A3H',{'format':'A3','orientation':'landscape'}),('CUSTOM',{'format':'custom','orientation':'portrait','width_mm':230,'height_mm':330})]:
    cfg['sheets'].append({'code':code,'title':'Prueba de tamaño físico','page':page,'notes':['Geometría nativa de verificación.'],'views':[{'id':'Guía','model':model,'position_mm':[100,180],'scale':1,'eye':[0,-100,0],'up':[0,0,1],'dimensions':['x','y']}]})
d,a=build_document(app,cfg)
assert a['sheets'][0]['paper_mm']==[420,297]and a['sheets'][1]['paper_mm']==[230,330]
print('FORMATOS_NATIVOS_OK',[(s['paper_mm'],s['views'][0]['dimensions'])for s in a['sheets']])
