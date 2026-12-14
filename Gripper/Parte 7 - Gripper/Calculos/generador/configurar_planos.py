from pathlib import Path
import json,sys,textwrap
ROOT=Path(__file__).resolve().parents[3];B=ROOT/'Parte 7 - Gripper';O=B/'Planos';sys.path.insert(0,str(ROOT/'.agents/skills/fusion-technical-sheets/scripts'))
from paper import choose_scale
I=json.loads((O/'Inventario_y_Derivados.json').read_text(encoding='utf-8'));M=I['modelos'];parts={Path(r['archivo']).stem:r for r in I['bom']}
base={'project':'SCARA - Gripper Grupo A','date':'10/11/2026','revision':'C','source':'Inventor 2027 | Revisión compacta | Grupo A','projection':'Primer diedro','status':'PRELIMINAR - COMPLETAR TOLERANCIAS','page':{'format':'A4','orientation':'portrait','margin_mm':10,'footer_mm':30,'notes_mm':22}}
def view(id,model,x,y,scale,eye=(0,-100,0),up=(0,0,1),**kw):return dict(id=id,model=model,position_mm=[x,y],scale=scale,eye=eye,up=up,**kw)
def note(text,x,y):return dict(position_mm=[x,y],text=text)
closed=M['Carga_Tomada'];opened=M['Abierto_Antes_De_Tomar'];exploded=M['Despiece_Documental']
assembly=[
 {'code':'GA-01','title':'Conjunto - vistas generales','views':[view('Alzado',closed,57,200,.4,dimensions=['x','y']),view('Perfil izquierdo',closed,147,200,.4,eye=(-100,0,0)),view('Planta',closed,57,100,.4,eye=(0,0,100),up=(0,1,0))],
  'annotations':[note('Carga Grupo A\nØ87,5 mm / 3 kg\nAltura 63,717 mm',118,102)],'notes':['Masa CAD gripper sin carga: 2,800 kg; eje Z + gripper: 3,418 kg.','Unidades mm; cotas generales asociativas. Resorte de diseño a medida.']},
 {'code':'GA-02','title':'Ensamble completo - isométrica','views':[view('Ensamble completo',closed,105,175,.5,eye=(42,-55,30),style=32259)],'annotations':[note('Cierre por resorte; apertura por tracción neumática.\nAEVUZ-50-25; regulación adoptada 7 bar.\nRacor G1/8 y tubo PU 6 × 4 mm.',23,91)],'notes':['Cuerpo y dedos: Al 6061-T6; zapatas, lengüetas y conos: acero.','Carga de 3 kg representada únicamente para mostrar el agarre.']},
 {'code':'GA-03','title':'Mecanismo - corte A-A','views':[view('Alzado',closed,57,177,.4),dict(id='Corte A-A',section_of='Alzado',section_name='A',position_mm=[147,177],scale=.4)],'annotations':[note('β = 12°\nCarrera axial útil: 6 mm\nApertura por lado: 1,275 mm',22,97)],'notes':['Sin aire: el resorte tira del tirante y el cono exterior cierra las mordazas.','Con aire: suben vástago y conos; el cono interior abre las lengüetas.']},
 {'code':'GA-04','title':'Despiece documental - isométrica','views':[view('Despiece',exploded,105,177,.32,eye=(42,-55,30),style=32258)],'notes':['Desplazamientos de documentación; no son trayectorias de desmontaje validadas.','Posiciones de piezas según lista GA-05/06. La carga no integra el gripper.']},
 {'code':'GA-07','title':'Funcionamiento - abierto / carga tomada','views':[view('Abierto antes de tomar',opened,58,177,.4,eye=(42,-55,30),style=32259),view('Carga tomada',closed,148,177,.4,eye=(42,-55,30),style=32259)],'annotations':[note('AIRE: 7 bar\ns = 6 mm\nAproximación vertical',23,91),note('ESCAPE\ns = 0 mm\nCarga de 3 kg',123,91)],'notes':['La pinza se muestra abierta sobre la carga y cerrada en el tercio superior.','Estados cinemáticos documentales; no representan una simulación de esfuerzos.']}
]
# Globos desde centros geométricos trasladados del derivado, nunca desde píxeles.
positions={r['nombre']:r for r in I['movimientos']['Despiece_Documental']}
chosen=['Soporte_Aluminio','Tapa_brida','Festo_cuerpo','Cono_bloqueo','Cono_desbloqueo','Dedo_aluminio_derecho','Zapata_acero_derecho','Lengueta_acero_derecho','Tirante_M8','Guia_resorte','Resorte_compresion','Arandela_movil']
balloons=[]
for i,name in enumerate(chosen):
    r=positions[name];pid=next(v['id']for v in I['bom']if v['archivo']==r['archivo'])
    balloons.append({'view':'Despiece','model_point_mm':r['centro_mm'],'position_mm':[20 if i%2==0 else 190,252-(i//2)*27],'id':pid})
assembly[3]['balloons']=balloons
labels={'Soporte_Compacto_6061':'Bastidor Al 6061-T6','Tapa_Brida_Compacta':'Tapa de brida','Guia_Resorte_Corta':'Guía de resorte','AEVUZ_50_25_Cuerpo_Compacto':'AEVUZ - cuerpo (*)','AEVUZ_50_25_Vastago_Compacto':'AEVUZ - móvil (*)','Mordaza_Aluminio_6061':'Dedo de aluminio','Zapata_Contacto_Acero':'Zapata de acero','Lengueta_Acero':'Lengüeta de acero','Cono_Bloqueo_Compacto':'Cono de bloqueo','Cono_Desbloqueo_Compacto':'Cono de desbloqueo','Tirante_M8_Compacto':'Tirante M8','Tuerca_Apoyo_Cono_M8':'Tuerca de apoyo con brida','Contratuerca_M8':'Contratuerca M8','Arandela_Precarga_Compacta':'Arandela de precarga','Acople_M12_M8_Compacto':'Acople M12-M8','Tope_Apertura_6mm':'Tope axial de apertura','Racor_Codo_G1_8_6':'Racor G1/8 - tubo 6','Manguera_PU_6x4':'Tubo PU 6 × 4','Resorte_Compacto_Cerrado':'Resorte de cierre calculado','Reten_Guia_PosY':'Guía positiva','Reten_Guia_NegY':'Guía negativa'}
rows=[]
for item in I['bom']:
    key=Path(item['archivo']).stem;rows.append([item['id'],labels.get(key,key.replace('_',' ')),str(item['cantidad'])])
for j in range(2):
    assembly.insert(4+j,dict(code=f'GA-0{5+j}',title='Lista de piezas'+(' - continuación'if j else ''),table={'position_mm':[20,260],'width_mm':170,'row_mm':10,'columns_mm':[0,18,157],'rows':[['POS.','DESCRIPCIÓN','CANT.']]+rows[j*15:(j+1)*15]},notes=['(*) Cuerpo y móvil representan un único cilindro comercial AEVUZ-50-25.','Cantidades del CAD; tornillos y roscas representados de forma simplificada.']))
config=dict(base,idw=str(O/'Gripper_GrupoA_Conjunto_A4.idw'),pdf=str(O/'Gripper_GrupoA_Conjunto_A4.pdf'),sheets=assembly)
(O/'libro_conjunto.json').write_text(json.dumps(config,indent=2,ensure_ascii=False),encoding='utf-8')
functional={
 'Soporte_Compacto_6061':['Fijación AEVUZ: 4 pasos Ø9, paso 50 × 50.','Cazoleta Ø50,2 × 10; paso superior Ø24.','Bastidor 102 × 80; base de asiento 6.'],
 'Tapa_Brida_Compacta':['Exterior Ø76; paso Ø16,2; espesor 5.','4 pasos Ø5,5 en círculo Ø64.'],
 'Guia_Resorte_Corta':['Ø51,5 exterior / Ø47,5 interior.','Longitud 39; guía de centrado.'],
 'Mordaza_Aluminio_6061':['Dedo 60 × 12; radio de raíz R2.','Alojamiento zapata R47,75.','2 pasos M4: separación 30 (zapata).'],
 'Zapata_Contacto_Acero':['Radio de agarre R43,75; espesor 4.','Altura de agarre 21,239; ancho 60.','2 roscas M4: separación 30.'],
 'Lengueta_Acero':['Pie 16 × 20 × 6; sector cónico de 20°.','Altura inclinada 22; pendiente β12°.','2 roscas M4: separación 12.'],
 'Cono_Bloqueo_Compacto':['Base Ø58; agujero central Ø8,6.','Altura de copa 29; β12°.','Pared radial 4; tapa 5.'],
 'Cono_Desbloqueo_Compacto':['Base Ø42; agujero central Ø8,6.','Altura total 24; β12°.','Apoyo mediante tuerca con brida.'],
 'Tirante_M8_Compacto':['Cuerpo nominal Ø8; cabeza hexagonal 13.','Rosca M8 simplificada; completar longitud','roscada y terminaciones de fabricación.'],
 'Tuerca_Apoyo_Cono_M8':['Brida Ø24 × 4; hexágono 13.','Rosca M8; piloto Ø6,8 en el modelo.'],
 'Arandela_Precarga_Compacta':['Ø70 / Ø8,4; espesor 3.','Al 6061-T6; asiento móvil del resorte.'],
 'Acople_M12_M8_Compacto':['Exterior Ø22; longitud 16.','Paso Ø8,4 y alojamiento Ø12,2 × 8.','Roscas de interfaz a completar en plano.'],
 'Tope_Apertura_6mm':['Ø34 / Ø24; longitud 17.','Limita la carrera axial a 6 mm.'],
 'Reten_Guia_PosY':['Longitud 37; labio superior 6.','2 pasos Ø3,4 separados 12.'],
 'Reten_Guia_NegY':['Longitud 37; labio superior 6.','2 pasos Ø3,4 separados 12.'],
 'Resorte_Compacto_Cerrado':['d7 / D60 / De67; Na3 / nt5.','L0=62 / L1=45 / L2=39 / Ls=35.','k=36,358 N/mm; extremos amolados.']}
piece_sheets=[]
for key,notes in functional.items():
    item=parts[key];bx,by,bz=item['bbox_mm']
    # Mismo factor para las tres proyecciones; geometría completa y sitio para cotas.
    sf=min(choose_scale(bx,bz,(0,0,74,100),[2,1,.5,.25,.2,.1]),choose_scale(by,bz,(0,0,74,100),[2,1,.5,.25,.2,.1]),choose_scale(bx,by,(0,0,74,66),[2,1,.5,.25,.2,.1]))
    code='GP-'+item['id'];file=item['archivo'];title=labels[key]
    page=dict(code=code,title=title,views=[view('Alzado',file,57,204,sf,dimensions=['x','y']),view('Perfil izquierdo',file,147,204,sf,eye=(-100,0,0)),view('Planta',file,57,112,sf,eye=(0,0,100),up=(0,1,0),dimensions=['x','y']),view('Isométrica',file,147,119,sf,eye=(42,-55,30),style=32259)],annotations=[note('\n'.join(notes),21,75)],notes=[f"Cantidad en conjunto: {item['cantidad']}. Material CAD: {item['material']}.",'Acotado preliminar: completar tolerancias, roscas y detalles de fabricación.'])
    if key=='Resorte_Compacto_Cerrado':
        page['title']='Resorte - estado montado';page['notes']=['Resorte calculado a medida; referencia comercial pendiente de selección.','Se representa L1=45 mm; longitud libre especificada L0=62 mm.']
        page['views'][0]['dimensions']=[]
        page['views'][2]['dimensions']=[]
    if bz>140:page['views'][-1]['scale']=min(sf,1/3)
    piece_sheets.append(page)
config=dict(base,idw=str(O/'Gripper_GrupoA_Piezas_A4.idw'),pdf=str(O/'Gripper_GrupoA_Piezas_A4.pdf'),sheets=piece_sheets)
(O/'libro_piezas.json').write_text(json.dumps(config,indent=2,ensure_ascii=False),encoding='utf-8')
print('CONFIGURADOS',len(assembly),'conjunto y',len(piece_sheets),'piezas')
