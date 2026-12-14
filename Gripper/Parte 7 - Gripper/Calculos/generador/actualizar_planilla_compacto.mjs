import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const gen=path.dirname(fileURLToPath(import.meta.url)),base=path.resolve(gen,'../..');
const file=path.join(base,'Calculos/Calculo_Gripper_GrupoA.xlsx');
const backup=path.join(base,'Revision/Calculo_Gripper_GrupoA_antes_compacto.xlsx');
try{await fs.access(backup);}catch{await fs.copyFile(file,backup);}
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(backup));
const loc=JSON.parse(await fs.readFile(path.join(gen,'ubicaciones_planilla.json'),'utf8'));
const R=JSON.parse(await fs.readFile(path.join(base,'Calculos/Resultados_Compacto_GrupoA.json'),'utf8'));
const M=JSON.parse(await fs.readFile(path.join(base,'Modelo 3D/Compacto/Lista_Piezas_y_Masas.json'),'utf8'));
function cell(name){let[s,c]=loc[name];return wb.worksheets.getItem(s).getRange(c.replaceAll('$',''));}
function set(n,v){cell(n).values=[[v]];}
function note(n,v){const[s,c]=loc[n];wb.worksheets.getItem(s).getRange(c.replaceAll('$','').replace('C','E')).values=[[v]];}
for(const[n,v]of Object.entries({d_alambre:7,D_resorte:60,Na_resorte:3,L0_resorte:62,L1_resorte:45,s_trabajo:6,L_brazo:R.brazo_flexion_conservador_mm,Sy_mord:240,p_reg:7,p_red:7}))set(n,v);
note('p_red','Red de 7 bar; mínimo teórico 5,666 bar, regulación adoptada 7 bar');
note('p_reg','Adoptada 7 bar; tope físico limita la carrera a 6 mm');
note('Sy_mord','Aluminio 6061-T6, fluencia mínima adoptada 240 MPa; zapatas de acero');
cell('Sy_mord').offset(0,-2).values=[['Tensión de fluencia mínima Al 6061-T6']];
note('L_brazo','Brazo conservador CAD compacto; comprobación adicional con Kt = 2');
note('L0_resorte','Revisión compacta: d7, D60, Na3; L0=62 mm');
note('L1_resorte','Longitud instalada 45 mm; abierto 39 mm; bloqueo 35 mm');
note('estab','L0/D = 1,033, estable; guía incluida para centrar el resorte');
const dat=wb.worksheets.getItem('Datos');dat.getRange('C56').values=[[M.masa_gripper_sin_carga_kg]];
const sum=wb.worksheets.getItem('Resumen');sum.getRange('B30').values=[[6]];
sum.getRange('A1').values=[['Gripper Grupo A - revisión compacta en aluminio']];
sum.getRange('A32:D34').values=[['Seguridad flexión con Kt = 2',R.seguridad_mordaza_Kt_2,'-','Al 6061-T6, hipótesis conservadora'],['Masa anterior de acero',M.masa_anterior_kg,'kg','Versión anterior conservada'],['Comprobación cinemática CAD',5,'posiciones','Sin interferencias inesperadas; roscas simplificadas']];
sum.getRange('A32:D34').format.wrapText=true;sum.getRange('A32:D34').format.rowHeight=32;
sum.getRange('B32:B33').setNumberFormat('0.000');
wb.recalculate();
for(const[n,v]of Object.entries({N_mord:R.normal_instalada_por_mordaza_N,F_1:R.precarga_resorte_N,F_2:R.fuerza_resorte_abierto_N,p_min:R.presion_minima_bar,n_fat:R.seguridad_fatiga_Soderberg})){
 const x=cell(n).values[0][0];if(typeof x!=='number'||Math.abs(x-v)>1e-6)throw Error(`${n}: ${x} esperado ${v}`);
}
const errors=await wb.inspect({kind:'match',searchTerm:'#CIRC!|#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!',options:{useRegex:true,maxResults:8},maxChars:1200});console.log(errors.ndjson);
await(await SpreadsheetFile.exportXlsx(wb)).save(file);
for(const [s,range]of [['Resumen','A1:D34'],['B_Resorte','A1:E70'],['Contacto_Concavo','A1:E19']]){
const p=await wb.render({sheetName:s,range,scale:1});await fs.writeFile(path.join(base,'Revision',`Planilla_Compacto_${s}.png`),new Uint8Array(await p.arrayBuffer()));}
console.log('Planilla compacta reconciliada con CAD e independiente');
