d = app.ActiveDocument
d.Save2(True)
for x in app.Documents:
    if x.Dirty and "COR-01" in x.FullFileName: x.Save2(True)
print(d.FullFileName, "ok")
