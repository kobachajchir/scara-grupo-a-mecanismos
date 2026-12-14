"""Ejecutado dentro de execute_python del MCP; inspeccion sin guardar."""
import json
from pathlib import Path
root = Path(r'C:\Users\kobac\OneDrive\Escritorio\Facultad\Mecanismos y elementos de maquinas\Trabajo Practico Integrador-20261110T200320Z-1-001\Trabajo Practico Integrador')
for filename in ['Eje_z.ipt', 'Robot_GrupoA.iam']:
    d = app.Documents.Open(str(root / filename), False)
    try:
        c = d.ComponentDefinition
        rb = c.RangeBox
        print('ARCHIVO', filename)
        print('BBOX_MM', [[round(getattr(p,a)*10,3) for a in ['X','Y','Z']] for p in [rb.MinPoint,rb.MaxPoint]])
        print('MASA_KG', c.MassProperties.Mass)
        if filename.endswith('.ipt'):
            print('FEATURES', [(c.Features.Item(i).Name,c.Features.Item(i).Type) for i in range(1,c.Features.Count+1)])
            print('PARAMETROS', [(c.Parameters.Item(i).Name,c.Parameters.Item(i).Expression) for i in range(1,c.Parameters.Count+1)])
            for bi in range(1,c.SurfaceBodies.Count+1):
                b=c.SurfaceBodies.Item(bi)
                for fi in range(1,b.Faces.Count+1):
                    f=b.Faces.Item(fi)
                    data={'cara':fi,'tipo':f.SurfaceType,'vertices_mm':[[round(getattr(f.Vertices.Item(vi).Point,a)*10,3) for a in ['X','Y','Z']] for vi in range(1,f.Vertices.Count+1)]}
                    if f.SurfaceType==5891:
                        data['radio_mm']=f.Geometry.Radius*10
                    print(json.dumps(data))
        else:
            print('COMPONENTES',[(c.Occurrences.Item(i).Name,c.Occurrences.Item(i).Definition.Document.FullFileName) for i in range(1,c.Occurrences.Count+1)])
    finally:
        d.Close(True)
