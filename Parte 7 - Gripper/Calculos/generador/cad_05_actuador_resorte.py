exec(compile(open(__file__.replace('cad_05_actuador_resorte.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
newpart('Actuador_AEVUZ_50_25_Cuerpo','aluminium')
zb=ZP+8
box(-34,34,-34,34,zb,70.5,'Envolvente_Festo_68x68')
ring(50,0,zb+8,54.5,'Camara_interna',20482)
holes([(0,0)],16.2,zb,8,'Guia_vastago_16')
holes([(-25,-25),(25,-25),(-25,25),(25,25)],9,zb,70.5,'Paso_montaje_cilindro')
savepart('Actuador_AEVUZ_50_25_Cuerpo',0.588)
newpart('Actuador_AEVUZ_50_25_Vastago')
ring(16,0,'z_conos + 56 mm',47,'Vastago_16')
ring(12,0,'z_conos + 48 mm',8,'Rosca_M12x1_25')
ring(49.5,0,zb+22,6,'Piston_simplificado')
savepart('Actuador_AEVUZ_50_25_Vastago',0.152)
for name,L in [('Resorte_Bloqueo_Cerrado',P['L1_resorte']),('Resorte_Bloqueo_Abierto',P['L2_resorte']),('Resorte_Bloqueo_Libre',P['L0_resorte'])]:
    newpart(name)
    s=sk('XZ',0,'sk_Alambre_6_5')
    # Twelve and a half helical intervals represent thirteen and a half wire turns.
    circle(s,'-D_resorte/2','10 mm + d_alambre/2','d_alambre')
    f=cd.Features.CoilFeatures.AddByRevolutionAndHeight(s.Profiles.AddForSolid(),cd.WorkAxes.Item(3),'nt_resorte - 1 ul',str(L-P['d_alambre'])+' mm',20481,False,False,0,False,math.pi/2,math.pi/2,False,math.pi/2,math.pi/2)
    f.Name='Helice_parametrica_de_compresion'
    s.Visible=False
    # Flatten support faces with cuts. Nominal end specification: closed and ground.
    box(-30,30,-30,30,0,10,'Rectificado_extremo_inferior',20482)
    box(-30,30,-30,30,10+L,10,'Rectificado_extremo_superior',20482)
    savepart(name)
