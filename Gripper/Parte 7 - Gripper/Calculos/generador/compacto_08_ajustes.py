exec(compile(open(__file__.replace('compacto_08_ajustes.py','compacto_common.py'),encoding='utf-8').read(),'compacto_common.py','exec'))
for diameter,length,headD,headH,socket in [(4,14,7,4,3),(5,25,8.5,5,4)]:
    name='Tornillo_M'+str(diameter)+'x'+str(length);newpart(name)
    ring(diameter,0,-length,length,'Cuerpo_roscado');ring(headD,0,0,headH,'Cabeza')
    s=sk('XY',headH/2,'sk_Encastre')
    polygon(s,[(socket/math.sqrt(3)*math.cos(i*math.pi/3),socket/math.sqrt(3)*math.sin(i*math.pi/3)) for i in range(6)])
    ext(s,headH/2,'Encastre',20482);finish(name)
newpart('Arandela_M4')
ring(9,4.3,0,.8,'Arandela_ISO7089')
finish('Arandela_M4')
editpart('Mordaza_Aluminio_6061')
cd.Features.Item('Fijacion_zapata').Delete()
s=sk('YZ',41.5,'sk_Fijacion_zapata_revisada')
for y in [-15,15]:circle(s,y,-P['h_agarre']/2,4.5)
ext(s,14.25,'Fijacion_zapata_revisada',20482);finish('Mordaza_Aluminio_6061')
editpart('Zapata_Contacto_Acero')
cd.Features.Item('Roscas_M4_ciegas').Delete()
s=sk('YZ',42,'sk_Roscas_zapata_revisadas')
for y in [-15,15]:circle(s,y,-P['h_agarre']/2,3.3)
ext(s,4.5,'Roscas_M4_ciegas_revisadas',20482);finish('Zapata_Contacto_Acero')
editpart('Manguera_PU_6x4')
cd.Features.Item('Tubo_poliuretano_barrido').Delete()
pathsk=cd.Sketches.Item('sk_Recorrido_manguera');profile=cd.Sketches.Item('sk_Tubo_6x4')
curves=app.TransientObjects.CreateObjectCollection()
curves.Add(pathsk.SketchLines.Item(1));curves.Add(pathsk.SketchArcs.Item(1));curves.Add(pathsk.SketchLines.Item(2))
path=cd.Features.CreateSpecifiedPath(curves)
definition=cd.Features.SweepFeatures.CreateSweepDefinition(104449,profile.Profiles.AddForSolid(),path,20481)
cd.Features.SweepFeatures.Add(definition).Name='Tubo_poliuretano_barrido_completo'
profile.Visible=False;pathsk.Visible=False;finish('Manguera_PU_6x4')
assembly=app.Documents.ItemByName(str(MODELROOT/'Gripper_GrupoA_Compacto.iam'));ac=assembly.ComponentDefinition
for i in range(1,ac.Occurrences.Count+1):
    o=ac.Occurrences.Item(i)
    if o.Name.startswith('T_Brida_'):o.Replace(str(OUT/'Tornillo_M5x25.ipt'),False)
    elif o.Name.startswith('T_Zapata_'):
        o.Replace(str(OUT/'Tornillo_M4x14.ipt'),False)
        sign=-1 if '_-1_' in o.Name else 1;ysign=-1 if o.Name.endswith('_-20') else 1
        m=o.Transformation;m.SetTranslation(tg.CreateVector(sign*5.655,ysign*1.5,-P['h_agarre']/20),False);o.Transformation=m
        w=ac.Occurrences.Add(str(OUT/'Arandela_M4.ipt'),m)
        w.Name='W_Zapata_'+str(sign)+'_'+str(ysign*15);w.Grounded=True
        wm=m.Copy();wm.SetTranslation(tg.CreateVector(sign*5.575,ysign*1.5,-P['h_agarre']/20),False);w.Transformation=wm
auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
rule=(OUT/'Movimiento_Compacto.iLogicVb').read_text(encoding='utf-8').replace('Or o.Name.StartsWith("T_Zapata_")','Or o.Name.StartsWith("T_Zapata_") Or o.Name.StartsWith("W_Zapata_")').replace('If(o.Name.StartsWith("T_Lengueta_"),30,55.75)','If(o.Name.StartsWith("T_Lengueta_"),30,If(o.Name.StartsWith("W_Zapata_"),55.75,56.55))')
auto.GetRule(assembly,'Movimiento_Compacto').Text=rule
(OUT/'Movimiento_Compacto.iLogicVb').write_text(rule,encoding='utf-8')
auto.RunRule(assembly,'Movimiento_Compacto')
assembly.Update2(True);assembly.Save2(True)
print('AJUSTES_COMPLETADOS')
