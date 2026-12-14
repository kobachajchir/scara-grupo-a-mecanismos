d = app.ActiveDocument
print(d.FullFileName, d.Dirty)
d.Save2(True)
print("guardado", d.Dirty)
