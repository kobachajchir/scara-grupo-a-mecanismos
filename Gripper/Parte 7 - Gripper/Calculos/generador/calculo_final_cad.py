"""Verificacion independiente A B C con la geometria modelada del Grupo A."""
from pathlib import Path
import json, math, sys
G=Path(__file__).resolve().parent
BASE=G.parents[1]
compacto='--compacto' in sys.argv
P=json.loads((G/('parametros_compacto.json' if compacto else 'parametros_cad.json')).read_text(encoding='utf-8'))
R={}
def put(k,v): R[k]=v; return v
m=put('masa_carga_kg',3.0)
D=put('diametro_carga_mm',87.5)
rho=put('densidad_carga_g_cm3',7.83)
h=put('altura_carga_mm',4*m*1e6/(rho*math.pi*D**2))
hg=put('altura_contacto_mm',h/3)
# Part 2 explicitly adopts absolute angles for both links.
w1,w2=math.radians(290),math.radians(315)
L1,L2=.475,.275
an=put('aceleracion_normal_m_s2',w1*w1*L1+w2*w2*L2)
at=put('aceleracion_tangencial_m_s2',3*math.radians(950)*(L1+L2))
ah=put('aceleracion_horizontal_m_s2',math.hypot(an,at))
az=put('aceleracion_vertical_adoptada_m_s2',10)
ar=put('aceleracion_resultante_m_s2',math.hypot(ah,9.81+az))
Fh=put('fuerza_horizontal_N',m*ah)
Fz=put('fuerza_vertical_N',m*(9.81+az))
F=put('fuerza_resultante_N',m*ar)
mu=put('mu_contacto',.15)
S=put('seguridad_agarre_requerida',2)
Nreq=put('normal_minima_por_mordaza_N',S*F/(2*mu))
beta=put('beta_deg',12)
muc=put('mu_conos',.1)
d,Dm,Na=P['d_alambre'],P['D_resorte'],P['Na_resorte']
k=put('rigidez_N_mm',78500*d**4/(8*Dm**3*Na))
L0=put('longitud_libre_mm',P['L0_resorte'])
Lc=put('longitud_cerrado_mm',P['L1_resorte'])
Lo=put('longitud_abierto_mm',P['L2_resorte'])
Ls=put('longitud_bloque_mm',P['nt_resorte']*d)
F1=put('precarga_resorte_N',k*(L0-Lc))
F2=put('fuerza_resorte_abierto_N',k*(L0-Lo))
N=put('normal_instalada_por_mordaza_N',F1/(2*math.tan(math.radians(beta)+math.atan(muc))))
put('seguridad_deslizamiento',2*mu*N/F)
stroke=put('carrera_util_mm',P['carrera_vastago'])
put('apertura_por_mordaza_mm',stroke*math.tan(math.radians(beta)))
put('juego_total_abierto_mm',2*stroke*math.tan(math.radians(beta)))
put('momento_vuelco_N_mm',Fh*hg)
arm=put('brazo_flexion_conservador_mm',P['L_brazo'])
W=put('modulo_resistente_mm3',60*12**2/6)
sigma=put('tension_nominal_mordaza_MPa',N*arm/W)
Sy=put('fluencia_cuerpo_mordaza_MPa',240 if compacto else 310)
put('seguridad_nominal_mordaza',Sy/sigma)
put('seguridad_mordaza_Kt_2',Sy/(2*sigma))
C=put('indice_resorte',Dm/d)
Kw=put('factor_Wahl',(4*C-1)/(4*C-4)+.615/C)
tau1=put('tau_cerrado_MPa',Kw*8*F1*Dm/(math.pi*d**3))
tau2=put('tau_abierto_MPa',Kw*8*F2*Dm/(math.pi*d**3))
Sut=put('Sut_resorte_MPa',2005/d**.108)
Ssy=put('Ssy_resorte_MPa',.5*Sut)
put('seguridad_estatica_resorte',Ssy/tau2)
Se=put('Se_resorte_MPa',4.51*Sut**(-.265)*(1.24*d**(-.107))*.5*.753*1.2*686.5)
put('seguridad_fatiga_Soderberg',1/((tau2-tau1)/2/Se+(tau2+tau1)/2/Ssy))
put('separacion_hasta_bloque_abierto_mm',Lo-Ls)
put('margen_flecha_clase5',(L0-Ls)/(L0-Lo))
put('esbeltez_resorte',L0/Dm)
put('fuerza_bloque_N',k*(L0-Ls))
put('presion_minima_bar',(F2+60)/(.95*1665)*10)
put('presion_regulada_bar',7)
put('reaccion_tope_a_7bar_N',max(0,.95*.7*1665-60-F2))
put('area_tope_mm2',math.pi*((34**2-24**2) if compacto else (40**2-26**2))/4)
put('tension_tope_MPa',R['reaccion_tope_a_7bar_N']/R['area_tope_mm2'])
# Sufficient static equilibrium for the actual concave pads, including overturning.
# Four finite contact regions per pad; no point contacts or tensile pressures.
t0=put('contacto_theta_interior_deg',20)*math.pi/180
tm=put('contacto_theta_exterior_deg',math.degrees(math.asin(30/(D/2))))*math.pi/180
Q=put('contacto_Q',math.tan((tm+t0)/2))
zb=put('contacto_z_medio_mm',(6+hg/2)/2)
yb=put('contacto_y_medio_mm',D/2*(math.sin(tm)+math.sin(t0))/2)
xb=put('contacto_x_medio_mm',D/2*((tm-t0)/2+(math.sin(2*tm)-math.sin(2*t0))/4)/(math.sin(tm)-math.sin(t0)))
q=put('cociente_corte_normal_para_S2',S*Fz/(2*N))
U=put('contacto_U_S2',S*Fh/(2*N*Q)*(1+(hg+yb*q/Q)/zb))
V=put('contacto_V_S2',S*Fh/(2*N*zb)*(hg+xb*q))
H=put('contacto_condicion_presion_positiva_S2',math.hypot(U,V))
put('contacto_presion_maxima_cota_MPa',(N+S*Fh/2)/(4*(D/2)*(hg/2-6)*(math.sin(tm)-math.sin(t0)))*(1+H))
assert R['seguridad_deslizamiento']>=2
assert H<1 and q<mu
assert R['seguridad_mordaza_Kt_2']>1.5
assert R['seguridad_estatica_resorte']>1.5 and R['seguridad_fatiga_Soderberg']>1.2
assert Lo>Ls and R['margen_flecha_clase5']>=1.1
assert R['presion_minima_bar']<7<10
(BASE/'Calculos'/('Resultados_Compacto_GrupoA.json' if compacto else 'Resultados_Finales_CAD_GrupoA.json')).write_text(json.dumps(R,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(R,indent=2))
