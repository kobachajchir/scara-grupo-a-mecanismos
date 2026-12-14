from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import zipfile,json
out=Path(__file__).resolve().parent
files=sorted((out/'Fotos').glob('*Camara*.png'))
assert len(files)==16,len(files)
thumb=340;header=40
sheet=Image.new('RGB',(thumb*4,(thumb+header)*4),(239,242,245));draw=ImageDraw.Draw(sheet)
try:font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
except:font=ImageFont.load_default()
labels={'01':'Conjunto montado','02':'Gripper sujetando','03':'Gripper abierto','04':'Por agarrar'}
for i,f in enumerate(files):
 im=Image.open(f);assert im.size==(1400,1400);im.thumbnail((thumb,thumb));x=(i%4)*thumb;y=(i//4)*(thumb+header);sheet.paste(im.convert('RGB'),(x,y+header));label=labels[f.name[:2]]+' / '+f.stem.split('Camara_')[1];draw.text((x+10,y+10),label,fill=(20,32,45),font=font)
sheet.save(out/'Vista_general.jpg',quality=92)
with zipfile.ZipFile(out/'Entrega_Presentacion_Blender.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p in files+[out/'Montajes_Presentacion.blend',out/'LEEME.md',out/'Vista_general.jpg']:
  z.write(p,p.relative_to(out))
print('16 PNG comprobados. ZIP listo.',(out/'Entrega_Presentacion_Blender.zip').stat().st_size)
