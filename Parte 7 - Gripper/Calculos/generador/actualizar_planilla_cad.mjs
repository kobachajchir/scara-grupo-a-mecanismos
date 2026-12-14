import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {FileBlob,SpreadsheetFile} from '@oai/artifact-tool';
const gen=path.dirname(fileURLToPath(import.meta.url));
const base=path.resolve(gen,'../..');
const file=path.join(base,'Calculos','Calculo_Gripper_GrupoA.xlsx');
const backup=path.join(base,'Revision','Calculo_Gripper_GrupoA_v1_previo_CAD.xlsx');
try {await fs.access(backup);} catch {await fs.copyFile(file,backup);}
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(backup));
const loc=JSON.parse(await fs.readFile(path.join(gen,'ubicaciones_planilla.json'),'utf8'));
const results=JSON.parse(await fs.readFile(path.join(base,'Calculos','Resultados_Finales_CAD_GrupoA.json'),'utf8'));
const mass=JSON.parse(await fs.readFile(path.join(base,'Modelo 3D','Lista_Piezas_y_Masas.json'),'utf8'));
const before=await wb.render({sheetName:'Resumen',range:'A1:D26',scale:1});
await fs.writeFile(path.join(base,'Revision','Planilla_Resumen_antes.png'),new Uint8Array(await before.arrayBuffer()));
function cell(name){const [s,c]=loc[name];return wb.worksheets.getItem(s).getRange(c.replaceAll('$',''));}
function set(name,value){const c=cell(name);if(typeof value==='string'&&value.startsWith('=')) c.formulas=[[value]];else c.values=[[value]];}
function note(name,text){const [s,c]=loc[name];wb.worksheets.getItem(s).getRange(c.replaceAll('$','').replace('C','E')).values=[[text]];}
// Excel names are case insensitive. The inherited n_mord/N_mord pair collided.
for(const n of [...wb.names.items]) if(n.name.toLowerCase()==='n_mord') n.delete();
wb.names.add('N_mord',"='A_Apriete'!"+loc.N_mord[1]);
wb.names.add('num_mordazas',"='A_Apriete'!"+loc.n_mord[1]);
for(let si=0;si<wb.worksheets.items.length;si++){
 const sh=wb.worksheets.getItemAt(si),r=sh.getUsedRange(),f=r.formulas;
 for(let i=0;i<f.length;i++)for(let j=0;j<f[i].length;j++)if(typeof f[i][j]==='string'&&/\bn_mord\b/.test(f[i][j]))r.getCell(i,j).formulas=[[f[i][j].replace(/\bn_mord\b/g,'num_mordazas')]];
}
const data=wb.worksheets.getItem('Datos');
data.getRange('A50:E58').values=[
 ['Datos de la geometría final',null,null,null,null],
 ['Velocidad absoluta eslabón 2','ω2',315,'°/s','Parte 2 y Clase 4'],
 ['Alcance mínimo','Rmin',200,'mm','Parte 2'],
 ['Longitud eslabón 1','L1',null,'mm','(Rmax + Rmin)/2'],
 ['Longitud eslabón 2','L2',null,'mm','(Rmax - Rmin)/2'],
 ['Diámetro real del vástago Festo','d',16,'mm','Catálogo FESTO ADVU/AEVU'],
 ['Masa real del gripper sin carga','mg',mass.masa_gripper_sin_carga_kg,'kg','Inventor y masas de catálogo asignadas'],
 ['Masa real del eje Z','mZ',mass.masa_eje_Z_kg,'kg','Eje_z.ipt'],
 ['Resorte interno del AEVUZ',null,null,null,'FESTO ADVU_ENUS.PDF p.37: curva 2, cota 60 N']
];
data.getRange('C53').formulas=[['=(R_max+C52)/2']];
data.getRange('C54').formulas=[['=(R_max-C52)/2']];
data.getRange('A50:E58').format.font={name:'Calibri',size:11};
data.getRange('C51:C57').setNumberFormat('0.000');
set('a_n','=w1_rad^2*Datos!C53/1000+RADIANS(Datos!C51)^2*Datos!C54/1000');
note('a_n','Velocidades absolutas: ω1² L1 + ω2² L2');
set('L0_resorte',130);
note('L0_resorte','Longitud libre final; comprobar margen de 1,1 sobre flecha máxima');
set('L1_resorte',results.longitud_cerrado_mm);
note('L1_resorte','Cota instalada medida en CAD, entrada geométrica independiente');
set('F_1','=k_resorte*(L0_resorte-L1_resorte)');
set('N_mord','=F_1/(num_mordazas*TAN(RADIANS(beta+phi_c)))');
note('N_mord','Fuerza instalada por precarga. Mínimo requerido = S Freq/(2 μ)');
set('L_brazo',results.brazo_flexion_conservador_mm);
note('L_brazo','Distancia conservadora del CAD entre borde superior del carro y centro de agarre');
set('arco_contacto','=DEGREES(2*ASIN(b_mordaza/D_carga))');
note('arco_contacto','Arco real correspondiente a cuerda de 60 mm');
note('F_ret_int','Cota superior 60 N según curva FESTO, catálogo p.37');
set('p_red',7);
note('p_red','Alimentación requerida para regular a 7 bar; una red de 6 bar es insuficiente');
cell('F_ret_int').offset(0,-2).values=[['Resorte interno AEVUZ cota de catálogo']];
const cn=wb.worksheets.add('Contacto_Concavo');
cn.getRange('A1:E1').merge();cn.getRange('A1').values=[['A Verificación conjunta de las caras cóncavas']];
cn.getRange('A2:E2').merge();cn.getRange('A2').values=[['Campo de presión positivo y rozamiento vertical en cuatro bandas por mordaza']];
cn.getRange('A4:E19').values=[
 ['Magnitud','Símbolo','Valor','Unidad','Criterio'],
 ['Inicio banda angular','θ0',20,'deg','Geometría de contacto'],
 ['Final banda angular','θm',null,'deg','Borde de la cara de 60 mm'],
 ['Inicio banda vertical','z0',6,'mm','Respecto del centro de agarre'],
 ['Final banda vertical','zm',null,'mm','Borde superior e inferior'],
 ['Brazo medio vertical','z̄',null,'mm','Presión constante por banda'],
 ['Relación de normales tangenciales','Q',null,'—','tan((θm + θ0)/2)'],
 ['Brazo medio transversal','ȳ',null,'mm','Integral ponderada por cos θ'],
 ['Brazo medio longitudinal','x̄',null,'mm','Integral ponderada por cos θ'],
 ['Corte vertical normalizado','q',null,'—','Debe ser ≤ μ'],
 ['Fuerza horizontal con seguridad','S Fh',null,'N','Incluye el factor S adoptado'],
 ['Interacción en dirección transversal','U',null,'—','Incluye fuerza y vuelco'],
 ['Interacción en dirección de apriete','V',null,'—','Incluye fuerza y vuelco'],
 ['Condición de presión no negativa','H',null,'—','sqrt(U²+V²) < 1'],
 ['Cota de presión máxima','pmax',null,'MPa','Sin presiones de tracción'],
 ['Comprobación conjunta','Estado',null,'—','Modelo de contacto de la memoria final']
];
for(const [r,f] of Object.entries({6:'=DEGREES(ASIN(b_mordaza/D_carga))',8:'=h_agarre/2',9:'=(C7+C8)/2',10:'=TAN(RADIANS((C5+C6)/2))',11:'=D_carga/2*(SIN(RADIANS(C6))+SIN(RADIANS(C5)))/2',12:'=D_carga/2*((RADIANS(C6-C5))/2+(SIN(RADIANS(2*C6))-SIN(RADIANS(2*C5)))/4)/(SIN(RADIANS(C6))-SIN(RADIANS(C5)))',13:'=S_agarre*m_carga*a_v/(2*N_mord)',14:'=S_agarre*m_carga*a_h',15:'=C14/(2*N_mord*C10)*(1+(e_vuelco+C11*C13/C10)/C9)',16:'=C14/(2*N_mord*C9)*(e_vuelco+C12*C13)',17:'=SQRT(C15^2+C16^2)',18:'=(N_mord+C14/2)/(4*(D_carga/2)*(C8-C7)*(SIN(RADIANS(C6))-SIN(RADIANS(C5))))*(1+C17)',19:'=IF(AND(C17<1,C13<=mu),"Verifica S adoptado","NO verifica")'}))cn.getRange('C'+r).formulas=[[f]];
cn.getRange('A1:E19').format.font={name:'Calibri',size:11};
cn.getRange('A1:E1').format.font={bold:true,size:14,color:'#1F3864'};
cn.getRange('A4:E4').format.fill='#1F3864';cn.getRange('A4:E4').format.font={bold:true,color:'#FFFFFF'};
cn.getRange('A4:E19').format.borders={preset:'all',style:'thin',color:'#D9D9D9'};
cn.getRange('A:A').format.columnWidth=47;cn.getRange('B:B').format.columnWidth=12;cn.getRange('C:C').format.columnWidth=23;cn.getRange('D:D').format.columnWidth=10;cn.getRange('E:E').format.columnWidth=52;
cn.getRange('A4:E19').format.rowHeight=24;cn.getRange('C5:C18').setNumberFormat('0.000');cn.showGridLines=false;cn.freezePanes.freezeRows(4);
set('n_comb','=IF(AND(Contacto_Concavo!C17<1,Contacto_Concavo!C13<=mu),S_agarre,0)');
note('n_comb','Cota inferior de seguridad comprobada por equilibrio de las caras cóncavas');
cell('n_comb').offset(0,-2).values=[['Seguridad conjunta comprobada']];
const summary=wb.worksheets.getItem('Resumen');
summary.getRange('A9').values=[['A Seguridad conjunta comprobada con caras cóncavas']];
summary.getRange('A28:D30').values=[['Masa total del gripper sin carga',null,'kg','Modelo final'],['Masa del eje Z más gripper',null,'kg','Supera los 2 kg de Parte 2'],['Carrera limitada por tope',12,'mm','Regulación de apertura física']];
summary.getRange('B28').formulas=[['=Datos!C56']];summary.getRange('B29').formulas=[['=Datos!C56+Datos!C57']];
summary.getRange('B28:B29').setNumberFormat('0.000');
summary.getRange('A4:D30').format.wrapText=true;
summary.getRange('A5:D30').format.rowHeight=29;
summary.getRange('D:D').format.columnWidth=34;
summary.getRange('A9').values=[['A Seguridad conjunta comprobada']];
wb.recalculate();
for(const [name,expected] of Object.entries({N_mord:results.normal_instalada_por_mordaza_N,F_1:results.precarga_resorte_N,F_2:results.fuerza_resorte_abierto_N,p_min:results.presion_minima_bar})){const actual=cell(name).values[0][0];if(typeof actual!=='number'||!Number.isFinite(actual)||Math.abs(actual-expected)>1e-6)throw new Error(name+' '+actual+' esperado '+expected);}
console.log((await wb.inspect({kind:'match',searchTerm:'#CIRC!|#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!',options:{useRegex:true,maxResults:8},maxChars:1500})).ndjson);
const output=await SpreadsheetFile.exportXlsx(wb);await output.save(file);
for(const s of ['Resumen','Contacto_Concavo']){const preview=await wb.render({sheetName:s,range:s==='Resumen'?'A1:D30':'A1:E19',scale:1.3});await fs.writeFile(path.join(base,'Revision','Planilla_'+s+'_final.png'),new Uint8Array(await preview.arrayBuffer()));}
console.log('PLANILLA ACTUALIZADA Y RECONCILIADA CON CAD');
