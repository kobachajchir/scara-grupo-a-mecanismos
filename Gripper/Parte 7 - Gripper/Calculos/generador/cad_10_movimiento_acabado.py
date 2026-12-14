exec(compile(open(__file__.replace('cad_10_movimiento_acabado.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
# A slight preload increase covers both absolute link speeds from Part 2.
P['L0_resorte']=130
(GEN/'parametros_cad.json').write_text(json.dumps(P,indent=2),encoding='utf-8')
for name,stroke in [('Resorte_Bloqueo_Cerrado',0),('Resorte_Bloqueo_Abierto',12)]:
    editpart(name)
    cd.Parameters.Item('L0_resorte').Expression='130 mm'
    try: cd.Parameters.Item('Carrera_Resorte').Expression=str(stroke)+' mm'
    except Exception: cd.Parameters.UserParameters.AddByExpression('Carrera_Resorte',str(stroke)+' mm','mm')
    cd.Features.CoilFeatures.Item(1).Extent.Height.Expression='L1_resorte - Carrera_Resorte - d_alambre'
    savepart(name,0.4419059854063)
editpart('Resorte_Bloqueo_Libre')
cd.Parameters.Item('L0_resorte').Expression='130 mm'
cd.Features.CoilFeatures.Item(1).Extent.Height.Expression='L0_resorte - d_alambre'
savepart('Resorte_Bloqueo_Libre',0.4419059854063)
assembly=app.Documents.ItemByName(str(OUT/'Gripper_GrupoA.iam'))
ac=assembly.ComponentDefinition
def fastener(file,name,x,y,z,axis='Z'):
    m=tg.CreateMatrix()
    if axis=='-Z': m.SetToRotation(math.pi,tg.CreateVector(1,0,0),tg.CreatePoint(0,0,0))
    if axis=='+Y': m.SetToRotation(-math.pi/2,tg.CreateVector(1,0,0),tg.CreatePoint(0,0,0))
    if axis=='-Y': m.SetToRotation(math.pi/2,tg.CreateVector(1,0,0),tg.CreatePoint(0,0,0))
    m.SetTranslation(tg.CreateVector(x/10,y/10,z/10),False)
    o=ac.Occurrences.Add(str(OUT/(file+'.ipt')),m)
    o.Name=name
    o.Grounded=True
    return o
for x in [-46,-34,34,46]:
    for y in [-35.5,35.5]: fastener('Tornillo_M4x25_ISO4762','T_M4_guia_'+str(x)+'_'+str(y),x,y,J+18.2)
for x in [-45,45]:
    for y in [-45,45]:
        fastener('Tornillo_M5x16_ISO4762','T_M5_base_'+str(x)+'_'+str(y),x,y,P['L1_resorte']+10,'-Z')
        fastener('Tornillo_M5x16_ISO4762','T_M5_tapa_'+str(x)+'_'+str(y),x,y,ZT+8)
    for y in [-49,49]: fastener('Tornillo_M5x14_ISO4762','T_M5_placa_'+str(x)+'_'+str(y),x,y,ZP+4,'+Y' if y>0 else '-Y')
for x in [-22.627,22.627]:
    for y in [-22.627,22.627]:
        fastener('Tornillo_M5x30_ISO4762','T_M5_brida_'+str(x)+'_'+str(y),x,y,ZT+24)
        fastener('Tuerca_M5_ISO4032','N_M5_brida_'+str(x)+'_'+str(y),x,y,ZT-4)
for x in [-25,25]:
    for y in [-25,25]:
        fastener('Tornillo_M8x90_ISO4762','T_M8_Festo_'+str(x)+'_'+str(y),x,y,ZP+78.5)
        fastener('Tuerca_M8_ISO4032','N_M8_Festo_'+str(x)+'_'+str(y),x,y,ZP-6.5)
pal={}
for name,rgb in [('Estructura_azul',(46,102,142)),('Acero_mecanizado',(166,176,185)),('Conos',(77,91,105)),('Carga_GrupoA',(220,158,54)),('Tornilleria',(78,83,88)),('Resorte',(82,108,125))]:
    a=assembly.Assets.Add(99073,'Generic',name,name)
    a.Item('generic_diffuse').Value=app.TransientObjects.CreateColor(*rgb)
    pal[name]=a
for i in range(1,ac.Occurrences.Count+1):
    o=ac.Occurrences.Item(i)
    n=o.Name
    color='Acero_mecanizado'
    if n.startswith(('T_','N_')): color='Tornilleria'
    elif 'Carga' in n: color='Carga_GrupoA'
    elif 'Cono' in n: color='Conos'
    elif 'Resorte_comp' in n: color='Resorte'
    elif n.startswith(('Lateral','Placa','Adaptador','Tapa','Guia_','Asiento_fijo')): color='Estructura_azul'
    o.Appearance=pal[color]
assembly.Update2(True)
assembly.Save()
# Embed an automatic iLogic rule so the coil follows the opening parameter.
rule='''Dim s As Double = Carrera_Apertura
If s < 0 Or s > 12 Then
    Carrera_Apertura = Math.Max(0, Math.Min(12, s))
    s = Carrera_Apertura
End If
Parameter("Resorte_compresion", "Carrera_Resorte") = s
InventorVb.DocumentUpdate()
'''
(OUT/'Movimiento_Gripper.iLogicVb').write_text(rule,encoding='utf-8')
try:
    addin=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}')
    if not addin.Activated: addin.Activate()
    automation=addin.Automation
    automation.AddRule(assembly,'Movimiento_del_gripper',rule)
    print('ILOGIC_AUTOMATICO_OK')
except Exception as e: print('ILOGIC_PENDIENTE',str(e))
cam=app.ActiveView.Camera
cam.Eye=tg.CreatePoint(45,-65,42)
cam.Target=tg.CreatePoint(0,0,12)
cam.UpVector=tg.CreateUnitVector(0,0,1)
cam.Fit()
cam.Apply()
assembly.Save()
app.ActiveView.SaveAsBitmap(str(CAP/'Gripper_Cerrado_Isometrica.png'),1600,1400)
print('COMPONENTES',ac.Occurrences.Count,'MASA_KG',ac.MassProperties.Mass)
