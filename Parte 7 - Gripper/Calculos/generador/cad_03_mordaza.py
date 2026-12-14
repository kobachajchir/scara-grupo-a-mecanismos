exec(compile(open(__file__.replace('cad_03_mordaza.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
newpart('Mordaza_GrupoA')
box('D_carga/2','D_carga/2 + e_mordaza','-b_mordaza/2','b_mordaza/2',0,'z_guia + e_mordaza','Brazo_vertical')
box(31.5,'D_carga/2 + e_mordaza','-b_mordaza/2','b_mordaza/2','-h_agarre','h_agarre','Zapata_de_contacto')
ring('D_carga',0,'-h_agarre','h_agarre','Contacto_concavo',20482)
box(26,'D_carga/2 + e_mordaza','-b_mordaza/2','b_mordaza/2','z_guia','e_mordaza','Carro_radial')
rb=31+2*T
rt=31-30*T
revolve_profile([(rb-4,'z_conos - 2 mm'),(rb,'z_conos - 2 mm'),(rt,'z_conos + 30 mm'),(rt-4,'z_conos + 30 mm')],'Lengueta_conica_12deg',angle=20)
savepart('Mordaza_GrupoA')
