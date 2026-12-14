"""Captura la vista activa con orientaciones fijas: python run_inv.py _capturar.py (usa CAP_NAME del entorno)."""
import os
from pathlib import Path

OUT = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Diseno_R03\Modal")
name = os.environ["CAP_NAME"]
views = os.environ.get("CAP_VIEWS", "iso").split(",")
ORI = {"iso": 10759, "front": 10764, "top": 10768, "right": 10766}
v = app.ActiveView
bg = app.TransientObjects.CreateColor(255, 255, 255)
for k in views:
    cam = v.Camera
    cam.ViewOrientationType = ORI[k]
    cam.Fit()
    cam.ApplyWithoutTransition()
    p = OUT / f"{name}_{k}.png"
    if p.exists():
        p.unlink()
    cam.SaveAsBitmap(str(p), 1600, 1000, bg, bg)
    print(p)
