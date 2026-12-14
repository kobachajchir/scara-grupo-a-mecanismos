exec(compile(open(__import__('pathlib').Path(__file__).with_name('compacto_common.py'),encoding='utf-8').read(),'compacto_common.py','exec'))
a=app.Documents.ItemByName(str(MODELROOT/'Gripper_GrupoA_Compacto.iam'));ac=a.ComponentDefinition
auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
ac.RepresentationsManager.DesignViewRepresentations.Item('Isometrica').Activate()
ac.Parameters.Item('Carrera_Apertura').Expression='6 mm';auto.RunRule(a,'Movimiento_Compacto');a.Update2(True)
ac.Occurrences.ItemByName('Resorte_compresion').Replace(str(OUT/'Resorte_Compacto_Abierto.ipt'),False);auto.RunRule(a,'Movimiento_Compacto');a.Update2(True)
a.SaveAs(str(MODELROOT/'Gripper_GrupoA_Compacto_Abierto.iam'),True)
ac.Occurrences.ItemByName('Resorte_compresion').Replace(str(OUT/'Resorte_Compacto_Cerrado.ipt'),False)
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';auto.RunRule(a,'Movimiento_Compacto');a.Update2(True);a.Save2(True)
translator=app.ApplicationAddIns.ItemById('{90AF7F40-0C01-11D5-8E83-0010B541CD80}')
context=app.TransientObjects.CreateTranslationContext();context.Type=13059
options=app.TransientObjects.CreateNameValueMap();translator.HasSaveCopyAsOptions(a,context,options)
medium=app.TransientObjects.CreateDataMedium();medium.FileName=str(MODELROOT/'Gripper_GrupoA_Compacto.step');translator.SaveCopyAs(a,context,options,medium)
mount=app.Documents.Add(12291,app.FileManager.GetTemplateFile(12291),True);mc=mount.ComponentDefinition
gr=mc.Occurrences.Add(str(MODELROOT/'Gripper_GrupoA_Compacto.iam'),tg.CreateMatrix());gr.Name='Gripper_Compacto';gr.Grounded=True
m=tg.CreateMatrix();m.SetTranslation(tg.CreateVector(0,0,(ZT+16)/10),False)
eje=mc.Occurrences.Add(str(ROOT/'Eje_z.ipt'),m);eje.Name='Eje_Z_Original';eje.Grounded=True
g1=app.TransientObjects.CreateObjectCollection();g1.Add(gr);g2=app.TransientObjects.CreateObjectCollection();g2.Add(eje)
inter=mc.AnalyzeInterference(g1,g2)
report={'interferencias_montaje_eje':inter.Count,'desplazamiento_eje_Z_mm':ZT+16}
(OUT/'Verificacion_Montaje_Eje.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
for i in range(1,mc.WorkPlanes.Count+1):mc.WorkPlanes.Item(i).Visible=False
mount.SaveAs(str(MODELROOT/'Montaje_Compacto_Eje_Z.iam'),False)
a.Activate();c=app.ActiveView.Camera;c.Eye=tg.CreatePoint(42,-55,30);c.Target=tg.CreatePoint(0,0,10);c.UpVector=tg.CreateUnitVector(0,0,1);c.Fit();c.Apply();a.Save2(True)
app.SilentOperation=False
print('EXPORTADOS STEP, abierto, montaje Eje Z',report)
