import openpyxl
w=openpyxl.load_workbook('Parte 7 - Gripper/Calculos/Calculo_Gripper_GrupoA.xlsx',data_only=False)
for s in w:
    for row in s:
        if (s.title=='B_Resorte' and 55<=row[0].row<=63) or any(c.data_type=='s' and c.value and any(x in str(c.value) for x in ['1045','130','104','12 mm','7 bar']) for c in row):
            print(s.title,row[0].row,[c.value for c in row][:5])
