from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
B=Path(__file__).resolve().parents[2]
A=B/'Modelo 3D/Compacto/Animacion'
timeline=json.loads((A/'timeline.json').read_text(encoding='utf-8'))
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
frames=[]
for r in timeline:
    im=Image.open(A/'Frames'/r['archivo']).convert('RGB')
    canvas=Image.new('RGB',(820,1084),(26,33,43));canvas.paste(im,(0,84))
    d=ImageDraw.Draw(canvas);d.text((22,14),r['fase'],font=font,fill='white')
    air='AIRE 7 bar' if r['aire'] else 'ESCAPE: cierre por resorte'
    d.text((22,47),f"{air}    |    Carga Grupo A: 3 kg - diametro 87,5 mm",font=small,fill=(100,196,244))
    frames.append(canvas.quantize(colors=128,method=Image.Quantize.MEDIANCUT))
frames[0].save(A/'Animacion_Agarre_GrupoA.gif',save_all=True,append_images=frames[1:],duration=[r['duracion_ms'] for r in timeline],loop=0,optimize=False,disposal=2)
print(A/'Animacion_Agarre_GrupoA.gif')
