exec(compile(open(__file__.replace('compacto_06_ensamble.py','compacto_common.py'),encoding='utf-8').read(),'compacto_common.py','exec'))
assembly=app.Documents.Add(12291,r'C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\es-ES\Standard.iam',True)
assembly.DisplayName='Gripper_GrupoA_Compacto'
ac=assembly.ComponentDefinition
up=ac.Parameters.UserParameters
up.AddByExpression('Carrera_Apertura','0 mm','mm')
up.AddByExpression('beta','12 deg','deg')
up.AddByExpression('Apertura_Mordaza','Carrera_Apertura*tan(beta)','mm')
up.AddByExpression('Carrera_Maxima','6 mm','mm')
occs={}
def add(file,name,rot=0,moving=None,ref=False):
    m=tg.CreateMatrix()
    if rot:m.SetToRotation(rot,tg.CreateVector(0,0,1),tg.CreatePoint(0,0,0))
    o=ac.Occurrences.Add(str(OUT/(file+'.ipt')),m);o.Name=name;occs[name]=o
    if ref:o.BOMStructure=51972
    if moving:
        for idx,offset in [(1,moving[0]),(2,'0 mm'),(3,moving[1])]:
            native=o.Definition.WorkPlanes.Item(idx);proxy=o.CreateGeometryProxy(native);fixed=ac.WorkPlanes.Item(idx)
            co=ac.Constraints.AddFlushConstraint(fixed,proxy,offset) if proxy.Plane.Normal.DotProduct(fixed.Plane.Normal)>0 else ac.Constraints.AddMateConstraint(fixed,proxy,offset)
            co.Name=name+'_'+str(idx)
    else:o.Grounded=True
    return o
for f,n in [('Soporte_Compacto_6061','Soporte_Aluminio'),('Tapa_Brida_Compacta','Tapa_brida'),('Guia_Resorte_Corta','Guia_resorte'),('AEVUZ_50_25_Cuerpo_Compacto','Festo_cuerpo'),('Tope_Apertura_6mm','Tope_6mm'),('Racor_Codo_G1_8_6','Racor_entrada_aire'),('Manguera_PU_6x4','Manguera_entrada_aire')]:add(f,n)
for f,n in [('Reten_Guia_PosY','Guia_trasera'),('Reten_Guia_NegY','Guia_delantera')]:
    add(f,n+'_derecha');add(f,n+'_izquierda',math.pi)
for f,n in [('Mordaza_Aluminio_6061','Dedo_aluminio'),('Zapata_Contacto_Acero','Zapata_acero'),('Lengueta_Acero','Lengueta_acero')]:
    add(f,n+'_derecho',moving=('Apertura_Mordaza','0 mm'))
    add(f,n+'_izquierdo',math.pi,moving=('-Apertura_Mordaza','0 mm'))
for f,n in [('Cono_Bloqueo_Compacto','Cono_bloqueo'),('Cono_Desbloqueo_Compacto','Cono_desbloqueo'),('Tirante_M8_Compacto','Tirante_M8'),('Tuerca_Apoyo_Cono_M8','Tuerca_apoyo_diafragma'),('Contratuerca_M8','Contratuerca_apoyo'),('Arandela_Precarga_Compacta','Arandela_movil'),('Acople_M12_M8_Compacto','Acople'),('AEVUZ_50_25_Vastago_Compacto','Festo_vastago'),('Resorte_Compacto_Cerrado','Resorte_compresion')]:add(f,n,moving=('0 mm','Carrera_Apertura'))
add('Carga_GrupoA','Carga_GrupoA',ref=True)
def screw(file,name,pos,axis='Z',move=None,rot180=False):
    m=tg.CreateMatrix()
    if axis=='-Z':m.SetToRotation(math.pi,tg.CreateVector(1,0,0),tg.CreatePoint(0,0,0))
    elif axis=='X':m.SetToRotation(math.pi/2,tg.CreateVector(0,1,0),tg.CreatePoint(0,0,0))
    elif axis=='-X':m.SetToRotation(-math.pi/2,tg.CreateVector(0,1,0),tg.CreatePoint(0,0,0))
    m.SetTranslation(tg.CreateVector(*[v/10 for v in pos]),False)
    o=ac.Occurrences.Add(str(OUT/(file+'.ipt')),m);o.Name=name;o.Grounded=True;occs[name]=o
    if move:
        # The screw follows the radial jaw by driving its own X position below.
        o.Grounded=False
        for idx,offset in [(1,move),(2,str(pos[1])+' mm'),(3,str(pos[2])+' mm')]:
            proxy=o.CreateGeometryProxy(o.Definition.WorkPlanes.Item(idx));fixed=ac.WorkPlanes.Item(idx)
            if abs(proxy.Plane.Normal.DotProduct(fixed.Plane.Normal))<.9:
                # Radial screws need an orientation-stable rigid connection, driven in iLogic.
                o.Grounded=True;break
            co=ac.Constraints.AddFlushConstraint(fixed,proxy,offset) if proxy.Plane.Normal.DotProduct(fixed.Plane.Normal)>0 else ac.Constraints.AddMateConstraint(fixed,proxy,offset)
    return o
