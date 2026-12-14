"""Geometría y selecciones de los dos estudios nativos de la Etapa 2."""
import json
from math import cos, pi, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "FEM_Inventor"
OUTPUT.mkdir(exist_ok=True)
G = json.loads((HERE / "geometria_columna.json").read_text(encoding="utf-8"))


def collection(items):
    return (items.Item(index) for index in range(1, items.Count + 1))


def assign_steel(document):
    library_choices = []
    for library in collection(app.AssetLibraries):
        for asset in collection(library.MaterialAssets):
            label = (asset.Name + " " + asset.DisplayName).casefold()
            if any(term in label for term in ("mild steel", "steel, mild", "acero dulce", "acero suave", "acero, suave")):
                library_choices.append(asset)
    if library_choices:
        steel = library_choices[0].CopyTo(document)
        document.ActiveMaterial = steel
    material = document.ActiveMaterial
    props = material.PhysicalPropertiesAsset
    print("Material", material.DisplayName, [(v.Name, getattr(v, "Value", None))
          for v in collection(props) if any(s in v.Name.casefold() for s in ("young", "poisson", "tensile", "yield"))])


def face_at(document, z, smallest=False):
    faces = [face for body in collection(document.ComponentDefinition.SurfaceBodies)
             for face in collection(body.Faces)
             if face.SurfaceType == 5890 and abs(face.PointOnFace.Z - z / 10) < .001]
    if not faces:
        raise ValueError(f"No hay caras planas en z={z}")
    return (min if smallest else max)(faces, key=lambda face: face.Evaluator.Area)


def stamp_hole_masks(document):
    part = document.ComponentDefinition
    z = G["espesor_D1_mm"]
    plane = part.WorkPlanes.AddByPlaneAndOffset(part.WorkPlanes.Item(3), z / 10)
    plane.Visible = False
    sketch = part.Sketches.Add(plane)
    sketch.Name = "Huellas nominales de arandela"
    R = G["radio_pernos_D1_mm"]
    for i in range(6):
        angle = 2*pi*i/6
        rim = sketch.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(R*cos(angle)/10, R*sin(angle)/10), 1.05)
        targets = app.TransientObjects.CreateObjectCollection()
        targets.Add(face_at(document, z))
        split = part.Features.SplitFeatures.SplitFaces(part.Features.CreatePath(rim), False, targets)
        split.Name = f"Huellas arandela {i+1}"
    sketch.Visible = False


def weld_shape():
    path = OUTPUT / "FEM_01_Cordon_tubo_brida.ipt"
    if path.exists():
        return app.Documents.Open(str(path), True)
    document = app.Documents.Add(12290, app.FileManager.GetTemplateFile(12290), True)
    document.UnitsOfMeasure.LengthUnits = 11269
    part = document.ComponentDefinition
    z1 = G["espesor_fundacion_mm"]
    z2 = z1 + G["espesor_D1_mm"]
    z3 = z2 + G["largo_tubo_mm"]
    z4 = z3 + G["espesor_D2_mm"]
    ro, ri = G["diametro_exterior_tubo_mm"]/2, G["diametro_interior_tubo_mm"]/2
    rb, rt = G["diametro_brida_D1_mm"]/2, G["diametro_brida_D2_mm"]/2
    leg = G["cateto_cordon_mm"]
    sketch = part.Sketches.Add(part.WorkPlanes.Item(2))
    sketch.Name = "Seccion axial de la columna soldada"
    profile = ((ri,z1), (rb,z1), (rb,z2), (ro+leg,z2), (ro,z2+leg), (ro,z3-leg),
               (ro+leg,z3), (rt,z3), (rt,z4), (ri,z4), (ri,z2), (ro,z2), (ro,z2-.2), (ri,z2-.2))
    vertices = [sketch.ModelToSketchSpace(tg.CreatePoint(r/10, 0, z/10)) for r, z in profile]
    lines = sketch.SketchLines
    edge = lines.AddByTwoPoints(vertices[0], vertices[1])
    first = edge.StartSketchPoint
    for point in vertices[2:]:
        edge = lines.AddByTwoPoints(edge.EndSketchPoint, point)
    lines.AddByTwoPoints(edge.EndSketchPoint, first)
    feature = part.Features.RevolveFeatures.AddFull(sketch.Profiles.AddForSolid(), part.WorkAxes.Item(3), 20481)
    feature.Name = "Tubo y cordones con pie aliviado 0,2 mm"
    sketch.Visible = False
    plane = part.WorkPlanes.AddByPlaneAndOffset(part.WorkPlanes.Item(3), z2/10)
    holes = part.Sketches.Add(plane)
    holes.Name = "Patron D1"
    for i in range(6):
        angle = 2*pi*i/6
        radius = G["radio_pernos_D1_mm"]
        holes.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(radius*cos(angle)/10, radius*sin(angle)/10), .55)
    part.Features.ExtrudeFeatures.AddByDistanceExtent(holes.Profiles.AddForSolid(), 2.5, 20994, 20482)
    holes.Visible = plane.Visible = False
    assign_steel(document)
    if not document.Update2(False):
        raise RuntimeError("El sólido de garganta no se pudo actualizar.")
    document.SaveAs(str(path), False)
    return document


def flange_shape():
    path = OUTPUT / "FEM_02_Brida_D1_agujeros.ipt"
    if not path.exists():
        source = app.Documents.Open(str(HERE / "Columna_R01/CL-02_Brida_D1.ipt"), False)
        source.SaveAs(str(path), True)
    document = app.Documents.Open(str(path), True)
    document.UnitsOfMeasure.LengthUnits = 11269
    if document.ComponentDefinition.Features.SplitFeatures.Count == 0:
        stamp_hole_masks(document)
    assign_steel(document)
    if not document.Update2(False):
        raise RuntimeError("La brida no se pudo actualizar.")
    document.Save2(False)
    return document


silence = app.SilentOperation
app.SilentOperation = True
try:
    weld = weld_shape()
    try:
        flange_shape()
    except Exception as error:
        print("Preparación de huellas D1:", error)
    weld.Activate()
    cam = app.ActiveView.Camera
    cam.Eye = tg.CreatePoint(45, -65, 41)
    cam.Target = tg.CreatePoint(0, 0, 13)
    cam.UpVector = tg.CreateUnitVector(0, 0, 1)
    cam.Fit()
    cam.ApplyWithoutTransition()
    app.ActiveView.Update()
    print("Documentos preparados:", OUTPUT)
    for addin in collection(app.ApplicationAddIns):
        if any(word in addin.DisplayName.casefold() for word in ("análisis", "stress analysis", "simulation", "simulación")):
            print("Complemento", addin.DisplayName, addin.ClassIdString, addin.Activated)
finally:
    app.SilentOperation = silence
