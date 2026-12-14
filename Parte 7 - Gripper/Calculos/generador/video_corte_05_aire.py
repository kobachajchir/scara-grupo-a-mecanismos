"""Añade una región de gas al derivado del video; sin editar el diseño maestro."""
from pathlib import Path
import json,hashlib,math
ROOT=Path(__file__).resolve().parents[3];G=ROOT if ROOT.name.lower()=='gripper' else ROOT/'gripper'
O=G/'Videos/Corte_AA';F=O/'Fotogramas_Aire';F.mkdir(exist_ok=True)
meta=json.loads((O/'Escena_y_Procedencia.json').read_text(encoding='utf-8'))
airfile=O/'Modelo/Aire_Camara_Vastago.ipt'
old=app.SilentOperation;app.SilentOperation=True
try:
    doc=app.Documents.Open(meta['ensamble'],True);doc.Activate();ac=doc.ComponentDefinition
    il=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
    if not airfile.exists():
        air=app.Documents.Add(12290,app.FileManager.GetTemplateFile(12290),False);cd=air.ComponentDefinition
        cd.Parameters.UserParameters.AddByExpression('Carrera_Aire','0 mm','mm')
        wp=cd.WorkPlanes.AddByPlaneAndOffset(cd.WorkPlanes.Item(3),'139.22 mm');wp.Visible=False
        sk=cd.Sketches.Add(wp);sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(0,0),2.497)
        sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(0,0),.805)
        ex=cd.Features.ExtrudeFeatures.AddByDistanceExtent(sk.Profiles.AddForSolid(),'22.46 mm + Carrera_Aire',20993,20481)
        ex.Name='Volumen_gas_camara_anular';sk.Visible=False
        air.PropertySets.Item('Design Tracking Properties').Item('Description').Value='Región gráfica del aire presurizado, cámara del lado del vástago. No es una pieza física.'
        air.SaveAs(str(airfile),False)
        occ=ac.Occurrences.Add(str(airfile),tg.CreateMatrix());occ.Name='Aire_camara_vastago';occ.Grounded=True;occ.BOMStructure=51972
        col=doc.Assets.Add(99073,'Generic','Gas_presurizado','Aire a presión');col.Item('generic_diffuse').Value=app.TransientObjects.CreateColor(30,188,250);occ.Appearance=col
        ac.Parameters.UserParameters.AddByExpression('Aire_Presurizado','0','ul')
        rule=il.GetRule(doc,'Accionamiento_Corte_AA')
        rule.Text=rule.Text+'\nParameter("Aire_camara_vastago", "Carrera_Aire") = Carrera_Apertura\nComponent.Visible("Aire_camara_vastago") = (Aire_Presurizado > 0.5)\nInventorVb.DocumentUpdate()\n'
        (O/'Accionamiento_Corte_AA.iLogicVb').write_text(rule.Text,encoding='utf-8')
    air=app.Documents.Open(str(airfile),False)
    doc.Activate();ac.RepresentationsManager.DesignViewRepresentations.Item('Corte_A_A').Activate()
    def capture(i,kind):
        cam=app.ActiveView.Camera
        if kind=='general':
            cam.Eye=tg.CreatePoint(26,-65,20.5);cam.Target=tg.CreatePoint(0,0,8.5);cam.SetExtents(25,36);width,height=1000,1440
        else:
            cam.Eye=tg.CreatePoint(26,-65,28.5);cam.Target=tg.CreatePoint(0,0,16.5);cam.SetExtents(12,9);width,height=1200,900
        cam.UpVector=tg.CreateUnitVector(0,0,1);cam.Perspective=False;cam.ApplyWithoutTransition();app.ActiveView.Update()
        bg=app.TransientObjects.CreateColor(24,32,43)
        cam.SaveAsBitmap(str(F/f'{i:03d}_{kind}.png'),width,height,bg,bg)
    checks=[]
    for i in range(61):
        s=i/10;ac.Parameters.Item('Carrera_Apertura').Expression=f'{s} mm'
        ac.Parameters.Item('Aire_Presurizado').Expression='1';il.RunRule(doc,'Accionamiento_Corte_AA');doc.Update2(True)
        if i in (0,30,60):
            bb=ac.Occurrences.ItemByName('Aire_camara_vastago').RangeBox
            assert abs(bb.MinPoint.Z*10-139.22)<.01
            assert abs(bb.MaxPoint.Z*10-(161.68+s))<.01
            # Región anular: no invade ni vástago ni pistón. Comprobar volumen real.
            vol=air.ComponentDefinition.MassProperties.Volume*1000
            expected=math.pi*(24.97**2-8.05**2)*(22.46+s)
            assert abs(vol-expected)<.1,(vol,expected)
            checks.append({'carrera_mm':s,'z_inferior_mm':139.22,'z_superior_mm':bb.MaxPoint.Z*10,'volumen_mm3':vol})
        capture(i,'general');capture(i,'cilindro_presion')
        ac.Parameters.Item('Aire_Presurizado').Expression='0';il.RunRule(doc,'Accionamiento_Corte_AA');doc.Update2(True)
        capture(i,'cilindro_escape')
        (O/'Progreso_Aire.json').write_text(json.dumps({'completados':i+1,'total':61}),encoding='utf-8')
    ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';il.RunRule(doc,'Accionamiento_Corte_AA');doc.Update2(True)
    capture(0,'cilindro_escape')
    cam=app.ActiveView.Camera;cam.Eye=tg.CreatePoint(26,-65,20.5);cam.Target=tg.CreatePoint(0,0,8.5);cam.SetExtents(25,36);cam.ApplyWithoutTransition()
    air.Save2(False)
    ac.Occurrences.ItemByName('Resorte_compresion').Definition.Document.Save2(False);doc.Save2(False)
    assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in meta['fuentes_sha256'].items())
    (O/'Verificacion_Camara_Aire.json').write_text(json.dumps({'camara':'Lado del vástago, debajo del pistón','color':'Azul = presurizada; sin azul = descargada','holgura_visual_mm':.02,'radio_exterior_mm':24.97,'radio_interior_mm':8.05,'posiciones':checks,'maestros_sin_cambios':True,'fuente_festo':'https://ftp.festo.com/public/PNEUMATIC/SOFTWARE_SERVICE/DataSheet/EN_GB/157285.pdf','nota':'Volumen auxiliar explicativo de gas; no representa una pieza ni una simulación de llenado o presión.'},indent=2,ensure_ascii=False),encoding='utf-8')
    print('AIRE_OK: 61 posiciones, cámara anular real cortada; maestros sin cambios')
finally:app.SilentOperation=old
