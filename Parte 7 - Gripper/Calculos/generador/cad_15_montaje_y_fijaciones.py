exec(compile(open(__file__.replace('cad_15_montaje_y_fijaciones.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
main=app.Documents.ItemByName(str(OUT/'Gripper_GrupoA.iam'))
ac=main.ComponentDefinition
allparts=app.TransientObjects.CreateObjectCollection()
for i in range(1,ac.Occurrences.Count+1): allparts.Add(ac.Occurrences.Item(i))
rs=ac.AnalyzeInterference(allparts)
records=[]
for i in range(1,rs.Count+1):
    r=rs.Item(i)
    if r.Volume*1000>1e-4:
        n1,n2=r.OccurrenceOne.Name,r.OccurrenceTwo.Name
        records.append({'pieza1':n1,'pieza2':n2,'volumen_mm3':r.Volume*1000,'incluye_fijacion':n1.startswith(('T_','N_')) or n2.startswith(('T_','N_'))})
(OUT/'interferencias_con_tornilleria.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print('INTERFERENCIAS_FIJACIONES',json.dumps(records))
silent=app.SilentOperation
app.SilentOperation=True
try:
    mount=app.Documents.Add(12291,r'C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\es-ES\Standard.iam',True)
    mc=mount.ComponentDefinition
    g=mc.Occurrences.Add(str(OUT/'Gripper_GrupoA.iam'),tg.CreateMatrix())
    g.Name='Gripper_GrupoA'
    g.Grounded=True
    m=tg.CreateMatrix()
    m.SetTranslation(tg.CreateVector(0,0,(ZT+18)/10))
    z=mc.Occurrences.Add(str(ROOT/'Eje_z.ipt'),m)
    z.Name='Eje_Z_existente'
    z.Grounded=True
    mount.Update2(True)
    sel=app.TransientObjects.CreateObjectCollection()
    sel.Add(g);sel.Add(z)
    ri=mc.AnalyzeInterference(sel)
    print('INTERFERENCIA_MONTAJE_EJE_Z',ri.Count)
    mount.SaveAs(str(OUT/'Montaje_Gripper_Eje_Z.iam'),False)
    c=app.ActiveView.Camera
    c.Eye=tg.CreatePoint(50,-70,60)
    c.Target=tg.CreatePoint(0,0,25)
    c.UpVector=tg.CreateUnitVector(0,0,1)
    c.Fit();c.Apply()
    app.ActiveView.SaveAsBitmap(str(CAP/'Montaje_Gripper_Eje_Z.png'),1500,1700)
    mount.Save()
    main.Activate()
    main.ComponentDefinition.RepresentationsManager.DesignViewRepresentations.Item('Isometrica').Activate()
finally:
    app.SilentOperation=silent
