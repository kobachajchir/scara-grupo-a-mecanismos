"""Verifica papel real, continuidad de BOM y ausencia de datos de otro proyecto."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[3];S=ROOT/'.agents/skills/fusion-technical-sheets/scripts';sys.path.insert(0,str(S))
from paper import page_config
from componer import compose
from pypdf import PdfReader
O=ROOT/'Parte 7 - Gripper/Revision/Skill';O.mkdir(exist_ok=True)
book={'project':'Prueba de formatos CAD','date':'2026-11-10','source':'Geometría sintética de verificación','sheets':[]}
for code,page in [('A4V',{'format':'A4','orientation':'portrait'}),('A3H',{'format':'A3','orientation':'landscape'}),('CUSTOM',{'format':'custom','orientation':'portrait','width_mm':230,'height_mm':330})]:
    book['sheets'].append({'code':code,'title':'Configuración de papel','kind':'part','page':page,'notes':['Prueba de composición; no es plano del gripper.'],'views':[{'title':'Rectángulo 40 × 25','bounds':[0,0,40,25],'lines':[{'a':a,'b':b,'hidden':False}for a,b in [([0,0],[40,0]),([40,0],[40,25]),([40,25],[0,25]),([0,25],[0,0])]]}]})
path=O/'Formatos_Verificacion.pdf';compose(book,path);r=PdfReader(path)
for s,p in zip(book['sheets'],r.pages):
    expected=page_config(book,s);actual=[float(p.mediabox.width)*25.4/72,float(p.mediabox.height)*25.4/72]
    assert abs(actual[0]-expected['width'])<.01 and abs(actual[1]-expected['height'])<.01
    assert 'AutoFinal'not in p.extract_text()
print('PAPELES_OK A4 210x297, A3 420x297, personalizado 230x330')
bm={'project':'Prueba BOM','date':'2026-11-10','page':{'format':'A4','orientation':'portrait'},'sheets':[{'code':'BOM','title':'Continuidad de inventario','kind':'bom','bom':[{'id':f'ID{i:03d}','label':'Componente '+str(i),'qty':1}for i in range(45)]}]}
path=O/'BOM_Verificacion.pdf';compose(bm,path);r=PdfReader(path);txt='\n'.join(p.extract_text()for p in r.pages)
assert all(txt.count(f'ID{i:03d}')==1 for i in range(45))
print('BOM_OK 45 filas sin truncar,',len(r.pages),'hojas de continuación')
