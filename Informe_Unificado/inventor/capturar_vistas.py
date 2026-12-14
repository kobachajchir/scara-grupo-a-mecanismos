"""Captura las vistas de conjunto y los tres cortes del gripper de la Etapa 7."""
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "Figuras_R01"
OUT.mkdir(exist_ok=True)
GRIPPER = ROOT / "Gripper" / "Gripper_1M" / "Modelo_3D"
sys.path.insert(0, str(ROOT / ".agents/skills/fusion-technical-sheets/scripts"))
from inventor_sheets import capture_active_view


def camera(document, eye, target, up=(0, 0, 1), extent=None):
    document.Activate()
    cam = app.ActiveView.Camera
    cam.Eye = tg.CreatePoint(*eye)
    cam.Target = tg.CreatePoint(*target)
    cam.UpVector = tg.CreateUnitVector(*up)
    cam.Perspective = False
    if extent is None:
        cam.Fit()
    else:
        cam.SetExtents(*extent)
    cam.ApplyWithoutTransition()
    app.ActiveView.Update()


def capture(name, document, eye, target, up=(0, 0, 1), extent=None):
    if (OUT / name).exists():
        return
    camera(document, eye, target, up, extent)
    print(capture_active_view(app, OUT / name, size_px=(1750, 1460)), flush=True)


def gripper_scene():
    source = app.Documents.Open(str(GRIPPER / "Gripper_1_millon_Refuerzo_Experimental.iam"), False)
    scene_file = OUT / "Gripper_Documental_1L51090.iam"
    spring_file = OUT / "Envolvente_1L51090_Documental.ipt"
    if not scene_file.exists():
        source.SaveAs(str(scene_file), True)
    if not spring_file.exists():
        spring = app.Documents.Open(str(GRIPPER / "Envolvente_1L51090.ipt"), False)
        spring.SaveAs(str(spring_file), True)
    document = app.Documents.Open(str(scene_file), True)
    definition = document.ComponentDefinition
    spring_occurrence = definition.Occurrences.ItemByName("Resorte_compresion")
    if Path(spring_occurrence.ReferencedDocumentDescriptor.FullDocumentName) != spring_file:
        spring_occurrence.Replace(str(spring_file), False)
    ilogic = app.ApplicationAddIns.ItemById("{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}").Automation

    def set_stroke(value):
        definition.Parameters.Item("Carrera_Apertura").Expression = f"{value} mm"
        ilogic.RunRule(document, "Movimiento_Compacto")
        document.Update2(False)

    set_stroke(0)
    capture("gripper_1m_isometrico.png", document, (30, -50, 35), (0, 0, 12), extent=(30, 30))
    views = definition.RepresentationsManager.DesignViewRepresentations
    def named_view(name):
        for i in range(1, views.Count + 1):
            view = views.Item(i)
            if view.Name == name:
                return view
        return views.Add(name)

    longitudinal = named_view("A-A longitudinal")
    longitudinal.Activate()
    longitudinal.SetSectionView(110850, tg.CreatePlane(tg.CreatePoint(0, 0, 0), tg.CreateVector(0, 1, 0)))
    capture("gripper_1m_AA_cerrado_R01.png", document, (0, -60, 10.5), (0, 0, 10.5), extent=(38, 38))
    capture("gripper_1m_AA_detalle_R01.png", document, (0, -60, 11.5), (0, 0, 11.5), extent=(14, 14))
    set_stroke(6)
    capture("gripper_1m_AA_abierto_R01.png", document, (0, -60, 10.5), (0, 0, 10.5), extent=(38, 38))
    set_stroke(0)
    transverse = named_view("B-B horizontal z110")
    transverse.Activate()
    transverse.SetSectionView(110850, tg.CreatePlane(tg.CreatePoint(0, 0, 11), tg.CreateVector(0, 0, -1)))
    capture("gripper_1m_BB_horizontal_R01.png", document, (0, 0, 60), (0, 0, 11), (0, 1, 0), (15, 15))
    longitudinal.Activate()
    definition.Occurrences.ItemByName("Resorte_compresion").Definition.Document.Save2(False)
    document.Save2(False)


old = app.SilentOperation
app.SilentOperation = True
try:
    for source, name, eye, target in (
        ("Columna_R01/CL-00_Columna_GrupoA.iam", "columna_203_R01.png", (50, -100, 80), (0, 0, 13)),
        ("Brazo_R01/BR-00_Brazo_Extendido_Estudio.iam", "brazo_extendido.png", (90, -140, 95), (37, 0, 4)),
        ("../../Caja_Planetaria.iam", "planetario_origen.png", (40, -60, 45), (0, 0, 0)),
    ):
        doc = app.Documents.Open(str((HERE / source).resolve()), True)
        capture(name, doc, eye, target)
    gripper_scene()
finally:
    app.SilentOperation = old
