from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import zipfile,math,json
out=Path(__file__).resolve().parent;files=sorted((out/'Fotos_Transparentes').glob('*Camara*.png'))
assert len(files)==24,len(files)
records=[]
for f in files:
 with Image.open(f) as im:
  assert im.mode=='RGBA',(f.name,im.mode)
  assert im.size==(1400,1400)
  a=im.getchannel('A');assert a.getextrema()==(0,255),(f.name,a.getextrema());assert a.getpixel((0,0))==0
  records.append({'archivo':f.name,'modo':im.mode,'resolucion':im.size,'alpha':a.getextrema()})
(out/'Verificacion_transparencia.json').write_text(json.dumps(records,indent=2),encoding='utf8')
thumb=300;header=34;sheet=Image.new('RGB',(thumb*4,(thumb+header)*6),(235,238,242));draw=ImageDraw.Draw(sheet)
try:font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
except:font=ImageFont.load_default()
labels={'01':'Conjunto completo','02':'Gripper sujetando','03':'Gripper abierto','04':'Por agarrar','05':'Planetario en corte','06':'Planetario despiece'}
for i,f in enumerate(files):
 im=Image.open(f);im.thumbnail((thumb,thumb));x=(i%4)*thumb;y=(i//4)*(thumb+header)
 for yy in range(0,thumb,20):
  for xx in range(0,thumb,20):
   c=(223,227,232) if (xx//20+yy//20)%2 else (245,247,249);draw.rectangle((x+xx,y+header+yy,x+xx+19,y+header+yy+19),fill=c)
 sheet.paste(im,(x,y+header),im);draw.text((x+8,y+8),labels[f.name[:2]]+' / '+f.stem.split('Camara_')[1],fill=(20,32,45),font=font)
sheet.save(out/'Vista_general_transparentes.jpg',quality=93)
with zipfile.ZipFile(out/'Fotos_Transparentes.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p in files:z.write(p,p.name)
with zipfile.ZipFile(out/'Entrega_Presentacion_Blender.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p in files+[out/'Montajes_Presentacion.blend',out/'LEEME.md',out/'Vista_general_transparentes.jpg',out/'Verificacion_transparencia.json']:z.write(p,p.relative_to(out))
print('24 PNG RGBA verificados; ZIP de fotos y entrega completa actualizados.')
