"""Funciones de construccion Inventor. Ejecutar dentro de execute_python MCP."""
import json, math, time
from pathlib import Path
ROOT=Path(r'C:\Users\kobac\OneDrive\Escritorio\Facultad\Mecanismos y elementos de maquinas\Trabajo Practico Integrador-20261110T200320Z-1-001\Trabajo Practico Integrador')
GEN=ROOT/'Parte 7 - Gripper'/'Calculos'/'generador'
OUT=ROOT/'Parte 7 - Gripper'/'Modelo 3D'
OUT.mkdir(exist_ok=True)
CAP=OUT/'Capturas'
CAP.mkdir(exist_ok=True)
P=json.loads((GEN/'parametros_cad.json').read_text(encoding='utf-8'))
J=P['L1_resorte']+10+8+0.2
ZC=J+12
ZP=J+75
ZT=J+162
T=math.tan(math.radians(P['beta']))
report_path=OUT/'verificacion_geometrica.json'
REPORT=json.loads(report_path.read_text(encoding='utf-8')) if report_path.exists() else {}
cd=None
dd=None

def uv(v):
    if isinstance(v,str):
        return dd.UnitsOfMeasure.GetValueFromExpression(v,'mm')*10
    return float(v)

def expr(v):
    return v if isinstance(v,str) else str(v)+' mm'

def newpart(name,material='steel'):
    global cd,dd
    target=OUT/(name+'.ipt')
    if target.exists():
        raise RuntimeError('El archivo ya existe; no se sobrescribe: '+str(target))
    inv.create_part(name=name)
    dd=app.ActiveDocument
    cd=dd.ComponentDefinition
    dd.UnitsOfMeasure.LengthUnits=11269
    for key,value in P.items():
        units='deg' if key in ['beta','arco_contacto'] else ('ul' if key in ['Na_resorte','nt_resorte'] else 'mm')
        cd.Parameters.UserParameters.AddByExpression(key,str(value)+' '+units,units)
    for k,v in {'z_guia':J,'z_conos':ZC,'z_placa_cilindro':ZP,'z_interfaz':ZT}.items():
        cd.Parameters.UserParameters.AddByExpression(k,str(v)+' mm','mm')
    mats=[]
    for i in range(1,dd.Materials.Count+1):
        m=dd.Materials.Item(i)
        mats.append((m.Name,m))
    candidates=[m for n,m in mats if ('alumin' in n.lower() and '6061' in n.lower())] if material=='aluminium' else [m for n,m in mats if ('1045' in n or 'steel' in n.lower() or 'acero' in n.lower())]
    if candidates:
        cd.Material=candidates[0]
    props=dd.PropertySets.Item('Design Tracking Properties')
    props.Item('Part Number').Value=name
    props.Item('Description').Value=name.replace('_',' ')
    return dd

def editpart(name,clear=False):
    global cd,dd
    dd=app.Documents.Open(str(OUT/(name+'.ipt')),False)
    cd=dd.ComponentDefinition
    if clear:
        while cd.Features.Count: cd.Features.Item(cd.Features.Count).Delete()
        while cd.Sketches.Count: cd.Sketches.Item(cd.Sketches.Count).Delete()
    return dd

def sk(plane='XY',offset=0,name='Perfil'):
    idx={'XY':3,'XZ':2,'YZ':1}[plane]
    wp=cd.WorkPlanes.Item(idx)
    if offset:
        wp=cd.WorkPlanes.AddByPlaneAndOffset(wp,uv(offset)/10)
        wp.Visible=False
    s=cd.Sketches.Add(wp)
    s.Name=name
    return s

def anchor(s):
    o=s.AddByProjectingEntity(cd.WorkPoints.Item(1))
    try:
        return o.Item(1)
    except Exception:
        return o

def position(s,point,x,y):
    # Point dimensions fully constrain each vertex; shared endpoints close loops.
    origin=anchor(s)
    xv,yv=uv(x),uv(y)
    for axis,value,orientation in [('x',x,19201),('y',y,19202)]:
        vv=uv(value)
        if abs(vv)<1e-8:
            # A projected origin point + vertical/horizontal alignment fixes zeros.
            if axis=='x': s.GeometricConstraints.AddVerticalAlign(origin,point)
            else: s.GeometricConstraints.AddHorizontalAlign(origin,point)
        else:
            q=s.DimensionConstraints.AddTwoPointDistance(origin,point,orientation,tg.CreatePoint2d((xv+5)/10,(yv+5)/10))
            q.Parameter.Expression=expr(value) if vv>0 else 'abs('+expr(value)+')'

