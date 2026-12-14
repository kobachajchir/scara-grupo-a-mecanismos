from pathlib import Path
import json,hashlib,math
ROOT=Path(__file__).resolve().parents[3];G=ROOT if ROOT.name.lower()=='gripper' else ROOT/'gripper';O=G/'Videos/Corte_AA'
data=json.loads((O/'Escena_y_Procedencia.json').read_text(encoding='utf-8'))
old=app.SilentOperation;app.SilentOperation=True
try:
    doc=app.Documents.Open(data['ensamble'],True);doc.Activate();ac=doc.ComponentDefinition
    il=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
    results=[]
    for s in (0,3,6):
        ac.Parameters.Item('Carrera_Apertura').Expression=f'{s} mm';il.RunRule(doc,'Accionamiento_Corte_AA');doc.Update2(True)
        sp=ac.Occurrences.ItemByName('Resorte_compresion');bb=sp.RangeBox
        # Límites analíticos del sólido real en cada estado, en mm.
        h=(bb.MaxPoint.Z-bb.MinPoint.Z)*10;top=bb.MaxPoint.Z*10
        assert abs(h-(45-s))<.02,(s,h)
        assert abs(top-55)<.02,(s,top)
        for row in data['componentes']:
            if not(row['axial'] or row['radial']):continue
            t=ac.Occurrences.ItemByName(row['nombre']).Transformation.Translation
            z=row['base_cm'][2]+(s/10 if row['axial'] else 0)
            x=row['base_cm'][0]+(row['signo']*s*math.tan(math.radians(12))/10 if row['radial'] else 0)
            assert abs(t.Z-z)<1e-7 and abs(t.X-x)<1e-7,row['nombre']
        results.append({'carrera_mm':s,'resorte_medido_mm':h,'asiento_superior_z_mm':top,'transformaciones':'OK'})
    ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';il.RunRule(doc,'Accionamiento_Corte_AA');doc.Update2(True)
    cam=app.ActiveView.Camera;cam.Eye=tg.CreatePoint(26,-65,20.5);cam.Target=tg.CreatePoint(0,0,8.5);cam.UpVector=tg.CreateUnitVector(0,0,1);cam.Perspective=False;cam.SetExtents(25,36);cam.ApplyWithoutTransition()
    sp.Definition.Document.Save2(False);doc.Save2(False)
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in data['fuentes_sha256'].items())
    (O/'Verificacion_Cinematica.json').write_text(json.dumps(results,indent=2),encoding='utf-8');print('CINEMATICA_VERIFICADA',results)
finally:app.SilentOperation=old
