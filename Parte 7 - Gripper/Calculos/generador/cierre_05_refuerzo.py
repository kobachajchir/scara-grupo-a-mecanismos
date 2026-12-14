from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
exec(compile((ROOT/'Parte 7 - Gripper/Calculos/generador/compacto_common.py').read_text(encoding='utf-8'),'compacto_common.py','exec'))
OUT=ROOT/'gripper/Verificaciones/Revision_Refuerzo';OUT.mkdir(exist_ok=True)
source=(GEN/'compacto_02_mordazas.py').read_text(encoding='utf-8')
section="newpart('Lengueta_Acero')"+source.split("newpart('Lengueta_Acero')",1)[1]
section=section.replace("(21,'z_conos'),(25,'z_conos')","(17,'z_conos'),(25,'z_conos')").replace("'21 mm-22 mm*tan(beta)'","'17 mm-22 mm*tan(beta)'").replace("],'Lengueta_inclinada',20)","],'Lengueta_inclinada',40)").replace("(-21,ZC),(-(21-22*T),ZC+22)","(-17,ZC),(-(17-22*T),ZC+22)")
section=section.replace("s=sk('XZ',-8,'sk_Cara_interior_tangente')","s=sk('XZ',-12,'sk_Cara_interior_tangente')").replace("ext(s,16,'Alivio_tangente'","ext(s,24,'Alivio_tangente'")
exec(compile(section,'lengueta_reforzada','exec'))
source=(GEN/'compacto_03_accionamiento.py').read_text(encoding='utf-8')
section="newpart('Cono_Desbloqueo_Compacto')"+source.split("newpart('Cono_Desbloqueo_Compacto')",1)[1].split("newpart('Tirante_M8_Compacto')",1)[0]
section=section.replace("(18,'z_conos'),(21,'z_conos')","(14,'z_conos'),(17,'z_conos')").replace("'21 mm-22 mm*tan(beta)'","'17 mm-22 mm*tan(beta)'").replace("'18 mm-18 mm*tan(beta)'","'14 mm-18 mm*tan(beta)'")
exec(compile(section,'cono_adaptado','exec'))
print('REFUERZO_CREADO',OUT)
