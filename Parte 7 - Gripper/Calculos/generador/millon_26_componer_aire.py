from pathlib import Path
import sys,subprocess
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'gripper/Gripper_1M';F=O/'Videos/Fotogramas_Corte_Aire';T=O/'Videos/Fotogramas_Aire_rotulados';T.mkdir(exist_ok=True)
sys.path.insert(0,r'C:\Users\kobac\AppData\Local\Temp\codex-gripper-video')
import imageio_ffmpeg
font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',21)
order=[(0,'escape')]*3+[(i,'presion') for i in range(13)]+[(12,'presion')]*3+[(i,'escape') for i in range(12,-1,-1)]+[(0,'escape')]*3
for n,(i,state) in enumerate(order):
 im=Image.open(F/f'{i:03}_{state}.png').convert('RGB');draw=ImageDraw.Draw(im);draw.rectangle((0,0,900,75),fill=(20,30,45))
 draw.text((20,7),'GRIPPER 1M - CORTE A-A - MODELO PRELIMINAR',font=font,fill='white')
 text='AZUL: AIRE PRESURIZADO' if state=='presion' else 'CAMARA DESCARGADA'
 draw.text((20,38),f'{text}  |  CARRERA: {i*.5:.1f} mm',font=font,fill='white');im.save(T/f'{n:03}.png')
out=O/'Videos/Accionamiento_Corte_AA_Aire_1M_Preliminar.mp4'
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-framerate','6','-i',str(T/'%03d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
print('VIDEO_AIRE',out,'frames',len(order))
