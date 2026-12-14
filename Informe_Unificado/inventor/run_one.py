import sys, runpy, win32com.client as w
app = w.GetActiveObject("Inventor.Application")
runpy.run_path("crear_planos_r03.py", init_globals={"app": app, "tg": app.TransientGeometry, "ONLY_BOOK": None}, run_name="__main__")
