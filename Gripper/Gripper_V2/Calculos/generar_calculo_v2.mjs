import { SpreadsheetFile, Workbook } from 'file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1110-973-0_26.1110.973.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const out=path.join(path.dirname(fileURLToPath(import.meta.url)),'Calculo_Gripper_V2.xlsx');
const w=Workbook.create(),s=w.worksheets.add('Calculo V2');
const rows=[
['GRIPPER V2 Grupo A — Cálculo preliminar','','',''],
['Magnitud','Valor','Unidad','Procedencia o limitación'],
['Masa carga',3,'kg','Grupo A'],['Diámetro carga',87.5,'mm','Grupo A'],
['Fuerza horizontal',127.675645076,'N','Resultado previo con dinámica adoptada'],['Fuerza vertical',59.43,'N','Incluye gravedad y az = 10 m/s² adoptada'],
['Coeficiente de rozamiento carga',0.15,'','Supuesto; depende de superficie'],['Seguridad de agarre',2,'','Objetivo'],
['Fuerza de resorte del caso previo',618.0815008,'N','Precarga de la revisión anterior'],['Normal por mordaza caso previo',967.7348792,'N','Relación heredada para beta 12°, sujeta a contacto y rozamiento'],
['Preload objetivo',640,'N','Se supone medida y ajustada'],['Tolerancia de ajuste',0.01,'fracción','Hipótesis, no demostrada'],
['Rigidez 1L38065',39.7,'N/mm','Catálogo Bordignon; verificar suministro'],['Tolerancia rigidez',0.10,'fracción','Supuesto de cálculo'],['Carrera nominal',6,'mm','Modelo V2'],['Carrera máxima considerada',6.1,'mm','Hipótesis'],
['Longitud libre',64,'mm','Catálogo Bordignon'],['Deflexión de larga duración',22.4,'mm','Catálogo; no garantiza vida'],['Deflexión máxima de catálogo',32,'mm','Catálogo'],
['Área neumática efectiva',1665,'mm²','Supuesto'],['Eficiencia neumática',0.95,'','Supuesto'],['Retorno interno actuador',60,'N','Supuesto no confirmado'],['Presión máxima',7,'bar','Límite confirmado'],
['Fuerza resultante','','N','Raíz de suma de componentes'],['Normal mínima por mordaza','','N','Seguridad × resultante / (2 × rozamiento)'],
['Relación normal por fuerza resorte','','','Transferencia de la revisión previa'],['Compresión inicial nominal','','mm','Precarga / rigidez'],['Compresión abierta nominal','','mm','Compresión inicial + carrera'],
['Fuerza abierta nominal','','N','Precarga + rigidez × carrera'],['Presión nominal','','bar','Incluye retorno y eficiencia'],
['Precarga mínima','','N','Asume ajuste de fuerza medido'],['Precarga máxima','','N','Asume ajuste de fuerza medido'],
['Rigidez mínima','','N/mm','Rigidez × (1 - tolerancia)'],['Rigidez máxima','','N/mm','Rigidez × (1 + tolerancia)'],
['Fuerza abierta máxima supuesta','','N','Precarga máxima + rigidez máxima × carrera máxima'],['Presión máxima calculada','','bar','No incluye caída de línea adicional'],
['Normal mínima estimada','','N','Precarga mínima × relación anterior'],['Deflexión máxima estimada','','mm','Precarga máxima / rigidez mínima + carrera máxima'],
['Estado técnico','','','Preliminar: no apto para fabricación ni uso con carga'],
['Fuentes','','','Bordignon https://bordignonsprings.com/en/mold-springs/1l-series/; Resultados_base_version_anterior.json'],
['Pendientes','','','Confirmar cátedra, fricción, caída de presión, retorno real, tolerancias, uniones, FEM convergido y vida del resorte']
];
s.getRange(`A1:D${rows.length}`).values=rows;
const formulas={24:'=SQRT(B5^2+B6^2)',25:'=B8*B24/(2*B7)',26:'=B10/B9',27:'=B11/B13',28:'=B27+B15',29:'=B11+B13*B15',30:'=10*(B29+B22)/(B20*B21)',31:'=B11*(1-B12)',32:'=B11*(1+B12)',33:'=B13*(1-B14)',34:'=B13*(1+B14)',35:'=B32+B34*B16',36:'=10*(B35+B22)/(B20*B21)',37:'=B31*B26',38:'=B32/B33+B16'};
for(const [r,f] of Object.entries(formulas))s.getRange(`B${r}`).formulas=[[f]];
s.getRange('A1:D1').merge();s.getRange('A1:D2').format={fill:'#17365D',font:{bold:true,color:'#FFFFFF'},rowHeight:22};
s.getRange('A1:A41').format.columnWidth=38;s.getRange('B1:B41').format.columnWidth=16;s.getRange('C1:C41').format.columnWidth=12;s.getRange('D1:D41').format.columnWidth=68;
s.getRange('D2:D41').format.wrapText=true;s.getRange('B3:B23').format.font.color='#1565C0';s.getRange('B24:B38').format.numberFormat='0.00';s.showGridLines=false;
const t=w.worksheets.add('1 millon ciclos');
const comp=[['COMPARACION PARA 1 000 000 CICLOS - PRELIMINAR','','','',''],['Referencia','1L38065 V2','1L51090 propuesta','','Fuente'],['Vida objetivo',1000000,1000000,'ciclos','Requisito del usuario'],['Largo libre nominal',64,89,'mm','Catálogo Bordignon'],['Rigidez nominal',39.7,56.6,'N/mm','Catálogo Bordignon'],['Alojamiento',40,50,'mm','Catálogo Bordignon'],['Guía nominal',20,25,'mm','Catálogo Bordignon'],['Precarga medida objetivo',640,640,'N','Hipótesis de ajuste individual'],['Tolerancia precarga',0.01,0.01,'','Hipótesis no demostrada'],['Tolerancia rigidez',0.10,0.10,'','Catálogo ±10%'],['Carrera nominal',6,6,'mm','Carrera actual'],['Carrera máxima',6.1,6.1,'mm','Supuesto'],['Tolerancia largo libre',0.75,0.89,'mm','Mayor de ±1% o ±0,75 mm'],['Compresión nominal cerrada','','','mm','Precarga dividida por k nominal'],['Largo instalado nominal','','','mm','L0 - compresión cerrada'],['Compresión abierta nominal','','','mm','Compresión inicial + carrera nominal'],['Compresión abierta máxima','','','mm','Precarga máxima / k mínima + carrera máxima'],['Umbral larga duración con L0 mínima','','','mm','35% de longitud libre mínima'],['Margen a larga duración','','','mm','Positivo implica cumple el umbral adoptado'],['Fuerza abierta máxima','','','N','Fuerza medida máxima + k máxima × carrera máxima'],['Presión máxima estimada','','','bar','Área 1665 mm²; eficiencia 0,95; retorno 60 N'],['Normal mínima estimada','','','N','Relación de fuerza del modelo previo'],['Compresión en soporte fijo mínimo','','','mm','L0 mínima - largo nominal instalado'],['Precarga mínima en soporte fijo','','','N','Rigidez mínima × compresión mínima'],['Normal mínima soporte fijo','','','N','Usa relación previa; no cumple si inferior a 938,9 N'],['AVISO','','','','El resorte candidato NO está modelado; requiere rediseño del alojamiento, comprobación de presión real y validación de vida y fatiga del conjunto.'],['CATALOGO','','','','Bordignon serie 1L: vida estadística mayor a 3 millones de ciclos al 35% de deflexión total y bajo sus condiciones. No es garantía individual.'],['FUENTE','','','','https://shop102456.sfstatic.io/upload_dir/docs/Bordignon/Cat-Generale-06-25-Ita-Eng.pdf']];
t.getRange(`A1:E${comp.length}`).values=comp;
for(const col of ['B','C']){const fs={14:`=${col}8/${col}5`,15:`=${col}4-${col}14`,16:`=${col}14+${col}11`,17:`=${col}8*(1+${col}9)/(${col}5*(1-${col}10))+${col}12`,18:`=0.35*(${col}4-${col}13)`,19:`=${col}18-${col}17`,20:`=${col}8*(1+${col}9)+${col}5*(1+${col}10)*${col}12`,21:`=10*(${col}20+60)/(1665*0.95)`,22:`=${col}8*(1-${col}9)*'Calculo V2'!B26`,23:`=${col}4-${col}13-${col}15`,24:`=${col}23*${col}5*(1-${col}10)`,25:`=${col}24*'Calculo V2'!B26`};for(const [r,f] of Object.entries(fs))t.getRange(`${col}${r}`).formulas=[[f]];}
t.getRange('A1:E1').merge();t.getRange('A1:E2').format={fill:'#17365D',font:{bold:true,color:'#FFFFFF'},rowHeight:22};t.getRange('A1:A28').format.columnWidth=40;t.getRange('B1:C28').format.columnWidth=20;t.getRange('D1:D28').format.columnWidth=12;t.getRange('E1:E28').format.columnWidth=70;t.getRange('E2:E28').format.wrapText=true;t.getRange('B14:C25').format.numberFormat='0.00';t.showGridLines=false;
const file=await SpreadsheetFile.exportXlsx(w);await file.save(out);console.log('GUARDADO',out);
