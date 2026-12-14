"""Compone el video exclusivamente con fotogramas del CAD en corte real."""
from pathlib import Path
import sys,json,math,subprocess,hashlib
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[3]
G=ROOT if ROOT.name.lower()=='gripper' else ROOT/'gripper'
O=G/'Videos/Corte_AA';F=O/'Fotogramas';V=G/'Videos'
assert len(json.loads((O/'Fotogramas.json').read_text()))==61
sys.path.insert(0,r'C:\Users\kobac\AppData\Local\Temp\codex-gripper-video')
import imageio_ffmpeg
exe=imageio_ffmpeg.get_ffmpeg_exe()
BG=(24,32,43);WHITE=(237,243,250);MUTED=(171,189,207)
def font(n,bold=False):return ImageFont.truetype(str(Path('C:/Windows/Fonts')/('arialbd.ttf' if bold else 'arial.ttf')),n)
@lru_cache(maxsize=4)
def panels(i):
    a=Image.open(F/f'{i:03d}_general.png').convert('RGB').resize((625,900),Image.Resampling.LANCZOS)
    b=Image.open(F/f'{i:03d}_detalle.png').convert('RGB').resize((890,890),Image.Resampling.LANCZOS)
    return a,b
def compose(i,phase):
    s=i/10;im=Image.new('RGB',(1920,1080),BG);d=ImageDraw.Draw(im)
    d.text((36,22),'GRIPPER GRUPO A  /  ACCIONAMIENTO EN CORTE A-A',font=font(34,True),fill=WHITE)
    d.text((36,81),'VISTA GENERAL',font=font(23,True),fill=MUTED)
    d.text((680,81),'DETALLE DEL MECANISMO',font=font(23,True),fill=MUTED)
    a,b=panels(i);im.paste(a,(20,125));im.paste(b,(670,125))
    x=1590;w=300
    active=phase in ('APERTURA','ABIERTO')
    d.rounded_rectangle((x,125,1890,192),12,fill=(32,93,130) if active else (55,69,82))
    d.text((x+15,144),phase,font=font(26,True),fill=WHITE)
    d.text((x,217),'Aire: 7 bar' if active else 'Aire evacuado',font=font(23,True),fill=(91,195,249) if active else MUTED)
    desc={'CERRADO':['El resorte mantiene','el apriete.'], 'APERTURA':['El cilindro tira;','suben los dos conos.'], 'ABIERTO':['Mordazas separadas.','Carga apoyada.'], 'CIERRE':['El resorte retorna;','cierran las mordazas.']}[phase]
    for j,t in enumerate(desc):d.text((x,256+j*30),t,font=font(21),fill=WHITE)
    for j,(lab,val) in enumerate([('Carrera axial',f'{s:.1f} mm'),('Avance radial / lado',f'{s*math.tan(math.radians(12)):.2f} mm'),('Largo del resorte',f'{45-s:.1f} mm')]):
        y=345+j*79;d.text((x,y),lab,font=font(20),fill=MUTED);d.text((x,y+27),val,font=font(26,True),fill=WHITE)
    legend=[('Vástago / tirante',(245,158,35)),('Cono de bloqueo',(244,97,111)),('Cono de desbloqueo',(47,199,222)),('Lengüetas',(189,145,247)),('Resorte',(102,218,134)),('Mordazas',(86,160,219))]
    for j,(lab,col) in enumerate(legend):
        y=614+j*42;d.ellipse((x,y+5,x+18,y+23),fill=col);d.text((x+31,y),lab,font=font(21),fill=WHITE)
    d.text((x,899),'CARGA: 3 kg',font=font(24,True),fill=(226,176,68))
    d.text((x,936),'Ø 87,5 mm  |  β = 12°',font=font(22),fill=MUTED)
    d.line((35,1033,1888,1033),fill=(61,78,95),width=1)
    d.text((36,1047),'Secuencia cinemática · Tiempos ilustrativos · Geometría real de Inventor · Plano de corte Y = 0',font=font(20),fill=MUTED)
    return im

# Un ciclo lento: 2 s cerrado, 3 s apertura, 2 s abierto, 3 s cierre, 2 s cerrado.
FPS=24;timeline=[]
for phase,duration in [('CERRADO',2),('APERTURA',3),('ABIERTO',2),('CIERRE',3),('CERRADO',2)]:
    n=duration*FPS
    for j in range(n):
        u=j/(n-1)
        i=round(60*u) if phase=='APERTURA' else round(60*(1-u)) if phase=='CIERRE' else 60 if phase=='ABIERTO' else 0
        timeline.append((i,phase))
out=V/'Accionamiento_Gripper_Corte_AA.mp4'
args=[exe,'-y','-f','rawvideo','-vcodec','rawvideo','-s','1920x1080','-pix_fmt','rgb24','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
with (O/'Codificacion_FFmpeg.log').open('wb') as log:
    p=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=log)
    last=None;raw=None
    for state in timeline:
        if state!=last:raw=compose(*state).tobytes();last=state
        p.stdin.write(raw)
    p.stdin.close()
    if p.wait()!=0:raise RuntimeError('Falló FFmpeg; consultar log')
compose(0,'CERRADO').save(V/'Corte_AA_Cerrado.png')
compose(60,'ABIERTO').save(V/'Corte_AA_Abierto.png')
# Vista previa liviana, mismo ciclo y mismos fotogramas CAD.
preview=[]
for i,phase in timeline[::3]:
    preview.append(compose(i,phase).resize((960,540),Image.Resampling.LANCZOS).quantize(colors=128))
preview[0].save(V/'Vista_Previa_Corte_AA.gif',save_all=True,append_images=preview[1:],duration=125,loop=0,optimize=False)
check=subprocess.run([exe,'-v','error','-i',str(out),'-f','null','-'],capture_output=True)
assert check.returncode==0,check.stderr.decode(errors='replace')
data=json.loads((O/'Escena_y_Procedencia.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in data['fuentes_sha256'].items())
report={'video':out.name,'resolucion':[1920,1080],'fps':FPS,'duracion_s':12,'fotogramas_video':len(timeline),'posiciones_CAD':61,'vistas_por_posicion':2,'decodificacion_completa':'OK','fuentes_sin_modificar':True,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'tamano_bytes':out.stat().st_size}
(O/'Verificacion_Video.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
