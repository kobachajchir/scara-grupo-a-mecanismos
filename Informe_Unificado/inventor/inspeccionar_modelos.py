"""Inventario de modelos del SCARA, ejecutado por el MCP de Inventor."""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
MODELS = (
    "Tubo", "Brida_Inf", "Brida_Sup", "Base_Fundacion", "Base_Columna",
    "Eslabon1", "Eslabon2", "Eje1", "Eje2", "Eje_z",
    "Tubo_Bridas_Soldado.iam", "Robot_GrupoA.iam",
    "Gripper/Gripper_1M/Modelo_3D/Gripper_1_millon_Refuerzo_Experimental.iam",
)


def items(collection):
    return (collection.Item(index) for index in range(1, collection.Count + 1))


def xyz_mm(point):
    return [round(number * 10, 4) for number in (point.X, point.Y, point.Z)]


def bounds(box):
    return [xyz_mm(box.MinPoint), xyz_mm(box.MaxPoint)]


def inspect_document(document):
    definition = document.ComponentDefinition
    result = {"bounds_mm": bounds(definition.RangeBox)}
    if document.DocumentType == 12291:
        result["occurrences"] = [
            {
                "name": occurrence.Name,
                "file": occurrence.ReferencedDocumentDescriptor.FullDocumentName,
                "grounded": occurrence.Grounded,
                "origin_mm": xyz_mm(occurrence.Transformation.Translation),
                "bounds_mm": bounds(occurrence.RangeBox),
            }
            for occurrence in items(definition.Occurrences)
            if not occurrence.Suppressed
        ]
        result["constraints"] = [constraint.Name for constraint in items(definition.Constraints)]
    else:
        result["parameters"] = {
            parameter.Name: parameter.Expression
            for parameter in items(definition.Parameters.ModelParameters)
        }
        result["features"] = [feature.Name for feature in items(definition.Features)]
        result["cylinders"] = [
            {
                "diameter_mm": round(face.Geometry.Radius * 20, 4),
                "axis_point_mm": xyz_mm(face.Geometry.BasePoint),
            }
            for body in items(definition.SurfaceBodies)
            for face in items(body.Faces)
            if face.SurfaceType == 5891
        ]
    return result


before = app.SilentOperation
app.SilentOperation = True
report = {}
try:
    for name in MODELS:
        source = ROOT / (name if Path(name).suffix else name + ".ipt")
        try:
            doc = app.Documents.Open(str(source), False)
            report[name] = inspect_document(doc)
        except Exception as error:
            report[name] = {"error": str(error)}
    output = Path(__file__).with_name("inventario_origen.json")
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(str(output))
finally:
    app.SilentOperation = before
