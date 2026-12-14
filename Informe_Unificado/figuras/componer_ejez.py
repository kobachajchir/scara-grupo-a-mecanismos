"""Figuras del eje Z: render propio rotulado y recortes citados (THK y Guia 6). Argumentos: png de THK y png de la guia."""
import sys, os
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({'font.family':'STIXGeneral','mathtext.fontset':'stix','font.size':11})
f,ax=plt.subplots(figsize=(6.5,6.2)); ax.set_xlim(-160,215); ax.set_ylim(-15,365); ax.set_aspect('equal'); ax.axis('off')
a=plt.imread(H+'/bns_frente.png'); ax.imshow(a,extent=(-51.8,51.8,-10,360))
b=plt.imread(H+'/bns_iso.png'); h=385*.93; ax.imshow(b,extent=(150-h*.45/2,150+h*.45/2,-5,-5+h))
ax.set_xlim(-165,235); ax.set_ylim(-15,365)
def lab(t,p,q):
    ax.annotate(t,p,q,ha='center',va='center',arrowprops=dict(arrowstyle='-',lw=.7),bbox=dict(fc='white',ec='#888',lw=.5,pad=2))
lab('eje hueco con\nranura helicoidal\n(husillo) y recta\n(estriado)',(-10,175),(-115,175)); lab('tuerca del husillo\n(movimiento Z)',(-36,240),(-115,262)); lab('tuerca estriada\n(giro $\\theta$ y guía)',(-31,100),(-115,92)); lab('paso de aire\n$\\varnothing18$',(0,349),(-95,345)); lab('extremo para\nel gripper',(-8,6),(-95,14))
def cota(x,z0,z1,t):
    ax.annotate('',(x,z0),(x,z1),arrowprops=dict(arrowstyle='<|-|>',lw=.7,color='#555',shrinkA=0,shrinkB=0)); ax.text(x+3,(z0+z1)/2,t,va='center',rotation=90,fontsize=10)
    for z in(z0,z1): ax.plot([20,x],[z,z],color='#999',lw=.5)
cota(54,215,280,'65'); cota(54,60,131,'71')
for z,t in((198,'$\\varnothing92$ / $\\varnothing72$'),(44,'$\\varnothing78$ / $\\varnothing62$')): ax.text(31,z,t,ha='left',va='center',fontsize=10)
ax.text(16,152,'$\\varnothing25$',fontsize=10)
f.savefig(H+'/f60_bns.png',dpi=220,bbox_inches='tight',pad_inches=.05)
if len(sys.argv)>2:
    t=Image.open(sys.argv[1]).convert('RGB'); w,h=t.size; t.crop((int(.07*w),int(.095*h),int(.97*w),int(.355*h))).save(H+'/f60_thk.png')
    g=Image.open(sys.argv[2]).convert('RGB'); w,h=g.size; g.crop((int(.14*w),int(.15*h),int(.86*w),int(.915*h))).save(H+'/f60_guia6.png')
