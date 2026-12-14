import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const here = path.dirname(fileURLToPath(import.meta.url));
const data = JSON.parse((await fs.readFile(path.join(here, "parametros.json"), "utf8")).replace(/^\uFEFF/, ""));
const bom = (await fs.readFile(path.join(here, "../04_Calculos/BOM_gripper_R01.csv"), "utf8")).trim().split(/\r?\n/);
const cadMass = bom.slice(1).reduce((sum, line) => {
  const [id, , , , value] = line.split(";");
  return id === "R01" ? sum : sum + Number(value.replace(",", "."));
}, 0);
const { piece: p, mechanism: m, spring: s, motion: a, sizing: z, cylinder: c } = data;
const wb = Workbook.create();
const results = wb.worksheets.add("Predimensionamiento");
const inputs = wb.worksheets.add("Entradas");
const ink = "#142934";
const dark = "#0C3442";
const pale = "#E6F2F0";
const rail = "#F0F4F7";
const teal = "#096D65";
const amber = "#FFF1D8";

function cell(sheet, address, value) {
  sheet.getRange(address).values = [[value]];
}

function banner(sheet, title, sub, headers, end) {
  sheet.showGridLines = false;
  sheet.getRange("A:A").format.columnWidthPx = 322;
  sheet.getRange("B:B").format.columnWidthPx = 104;
  sheet.getRange("C:C").format.columnWidthPx = 101;
  sheet.getRange("D:D").format.columnWidthPx = 529;
  sheet.getRange("A1:D" + end).format.font = {name:"Aptos",size:11,color:ink};
  sheet.getRange("A1:D" + end).format.rowHeight = 18;
  sheet.getRange("A1:D1").merge();
  cell(sheet, "A1", title);
  sheet.getRange("A1:D1").format = {fill:dark,font:{name:"Aptos",size:22,bold:true,color:"#FFFFFF"},rowHeight:38,verticalAlignment:"center"};
  sheet.getRange("A2:D2").merge();
  cell(sheet, "A2", sub);
  sheet.getRange("A2:D2").format = {fill:pale,font:{name:"Aptos",size:10,color:teal},rowHeight:24};
  sheet.getRange("A4:D4").values = [headers];
  sheet.getRange("A4:D4").format = {fill:dark,font:{name:"Aptos",size:11,bold:true,color:"#FFFFFF"},rowHeight:23};
  sheet.freezePanes.freezeRows(4);
}

