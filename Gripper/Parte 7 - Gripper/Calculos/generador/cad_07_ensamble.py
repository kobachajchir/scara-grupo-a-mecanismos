exec(compile(open(__file__.replace('cad_07_ensamble.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
template=r'C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\es-ES\Standard.iam'
assembly=app.Documents.Add(12291,template,True)
assembly.DisplayName='Gripper_GrupoA'
ac=assembly.ComponentDefinition
up=ac.Parameters.UserParameters
up.AddByExpression('Carrera_Apertura','0 mm','mm')
up.AddByExpression('beta','12 deg','deg')
up.AddByExpression('Apertura_Mordaza','Carrera_Apertura * tan(beta)','mm')
up.AddByExpression('Carrera_Maxima','12 mm','mm')
occs={}
constraints={}
def addocc(file,key,rot=0,shift=(0,0,0),moving=None):
    m=tg.CreateMatrix()
    if rot: m.SetToRotation(rot,tg.CreateVector(0,0,1),tg.CreatePoint(0,0,0))
    m.SetTranslation(tg.CreateVector(*[v/10 for v in shift]),False)
    o=ac.Occurrences.Add(str(OUT/(file+'.ipt')),m)
    o.Name=key
    occs[key]=o
    if moving:
        cons=[]
        # YZ, XZ, XY origin planes define radial and axial displacement.
        for idx,offset in [(1,moving[0]),(2,'0 mm'),(3,moving[1])]:
            native=o.Definition.WorkPlanes.Item(idx)
            proxy=o.CreateGeometryProxy(native)
            normal=proxy.Plane.Normal
            fixed=ac.WorkPlanes.Item(idx)
            dot=normal.DotProduct(fixed.Plane.Normal)
            c=ac.Constraints.AddFlushConstraint(fixed,proxy,offset) if dot>0 else ac.Constraints.AddMateConstraint(fixed,proxy,offset)
            c.Name=key+'_'+['','X','Y','Z'][idx]
            cons.append(c)
        constraints[key]=cons
    else: o.Grounded=True
    return o

for f,k in [('Placa_Asiento_Resorte','Asiento_fijo'),('Guia_Resorte','Guia_fija'),('Placa_Actuador','Placa_cilindro'),('Tope_Apertura_12mm','Tope_12mm'),('Actuador_AEVUZ_50_25_Cuerpo','Festo_cuerpo'),('Adaptador_Brida_Z','Adaptador_eje_Z'),('Tapa_Captura_Brida_Z','Tapa_brida_Z')]: addocc(f,k)
addocc('Lateral_Soporte','Lateral_posterior')
addocc('Lateral_Soporte','Lateral_anterior',rot=math.pi)
for f,k in [('Reten_Guia_Mordaza','Guia_der_trasera'),('Reten_Guia_Mordaza_NegY','Guia_der_delantera')]:
    addocc(f,k)
    addocc(f,k.replace('der','izq'),rot=math.pi)
addocc('Mordaza_GrupoA','Mordaza_derecha',moving=('Apertura_Mordaza','0 mm'))
addocc('Mordaza_GrupoA','Mordaza_izquierda',rot=math.pi,moving=('-Apertura_Mordaza','0 mm'))
for f,k in [('Cono_Bloqueo','Cono_exterior'),('Cono_Desbloqueo','Cono_interior'),('Tirante_Precarga_M8','Tirante_M8'),('Arandela_Asiento_Precarga','Asiento_movil'),('Acople_Vastago_M12_M8','Acople_M12_M8'),('Actuador_AEVUZ_50_25_Vastago','Festo_vastago'),('Resorte_Bloqueo_Cerrado','Resorte_compresion')]:
    addocc(f,k,moving=('0 mm','Carrera_Apertura'))
load=addocc('Carga_GrupoA','Carga_3kg_87_5mm')
load.BOMStructure=51972  # reference geometry is excluded from gripper mass/BOM
assembly.Update2(True)
print('CONSTRAINTS',ac.Constraints.Count)
up.Item('Carrera_Apertura').Expression='12 mm'
assembly.Update2(True)
for k in ['Mordaza_derecha','Mordaza_izquierda','Cono_exterior']:
    m=occs[k].Transformation
    print('POS_ABIERTO',k,[round(m.Cell(i,4)*10,5) for i in [1,2,3]])
up.Item('Carrera_Apertura').Expression='0 mm'
assembly.Update2(True)
for i in range(1,ac.WorkPlanes.Count+1): ac.WorkPlanes.Item(i).Visible=False
assembly.SaveAs(str(OUT/'Gripper_GrupoA.iam'),False)
print('GUARDADO',assembly.FullFileName,'componentes',ac.Occurrences.Count)
cam=app.ActiveView.Camera
cam.ViewOrientationType=10759
cam.Fit()
cam.Apply()
app.ActiveView.SaveAsBitmap(str(CAP/'Gripper_Cerrado_Isometrica.png'),1600,1400)
