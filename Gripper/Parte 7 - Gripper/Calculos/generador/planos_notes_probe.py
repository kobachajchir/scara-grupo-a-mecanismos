from pathlib import Path
import json
d=app.ActiveDocument;sh=d.ActiveSheet
ts=d.StylesManager.TextStyles.Item(1)
print('TEMPLATE',app.FileManager.GetTemplateFile(12292),'STYLE',ts.Name,'FONT',ts.Font,'SIZE',ts.FontSize)
for i,txt in enumerate(['Nota simple','<StyleOverride FontSize="0.25">Nota con tamaño</StyleOverride>','<StyleOverride Font="Arial" FontSize="0.25" Bold="True">Titulo</StyleOverride>']):
    try:
        n=sh.DrawingNotes.GeneralNotes.AddFitted(tg.CreatePoint2d(2,25-i),txt,ts);print('OK',i,n.Text)
    except Exception as e:print('FALLO',i,str(e))
