"""Video con cámara neumática seccionada y coloreada durante la alimentación."""
from pathlib import Path
import sys,json,math,subprocess,hashlib,shutil,os
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[3];G=ROOT if ROOT.name.lower()=='gripper' else ROOT/'gripper'
O=G/'Videos/Corte_AA';F=O/'Fotogramas';A=O/'Fotogramas_Aire';V=G/'Videos'
assert json.loads((O/'Progreso_Aire.json').read_text())['completados']==61
assert (O/'Verificacion_Camara_Aire.json').exists()
sys.path.insert(0,r'C:\Users\kobac\AppData\Local\Temp\codex-gripper-video')
import imageio_ffmpeg
exe=imageio_ffmpeg.get_ffmpeg_exe()
BG=(24,32,43);WHITE=(237,243,250);MUTED=(171,189,207);BLUE=(50,197,255)
def font(n,bold=False):return ImageFont.truetype(str(Path('C:/Windows/Fonts')/('arialbd.ttf' if bold else 'arial.ttf')),n)
@lru_cache(maxsize=4)
def panels(i,active):
    a=Image.open((A if active else F)/f'{i:03d}_general.png').convert('RGB').resize((500,720),Image.Resampling.LANCZOS)
    b=Image.open(F/f'{i:03d}_detalle.png').convert('RGB').resize((740,740),Image.Resampling.LANCZOS)
    c=Image.open(A/(f'{i:03d}_cilindro_'+('presion' if active else 'escape')+'.png')).convert('RGB')
    if active:
        # Flechas explicativas sobre la región de gas, orientadas hacia la cara del pistón.
        dr=ImageDraw.Draw(c)
        for x in (450,750):
            end=520-round(i*.92);start=640
            dr.line((x,start,x,end),fill=WHITE,width=6)
            dr.polygon([(x,end-9),(x-13,end+15),(x+13,end+15)],fill=WHITE)
    c=c.resize((580,435),Image.Resampling.LANCZOS)
    return a,b,c