const rows = [
  ["m","Masa máxima de la pieza",p.mass_kg,"kg","Enunciado Guía 7, tabla Grupo A"],
  ["d","Diámetro de la pieza",p.diameter_mm,"mm","Enunciado Guía 7, tabla Grupo A"],
  ["rho","Densidad de la pieza",p.density_kg_m3,"kg/m³","Enunciado Guía 7, tabla Grupo A"],
  ["r1","Radio dinámico R1",a.r1_m,"m","Excel Cálculo SCARA, B24"],
  ["r2","Radio dinámico R2",a.r2_m,"m","Excel Cálculo SCARA, B25"],
  ["w1","Velocidad angular ω1",a.w1_deg_s,"°/s","Excel Cálculo SCARA. Se adopta convención absoluta"],
  ["w2","Velocidad angular ω2",a.w2_deg_s,"°/s","Excel Cálculo SCARA. Se adopta convención absoluta"],
  ["acc","Desaceleración de emergencia",a.alpha_deg_s2,"°/s²","Memoria Guía 7, sobre cinemática del Excel de referencia"],
  ["a4","Aceleración angular de A4",a.alpha4_deg_s2,"°/s²","Hipótesis de la memoria Guía 7"],
  ["az","Aceleración vertical",a.az_m_s2,"m/s²","Hipótesis de trabajo"],
  ["g","Gravedad",a.g_m_s2,"m/s²","Valor adoptado"],
  ["mu","Rozamiento pieza–insertos",z.friction_insert,"—","Hipótesis para superficie limpia"],
  ["muc","Rozamiento del cono",z.friction_cone,"—","Hipótesis en condición lubricada"],
  ["eta","Rendimiento de guías",z.guide_efficiency,"—","Hipótesis de trabajo"],
  ["fs","Factor sobre demanda",z.load_factor,"—","Criterio de predimensionamiento"],
  ["beta","Semiángulo de los conos",m.cone_deg,"°","Propuesta Guía 7"],
  ["travel","Carrera axial útil",m.usable_stroke_mm,"mm","Propuesta Guía 7. Limitada mecánicamente"],
  ["wire","Alambre del resorte",s.wire_mm,"mm","Propuesta Guía 7"],
  ["dm","Diámetro medio de resorte",s.mean_diameter_mm,"mm","Propuesta Guía 7"],
  ["na","Espiras activas",s.active_turns,"—","Propuesta Guía 7"],
  ["nt","Espiras totales",s.total_turns,"—","Propuesta Guía 7"],
  ["l0","Longitud libre del resorte",s.free_length_mm,"mm","Propuesta Guía 7"],
  ["gwire","Módulo de corte adoptado",s.shear_mpa,"N/mm²","Hipótesis de material"],
  ["pre","Precarga en agarre",s.preload_n,"N","Propuesta Guía 7"],
  ["cd","Diámetro del pistón",c.piston_mm,"mm","Catálogo Festo ADVU/AEVU, AEVUZ tamaño 50"],
  ["cr","Diámetro del vástago",c.rod_mm,"mm","Catálogo Festo ADVU/AEVU, pag. 35"],
  ["return","Retorno interno del cilindro",c.return_n,"N","Presupuesto de cálculo. Depende del curso real"],
  ["loss","Pérdidas adicionales de apertura",c.opening_losses_n,"N","Presupuesto de cálculo, pieza apoyada"],
  ["supply","Presión de cámara adoptada",c.supply_bar,"bar(g)","Propuesta para dimensionar el margen"],
  ["jawF","Carga radial local de mordaza",z.jaw_radial_load_n,"N","Caso simplificado de la memoria Guía 7"],
  ["jawL","Longitud libre inicial",z.jaw_lever_mm,"mm","Propuesta Guía 7"],
  ["jawW","Ancho de sección",m.jaw_width_mm,"mm","Propuesta Guía 7"],
  ["jawT","Espesor de sección",m.jaw_thickness_mm,"mm","Propuesta Guía 7"],
  ["mass","Masa nominal del gripper R01",Number(cadMass.toFixed(5)),"kg","Suma de BOM R01, excluida la carga"],
  ["budget","Presupuesto de masa Z + gripper",z.robot_z_and_gripper_budget_kg,"kg","Memoria previa del SCARA"],
];
banner(inputs,"Entradas · Guía 7 / SCARA R01","Celdas teal con datos editables. Los supuestos del cálculo se identifican en la última columna.",["Entrada","Valor","Unidad","Origen y condición"],4+rows.length);
inputs.getRange("A5:D"+(4+rows.length)).values = rows.map(row=>row.slice(1));
inputs.getRange("B5:B"+(4+rows.length)).format.fill = pale;
inputs.getRange("B5:B"+(4+rows.length)).format.font = {bold:true,color:teal};
inputs.getRange("B5:B"+(4+rows.length)).setNumberFormat("0.###");
const rowIndex = new Map(rows.map(([id], index)=>[id,index+5]));
const I = id => "Entradas!$B$"+rowIndex.get(id);
const map = new Map();
let row = 12;
const builds = [];
function section(label) {
  builds.push({row:row++,label});
}
function calc(id, label, unit, explain, formula) {
  map.set(id,row);
  builds.push({row:row++,label,unit,explain,formula});
}
const O = id => "B"+map.get(id);

