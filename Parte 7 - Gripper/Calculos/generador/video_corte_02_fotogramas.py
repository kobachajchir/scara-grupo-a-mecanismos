from pathlib import Path
import json,hashlib,time
ROOT=Path(__file__).resolve().parents[3]
G=ROOT if ROOT.name.lower()=='gripper' else ROOT/'gripper'
O=G/'Videos/Corte_AA';F=O/'Fotogramas';data=json.loads((O/'Escena_y_Procedencia.json').read_text(encoding='utf-8'))
old=app.SilentOperation;app.SilentOperation=True
try:
    scene=app.Documents.Open(data['ensamble'],True);scene.Activate()
    ac=scene.ComponentDefinition
    ac.RepresentationsManager.DesignViewRepresentations.Item('Corte_A_A').Activate()
    addin=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
    frames=[]
    for i in range(61):
        s=i/10
        ac.Parameters.Item('Carrera_Apertura').Expression=f'{s} mm'
        addin.RunRule(scene,'Accionamiento_Corte_AA');scene.Update2(True)
        for detail in (False,True):
            name=f'{i:03d}_'+('detalle' if detail else 'general')+'.png'
            cam=app.ActiveView.Camera;z=6.6 if detail else 8.5
            cam.Eye=tg.CreatePoint(26,-65,z+12);cam.Target=tg.CreatePoint(0,0,z);cam.UpVector=tg.CreateUnitVector(0,0,1);cam.Perspective=False
            cam.SetExtents(18.5,18.5) if detail else cam.SetExtents(25,36)
            cam.ApplyWithoutTransition();app.ActiveView.Update()
            bg=app.TransientObjects.CreateColor(24,32,43)
            cam.SaveAsBitmap(str(F/name),1100 if detail else 1000,1100 if detail else 1440,bg,bg)
        frames.append({'indice':i,'carrera_mm':s,'largo_resorte_mm':45-s})
        (O/'Progreso.json').write_text(json.dumps({'completados':i+1,'total':61}),encoding='utf-8')
    ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';addin.RunRule(scene,'Accionamiento_Corte_AA');scene.Update2(True)
    for row in data['componentes']:
        if row['nombre']=='Resorte_compresion':app.Documents.ItemByName(row['archivo']).Save2(False)
    scene.Save2(False)
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in data['fuentes_sha256'].items())
    (O/'Fotogramas.json').write_text(json.dumps(frames,indent=2),encoding='utf-8')
    print('FOTOGRAMAS_OK',len(frames),'posiciones, 122 imágenes; maestros sin cambios')
finally:app.SilentOperation=old
