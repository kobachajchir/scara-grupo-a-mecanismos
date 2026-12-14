from pathlib import Path
import sys,subprocess
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'gripper/Gripper_1M';F=O/'Videos/Fotogramas_Corte';T=O/'Videos/Fotogramas_Corte_rotulados';T.mkdir(exist_ok=True)
sys.path.insert(0,r'C:\Users\kobac\AppData\Local\Temp\codex-gripper-video')
import imageio_ffmpeg
font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',22)
frames=[]
for index in range(13):
 im=Image.open(F/f'{index:03}.png').convert('RGB');draw=ImageDraw.Draw(im)
 draw.rectangle((0,0,900,75),fill=(20,30,45))
 draw.text((20,8),'GRIPPER 1M - CORTE A-A CINEMATICO PRELIMINAR',font=font,fill='white')
 draw.text((20,38),f'Carrera: {index*.5:.1f} mm   |   Resorte representado por envolvente',font=font,fill='white')
 frames.append(im)
order=[0]*3+list(range(13))+[12]*3+list(range(11,-1,-1))+[0]*3
for i,index in enumerate(order):frames[index].save(T/f'{i:03}.png')
out=O/'Videos/Accionamiento_Corte_AA_1M_Preliminar.mp4'
cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-y','-framerate','6','-i',str(T/'%03d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
print('VIDEO',out,'frames',len(order))

