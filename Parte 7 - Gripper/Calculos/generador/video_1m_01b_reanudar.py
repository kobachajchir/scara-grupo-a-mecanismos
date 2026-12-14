"""Capturas de la revisión 1M desde la escena Inventor seccionada independiente."""
from pathlib import Path
import json,math,time
ROOT=Path(__file__).resolve().parents[3]
O=ROOT/'gripper/Gripper_1M';V=O/'Videos';F=V/'Capturas_Estilo_Anterior';F.mkdir(exist_ok=True)
old=app.SilentOperation;app.SilentOperation=True
try:
    doc=app.Documents.Open(str(V/'Escena_Corte_1M.iam'),True);doc.Activate();ac=doc.ComponentDefinition
    rep=ac.RepresentationsManager.DesignViewRepresentations.Item('Corte_1M_A_A');rep.Activate()
    auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
    tg=app.TransientGeometry
    # Se conserva la paleta ya asignada a la escena abierta.
    def capture(filename,kind):
        cam=app.ActiveView.Camera
        if kind=='general':
            cam.Eye=tg.CreatePoint(26,-65,23.5);cam.Target=tg.CreatePoint(0,0,11.5);cam.SetExtents(25,36);width,height=1000,1440
        elif kind=='mecanismo':
            cam.Eye=tg.CreatePoint(26,-65,21.6);cam.Target=tg.CreatePoint(0,0,9.6);cam.SetExtents(18.5,18.5);width,height=1100,1100
        else:
            cam.Eye=tg.CreatePoint(26,-65,31.5);cam.Target=tg.CreatePoint(0,0,19.5);cam.SetExtents(12,9);width,height=1200,900
        cam.UpVector=tg.CreateUnitVector(0,0,1);cam.Perspective=False;cam.ApplyWithoutTransition();app.ActiveView.Update()
        bg=app.TransientObjects.CreateColor(24,32,43)
        path=F/filename
        if path.is_file() and path.stat().st_size>1000:return
        for attempt in range(4):
            try:
                cam.SaveAsBitmap(str(path),width,height,bg,bg);return
            except Exception:
                if attempt==3:raise
                doc.Activate();app.ActiveView.Update();time.sleep(1)
    checks=[]
    for i in range(31):
        stroke=i*.2;ac.Parameters.Item('Carrera_Apertura').Expression=f'{stroke:.1f} mm'
        for state in ('presion','escape'):
            ac.Parameters.Item('Aire_Presurizado').Expression='1' if state=='presion' else '0'
            auto.RunRule(doc,'Movimiento_Compacto');doc.Update2(True)
            capture(f'{i:03}_general_{state}.png','general')
            capture(f'{i:03}_mecanismo_{state}.png','mecanismo')
            capture(f'{i:03}_cilindro_{state}.png','cilindro')
        if i in (0,15,30):
            move=ac.Occurrences.ItemByName('Dedo_aluminio_derecho').Transformation.Translation.X*10
            assert abs(move-stroke*math.tan(math.radians(12)))<1e-5,(stroke,move)
            checks.append({'carrera_mm':stroke,'desplazamiento_por_lado_mm':move})
        (V/'Progreso_Estilo_Anterior.json').write_text(json.dumps({'posiciones_completadas':i+1,'total':31}),encoding='utf-8')
    ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';ac.Parameters.Item('Aire_Presurizado').Expression='0'
    auto.RunRule(doc,'Movimiento_Compacto');doc.Update2(True)
    ac.Occurrences.ItemByName('Resorte_compresion').Definition.Document.Save2(False)
    ac.Occurrences.ItemByName('Aire_camara_vastago').Definition.Document.Save2(False);doc.Save2(False)
    (V/'Verificacion_Capturas_Estilo_Anterior.json').write_text(json.dumps({'posiciones':31,'cortes':'Y=0','paso_mm':.2,'comprobaciones':checks,'nota':'El resorte es una envolvente; la presion es indicativa.'},indent=2,ensure_ascii=False),encoding='utf-8')
    print('CAPTURAS_OK',len(list(F.glob('*.png'))))
finally:
    app.SilentOperation=old
