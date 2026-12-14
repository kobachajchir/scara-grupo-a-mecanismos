"""Video documental de la revisión 1M con tres vistas simultáneas de Inventor."""
from pathlib import Path
from functools import lru_cache
import sys,json,math,subprocess,hashlib
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'gripper/Gripper_1M';V=O/'Videos';F=V/'Capturas_Estilo_Anterior'
assert json.loads((V/'Progreso_Estilo_Anterior.json').read_text())['posiciones_completadas']==31
sys.path.insert(0,r'C:\Users\kobac\AppData\Local\Temp\codex-gripper-video')
import imageio_ffmpeg
exe=imageio_ffmpeg.get_ffmpeg_exe()
BG=(24,32,43);WHITE=(237,243,250);MUTED=(171,189,207);BLUE=(50,197,255)
def font(size,bold=False):return ImageFont.truetype(str(Path('C:/Windows/Fonts')/('arialbd.ttf' if bold else 'arial.ttf')),size)
@lru_cache(maxsize=6)
def panels(index,active):
    suffix='presion' if active else 'escape'
    a=Image.open(F/f'{index:03}_general_{suffix}.png').convert('RGB').resize((500,720),Image.Resampling.LANCZOS)
    b=Image.open(F/f'{index:03}_mecanismo_{suffix}.png').convert('RGB').resize((740,740),Image.Resampling.LANCZOS)
    c=Image.open(F/f'{index:03}_cilindro_{suffix}.png').convert('RGB')
    if active:
        d=ImageDraw.Draw(c)
        for x in (450,750):
            y=520-round(index*1.84);d.line((x,640,x,y),fill=WHITE,width=6);d.polygon([(x,y-9),(x-13,y+15),(x+13,y+15)],fill=WHITE)
    return a,b,c.resize((580,435),Image.Resampling.LANCZOS)
def compose(index,phase):
    active=phase in ('APERTURA','ABIERTO');stroke=index*.2
    im=Image.new('RGB',(1920,1080),BG);d=ImageDraw.Draw(im)
    d.text((35,22),'GRIPPER GRUPO A  /  ACCIONAMIENTO Y CÁMARA DE AIRE EN CORTE A-A',font=font(32,True),fill=WHITE)
    for xy,txt in [((35,91),'VISTA GENERAL'),((530,91),'CONOS, TIRANTE Y RESORTE'),((1300,91),'CILINDRO · CÁMARA DEL VÁSTAGO')]:d.text(xy,txt,font=font(22,True),fill=MUTED)
    a,b,c=panels(index,active);im.paste(a,(5,145));im.paste(b,(525,230));im.paste(c,(1300,140))
    legend=[('Vástago / tirante',(245,158,35)),('Cono de bloqueo',(244,97,111)),('Cono de desbloqueo',(47,199,222)),('Lengüetas',(189,145,247)),('Resorte: envolvente',(102,218,134)),('Mordazas',(86,160,219))]
    for j,(label,col) in enumerate(legend):
        x=530+(j%3)*250;y=139+(j//3)*36;d.ellipse((x,y+3,x+13,y+16),fill=col);d.text((x+22,y),label,font=font(18),fill=WHITE)
    d.text((1300,579),'Azul: aire en cámara del vástago.',font=font(20),fill=BLUE)
    d.rounded_rectangle((1300,621,1880,676),10,fill=(32,93,130) if active else (55,69,82));d.text((1315,632),phase,font=font(26,True),fill=WHITE)
    d.text((1300,698),'CÁMARA PRESURIZADA' if active else 'CÁMARA DESCARGADA',font=font(23,True),fill=BLUE if active else MUTED)
    lines={'CERRADO':['El resorte mantiene las mordazas','en posición de cierre.'],'APERTURA':['El pistón y los conos se elevan;','el resorte se comprime y la pinza abre.'],'ABIERTO':['La cámara permanece presurizada.','La carga se representa fija.'],'CIERRE':['Se descarga la cámara; el resorte','retorna y cierra las mordazas.']}[phase]
    for j,line in enumerate(lines):d.text((1300,743+j*29),line,font=font(21),fill=WHITE)
    for j,(lab,val) in enumerate([('Carrera axial',f'{stroke:.1f} mm'),('Avance radial / lado',f'{stroke*math.tan(math.radians(12)):.2f} mm'),('Largo resorte nominal',f'{77.69258-stroke:.1f} mm')]):
        y=842+j*47;d.text((1300,y),lab,font=font(22),fill=MUTED);d.text((1700,y),val,font=font(24,True),fill=WHITE)
    d.text((45,914),'CARGA GRUPO A',font=font(25,True),fill=(226,176,68));d.text((45,954),'3 kg  ·  Ø 87,5 mm',font=font(25),fill=WHITE)
    d.line((35,1033,1888,1033),fill=(61,78,95),width=1)
    d.text((35,1047),'Cinemática ilustrativa · Resorte como envolvente · Azul indica presión, no nivel · Diseño preliminar',font=font(19),fill=MUTED)
    return im
FPS=24;timeline=[]
for phase,duration in [('CERRADO',2),('APERTURA',3),('ABIERTO',2),('CIERRE',3),('CERRADO',2)]:
    n=duration*FPS
    for j in range(n):
        u=j/(n-1);idx=round(30*u) if phase=='APERTURA' else round(30*(1-u)) if phase=='CIERRE' else 30 if phase=='ABIERTO' else 0
        timeline.append((idx,phase))
out=V/'Accionamiento_Gripper_1M_Corte_AA.mp4'
cmd=[exe,'-y','-f','rawvideo','-vcodec','rawvideo','-s','1920x1080','-pix_fmt','rgb24','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
with (V/'Codificacion_Estilo_Anterior.log').open('wb') as log:
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=log);last=None;raw=None
    for state in timeline:
        if state!=last:raw=compose(*state).tobytes();last=state
        proc.stdin.write(raw)
    proc.stdin.close();assert proc.wait()==0
test=subprocess.run([exe,'-v','error','-i',str(out),'-f','null','-'],capture_output=True);assert test.returncode==0,test.stderr.decode(errors='replace')
compose(0,'CERRADO').save(V/'Vista_1M_Cerrado.png');compose(30,'ABIERTO').save(V/'Vista_1M_Abierto.png')
report={'archivo':out.name,'resolucion':[1920,1080],'fps':FPS,'duracion_s':12,'fotogramas':len(timeline),'posiciones_cad':31,'vistas':3,'decodificacion':'OK','sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'resorte':'Envolvente de 1L51090; no geometría real','nota':'Cinemática ilustrativa, sin validación de presión ni fatiga'}
(V/'Verificacion_Video_Estilo_Anterior.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print('VIDEO_OK',json.dumps(report,ensure_ascii=False))
