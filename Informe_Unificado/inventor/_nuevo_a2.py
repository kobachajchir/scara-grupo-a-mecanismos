import win32api, win32con, win32gui, os
P = r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Diseno_R03\ArbolA2\EJ-02_Arbol_A2_R03.iam"
for d in list(app.Documents):
    if d.DocumentType == 12291 and "MOD-00" in d.FullFileName:
        pass
if os.path.exists(P):
    doc = app.Documents.Open(P, True)
else:
    doc = app.Documents.Add(12291, app.FileManager.GetTemplateFile(12291, 8962), True)
    doc.SaveAs(P, False)
doc.Activate()
h = app.MainFrameHWND
win32api.keybd_event(0x12,0,0,0)
win32gui.ShowWindow(h, win32con.SW_MAXIMIZE)
win32gui.SetForegroundWindow(h)
win32api.keybd_event(0x12,0,2,0)
print(doc.FullFileName, doc.UnitsOfMeasure.LengthUnits)
