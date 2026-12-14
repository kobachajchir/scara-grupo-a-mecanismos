"""Abre MOD-00 (modelo actual) visible y trae Inventor al frente."""
import win32con
import win32gui

P = r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Diseno_R03\Modal\MOD-00_Modal_SCARA_R03.iam"
for d in list(app.Documents):
    if d.FullFileName.lower() == P.lower() and not d.Views.Count:
        d.Close(True)
doc = app.Documents.Open(P, True)
doc.Activate()
h = app.MainFrameHWND
win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
try:
    win32gui.SetForegroundWindow(h)
except Exception as e:
    print("fg", e)
print(doc.DisplayName, doc.ComponentDefinition.Occurrences.Count)
