"""Compositor CAD configurable: formatos ISO/custom, orientación y escalas."""
import json,sys,math
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image

# Incrustar fuentes cuando estan disponibles para conservar acentos y diametros.
for normal,bold in [('C:/Windows/Fonts/arial.ttf','C:/Windows/Fonts/arialbd.ttf'),('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')]:
 if Path(normal).exists() and Path(bold).exists():
  pdfmetrics.registerFont(TTFont('Helvetica',normal));pdfmetrics.registerFont(TTFont('Helvetica-Bold',bold));break

ACCENT='#a91843'
def text(c,x,y,s,size=8,bold=False,color='#111111'):
 c.setFillColor(color);c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.drawString(x*mm,y*mm,str(s))
def rule(c,x1,y1,x2,y2,width=.2,color='#111111'):
 c.setStrokeColor(color);c.setLineWidth(width*mm);c.line(x1*mm,y1*mm,x2*mm,y2*mm)
def wrapped(c,s,x,y,w,size=8,leading=4,maxlines=20):
 lines=[];line=''
 for word in s.split():
  trial=(line+' '+word).strip()
  if c.stringWidth(trial,'Helvetica',size)>w*mm and line:lines.append(line);line=word
  else:line=trial
 if line:lines.append(line)
 if len(lines)>maxlines:raise ValueError('Texto excede su contenedor: '+s[:80])
 for i,l in enumerate(lines):text(c,x,y-i*leading,l,size)
 return y-len(lines)*leading
def imagebox(c,path,x,y,w,h):
 source=Image.open(path).convert('RGBA');ow,oh=source.size
 bb=source.getchannel('A').getbbox() or (0,0,ow,oh)
 pad=max(3,int(max(bb[2]-bb[0],bb[3]-bb[1])*.035))
 bb=(max(0,bb[0]-pad),max(0,bb[1]-pad),min(ow,bb[2]+pad),min(oh,bb[3]+pad))
 crop=source.crop(bb);iw,ih=crop.size;scale=min(w/iw,h/ih);dw,dh=iw*scale,ih*scale
 dx=x+(w-dw)/2;dy=y+(h-dh)/2
 c.drawImage(ImageReader(crop),dx*mm,dy*mm,dw*mm,dh*mm,mask='auto')
 # Afin para globos expresados en coordenadas normalizadas del PNG original.
 return dx-bb[0]*scale,dy-(oh-bb[3])*scale,ow*scale,oh*scale
def dim(c,a,b,offset,label,horizontal=True):
 x1,y1=a;x2,y2=b
 if horizontal:
  yd=min(y1,y2)-offset;rule(c,x1,y1-1,x1,yd-1,.12);rule(c,x2,y2-1,x2,yd-1,.12);rule(c,x1,yd,x2,yd,.15)
  for x in [x1,x2]:rule(c,x-.7,yd-.7,x+.7,yd+.7,.18)
  tw=c.stringWidth(label,'Helvetica',7.2)/mm;c.setFillColorRGB(1,1,1);c.rect(((x1+x2)/2-tw/2-1)*mm,(yd-.9)*mm,(tw+2)*mm,3*mm,stroke=0,fill=1);text(c,(x1+x2)/2-tw/2,yd+.2,label,7.2)
 else:
  xd=min(x1,x2)-offset;rule(c,x1-1,y1,xd-1,y1,.12);rule(c,x2-1,y2,xd-1,y2,.12);rule(c,xd,y1,xd,y2,.15)
  for y in [y1,y2]:rule(c,xd-.7,y-.7,xd+.7,y+.7,.18)
  c.saveState();c.translate((xd-1)*mm,(y1+y2)/2*mm);c.rotate(90);c.setFillColorRGB(1,1,1);tw=c.stringWidth(label,'Helvetica',7.2);c.rect(-tw/2-2,-1,tw+4,9,fill=1,stroke=0);c.setFillColorRGB(0,0,0);c.setFont('Helvetica',7.2);c.drawCentredString(0,0,label);c.restoreState()
def fmt(v):return ('%.2f'%v).rstrip('0').rstrip('.')
def view(c,v,box,scale):
 x,y,w,h=box;b=v['bounds'];cx=(b[0]+b[2])/2;cy=(b[1]+b[3])/2
 tr=lambda p:(x+w/2+(p[0]-cx)*scale,y+h/2+(p[1]-cy)*scale)
 text(c,x,y+h+5,v['title'],8,True,ACCENT)
 c.saveState()
 for hidden in [True,False]:
  c.setDash(1.1*mm,.8*mm) if hidden else c.setDash()
  c.setStrokeColorRGB(.55,.55,.55) if hidden else c.setStrokeColorRGB(0,0,0)
  c.setLineWidth((.09 if hidden else .15)*mm)
  p=c.beginPath()
  for line in v['lines']:
   if line['hidden']!=hidden:continue
   a=tr(line['a']);bb=tr(line['b']);p.moveTo(a[0]*mm,a[1]*mm);p.lineTo(bb[0]*mm,bb[1]*mm)
  c.drawPath(p)
 c.restoreState()
 mn=tr(b[:2]);mx=tr(b[2:]);dim(c,(mn[0],mn[1]),(mx[0],mn[1]),5,fmt(b[2]-b[0]));dim(c,(mn[0],mn[1]),(mn[0],mx[1]),5,fmt(b[3]-b[1]),False)
from sheet_layout import compose_configurable
def compose(book,out):
 return compose_configurable(book,out,globals())
if __name__=='__main__':
 book=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'));compose(book,Path(sys.argv[2]))
