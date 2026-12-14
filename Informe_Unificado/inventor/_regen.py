for d in list(app.Documents):
    if d.DisplayName.startswith(("Planetario_Porta_R03","Dibujo")):
        d.Close(True)
import os
for e in (".idw",".pdf"):
    f=r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planos_R03\Planetario_Porta_R03"+e
    if os.path.exists(f): os.remove(f)
import runpy
runpy.run_path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\crear_planos_r03.py", init_globals={"app":app,"tg":tg,"ONLY_BOOK":"Planetario_Porta_R03"}, run_name="__main__")