for x in [-46,-34,34,46]:
    for y in [-32.7,32.7]:screw('Tornillo_M3x25','T_Guia_'+str(x)+'_'+str(y),(x,y,J+18.2))
for sign in [-1,1]:
    for y in [-6,6]:screw('Tornillo_M4x12','T_Lengueta_'+str(sign)+'_'+str(y),(30*sign,y,J),'-Z')
    for y in [-20,20]:screw('Tornillo_M4x16','T_Zapata_'+str(sign)+'_'+str(y),(55.75*sign,y,-P['h_agarre']/2),'X' if sign>0 else '-X')
for x,y in [(32,0),(0,32),(-32,0),(0,-32)]:
    screw('Tornillo_M5x30','T_Brida_'+str(x)+'_'+str(y),(x,y,ZT+21))
    screw('Tuerca_M5','N_Brida_'+str(x)+'_'+str(y),(x,y,ZT-4))
for x in [-25,25]:
    for y in [-25,25]:
        screw('Tornillo_M8x85','T_Festo_'+str(x)+'_'+str(y),(x,y,ZP+76.5))
        screw('Tuerca_M8','N_Festo_'+str(x)+'_'+str(y),(x,y,ZP-6.5))
rule='''Dim s As Double = Carrera_Apertura
If s < 0 Or s > 6 Then
 Carrera_Apertura = Math.Max(0, Math.Min(6, s))
 s = Carrera_Apertura
End If
Parameter("Resorte_compresion", "Carrera_Resorte") = s
Dim a As Double = s * Math.Tan(12*Math.PI/180)
For Each o As Inventor.ComponentOccurrence In ThisDoc.Document.ComponentDefinition.Occurrences
 If o.Name.StartsWith("T_Lengueta_") Or o.Name.StartsWith("T_Zapata_") Then
  Dim mt As Inventor.Matrix = o.Transformation
  Dim sg As Double = If(o.Name.Contains("_-1_"), -1, 1)
  Dim bx As Double = If(o.Name.StartsWith("T_Lengueta_"),30,55.75)
  mt.Cell(1,4) = sg*(bx+a)/10
  o.Transformation = mt
 End If
Next
InventorVb.DocumentUpdate()
'''
addin=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}')
if not addin.Activated:addin.Activate()
addin.Automation.AddRule(assembly,'Movimiento_Compacto',rule)
(OUT/'Movimiento_Compacto.iLogicVb').write_text(rule,encoding='utf-8')
palette={}
for n,rgb in [('Aluminio',(178,193,203)),('Cuerpo',(47,110,148)),('Acero',(77,87,99)),('Carga',(224,164,55)),('Manguera',(20,126,205)),('Racor',(178,168,131))]:
    a=assembly.Assets.Add(99073,'Generic',n,n);a.Item('generic_diffuse').Value=app.TransientObjects.CreateColor(*rgb);palette[n]=a
for i in range(1,ac.Occurrences.Count+1):
    o=ac.Occurrences.Item(i);n=o.Name
    color='Acero'
    if n.startswith(('Dedo','Soporte','Tapa','Guia_')):color='Aluminio'
    if n=='Festo_cuerpo':color='Cuerpo'
    if n=='Carga_GrupoA':color='Carga'
    if n.startswith('Manguera'):color='Manguera'
    if n.startswith('Racor'):color='Racor'
    o.Appearance=palette[color]
for i in range(1,ac.WorkPlanes.Count+1):ac.WorkPlanes.Item(i).Visible=False
assembly.Update2(True)
assembly.SaveAs(str(MODELROOT/'Gripper_GrupoA_Compacto.iam'),False)
c=app.ActiveView.Camera;c.Eye=tg.CreatePoint(42,-55,30);c.Target=tg.CreatePoint(0,0,10);c.UpVector=tg.CreateUnitVector(0,0,1);c.Fit();c.Apply()
app.ActiveView.SaveAsBitmap(str(CAP/'Compacto_Isometrica.png'),1400,1500)
assembly.Save2(True)
print('ENSAMBLE_COMPACTO',ac.Occurrences.Count,'RESTRICCIONES',ac.Constraints.Count,'MASA',ac.MassProperties.Mass)
