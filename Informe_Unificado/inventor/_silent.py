app.SilentOperation = True
for d in list(app.Documents):
    if d.DocumentType == 12292: d.Close(True)
