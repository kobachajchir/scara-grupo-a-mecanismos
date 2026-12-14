# -*- coding: utf-8 -*-
"""Diferencias de datos para decidir. (num, tema, que dicen las fuentes, que se uso, efecto, donde revisar). Los <<>> salen del motor."""
A = [
 ('R1', 'Carga máxima', r'Clase 4, p.~1: la carga útil incluye gripper \emph{y} pieza. Guías 1 y 7: 3 kg es la pieza ($\varnothing87{,}5$; 7,83 g/cm$^3$), y 2 kg aparte para eje Z + gripper', r'Pieza 3 kg + estimación constructiva de <<m_zg|2>> kg', r'Con la masa de la guía serían 5 kg concentrados en la punta. La Etapa 7 detalla la estimación constructiva.', 'Etapa 7'),
 ('R2', 'Pose de cálculo', r'Clase 4, p.~9: la inercia se calcula “obligatoriamente” con el brazo extendido. Guía 1: $80^\circ$ y $97{,}5^\circ$', 'La de la guía', r'Extendido: $M_{z,e}=<<ext.Mz|1>>$ (+<<difx|1>>\,\%), $F_R=<<ext.Frv|1>>\Nw$, $M_{f,b}=<<ext.Mb|1>>\Nm$, $M_{t,A2}=<<ext.T2|1>>\Nm$, $P_{req}=<<ext.jPr1|0>>\kgf$', 'Etapas 1 a 5'),
 ('R3', r'Velocidad de A2', 'Guía 1 y decisión del grupo', '315 grados por segundo relativos a A1', r'Velocidad absoluta 605 grados por segundo. Con 2 kg de efector: $F_R=<<guia.Frv|1>>\Nw$. Con masa estimada: $<<Frv|1>>\Nw$. Se mantiene la desaceleración absoluta para cada barra.', 'Todas'),
 ('R4', 'Factor de emergencia', r'Clase 4, p.~10: 1,5 a 2 veces. Guía 1: 3 veces', '3 (guía)', r'Con 2: $M_{z,e}=<<fe2.Mz|1>>$, $M_{f,b}=<<fe2.Mb|1>>\Nm$, $n_{cor}$ L $=<<fe2.nce|2>>$, $\delta_{XY}=<<fe2.dXYg|2>>\mm$. Con 1,5: $\delta_{XY}=<<fe15.dXYg|2>>\mm$', 'Todas'),
 ('R5', r'Par del eje A2', r'Guía 1: desaceleran “Eslabones 1 y 2”. La versión anterior usaba sólo el eslabón 2', 'Los dos a la vez', r'Sólo eslabón 2: $M_{t,A2}=<<solo.T2|1>>\Nm$, $n_{cor}$ L $=<<solo.ncn|2>>$ normal y $<<solo.nce|2>>$ emergencia, $FS$ 7204B $=<<solo.FSBc|2>>$, $\delta_{XY}=<<solo.dXYg|2>>\mm$', 'Etapas 4, 5 y 6'),
 ('R6', 'Velocidad y aceleración', r'Clase 4, pp.~3--4: punta 1,5 a 2,5 m/s; $\alpha$ de 1500 a 3000 °/s$^2$', 'Guía: 290 y 315 °/s; 950 °/s$^2$', r'La punta llega a <<vTCP|2>> m/s con el brazo extendido, por encima del rango de comparación, y la $\alpha$ normal es menor a la recomendada. Son datos impuestos', 'Sin cambios'),
 ('R7', r'Fuerza horizontal', 'Dos componentes horizontales en el mismo plano de carga', r'$\vec F_R$ para corte y vuelco', r'Se usa el transporte vectorial. Resulta $M_{f,b}=<<Mb|1>>\Nm$ y $M_{f,D1}=<<MD1|1>>\Nm$', 'Etapas 2 y 3'),
 ('R8', 'Geometría de la columna', 'Guía 3, p. 2 y diámetro confirmado por el grupo', r'Tubo de $\varnothing203/183$ y largo 217 mm', 'Bridas D1/D2 de diámetros 300 y 270 mm y radios de 130 y 120 mm. D2 se amplió para dejar lugar a cordón y arandela. La placa conserva 15 mm de espesor, con paso 100 mm.', 'Etapas 1 a 3 y CAD'),
 ('R9', 'Excentricidad del tubo', 'Modelo anterior: 3,25 mm', 'Columna R01 concéntrica', 'Tubo, cordones, bridas y placa comparten el eje Z. Versiones originales conservadas.', 'CAD y FEM'),
 ('R10', 'Material del tubo', 'La guía sólo da SAE 1045 para las placas', 'SAE 1020 (grupo)', r'Gobierna la ZAC de la brida 1045 ($n=<<nZ45|1>>$); con tubo 1045 no cambia', 'Etapa 2'),
 ('R11', 'Fluencia en la ZAC', r'Clase 6, p.~16: sin reducción sólo hasta SAE 1020', r'$0{,}6\,\sigma_f$ en la brida 1045', r'Antes no se reducía: $n_{ZAC}$ pasa de <<nZAC|1>> a <<nZ45|1>>', 'Etapa 2'),
 ('R12', 'Electrodo', 'Clase 6, p.~22: Rf 499 MPa. Informe anterior: 400', '499', r'Con 400: $n_{MA}=<<nMA400|1>>$', 'Etapa 2'),
 ('R13', 'Tornillo D1', r'Clase 7, p.~20: ISO 8765 es de paso fino y se fabrica en 8.8 y 10.9. Guía 3: M10$\times$1,5 clase 12.9', 'M10x1,5, 12.9', r'Con ISO 4014 no cambia el cálculo: sólo la designación', 'Etapa 3 y planos'),
 ('R14', 'Clase 8.8', r'Clase 7, p.~26: 600/830/660 MPa, pero para M16--M36. ISO 898-1 para M10: 580/800/640', 'ISO 898-1', r'Con la tabla de la clase: $n_{est}$ D2 $=<<c88.jnea2|2>>$ (en vez de <<jnea2|2>>)', 'Etapa 3'),
 ('R15', 'Rozamiento', r'Clase 7, p.~17: 0,15 a 0,25 para \emph{pares roscados} en seco. No hay tabla para placas ni para las zapatas', '0,15 (mínimo)', r'Con 0,25: $P_{req}=<<mu25.jPr1|0>>\kgf$ en D1 y la precarga puede bajar', 'Etapas 3 y 7'),
 ('R16', 'Tuerca en D1', r'Guía 3, p.~3: D1 no muestra tuerca; D2 sí (ISO 8673)', 'Rosca en la placa', 'Si llevara tuerca, el agarre no cambia', 'Etapa 3 y CAD'),
 ('R17', r'Separaciones $L_v$, $L_s$, $L_a$', 'Guía 4: acotadas entre caras, no entre centros de presión', 'Como están', 'En montaje «O» los centros quedan más separados: las reacciones reales son menores', 'Etapa 4'),
 ('R18', 'Precarga del 7204', r'Clase 8, p.~30: la tabla es de la serie C ($15^\circ$). El catálogo FAG de la cátedra sólo trae 7204B ($40^\circ$)', '110 N; 30 N/µm', r'Con 55 N y 20 N/µm: $\delta_r=<<p72.dib|2>>\si{\mu m}$ y $W_{s,r}=<<p72.WsB|0>>\Nw$. No cambia la vida', 'Etapa 4'),
 ('R19', 'Rodamiento en el CAD', 'El ensamble tiene SKF 7206 y SKF 32007 X', 'FAG 7204 y 32007X (guía)', 'Reemplazar en el modelo', 'CAD'),
 ('R20', 'NA 6902', 'Informe anterior: 20,4/26,5 kN, sin fuente. INA: 19,5/25,5 kN', 'INA', r'$FS=<<FSNA|1>>$', 'Etapa 5'),
 ('R21', 'Engranajes SAE 4340', 'La guía no da tratamiento. Planilla: 352/1140 MPa, sin fuente', 'AGMA grado 1, 400 HB: 301,5/1088', r'$n$ contacto $=<<nHspe|2>>$ (antes 1,74). Con temple superficial sube', 'Etapa 5'),
 ('R22', 'Chaveta (b)', r'Guía 5, p.~3: entre solar y eje', 'Acople con el motor', r'Con $D_i=21{,}4\mm$ no entra en el solar', 'Etapa 5 y CAD'),
 ('R23', 'Correa', 'Guía 5: L, 25,4 mm, 15/30 dientes', 'La de la guía', r'No verifica. Candidatas redimensionadas 8M y 14M: $n=<<m8.nce|2>>$ y $<<m14.nce|2>>$', 'Etapas 4, 5 y 6'),
 ('R24', 'Árboles A1 y A2', 'Ninguna guía los acota. El informe anterior los atribuía a “Clase 5”, que es de resortes', r'$\varnothing35$, $\varnothing25$; 150 y 65 mm', r'El CAD tiene tramos de $\varnothing30$ en A1: $\theta_1$ sube hasta 1,85 veces si fuera todo $\varnothing30$', 'Etapa 6'),
 ('R25', 'Fluencia SAE 4140', r'Clase 7, p.~23: 65 kgf/mm$^2=637\MPa$ (LC). Informe de ejes: 655', '637', 'Coeficiente del árbol porta-planetario: 4,4 en lugar de 4,5', 'Etapa 5'),
 ('R26', 'Densidades', r'Clase 7: acero 7,68 y aluminio 2,77 g/cm$^3$', '7,85 y 2,70', r'Masa del gripper <<dens.mgr|2>> en lugar de <<mgr|2>> kg', 'Etapa 7'),
 ('R27', 'Carrera Z', 'Guía 1: 525 mm. Guía 6: 50 mm para elegir el actuador', '50 mm', 'Con 525 mm de carrera el voladizo y el pandeo del eje Z serían inviables en BNS 2525', 'Etapa 6'),
 ('R28', 'Seguridad del eje Z', r'Clase 4, p.~7: 3,0 a 4,5', 'BNS 2525 evaluado', r'El 2525 queda por debajo de 3. El 1616 da <<nM16|2>> y BNS 2020, <<nM20|2>>; con 2525 la masa sube <<difB|2>> kg respecto de 1616', 'Etapas 6 y 7'),
 ('R29', r'$a_z$', r'Clase 4, p.~4: 3 a 5. Memoria del gripper: 10', r'$4\si{m/s^2}$', r'Con 10: $S_g=<<Sreal10|2>>$', 'Etapas 6 y 7'),
 ('R30', 'Resorte 1L51090', 'Catálogo oficial Bordignon, serie 1L', '89 mm y 56,6 N/mm', 'Alojamiento 50 mm, guía 25 mm, deflexión de larga duración 35 por ciento y tolerancia de rigidez de 10 por ciento.', 'Etapa 7'),
 ('R31', 'Peso estimado', 'Guía 1: 25 kg', 'No se usa', r'El brazo y la carga pesan $<<Fz|1>>\Nw$', 'Sin cambios'),
 ('R32', 'Forma de Soderberg', r'Clase 3, p.~11: $\sigma_{a(adm)}$ sin dividir por $K_f$ fuera del corchete', 'Como la cátedra', r'Con la forma habitual: $n_{fat}$ D1 $=<<jnfr_a1|2>>$ en vez de <<jnfkra1|2>>', 'Etapa 3'),
 ('R34', 'Masa de los motores', 'Decisión del grupo', 'Excluida', 'Se incluyen eslabones de 7,885 y 3,1625 kg y se agrega el eje Z con gripper a la carga de 3 kg.', 'Todas'),
 ('R35', 'Velocidad de la correa y del 7204B', 'Cinemática relativa de A2', '52,5 rpm en la salida', 'Usar velocidad relativa para rodamiento y correa, y absoluta para fuerzas centrífugas.', 'Etapas 4 y 5'),
 ('R36', 'Presión y precarga del gripper', 'La presión de 7 bar y la precarga de 640 N son decisiones del grupo', '7 bar; 640 N', r'Con 6 bar de línea la apertura (<<preq|2>> bar) no se logra', 'Etapa 7'),
 ('R37', 'Correcciones hechas en esta revisión', 'Comparación con la versión anterior', 'Valores nuevos', r'Cortes con $F_R$ ($\sigma_{VM}$: 7,18 a <<VMw|2>> MPa); ZAC de la brida; $P_a$ 450 a <<jPa1|0>> kgf; fatiga de tornillos con la fórmula de Clase 3; $M_{t,A2}$ 22,8 a <<T2|1>> N·m; AGMA; NA 6902; BNS 1616 a 2525; roce de la guía del gripper', 'Todas'),
 ('R38', 'Páginas de Clase 6', r'La numeración impresa va una hoja atrás (la hoja 1 del PDF no está numerada)', 'Número de hoja del PDF', 'Si se citan las impresas, restar 1', 'Anexos B y C'),
 ('R33', 'Caso de cálculo', 'Confirmación del grupo', 'Caso A', 'Aplicado a todo el informe.', 'Portada'),
 ('R39', 'Concentración en los agujeros D1', r'Shigley Fig.~A-15-1 (agujero libre): $K_t\approx2{,}4$. Fig.~A-15-12 (cargado por pasador): $4{,}35$, más 35 a 50\,\% por holgura. FEM de Inventor: coincide con A-15-12', 'A-15-12 con 50 por ciento por holgura', r'$n_{ag}$ pasa de 166 a <<nag|0>> (<<nag0|0>> sin holgura). Sigue verificando', 'Etapa 2'),
 ('R40', 'Punto de aplicación de la fuerza horizontal', 'Guía 4, p. 2: la dibuja en el eje del brazo. La versión anterior la aplicaba en D2 en las Etapas 2 y 3 y en el eje del brazo en la 4', 'Eje del brazo en todo el informe, 59 mm sobre D2 (decisión del grupo)', r'$M_{f,D2}=<<MD2|1>>$, cordón $<<Mb|1>>$ y D1 $<<MD1|1>>\Nm$ según la geometría y las cargas vigentes.', 'Etapas 1, 2 y 3, Anexo E'),
 ('R41', 'Precarga de las juntas', 'Shigley p. 420: coeficiente de variación del apriete 0,15. Ec. 8-31: 75 por ciento de la carga de prueba', r'$P_a=<<jPa1|0>>$ kgf, verificada entre 70 y 130 por ciento', r'Con 500 kgf el mínimo era 350, menor que $P_{req}=<<jPr2|0>>$. Ahora $n_{des}$ mínimo es <<jndsn1|2>> (D1) y <<jndsn2|2>> (D2). Limita la rosca de D1 en la placa, <<jnrosx1|2>>', 'Etapa 3, Anexo E'),
]


def tex():
    o = []
    for n, t, d, u, e, r in sorted(A, key=lambda x: int(x[0][1:])):
        o.append(r'\begin{rev}{%s}{%s}\textbf{Qué dicen las fuentes:} %s.\par\textbf{Qué se usó:} %s.\par\textbf{Efecto de cambiarlo:} %s.\par\textbf{Dónde revisar:} %s.\end{rev}' % (n, t, d, u, e, r))
    return '\n'.join(o)
