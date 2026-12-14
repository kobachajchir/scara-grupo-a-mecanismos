import os,runpy
for d in list(app.Documents):
    if d.DisplayName.startswith(("Planetario_Componentes_R03","Dibujo")): d.Close(True)
D=r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planos_R03"
for n in ("Planetario_Componentes_R03",):
    for e in (".idw",".pdf"):
        if os.path.exists(f"{D}\{n}{e}"): os.remove(f"{D}\{n}{e}")
runpy.run_path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\crear_planos_r03.py", init_globals={"app":app,"tg":tg,"ONLY_BOOK":"Planetario_Componentes_R03"}, run_name="__main__")