def polygon(s,pts,constrain=True):
    # pts are coordinates in the sketch plane, in mm or parameter expressions.
    line=s.SketchLines.AddByTwoPoints(tg.CreatePoint2d(uv(pts[0][0])/10,uv(pts[0][1])/10),tg.CreatePoint2d(uv(pts[1][0])/10,uv(pts[1][1])/10))
    verts=[line.StartSketchPoint,line.EndSketchPoint]
    for pt in pts[2:]:
        line=s.SketchLines.AddByTwoPoints(line.EndSketchPoint,tg.CreatePoint2d(uv(pt[0])/10,uv(pt[1])/10))
        verts.append(line.EndSketchPoint)
    s.SketchLines.AddByTwoPoints(line.EndSketchPoint,verts[0])
    if constrain:
        for pt,(x,y) in zip(verts,pts): position(s,pt,x,y)

def circle(s,x,y,d):
    c=s.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(uv(x)/10,uv(y)/10),uv(d)/20)
    if abs(uv(x))+abs(uv(y))<1e-8:
        try: s.GeometricConstraints.AddCoincident(c.CenterSketchPoint,anchor(s))
        except Exception:
            try: s.GeometricConstraints.AddGround(c.CenterSketchPoint)
            except Exception: pass
    else: position(s,c.CenterSketchPoint,x,y)
    q=s.DimensionConstraints.AddDiameter(c,tg.CreatePoint2d((uv(x)+uv(d))/10,(uv(y)+5)/10))
    q.Parameter.Expression=expr(d)
    return c

def ext(s,length,name,op=20481,direction=20993):
    f=cd.Features.ExtrudeFeatures.AddByDistanceExtent(s.Profiles.AddForSolid(),expr(length),direction,op)
    f.Name=name
    s.Visible=False
    return f

def box(x0,x1,y0,y1,z,h,name,op=20481):
    s=sk('XY',z,'sk_'+name)
    polygon(s,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
    return ext(s,h,name,op)

def ring(od,id,z,h,name,op=20481,x=0,y=0):
    s=sk('XY',z,'sk_'+name)
    circle(s,x,y,od)
    if uv(id)>0: circle(s,x,y,id)
    return ext(s,h,name,op)

def holes(coords,d,z,depth,name):
    s=sk('XY',z,'sk_'+name)
    for x,y in coords: circle(s,x,y,d)
    return ext(s,depth,name,20482)

def revolve_profile(pts,name,angle=360,op=20481):
    s=sk('XZ',0,'sk_'+name)
    # Standard XZ plane is mirrored in X; positive radial coordinates use -X.
    polygon(s,[(('-('+x+')') if isinstance(x,str) else -x,z) for x,z in pts])
    profile=s.Profiles.AddForSolid()
    if angle==360: f=cd.Features.RevolveFeatures.AddFull(profile,cd.WorkAxes.Item(3),op)
    else: f=cd.Features.RevolveFeatures.AddByAngle(profile,cd.WorkAxes.Item(3),str(angle)+' deg',20995,op)
    f.Name=name
    s.Visible=False
    return f

def savepart(name,mass_override=None):
    dd.Update2(True)
    for i in range(1,cd.WorkPlanes.Count+1): cd.WorkPlanes.Item(i).Visible=False
    for i in range(1,cd.WorkAxes.Count+1): cd.WorkAxes.Item(i).Visible=False
    for i in range(1,cd.WorkPoints.Count+1): cd.WorkPoints.Item(i).Visible=False
    if mass_override is not None:
        cd.MassProperties.Mass=mass_override
    if dd.FullFileName: dd.Save()
    else: dd.SaveAs(str(OUT/(name+'.ipt')),False)
    rb=cd.RangeBox
    sketches=[]
    for i in range(1,cd.Sketches.Count+1):
        s=cd.Sketches.Item(i)
        sketches.append({'nombre':s.Name,'estado':s.ConstraintStatus})
    REPORT[name]={'masa_kg':cd.MassProperties.Mass,'volumen_mm3':cd.MassProperties.Volume*1000,'solidos':cd.SurfaceBodies.Count,'bbox_mm':[[round(getattr(p,a)*10,4) for a in ['X','Y','Z']] for p in [rb.MinPoint,rb.MaxPoint]],'bocetos':sketches,'material':dd.ActiveMaterial.DisplayName}
    report_path.write_text(json.dumps(REPORT,indent=2,ensure_ascii=False),encoding='utf-8')
    print(name, 'solidos',cd.SurfaceBodies.Count,'masa',round(cd.MassProperties.Mass,4),'sketch status',[s['estado'] for s in sketches])
    dd.Close(True)
