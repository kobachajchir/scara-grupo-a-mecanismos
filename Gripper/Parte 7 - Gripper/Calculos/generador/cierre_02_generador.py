from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
doc=app.Documents.Open(str(ROOT/'gripper/Verificaciones/Resorte/Comprobacion_Resorte.iam'),True);doc.Activate()
app.CommandManager.ControlDefinitions.Item('FDCompressSpringButton').Execute2(False)
print('GENERADOR_ABIERTO')
