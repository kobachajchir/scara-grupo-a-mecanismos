from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
d=app.Documents.ItemByName(str(ROOT/'Parte 7 - Gripper/Planos/Gripper_GrupoA_Conjunto_A4.idw'))
d.Activate();d.Sheets.Item(7).Activate();app.ActiveView.Fit();app.ActiveView.Update();app.SilentOperation=False
print('Planos de conjunto activos, hoja de funcionamiento abierto / carga tomada')