def compose(i,phase):
    active=phase in ('APERTURA','ABIERTO');s=i/10
    im=Image.new('RGB',(1920,1080),BG);d=ImageDraw.Draw(im)
    d.text((35,22),'GRIPPER GRUPO A  /  ACCIONAMIENTO Y CÁMARA DE AIRE EN CORTE A-A',font=font(32,True),fill=WHITE)
    d.text((35,91),'VISTA GENERAL',font=font(23,True),fill=MUTED)
    d.text((530,91),'CONOS, TIRANTE Y RESORTE',font=font(23,True),fill=MUTED)
    d.text((1300,91),'CILINDRO · CÁMARA DEL VÁSTAGO',font=font(22,True),fill=MUTED)
    a,b,c=panels(i,active);im.paste(a,(5,145));im.paste(b,(525,230));im.paste(c,(1300,140))
    legend=[('Vástago / tirante',(245,158,35)),('Cono de bloqueo',(244,97,111)),('Cono de desbloqueo',(47,199,222)),('Lengüetas',(189,145,247)),('Resorte',(102,218,134)),('Mordazas',(86,160,219))]
    for j,(label,col) in enumerate(legend):
        x=530+(j%3)*250;y=139+(j//3)*36
        d.ellipse((x,y+3,x+13,y+16),fill=col);d.text((x+22,y),label,font=font(18),fill=WHITE)
    d.text((1300,579),'Azul: aire presurizado debajo del pistón.',font=font(20),fill=BLUE)
    d.rounded_rectangle((1300,621,1880,676),10,fill=(32,93,130) if active else (55,69,82))
    d.text((1315,632),phase,font=font(26,True),fill=WHITE)
    d.text((1300,698),'ALIMENTACIÓN: 7 bar' if active else 'CÁMARA DESCARGADA A LA ATMÓSFERA',font=font(23,True),fill=BLUE if active else MUTED)
    lines={'CERRADO':['Sin presión neumática: el resorte','mantiene cerradas las mordazas.'], 'APERTURA':['La presión eleva el pistón y los conos;','el resorte se comprime y la pinza abre.'], 'ABIERTO':['La cámara permanece presurizada;','la carga sigue apoyada en la mesa.'], 'CIERRE':['El aire sale de la cámara; el resorte','retorna y cierra las mordazas.']}[phase]
    for j,t in enumerate(lines):d.text((1300,743+j*29),t,font=font(21),fill=WHITE)
    for j,(lab,val) in enumerate([('Carrera axial',f'{s:.1f} mm'),('Avance radial / lado',f'{s*math.tan(math.radians(12)):.2f} mm'),('Largo del resorte',f'{45-s:.1f} mm')]):
        y=842+j*47;d.text((1300,y),lab,font=font(22),fill=MUTED);d.text((1700,y),val,font=font(24,True),fill=WHITE)
    d.text((45,914),'CARGA GRUPO A',font=font(25,True),fill=(226,176,68))
    d.text((45,954),'3 kg  ·  Ø 87,5 mm',font=font(25),fill=WHITE)
    d.line((35,1033,1888,1033),fill=(61,78,95),width=1)
    d.text((35,1047),'Secuencia cinemática · Azul = presión, no nivel de líquido · Tiempos ilustrativos · Geometría real de Inventor',font=font(19),fill=MUTED)
    return im
FPS=24;timeline=[]
for phase,duration in [('CERRADO',2),('APERTURA',3),('ABIERTO',2),('CIERRE',3),('CERRADO',2)]:
    n=duration*FPS
    for j in range(n):
        u=j/(n-1);i=round(60*u) if phase=='APERTURA' else round(60*(1-u)) if phase=='CIERRE' else 60 if phase=='ABIERTO' else 0
        timeline.append((i,phase))
out=V/'Accionamiento_Gripper_Corte_AA_Con_Aire.mp4'
cmd=[exe,'-y','-f','rawvideo','-vcodec','rawvideo','-s','1920x1080','-pix_fmt','rgb24','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
with (O/'Codificacion_Aire_FFmpeg.log').open('wb') as log:
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=log)
    last=None;raw=None
    for state in timeline:
        if state!=last:raw=compose(*state).tobytes();last=state
        p.stdin.write(raw)
    p.stdin.close();assert p.wait()==0
check=subprocess.run([exe,'-v','error','-i',str(out),'-f','null','-'],capture_output=True)
assert check.returncode==0,check.stderr.decode(errors='replace')
archive=V/'Version_Anterior';archive.mkdir(exist_ok=True)
main=V/'Accionamiento_Gripper_Corte_AA.mp4'
if main.exists() and not (archive/main.name).exists():shutil.copy2(main,archive/main.name)
os.replace(out,main)
compose(0,'CERRADO').save(V/'Corte_AA_Cerrado.png');compose(60,'ABIERTO').save(V/'Corte_AA_Abierto.png')
preview=[compose(i,phase).resize((960,540),Image.Resampling.LANCZOS).quantize(colors=128) for i,phase in timeline[::3]]
preview[0].save(V/'Vista_Previa_Corte_AA.gif',save_all=True,append_images=preview[1:],duration=125,loop=0,optimize=False)
meta=json.loads((O/'Escena_y_Procedencia.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in meta['fuentes_sha256'].items())
report={'video':main.name,'revision':'Cámara neumática visible en corte','resolucion':[1920,1080],'fps':FPS,'duracion_s':12,'fotogramas_video':len(timeline),'posiciones_CAD':61,'vistas_simultaneas':3,'camara_presurizada':'Lado del vástago, debajo del pistón','sin_azul':'Descargada a la atmósfera','decodificacion_completa':'OK','fuentes_sin_modificar':True,'sha256':hashlib.sha256(main.read_bytes()).hexdigest(),'tamano_bytes':main.stat().st_size}
(O/'Verificacion_Video.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