section("A · Pieza, geometría y carga");
calc("height","Altura de la pieza","mm","Cilindro macizo de 3 kg.",()=> '4000000000*'+I("m")+'/(PI()*'+I("rho")+'*'+I("d")+'^2)');
calc("band","Banda de agarre y excentricidad","mm","Tercio superior de la pieza.",()=> O("height")+'/3');
calc("rad","Apertura radial ideal","mm","Δr = carrera axial útil × tan β.",()=> I("travel")+'*TAN(RADIANS('+I("beta")+'))');
calc("dia","Apertura diametral ideal","mm","Incremento en diámetro equivalente. Tres mordazas radiales.",()=> '2*'+O("rad"));
calc("hacc","Envolvente horizontal","m/s²","Suma de cotas tangenciales y centrípetas con ángulos absolutos.",()=> I("r1")+'*SQRT(RADIANS('+I("acc")+')^2+RADIANS('+I("w1")+')^4)+'+I("r2")+'*SQRT(RADIANS('+I("acc")+')^2+RADIANS('+I("w2")+')^4)');
calc("fh","Fuerza horizontal","N","Masa por envolvente de aceleración horizontal.",()=> I("m")+'*'+O("hacc"));
calc("fv","Fuerza vertical","N","Peso e inercia vertical adoptada.",()=> I("m")+'*('+I("g")+'+'+I("az")+')');
calc("fr","Resultante de fuerzas","N","Composición ortogonal de horizontal y vertical.",()=> 'SQRT('+O("fh")+'^2+'+O("fv")+'^2)');
calc("mb","Momento por vuelco","N·m","Fuerza horizontal por la excentricidad de agarre.",()=> O("fh")+'*'+O("band")+'/1000');
calc("t4","Par de la pieza sobre eje A4","N·m","Inercia cilíndrica por aceleración de A4 supuesta.",()=> I("m")+'*('+I("d")+'/1000)^2/8*RADIANS('+I("a4")+')');
calc("q","Demanda agregada de contacto","N","Resultante + vuelco/r efectivo + par/r. Radio efectivo = D/4.",()=> O("fr")+'+'+O("mb")+'/('+I("d")+'/4000)+'+O("t4")+'/('+I("d")+'/2000)');
calc("normal","Normal total requerida","N","Modelo agregado. Falta resolver contacto en cada mordaza.",()=> I("fs")+'*'+O("q")+'/'+I("mu"));
calc("jawsigma","Tensión nominal de la mordaza","MPa","Flexión simple, sección rectangular. Falta resistencia local.",()=> '6*'+I("jawF")+'*'+I("jawL")+'/('+I("jawW")+'*'+I("jawT")+'^2)');

section("B · Resorte de bloqueo y conos");
calc("phi","Ángulo de rozamiento","°","φ = arctan del rozamiento del cono.",()=> 'DEGREES(ATAN('+I("muc")+'))');
calc("springreq","Fuerza axial requerida","N","Normal requerida, pérdidas de guía y cono.",()=> O("normal")+'*TAN(RADIANS('+I("beta")+'+'+O("phi")+'))/'+I("eta"));
calc("available","Normal total disponible al cierre","N","Precarga, eficiencia y semiángulo con fricción.",()=> I("eta")+'*'+I("pre")+'/TAN(RADIANS('+I("beta")+'+'+O("phi")+'))');
calc("mumin","Rozamiento mínimo del inserto","—","Hipótesis restantes fijas. No sustituye ensayo del contacto.",()=> I("fs")+'*'+O("q")+'/'+O("available"));
calc("k","Rigidez de resorte","N/mm","Resorte helicoidal de compresión.",()=> I("gwire")+'*'+I("wire")+'^4/(8*'+I("dm")+'^3*'+I("na")+')');
calc("lc","Longitud de resorte cerrado","mm","Longitud libre menos compresión debida a la precarga.",()=> I("l0")+'-'+I("pre")+'/'+O("k"));
calc("lo","Longitud de resorte abierto","mm","Montaje cerrado menos carrera axial útil.",()=> O("lc")+'-'+I("travel"));
calc("lb","Altura sólida estimada","mm","Espiras totales por diámetro de alambre.",()=> I("nt")+'*'+I("wire"));
calc("reserve","Reserva estimada a espiras juntas","mm","Depende de extremos y tolerancias del resorte real.",()=> O("lo")+'-'+O("lb"));
calc("fmax","Fuerza axial máxima","N","Precarga más incremento elástico en la apertura.",()=> I("pre")+'+'+O("k")+'*'+I("travel"));
calc("ci","Índice del resorte","—","Diámetro medio dividido por diámetro de alambre.",()=> I("dm")+'/'+I("wire"));
calc("kw","Factor de Wahl","—","Corrección de curvatura y corte.",()=> '(4*'+O("ci")+'-1)/(4*'+O("ci")+'-4)+0.615/'+O("ci"));
calc("tmin","Tensión cortante a precarga","MPa","Sección de alambre. Falta límite admisible del proveedor.",()=> O("kw")+'*8*'+I("pre")+'*'+I("dm")+'/(PI()*'+I("wire")+'^3)');
calc("tmax","Tensión cortante a apertura","MPa","Fuerza máxima de resorte.",()=> O("kw")+'*8*'+O("fmax")+'*'+I("dm")+'/(PI()*'+I("wire")+'^3)');
calc("tm","Tensión media del ciclo","MPa","Entrada al cálculo de fatiga.",()=> '('+O("tmin")+'+'+O("tmax")+')/2');
calc("ta","Tensión alternante del ciclo","MPa","Entrada al cálculo de fatiga.",()=> '('+O("tmax")+'-'+O("tmin")+')/2');

