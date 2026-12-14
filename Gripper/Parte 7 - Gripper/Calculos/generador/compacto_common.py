exec(compile(open(__import__('pathlib').Path(__file__).with_name('cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
MODELROOT=OUT
OUT=MODELROOT/'Compacto'
OUT.mkdir(exist_ok=True)
CAP=OUT/'Capturas';CAP.mkdir(exist_ok=True)
P=json.loads((GEN/'parametros_compacto.json').read_text(encoding='utf-8'))
J=P['L1_resorte']+16.2
ZC=J+12
ZP=J+64
ZT=J+149
T=math.tan(math.radians(P['beta']))
report_path=OUT/'verificacion_geometrica.json'
REPORT=json.loads(report_path.read_text(encoding='utf-8')) if report_path.exists() else {}
app.SilentOperation=True
def finish(name,mass=None,desc=None):
    if desc:dd.PropertySets.Item('Design Tracking Properties').Item('Description').Value=desc
    savepart(name,mass)

