"""Lista documentos abiertos y ventana principal de la instancia de Inventor activa."""
print("Version", app.SoftwareVersion.DisplayVersion, "HWND", app.MainFrameHWND)
for d in app.Documents:
    print(d.DocumentType, d.FullFileName)
print("Activo:", app.ActiveDocument.FullFileName if app.ActiveDocument else None)
