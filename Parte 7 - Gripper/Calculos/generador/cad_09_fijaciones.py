exec(compile(open(__file__.replace('cad_09_fijaciones.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
editpart('Placa_Asiento_Resorte')
for side in [-1,1]:
    xx=sorted([side*43.55,side*53])
    box(xx[0],xx[1],-30.2,30.2,'L1_resorte + 10 mm',8,'Paso_dedo_'+str(side),20482)
savepart('Placa_Asiento_Resorte')
editpart('Placa_Actuador')
for side in [-1,1]:
    yy=sorted([side*43,side*50])
    box(-53,53,yy[0],yy[1],'z_placa_cilindro',8,'Encaje_lateral_'+str(side),20482)
    s=sk('XZ',35 if side>0 else -43,'sk_Roscas_fijacion_'+str(side))
    for x in [-45,45]: circle(s,x,ZP+4,4.2)
    ext(s,8,'Roscas_M5_lateral_'+str(side),20482)
savepart('Placa_Actuador')
editpart('Lateral_Soporte')
s=sk('XZ',43,'sk_Tornillos_horizontales')
for x in [-45,45]: circle(s,x,ZP+4,5.5)
ext(s,6,'Paso_M5_placa_cilindro',20482)
holes([(-45,45),(45,45)],4.2,P['L1_resorte']+18,8,'Roscas_inferiores_M5')
holes([(-45,45),(45,45)],4.2,ZT-8,8,'Roscas_superiores_M5')
savepart('Lateral_Soporte')
editpart('Adaptador_Brida_Z')
s=cd.Sketches.Item('sk_Cazoleta_brida_50')
for i in range(1,s.DimensionConstraints.Count+1):
    q=s.DimensionConstraints.Item(i)
    if abs(q.Parameter.Value*10-66)<.001: q.Parameter.Expression='76 mm'
savepart('Adaptador_Brida_Z')
for diameter,length,headD,headH,socket in [(4,25,7,4,3),(5,16,8.5,5,4),(5,14,8.5,5,4),(5,30,8.5,5,4),(8,90,13,8,6)]:
    name='Tornillo_M'+str(diameter)+'x'+str(length)+'_ISO4762'
    newpart(name)
    ring(diameter,0,-length,length,'Cuerpo_roscado_simplificado')
    ring(headD,0,0,headH,'Cabeza_cilindrica')
    s=sk('XY',headH/2,'sk_Hexagono_interior')
    polygon(s,[(socket/math.sqrt(3)*math.cos(i*math.pi/3),socket/math.sqrt(3)*math.sin(i*math.pi/3)) for i in range(6)])
    ext(s,headH/2,'Hexagono_interior',20482)
    savepart(name)
for diameter,s,height,inner in [(5,8,4,4.3),(8,13,6.5,6.8)]:
    name='Tuerca_M'+str(diameter)+'_ISO4032'
    newpart(name)
    skt=sk('XY',0,'sk_Hexagono_tuerca')
    polygon(skt,[(s/math.sqrt(3)*math.cos(i*math.pi/3),s/math.sqrt(3)*math.sin(i*math.pi/3)) for i in range(6)])
    ext(skt,height,'Tuerca_hexagonal')
    holes([(0,0)],inner,0,height,'Rosca_simplificada')
    savepart(name)
