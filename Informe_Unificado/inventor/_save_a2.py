app.SilentOperation = True
for d in list(app.Documents):
    if d.FullFileName.endswith("EJ-02_Arbol_A2_R03.iam"):
        print([o.Name for o in d.ComponentDefinition.Occurrences])
        d.Save()
        print("saved")
app.SilentOperation = False