section("C · Desbloqueo e integración");
calc("area","Área anular de tracción","mm²","Pistón menos sección de vástago.",()=> 'PI()*('+I("cd")+'^2-'+I("cr")+'^2)/4');
calc("pmin","Presión mínima estimada","bar(g)","Modelo por área y pérdidas presupuestadas, con pieza apoyada.",()=> '('+O("fmax")+'+'+I("return")+'+'+I("loss")+')/(0.1*'+O("area")+')');
calc("margin","Margen a la presión de cámara","bar","Diferencia nominal entre la propuesta y presión estimada.",()=> I("supply")+'-'+O("pmin"));
calc("mass","Exceso sobre presupuesto total","kg","El eje Z todavía consume parte del presupuesto.",()=> I("mass")+'-'+I("budget"));

banner(results,"Predimensionamiento del gripper","Grupo A · R01 · 30/11/2026. Magnitudes condicionadas por los supuestos de cálculo.",["Magnitud","Resultado","Unidad","Interpretación"],row+1);
const highlights = [
  ["Apertura diametral ideal","dia","mm","Con 6 mm de carrera axial y conos a 7,5°."],
  ["Normal requerida de agarre","normal","N","Demanda preliminar total de las tres mordazas."],
  ["Normal disponible de agarre","available","N","Calculada con precarga en condición de cierre."],
  ["Presión mínima estimada","pmin","bar(g)","Con la pieza apoyada y descuento de pérdidas adoptado."],
  ["Exceso de masa sobre presupuesto","mass","kg","R01 conceptual. La integración directa sigue pendiente."],
];
for (const [offset, [label,id,unit,note]] of highlights.entries()) {
  const n = offset+5;
  results.getRange("A"+n+":D"+n).values = [[label,null,unit,note]];
  results.getRange("B"+n).formulas = [["="+O(id)]];
  results.getRange("A"+n+":D"+n).format.fill = id === "mass" ? amber : pale;
  results.getRange("B"+n).format.font = {bold:true,color:teal};
}
for (const build of builds) {
  const n = build.row;
  if (!build.formula) {
    results.getRange("A"+n+":D"+n).merge();
    cell(results,"A"+n,build.label);
    results.getRange("A"+n+":D"+n).format = {fill:dark,font:{bold:true,color:"#FFFFFF"},rowHeight:22};
    continue;
  }
  results.getRange("A"+n+":D"+n).values = [[build.label,null,build.unit,build.explain]];
  results.getRange("B"+n).formulas = [["="+build.formula()]];
  if (n % 2 === 0) results.getRange("A"+n+":D"+n).format.fill = rail;
}
results.getRange("B5:B"+(row-1)).setNumberFormat("0.000");
wb.recalculate();
const output = await SpreadsheetFile.exportXlsx(wb);
await output.save(path.join(here, "../04_Calculos/Predimensionamiento_gripper_R01.xlsx"));

