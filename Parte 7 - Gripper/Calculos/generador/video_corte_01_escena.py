"""Escena documental en corte A-A, con resorte de animación independiente."""
from pathlib import Path
import math,json,hashlib
ROOT=Path(__file__).resolve().parents[3];G=ROOT if ROOT.name.lower()=='gripper' else ROOT/'gripper';M=G/'Parte 7 - Gripper/Modelo 3D';P=M/'Compacto'
O=G/'Videos/Corte_AA';D=O/'Modelo';F=O/'Fotogramas'
D.mkdir(parents=True,exist_ok=True);F.mkdir(exist_ok=True)
target=D/'Accionamiento_Corte_AA.iam';springfile=D/'Resorte_Video_Corte_AA.ipt'
if target.exists()or springfile.exists():raise FileExistsError('La escena de video ya existe; elegir otra revisión')
sources=[M/'Gripper_GrupoA_Compacto.iam',P/'Resorte_Compacto_Cerrado.ipt',ROOT/'Parte 7 - Gripper/Modelo 3D/Gripper_GrupoA_Compacto.iam',ROOT/'Parte 7 - Gripper/Modelo 3D/Compacto/Resorte_Compacto_Cerrado.ipt']
hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in sources}
old=app.SilentOperation;app.SilentOperation=True
try:
    source=app.Documents.Open(str(M/'Gripper_GrupoA_Compacto.iam'),False)
    sp=app.Documents.Open(str(P/'Resorte_Compacto_Cerrado.ipt'),False);sp.SaveAs(str(springfile),True)
    spring=app.Documents.Open(str(springfile),False)
    assert Path(spring.FullFileName).resolve()==springfile.resolve()
    spring.ComponentDefinition.Parameters.Item('Carrera_Resorte').Expression='0 mm';spring.Update2(True);spring.Save2(False)
    scene=app.Documents.Add(12291,app.FileManager.GetTemplateFile(12291),True);ac=scene.ComponentDefinition
    ac.Parameters.UserParameters.AddByExpression('Carrera_Apertura','0 mm','mm')
    palette={}
    colors={'Fijo':(162,178,190),'Cilindro':(72,115,147),'Tirante':(245,158,35),'Cono_exterior':(244,97,111),'Cono_interior':(47,199,222),'Lengueta':(189,145,247),'Resorte':(102,218,134),'Mordaza':(86,160,219),'Carga':(226,176,68),'Aire':(55,165,236),'Mesa':(98,117,133)}
    for name,rgb in colors.items():
        asset=scene.Assets.Add(99073,'Generic',name,name);asset.Item('generic_diffuse').Value=app.TransientObjects.CreateColor(*rgb);palette[name]=asset
    axial={'Cono_bloqueo','Cono_desbloqueo','Tirante_M8','Tuerca_apoyo_diafragma','Contratuerca_apoyo','Arandela_movil','Acople','Festo_vastago','Resorte_compresion'}
    rows=[]
    for i in range(1,source.ComponentDefinition.Occurrences.Count+1):
        so=source.ComponentDefinition.Occurrences.Item(i);name=so.Name
        file=springfile if name=='Resorte_compresion'else P/Path(so.Definition.Document.FullFileName).name
        if not file.is_file():raise FileNotFoundError(file)
        matrix=so.Transformation;oc=ac.Occurrences.Add(str(file),matrix);oc.Name=name;oc.Grounded=True
        radial=name.startswith(('Dedo_','Zapata_','Lengueta_','T_Lengueta_','T_Zapata_','W_Zapata_'))
        sign=-1 if ('izquierd'in name or '_-1_'in name)else 1
        key='Fijo'
        if name=='Festo_cuerpo':key='Cilindro'
        elif name in {'Tirante_M8','Festo_vastago','Tuerca_apoyo_diafragma','Contratuerca_apoyo','Acople'}:key='Tirante'
        elif name=='Cono_bloqueo':key='Cono_exterior'
        elif name=='Cono_desbloqueo':key='Cono_interior'
        elif name.startswith('Lengueta_'):key='Lengueta'
        elif name=='Resorte_compresion':key='Resorte'
        elif name.startswith(('Dedo_','Zapata_')):key='Mordaza'
        elif name=='Carga_GrupoA':key='Carga';oc.BOMStructure=51972
        elif name.startswith(('Manguera_','Racor_')):key='Aire'
        oc.Appearance=palette[key]
        t=matrix.Translation
        rows.append({'nombre':name,'archivo':str(file),'base_cm':[t.X,t.Y,t.Z],'axial':name in axial,'radial':radial,'signo':sign,'color':key})
    mesa=ac.Occurrences.Add(str(P/'Mesa_Demostracion.ipt'),tg.CreateMatrix());mesa.Name='Mesa_demostracion';mesa.Grounded=True;mesa.BOMStructure=51972;mesa.Appearance=palette['Mesa']
    for i in range(1,ac.WorkPlanes.Count+1):ac.WorkPlanes.Item(i).Visible=False
    # Regla editable en el derivado; nunca accede al resorte ni al IAM maestro.
    cases=[]
    for row in rows:
        if not(row['axial']or row['radial']):continue
        x,y,z=row['base_cm']
        xx=f'{x:.12f}'+(f' + ({row["signo"]})*a/10'if row['radial']else'')
        zz=f'{z:.12f}'+(' + s/10'if row['axial']else'')
        cases.extend([f'Case "{row["nombre"]}"',f' mt.Cell(1,4) = {xx}',f' mt.Cell(3,4) = {zz}'])
    rule='''Dim s As Double = Math.Max(0,Math.Min(6,Carrera_Apertura))
Carrera_Apertura = s
Parameter("Resorte_compresion","Carrera_Resorte") = s
Dim a As Double = s*Math.Tan(12*Math.PI/180)
For Each o As Inventor.ComponentOccurrence In ThisDoc.Document.ComponentDefinition.Occurrences
 Dim mt As Inventor.Matrix = o.Transformation
 Select Case o.Name
'''+ '\n'.join(cases)+'''
 Case Else
  Continue For
 End Select
 o.Transformation = mt
Next
InventorVb.DocumentUpdate()
'''
    addin=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}')
    if not addin.Activated:addin.Activate()
    addin.Automation.AddRule(scene,'Accionamiento_Corte_AA',rule)
    (O/'Accionamiento_Corte_AA.iLogicVb').write_text(rule,encoding='utf-8')
    rep=ac.RepresentationsManager.DesignViewRepresentations.Add('Corte_A_A');rep.Activate();rep.AutoSaveCamera=True
    rep.SetSectionView(110850,tg.CreatePlane(tg.CreatePoint(0,0,0),tg.CreateVector(0,1,0)))
    scene.SaveAs(str(target),False);scene.Activate()
    def capture(name,detail=False):
        cam=app.ActiveView.Camera;z=6.6 if detail else 8.5
        cam.Eye=tg.CreatePoint(26,-65,z+12);cam.Target=tg.CreatePoint(0,0,z);cam.UpVector=tg.CreateUnitVector(0,0,1);cam.Perspective=False
        cam.SetExtents(18.5,18.5)if detail else cam.SetExtents(25,36)
        cam.ApplyWithoutTransition();app.ActiveView.Update()
        bg=app.TransientObjects.CreateColor(24,32,43)
        cam.SaveAsBitmap(str(F/name),1100 if detail else 1000,1100 if detail else 1440,bg,bg)
    capture('cerrado_general.png');capture('cerrado_detalle.png',True)
    ac.Parameters.Item('Carrera_Apertura').Expression='6 mm';addin.Automation.RunRule(scene,'Accionamiento_Corte_AA');scene.Update2(True)
    capture('abierto_detalle.png',True)
    ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';addin.Automation.RunRule(scene,'Accionamiento_Corte_AA');scene.Update2(True)
    spring.Save2(False);scene.Save2(False)
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in hashes.items())
    record={'ensamble':str(target),'resorte_independiente':str(springfile),'componentes':rows,'colores':colors,'fuentes_sha256':hashes,'corte':{'plano':'Y=0','normal':[0,1,0]},'carrera_axial_mm':[0,6],'beta_deg':12,'masa_carga_kg':3,'diametro_carga_mm':87.5,'nota':'Tiempos de demostración; no es una simulación dinámica ni neumática.'}
    (O/'Escena_y_Procedencia.json').write_text(json.dumps(record,indent=2,ensure_ascii=False),encoding='utf-8')
    print('ESCENA_CORTE_CREADA',len(rows)+1,'ocurrencias; resorte independiente; maestros sin cambios')
finally:app.SilentOperation=old
