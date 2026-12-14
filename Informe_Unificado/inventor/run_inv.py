"""Ejecuta un script de modelado con `app` y `tg` ya definidos (Inventor abierto, API COM en cm).

Uso: python run_inv.py script.py
"""
import runpy
import sys

import win32com.client as win32

app = win32.GetActiveObject("Inventor.Application")
tg = app.TransientGeometry
runpy.run_path(sys.argv[1], init_globals={"app": app, "tg": tg}, run_name="__main__")
