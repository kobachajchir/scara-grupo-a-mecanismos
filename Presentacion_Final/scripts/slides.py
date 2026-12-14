# Especificación de diapositivas: contenido, ecuaciones (mathtext), resultados, estado, interpretación y notas.
S = []
def add(**k): S.append(k)

add(n=1, kind="cover", title="Diseño y Verificación Mecánica de un Robot SCARA RRPR",
    notes="Presentamos el proceso completo de diseño del manipulador SCARA RRPR de 4 grados de libertad del Grupo A. El recorrido sigue las siete guías del proyecto: parámetros y cargas, anclajes y soldadura, juntas precargadas, rodamientos, transmisiones y motores, actuador Z con rigidez y análisis modal, y finalmente el gripper neumático fail-safe. En cada etapa vamos a mostrar datos, modelo, ecuaciones, resultados y estado real de la verificación, distinguiendo lo que verifica, lo que no verifica y lo que queda pendiente.")

add(n=2, title="Descripción del robot SCARA RRPR", tag="BLOQUE 0 · INTRODUCCIÓN",
    obj="Definir el manipulador y la función de cada articulación antes de calcular.",
    fig="f02_cinematica",
    table=[["Art.", "Tipo", "Función"], ["A1", "R (eje vertical)", "Hombro: gira eslabón 1 · planetario 6:1"],
           ["A2", "R (eje vertical)", "Codo: gira eslabón 2 · correa 2:1"], ["A3", "P (vertical)", "Traslación Z · husillo de bolas"],
           ["A4", "R (eje Z)", "Muñeca: orienta el gripper · guía estriada"]],
    interp="SCARA = Selective Compliance Assembly Robot Arm: rígido en Z, compliante en XY. Con ejes verticales el peso no genera par en A1/A2, pero sí vuelco en la base y flexión en los eslabones.",
    notes="¿Qué diseñamos? Un SCARA RRPR: dos rotaciones planas (A1 hombro y A2 codo), una prismática vertical (A3) y una rotación de muñeca (A4). La ventaja de esta arquitectura es la alta rigidez vertical para pick-and-place. Como los ejes A1, A2 y A4 son verticales, la gravedad no carga los motores rotativos, pero sí genera momento de vuelco y flexión, que verificamos más adelante. Esta descripción condiciona todas las etapas posteriores.")

add(n=3, title="Requisitos generales del Grupo A", tag="BLOQUE 0 · INTRODUCCIÓN",
    obj="Fijar los datos de entrada que gobiernan geometría, masas y cargas dinámicas.",
    fig="f03_workspace",
    table=[["Parámetro", "Valor"], ["Payload", "3.0 kg"], ["Actuador Z + gripper", "2.0 kg → mp = 5.0 kg"],
           ["Alcance R_máx / R_mín", "750 mm / 200 mm"], ["Carrera Z", "525 mm"], ["λ1 / λ2", "16.6 / 11.5 kg/m"],
           ["ω1 / ω2", "290 °/s / 315 °/s"], ["α normal / α_f", "950 °/s² / 2850 °/s² (×3)"], ["a_z vertical", "4.0 m/s²"]],
    interp="El anillo 200–750 mm fija L1 y L2; las velocidades y la desaceleración de emergencia fijan las cargas dinámicas que dimensionan toda la estructura.",
    notes="Esta tabla es el origen de todos los números del proyecto. El alcance mínimo y máximo determinan las longitudes de los eslabones; las densidades lineales dan las masas; las velocidades y desaceleraciones dan pares e inercias. Si cambia algún dato de esta tabla, cambian en cascada todas las verificaciones de las guías siguientes.")

add(n=4, kind="wide", title="Mapa general de cálculos y dependencias", tag="BLOQUE 0 · METODOLOGÍA",
    obj="Mostrar cómo se transfieren las magnitudes entre las siete guías del proyecto.",
    fig="f04_mapa",
    interp="La Guía 1 es el nodo raíz: Mz, Mv, Fh y Fz alimentan anclajes, juntas, rodamientos y planetario. La cinemática alimenta la correa A2 y la rigidez; el gripper usa la masa de la pieza.",
    notes="Este mapa reproduce el diagrama de dependencias del mapa de cálculos, extendido con las etapas 6 y 7. La idea central es la trazabilidad: cada verificación consume resultados de una etapa anterior. Por eso un error en la pose crítica o en la inercia se propaga a bulones, soldadura, juntas y rodamientos. Durante la exposición vamos a indicar en cada diapositiva de dónde vienen los datos y a qué cálculo alimentan.")

add(n=5, kind="wide", title="Metodología de dimensionamiento", tag="BLOQUE 0 · METODOLOGÍA",
    obj="Explicar el ciclo de ingeniería y sus retroalimentaciones reales en este proyecto.",
    fig="f05_metodo",
    interp="El proceso no es lineal: dos verificaciones no se cumplen (fricción en D1/D2 y criterio modal) y obligan a volver al dimensionamiento; la validación CAD-FEM queda pendiente.",
    notes="Seguimos el ciclo requisitos, modelo, cargas, selección, dimensionamiento, verificación, optimización y validación. Lo importante es que el proyecto muestra lazos reales de retorno: la junta precargada no transmite el par de frenado por fricción y las frecuencias naturales estimadas quedan por debajo de 25–30 Hz. Ambas situaciones llevan a propuestas de rediseño que todavía deben confirmarse.")

# ---------------- BLOQUE 1
add(n=6, title="Parámetros iniciales y geometría", tag="BLOQUE 1 · GUÍA 1",
    obj="Identificar los datos que condicionan la geometría del brazo planar RR.",
    fig="f06_geometria",
    eq=[r"$R_{\max}=L_1+L_2$", r"$R_{\min}=|L_1-L_2|$"],
    res=["R_máx = 750 mm · R_mín = 200 mm", "λ1 = 16.6 kg/m · λ2 = 11.5 kg/m", "mp = 5.0 kg · carrera Z = 525 mm",
         "Secciones reportadas: a1 = 150 mm · a2 = 125 mm"],
    status=("REP", "Hipótesis: configuración planar RR"),
    interp="Extendido el brazo alcanza L1 + L2; plegado alcanza |L1 − L2|. Con estas dos condiciones se obtienen las longitudes sin iterar.",
    notes="Planteamos el brazo como un mecanismo planar RR. El alcance máximo se da con el brazo extendido y el mínimo con el brazo plegado. Estas dos ecuaciones son suficientes para despejar L1 y L2. Los valores a1 y a2 se conservan como dimensiones reportadas del borrador. Esto alimenta el dimensionamiento de eslabones de la diapositiva siguiente.")

add(n=7, title="Dimensionamiento de eslabones", tag="BLOQUE 1 · GUÍA 1",
    obj="Obtener longitudes, masas y centro de masa del eslabón 1.",
    fig="f07_eslabones",
    eq=[r"$L_1=\frac{R_{\max}+R_{\min}}{2}\qquad L_2=\frac{R_{\max}-R_{\min}}{2}$", r"$m_i=\lambda_i L_i\qquad d_1=\frac{L_1}{2}$"],
    res=["L1 = 475 mm · L2 = 275 mm", "m1 = 7.885 kg · m2 = 3.1625 kg", "d1 = 237.50 mm", "Control: L1 + L2 = 750 ✓ · L1 − L2 = 200 ✓"],
    status=("VER", "Geometría consistente con el anillo de trabajo"),
    interp="El eslabón 1 es más largo y pesado, pero la inercia total la domina la masa en punta: aligerar actuador Z + gripper es la palanca más eficaz.",
    notes="Despejamos L1 y L2 del sistema de alcances: 475 y 275 mm. Las masas salen de multiplicar la densidad lineal por la longitud, y suponiendo distribución uniforme el centro de masa del eslabón 1 está a la mitad, 237.5 mm. Estos valores pasan a la cinemática, a la dinámica y a la transmisión del eje A2.")

add(n=8, title="Modelo cinemático del manipulador", tag="BLOQUE 1 · GUÍA 1",
    obj="Definir el sistema de coordenadas y la cinemática directa de posición.",
    fig="f08_cinematica_xy",
    eq=[r"$\mathbf{P}_2=L_1(\cos\varphi_1,\ \sin\varphi_1)$", r"$\mathbf{P}=\mathbf{P}_2+L_2(\cos\varphi_2,\ \sin\varphi_2)$"],
    res=["Marco fijo XY con origen en A1", "φ1 y φ2: orientaciones ABSOLUTAS respecto de X", "(convención documentada en la fuente)",
         "Si φ2 fuese relativo → orientación φ1 + φ2"],
    status=("PEND", "Convención angular de A2 a unificar"),
    interp="La convención absoluta reproduce las coordenadas reportadas, pero condiciona la velocidad relativa de A2 usada luego en la transmisión por correa.",
    notes="Colocamos el origen en A1 y medimos ambos ángulos desde el eje X fijo, es decir como orientaciones absolutas; así se reproducen exactamente las coordenadas del borrador. En la notación típica de robots RR el segundo ángulo es relativo, y entonces habría que usar φ1 más φ2. Dejamos explícita esta diferencia porque impacta en la velocidad de la articulación A2 y en el motor A2.")

add(n=9, title="Configuración crítica analizada", tag="BLOQUE 1 · GUÍA 1",
    obj="Calcular posiciones y radios efectivos en la pose de peor caso para la base.",
    fig="f09_pose_critica",
    eq=[r"$\mathbf{CM}_2=\mathbf{P}_2+\frac{L_2}{2}(\cos\varphi_2,\sin\varphi_2)$", r"$d_2=\|\mathbf{CM}_2\|\qquad d_p=\|\mathbf{P}\|$"],
    res=["φ1 = 80° · φ2 = 97.5°", "P2 = (82.48; 467.78) mm", "P = (46.59; 740.43) mm", "d2 = 607.54 mm · dp = 741.90 mm"],
    status=("VER", "Coordenadas reproducidas con la convención absoluta"),
    interp="dp ≈ 0.99·R_máx: la pose casi extendida maximiza los brazos de palanca respecto de A1 y, por lo tanto, inercia, vuelco y par de frenado.",
    notes="Con los ángulos 80 y 97.5 grados calculamos el codo, el centro de masa del eslabón 2 y la punta. Los radios d2 y dp son las distancias a A1 que usaremos en Steiner y en los momentos. Elegimos esta pose porque la punta queda prácticamente en el alcance máximo, que es donde las cargas sobre la base son mayores.")

add(n=10, title="Velocidades angulares y frenado de emergencia", tag="BLOQUE 1 · GUÍA 1",
    obj="Convertir velocidades y definir la desaceleración dimensionante.",
    fig="f10_frenado",
    eq=[r"$\omega_i=\dot\varphi_i\,\frac{\pi}{180}\qquad n_i=\frac{60\,\omega_i}{2\pi}$", r"$\alpha_f=3\,\alpha$"],
    res=["ω1 = 290 °/s = 5.0615 rad/s = 48.33 rpm", "ω2 = 315 °/s = 5.4978 rad/s = 52.50 rpm", "α = 950 °/s² = 16.5806 rad/s²",
         "α_f = 2850 °/s² = 49.7419 rad/s²"],
    status=("VER", "Caso dimensionante: frenado de emergencia ×3"),
    interp="El frenado de emergencia triplica todas las cargas inerciales; por eso las verificaciones de base, juntas y transmisiones se hacen con α_f.",
    notes="Pasamos las velocidades de grados por segundo a radianes por segundo y a rpm, que se usan en motores y rodamientos. La desaceleración de emergencia se adopta como tres veces la normal. Como el par inercial es proporcional a la aceleración angular, este caso es el que dimensiona. El valor de ω2 se conserva como reportado, sujeto a la revisión de convención angular.")

add(n=11, title="Momento de inercia respecto de A1 (Steiner)", tag="BLOQUE 1 · GUÍA 1",
    obj="Sumar la inercia propia de los eslabones trasladada a A1 y la carga en punta.",
    fig="f11_inercia",
    eq=[r"$I_{esl,i}=\frac{m_iL_i^2}{12}+m_i\,d_i^2$", r"$I_{punta}=m_p\,d_p^2\qquad I_{total,1}=\sum I$"],
    res=["I eslabón 1 = 0.5930 kg·m²", "I eslabón 2 = 1.1872 kg·m²", "I punta = 2.7520 kg·m²", "I_total,1 = 4.5323 kg·m²"],
    status=("VER", "Resultado consistente con la pose crítica"),
    interp="La carga en punta aporta ≈ 61 % de la inercia total: por su distancia al eje, cada kilogramo en el extremo pesa mucho más que en el eslabón 1.",
    notes="Aplicamos Steiner: inercia propia de barra delgada respecto de su centro más masa por distancia al cuadrado hasta A1. La carga en punta se trata como masa puntual. El total de 4.53 kilogramo metro cuadrado es el que multiplica a la desaceleración para obtener el par de frenado en la siguiente diapositiva.")

add(n=12, title="Par de frenado y fuerzas inerciales", tag="BLOQUE 1 · GUÍA 1",
    obj="Determinar el par torsor en la base y las fuerzas horizontales de inercia.",
    fig="f12_dcl_inercial",
    eq=[r"$M=I_{total,1}\,\alpha\qquad M_z=I_{total,1}\,\alpha_f$", r"$F_h=\alpha_f(m_1d_1+m_2d_2+m_pd_p)\qquad F_c=m_p\omega_1^2d_p$"],
    res=["M_normal = 75.15 N·m", "Mz = 225.445 N·m = 22 981.17 kgf·mm", "Fh = 373.24 N = 38.05 kgf", "  (93.15 + 95.57 + 184.52 N)", "Fc punta = 95.03 N"],
    status=("PEND", "Modelo simplificado de masa rotante"),
    interp="Mz es la solicitación dominante del proyecto. El modelo trata el conjunto como masa rotante en A1 y suma módulos de Fh: es conservador, pero no reemplaza la dinámica acoplada RR.",
    notes="El par de frenado se obtiene como inercia por desaceleración: 75 N·m en frenado normal y 225 N·m en emergencia. La fuerza horizontal es la suma de las fuerzas tangenciales de cada masa; se suman módulos, lo que es conservador. La fuerza centrípeta de la punta es menor. Aclaramos que es un modelo simplificado que no incluye el acoplamiento entre articulaciones de un robot RR.")

add(n=13, title="Cargas gravitatorias y momento de vuelco", tag="BLOQUE 1 · GUÍA 1",
    obj="Calcular la carga axial y el momento de vuelco que transmite el brazo a la base.",
    fig="f13_vuelco",
    eq=[r"$F_z=g\,(m_1+m_2+m_p)$", r"$M_v=g\,(m_1d_1+m_2d_2+m_pd_p)$"],
    res=["Fz = 157.43 N = 16.05 kgf", "Mv = 73.61 N·m = 7503.52 kgf·mm"],
    status=("VER", "Cargas estáticas de la pose crítica"),
    interp="El peso es moderado, pero al actuar en voladizo genera un momento de vuelco que tracciona una fila de bulones y flexiona la columna.",
    notes="Sumamos los pesos para la carga axial y los pesos por su brazo de palanca para el momento de vuelco. Los brazos son los mismos radios d1, d2 y dp de la pose crítica. El vuelco de 73.6 N·m es menor que el par de frenado, pero define la tracción en bulones, la flexión en la soldadura y la carga externa en las juntas precargadas.")

add(n=14, title="Resultante de solicitaciones en la base", tag="BLOQUE 1 · GUÍA 1",
    obj="Consolidar las cuatro acciones que se transfieren a las guías 2 a 5.",
    fig="f14_base_dcl",
    table=[["Acción", "SI", "Equivalente"], ["Fz axial", "157.43 N", "16.05 kgf"], ["Fh horizontal", "373.24 N", "38.05 kgf"],
           ["Mv vuelco", "73.61 N·m", "7503.52 kgf·mm"], ["Mz torsor", "225.445 N·m", "22 981.17 kgf·mm"]],
    interp="Mz ≈ 3·Mv: el par torsor de frenado gobierna bulones, juntas precargadas y planetario; Mv y Fz gobiernan tracción y flexión.",
    notes="Este es el diagrama de cuerpo libre que entregamos a las etapas siguientes. Conservamos las unidades SI y las equivalencias en kgf y kgf·mm porque la guía de juntas trabaja en esas unidades. A partir de acá cada verificación toma este juego de cargas.")

# ---------------- BLOQUE 2
add(n=15, title="Geometría del anclaje: base, brida y bulones", tag="BLOQUE 2 · GUÍA 2",
    obj="Definir el patrón de 6 bulones M8 y la brida que reciben las cargas de base.",
    fig="f15_patron", img2="base_render",
    res=["Base tipo Epson LS3-B/LS6-B", "6 × M8 clase 10.9 · Sp = 830 MPa", "Agujeros Ø9 · brida SAE 1020 (σf = 210 MPa)",
         "t = 12 mm · Kt = 2.3", "r_máx = 88.46 mm · Σrᵢ² = 39 750 mm²", "n_t = 3 bulones a tracción (hipótesis)"],
    status=("REP", "Patrón dibujado compatible con r_máx y Σrᵢ²"),
    interp="El bulón de esquina, el más alejado del centro, recibe el mayor corte por torsión: es el bulón crítico a verificar.",
    notes="La base sigue la referencia comercial Epson LS3-B/LS6-B con seis bulones M8 clase 10.9. Para el corte por torsión importan la distancia del bulón más alejado y la suma de distancias al cuadrado; el dibujo se armó de forma compatible con esos dos valores. Bajo vuelco, la hipótesis es que una fila de tres bulones toma la tracción.")

add(n=16, title="Distribución de esfuerzos en los bulones", tag="BLOQUE 2 · GUÍA 2",
    obj="Combinar corte por torsión, corte directo y tracción por vuelco en el bulón crítico.",
    fig="f16_fuerzas_bulones",
    eq=[r"$V_{total}=\frac{M_z\,r_{\max}}{\sum r_i^2}+\frac{F_h}{N}$", r"$T=\frac{M_v}{n_t\,L_x}$"],
    res=["V_torsión = 501.70 N", "V_directo = 62.21 N", "V_total = 563.91 N (suma escalar)", "T = 188.74 N"],
    status=("PEND", "L_x no figura explícitamente en la fuente"),
    interp="El corte por torsión es proporcional a la distancia al centro; sumarlo escalarmente con el corte directo es conservador porque supone que ambos se alinean.",
    notes="Primero repartimos Mz como corte proporcional a la distancia: el bulón de esquina toma 501.7 N. El corte directo de Fh se reparte por igual entre seis bulones, 62.2 N. Se suman en forma escalar, conservadora. La tracción por vuelco se calcula con tres bulones y el brazo L_x; ese brazo no figura explícitamente en el mapa, por eso el valor se conserva como reportado.")

add(n=17, title="Verificación resistente del bulón M8 (Von Mises)", tag="BLOQUE 2 · GUÍA 2",
    obj="Obtener tensiones normal y cortante y compararlas con la resistencia de prueba.",
    fig="f17_bulon",
    eq=[r"$\sigma_t=\frac{T}{A_s}\qquad\tau=\frac{V_{total}}{A_s}$", r"$\sigma_{VM}=\sqrt{\sigma_t^2+3\tau^2}\qquad n=\frac{S_p}{\sigma_{VM}}$"],
    res=["As = 36.6 mm²", "σt = 5.16 MPa · τ = 15.41 MPa", "σ_VM = 27.18 MPa", "n = 830 / 27.18 = 30.54"],
    status=("VER", "VERIFICA ANALÍTICAMENTE · n = 30.54"),
    interp="La reserva es muy alta: el M8 10.9 está sobredimensionado para la carga y su elección responde a robustez y rigidez del anclaje.",
    notes="Con la sección resistente de 36.6 mm² obtenemos la tensión normal por tracción y la cortante por corte. Las combinamos con Von Mises, que pondera el corte por raíz de tres. La tensión equivalente de 27 MPa frente a 830 MPa de resistencia de prueba da un factor de 30.5. El bulón verifica con amplio margen.")

add(n=18, title="Verificación del agujero de la brida", tag="BLOQUE 2 · GUÍA 2",
    obj="Verificar sección neta con concentración de tensiones y aplastamiento.",
    fig="f18_agujero",
    eq=[r"$A_{neta}=(w-d)\,t$", r"$\sigma_{\max}=K_t\frac{V_{total}}{A_{neta}}\qquad\sigma_{apl}=\frac{V_{total}}{d\,t}$"],
    res=["A_neta = 372 mm²", "σ_máx = 3.49 MPa (Kt = 2.3)", "σ_apl = 5.22 MPa", "n_agujero = 60.23 (reportado)"],
    status=("VER", "VERIFICA ANALÍTICAMENTE · contraste FEM pendiente"),
    interp="La brida de 12 mm en SAE 1020 trabaja muy por debajo de su límite; el detalle de concentración debería contrastarse con el FEM de la base.",
    notes="En la brida verificamos dos mecanismos: tracción en la sección neta, amplificada por el factor de concentración 2.3, y aplastamiento del agujero contra el bulón. Ambas tensiones son de pocos MPa frente a 210 MPa del SAE 1020. El factor 60 se conserva como reportado; el contraste con simulación queda pendiente.")

add(n=19, title="Geometría de la soldadura columna–base", tag="BLOQUE 2 · GUÍA 2",
    obj="Obtener las propiedades de la sección de garganta del filete anular.",
    fig="f19_soldadura",
    eq=[r"$a=0.707\,h\qquad r_e=r_i+a$", r"$J_x=\frac{J_p}{2}$"],
    res=["Tubo Ø100 mm · filete h = 6 mm", "a = 4.242 mm · r_e = 54.242 mm", "As = 1389.2 mm²", "Jp = 3.78×10⁶ mm⁴ · Jx = Jp/2"],
    status=("REP", "As y Jp reportados en la fuente"),
    interp="La garganta del filete se trata como un anillo delgado: su momento polar resiste el par Mz y su momento axial resiste el vuelco Mv.",
    notes="La columna tubular de 100 mm se suelda a la base con un filete perimetral de 6 mm. La garganta efectiva es 0.707 por el cateto. Tratamos la soldadura como un anillo con radio exterior 54.24 mm; el área y el momento polar se conservan como reportados, y el momento axial es la mitad del polar por simetría.")

add(n=20, title="Tensiones y verificación de la soldadura", tag="BLOQUE 2 · GUÍA 2",
    obj="Combinar corte por torsión y fuerza horizontal con tensión normal por flexión y axial.",
    fig="f20_soldadura_vm",
    eq=[r"$\tau=\frac{M_z r_e}{J_p}+\frac{F_h}{A_s}\qquad\sigma=\frac{M_v r_e}{J_x}+\frac{F_z}{A_s}$", r"$\sigma'=\sqrt{\sigma^2+3\tau^2}\qquad n=\frac{\sigma_f}{\sigma'}$"],
    res=["τ = 3.235 + 0.269 = 3.504 MPa", "σ = 2.112 + 0.113 = 2.226 MPa", "σ' = 6.464 MPa", "n_ZAC = 210/6.464 = 32.49", "n_aporte = 400/6.464 = 61.88 (E7018)"],
    status=("VER", "VERIFICA ANALÍTICAMENTE · gobierna la ZAC"),
    interp="La zona afectada por el calor del SAE 1020 es la más débil; aun así la reserva supera 30. La evaluación real depende además de dirección de tensiones, norma y calidad de ejecución.",
    notes="El par torsor y la fuerza horizontal generan corte en la garganta; el vuelco y la carga axial generan tensión normal. Las combinamos con Von Mises y comparamos con el material base, que gobierna, y con el material de aporte E7018. Ambos factores son altos. Señalamos que la verificación de soldaduras real también depende del criterio normativo y de la ejecución.")

# ---------------- BLOQUE 3
add(n=21, title="Configuración de las juntas precargadas D1 y D2", tag="BLOQUE 3 · GUÍA 3",
    obj="Presentar geometría, materiales y condiciones de servicio de las dos juntas.",
    fig="f21_juntas",
    table=[["", "D1", "D2"], ["Tornillo", "ISO 8765 · 12.9", "DIN 912 · 8.8"], ["Longitud de agarre L", "40 mm", "30 mm"],
           ["Común", "6 × M10×1.5 laminados", "R_bc = 75 mm"], ["Placas · μ", "SAE 1045", "μ = 0.15"],
           ["Servicio", "100 °C · 99.9 %", "x = 0.3 · Kf = 3"]],
    interp="Las dos juntas comparten carga y geometría; difieren en clase del tornillo y longitud de agarre, lo que cambia la relación de rigideces y la reserva resistente.",
    notes="Analizamos dos juntas bridadas con seis tornillos M10 en un círculo de 75 mm. D1 usa tornillos 12.9 con 40 mm de agarre; D2 usa 8.8 con 30 mm. Las condiciones de servicio, temperatura de 100 grados y confiabilidad 99.9 por ciento, afectan la resistencia a fatiga. El coeficiente de fricción 0.15 será clave para la transmisión de par.")

add(n=22, title="Carga externa por tornillo y rigidez de la junta", tag="BLOQUE 3 · GUÍA 3",
    obj="Calcular la carga externa W y la relación de rigideces tornillo/placas.",
    fig="f22_rigidez_junta",
    eq=[r"$W=\frac{2M_v}{N\,R_{bc}}$", r"$K_T=\frac{A_tE}{L}\qquad K_P=\frac{K_{cono}}{2}\qquad r=\frac{K_T}{K_P}$"],
    res=["W = 33.349 kgf por tornillo", "r_D1 = 0.1714 (L = 40 mm)", "r_D2 = 0.2067 (L = 30 mm)"],
    status=("REP", "K_cono no detallado en el mapa"),
    interp="Con r pequeño el tornillo absorbe sólo r/(1+r) de la carga externa (≈ 14.6 % en D1 y 17.1 % en D2); el resto descomprime las placas.",
    notes="La carga externa por tornillo surge de repartir el momento de vuelco en el círculo de bulones. Luego modelamos tornillo y placas como resortes: la rigidez del tornillo es área por módulo sobre longitud y la de placas se obtiene con el cono de compresión. La relación r define qué fracción de la carga externa llega al tornillo. D2, más corta, tiene un tornillo relativamente más rígido.")

add(n=23, title="Precarga y par de apriete", tag="BLOQUE 3 · GUÍA 3",
    obj="Determinar la precarga que evita la separación y el par de apriete necesario.",
    fig="f23_rotscher",
    eq=[r"$P_i=W\left(x+\frac{1}{1+r}\right)$", r"$P_T=P_i+W\frac{r}{1+r}\qquad M_{t(T)}=M_{t(AP)}+M_{t(C)}$"],
    table=[["", "Pi [kgf]", "P_T [kgf]", "Mt [kgf·mm]"], ["D1", "38.475", "43.354", "79.45"], ["D2", "37.641", "43.354", "77.73"]],
    status=("VER", "Sin separación con reserva x = 0.3"),
    interp="La precarga se elige para que, aplicada W, quede una compresión remanente; ambas juntas llegan a la misma fuerza total en el tornillo.",
    notes="En el diagrama de Rötscher la recta del tornillo y la de las placas se cruzan en la precarga. Al aplicar W, el tornillo se carga un poco más y las placas se descomprimen. Con la reserva x de 0.3 calculamos la precarga y la fuerza total en el tornillo, 43.35 kgf en ambos casos. El par de apriete suma el par en la rosca y en la cabeza.")

add(n=24, title="Verificación estática y a fatiga de los tornillos", tag="BLOQUE 3 · GUÍA 3",
    obj="Verificar la resistencia del tornillo bajo carga media y alternante.",
    fig="f24_juntas_fs",
    eq=[r"$\sigma_a=\frac{W_T}{2A_t}\qquad\sigma_m=\frac{P_i+W_T/2}{A_t}$", r"$n_{est}=\frac{S_pA_t}{P_T}\qquad n_{fat}=\left(\frac{\sigma_m}{\sigma_f}+\frac{K_f\sigma_a}{\sigma_e}\right)^{-1}$"],
    res=["D1 (12.9): n_est = 132.31 · n_fat = 91.63", "D2 (8.8): n_est = 79.07 · n_fat = 55.27", "Kf = 3 · 100 °C · confiabilidad 99.9 %"],
    status=("VER", "VERIFICA resistencia · definiciones σf, σe a revisar"),
    interp="Los tornillos trabajan a una fracción mínima de su capacidad. Pero resistencia no es lo mismo que función: falta verificar si la junta transmite el par.",
    notes="La carga alternante es la mitad del incremento que recibe el tornillo, y la media incluye la precarga. Con estos valores la seguridad estática y a fatiga es muy alta en ambas juntas. Mantenemos la fórmula de fatiga tal como fue adoptada, con la observación de que deben revisarse las definiciones de los límites usados. Ahora viene el punto crítico: la fricción.")

add(n=25, title="Transmisión de par por fricción entre bridas", tag="BLOQUE 3 · GUÍA 3",
    obj="Comparar el par que la precarga puede transmitir por fricción con el par de frenado.",
    fig="f25_friccion",
    eq=[r"$M_{r(i)}=P_i\,\mu\,N\,R_{bc}$", r"$M_{r(i)}\approx 2597 < M_z\approx 22\,981\ \mathrm{kgf\,mm}$"],
    res=["Mr ≈ 2597 kgf·mm (μ = 0.15, N = 6, R_bc = 75)", "Mz = 22 981.17 kgf·mm", "Capacidad ≈ 11.3 % de la demanda", "Tornillos a < 1.5 % de su carga de prueba"],
    status=("NO", "NO VERIFICA frente al deslizamiento"),
    interp="La función real de la precarga es generar fricción. Con la precarga teórica la junta desliza: hay que aumentar la precarga o rediseñar la unión y volver a verificar todo el conjunto (propuesta, no verificada).",
    notes="Esta es la diapositiva más importante del bloque. La junta transmite el par por fricción entre bridas: la capacidad es precarga por coeficiente de fricción por número de tornillos por radio. Da unos 2600 kgf·mm contra casi 23 000 de demanda: sólo el 11 por ciento. Los factores de seguridad altos de la diapositiva anterior no resuelven esto. Como los tornillos trabajan a menos del 1.5 por ciento de su carga de prueba, el borrador propone aumentar la precarga, pero esa verificación todavía no está hecha.")

# ---------------- BLOQUE 4
add(n=26, title="Montaje en «O» del eje A1 y reacciones", tag="BLOQUE 4 · GUÍA 4",
    obj="Obtener las reacciones radiales en los dos apoyos del eje A1.",
    fig="f26_eje_A1",
    eq=[r"$R_1=\frac{F_r(L_v+L_s)+M_f}{L_s}$", r"$R_2=R_1-F_r$"],
    res=["Fr = Fh = 373.24 N · Ka = Fz · Mf = Mv", "Lv = 60 mm · Ls = 40 mm", "R1 = 2773.34 N", "R2 = 2400.10 N", "n = 48.33 rpm · objetivo L10h ≥ 20 000 h"],
    status=("VER", "Equilibrio de fuerzas y momentos"),
    interp="Con voladizo mayor que la separación entre apoyos, la carga radial se amplifica ≈ 7.4 veces: las reacciones, no la carga externa, dimensionan los rodamientos.",
    notes="Modelamos el eje A1 como viga con dos apoyos y voladizo. Tomamos momentos respecto del apoyo B para obtener R1, y por suma de fuerzas R2. El momento de vuelco se suma como momento externo. El resultado muestra que la separación corta entre apoyos multiplica la carga: por eso conviene el montaje en O, que aumenta la distancia efectiva entre centros de presión.")

add(n=27, title="Alternativa 1 · Rodamientos de rodillos cónicos FAG 32007X", tag="BLOQUE 4 · GUÍA 4",
    obj="Determinar carga axial inducida, carga equivalente, vida y seguridad estática.",
    fig="f27_conico",
    eq=[r"$F_{a(A)}=\frac{0.5F_{rB}}{Y_B}+K_a$", r"$L_{10h}=\frac{10^6}{60\,n}\left(\frac{C}{P}\right)^k$"],
    res=["Sin precarga", "Fa(A) = 1066.55 N", "Fa/Fr = 0.385 ≤ e → P = Fr = 2.773 kN", "L10h = 4 160 089 h", "FS_est = C0/P0 = 21.09"],
    status=("VER", "VERIFICA bajo el modelo adoptado"),
    interp="La geometría cónica induce carga axial, pero la capacidad de rodillos es muy alta: la vida supera holgadamente el objetivo. Y, e, C y C0 se toman del catálogo citado en la fuente.",
    notes="En los cónicos la carga radial induce una componente axial por la geometría del contacto. Con la condición de cargas de la fuente, el rodamiento A toma 1066 N axiales. Como la relación axial/radial es menor que e, la carga equivalente es la radial. La vida nominal resulta de millones de horas y la seguridad estática de 21: verifica con mucha reserva.")

add(n=28, title="Alternativa 2 · Contacto angular FAG 7204B.TVP con precarga", tag="BLOQUE 4 · GUÍA 4",
    obj="Verificar que la precarga mantiene el contacto y calcular vida y seguridad.",
    fig="f28_angular",
    eq=[r"$W_s=2\sqrt{2}\,P_i > K_a$", r"$\delta_i=\frac{2\sqrt{2}\,P_i}{K_C}$"],
    res=["α = 40° · Pi = 110 N (Pi_mín = 88.45 N)", "Ws = 311.13 N > Ka = 157.43 N", "δi = 10.37 µm · Fa(A) = 201.09 N", "P = 2.773 kN", "L10h = 38 896.29 h · FS_est = 2.76"],
    status=("VER", "VERIFICA · L10h > 20 000 h"),
    interp="La precarga elimina juego y rigidiza el eje; su vida es menor que la del cónico pero cumple el objetivo con margen ≈ 1.9.",
    notes="Con contacto angular de 40 grados aplicamos una precarga de 110 N, mayor que la mínima de 88 N. La carga de separación de 311 N supera la axial externa, así que los rodamientos no se descargan. La deformación inicial es de 10 micrones. La vida de casi 39 000 horas supera las 20 000 requeridas y la seguridad estática es 2.76.")

add(n=29, title="Comparación de alternativas y rodamiento del solar FAG 6206", tag="BLOQUE 4 · GUÍA 4",
    obj="Comparar soluciones del eje A1 y revisar la hipótesis de carga del 6206.",
    fig="f29_rodamientos",
    table=[["", "32007X", "7204B.TVP"], ["Tipo", "Rodillos cónicos", "Contacto angular 40°"], ["Precarga", "No", "110 N"],
           ["L10h [h]", "4 160 089", "38 896.29"], ["FS_est", "21.09", "2.76"]],
    res=["6206 (solar): dentado recto → Fa = 0", "3 planetas a 120° → ΣFr = 0 idealizado", "P → 0 kN: hipótesis reportada"],
    status=("PEND", "6206: el equilibrio global no prueba P = 0"),
    interp="Ambas soluciones cumplen la vida objetivo. Para el 6206, la simetría ideal cancela fuerzas en conjunto, pero desalineaciones, errores de engrane o reparto desigual pueden cargarlo: debe verificarse.",
    notes="Las dos alternativas del eje A1 cumplen; el cónico con enorme reserva, el angular con precarga y mayor rigidez. Para el rodamiento del solar la fuente supone que las tres fuerzas radiales de los planetas se cancelan y entonces la carga tiende a cero. Señalamos que eso no se deduce sólo del equilibrio global: un rodamiento particular puede tener carga por desalineación o reparto desigual, así que queda pendiente de revisión.")

# ---------------- BLOQUE 5
add(n=30, title="Configuración del tren planetario del eje A1", tag="BLOQUE 5 · GUÍA 5",
    obj="Definir número de dientes, módulo y condición de coaxialidad.",
    fig="f30_planetario", img2="planetario_render",
    eq=[r"$Z_s=\frac{Z_c}{K}\qquad Z_p=\frac{Z_c-Z_s}{2}$", r"$Z_s+2Z_p=Z_c\ \ (13+52=65)$"],
    res=["Zc = 65 · K = 5 → Zs = 13 · Zp = 26", "m = 2 mm · e = 28 mm · Np = 3", "Ø primitivos: 26 / 52 / 130 mm"],
    status=("VER", "Coaxialidad verificada"),
    interp="Corona fija, solar de entrada y portaplanetas de salida. La coaxialidad asegura que solar, planetas y corona engranen en un mismo eje.",
    notes="Partimos de la corona de 65 dientes y la relación de diseño 5 para el solar, que da 13 dientes; los planetas salen de la condición de coaxialidad, 26 dientes. Con módulo 2 los diámetros primitivos son 26, 52 y 130 mm. El modelo 3D con perfil de evolvente se generó en Autodesk Inventor; el render muestra el planetario en corte.")

add(n=31, title="Relación de transmisión y torques del planetario", tag="BLOQUE 5 · GUÍA 5",
    obj="Calcular la reducción, el intereje y el reparto de pares.",
    fig="f31_flujo_planetario",
    eq=[r"$i_t=\frac{\omega_{porta}}{\omega_{solar}}=\frac{Z_s}{Z_s+Z_c}=\frac{1}{6}$", r"$I=\frac{d_s+d_p}{2}\qquad M_{solar}=i_t\,M_{porta}$"],
    res=["i_t = 1/6 → reducción 6:1", "I = 39.0 mm", "M_porta = Mz = 225.45 N·m", "M_solar = 37.57 N·m", "M_corona = 187.87 N·m"],
    status=("VER", "Balance de pares consistente (sin pérdidas)"),
    interp="La corona fija toma la mayor parte del par como reacción; el motor sólo debe aportar un sexto del par de salida.",
    notes="Con corona fija, entrada por el solar y salida por el portaplanetas, la relación es Zs sobre Zs más Zc: un sexto. El portaplanetas debe entregar el par de frenado Mz. Despreciando pérdidas, el solar recibe un sexto y la corona reacciona con el resto; la suma cierra el balance. Estos pares pasan al cálculo de fuerzas en dientes y pernos.")

add(n=32, title="Fuerzas en planetas y pernos", tag="BLOQUE 5 · GUÍA 5",
    obj="Determinar fuerzas de engrane y carga sobre el perno de cada planeta.",
    fig="f32_planeta_dcl",
    eq=[r"$f_1=\frac{M_{solar}}{3\,R_{prim,s}}$", r"$f_3=2\,f_1$"],
    res=["f1 = 963.44 N (tangencial)", "Fr1 = 350.66 N (radial, reportada)", "f3 = 1926.88 N sobre el perno", "Apoyo: rodamientos INA NA 6902"],
    status=("REP", "Ángulo de presión no detallado en el mapa"),
    interp="Cada planeta recibe f1 del solar y f1 de la corona en el mismo sentido: el perno soporta el doble y lo transmite al portaplanetas.",
    notes="Repartimos el par del solar entre tres planetas sobre su radio primitivo: 963 N tangenciales. En un planeta en equilibrio, las fuerzas del solar y de la corona son iguales y del mismo sentido, por lo que el perno recibe el doble, 1927 N. La componente radial se conserva como reportada. Los rodamientos de agujas INA NA 6902 soportan esa carga en cada planeta.")

add(n=33, title="Requerimiento ideal del motor A1", tag="BLOQUE 5 · GUÍA 5",
    obj="Trasladar par y velocidad al eje del motor y obtener la potencia pico.",
    fig="f33_motorA1",
    eq=[r"$M_{mot}=M_{solar}\qquad\omega_{mot}=\frac{\omega_1}{i_t}$", r"$P_{mot}=M_{mot}\,\omega_{mot}$"],
    res=["M_motor = 37.57 N·m", "ω_motor = 30.37 rad/s ≈ 290 rpm", "P_motor = 1141.08 W (pico)", "Ejes SAE 4140 · chavetas ISO 2491 A"],
    status=("PEND", "Ideal: sin eficiencia, ciclo de trabajo ni térmica"),
    interp="Es el punto de operación mecánico ideal en frenado de emergencia. No constituye la selección comercial del motor.",
    notes="El motor ve el par del solar y gira seis veces más rápido que A1: 290 rpm. La potencia pico ideal resulta de 1141 W. Aclaramos que es un valor sin pérdidas; para seleccionar el motor real hay que incorporar rendimiento del planetario, ciclo de trabajo, margen de sobrecarga y comportamiento térmico.")

add(n=34, title="Geometría de la transmisión por correa del eje A2", tag="BLOQUE 5 · GUÍA 5",
    obj="Definir correa, poleas y relación de transmisión del codo.",
    fig="f34_correa",
    eq=[r"$i=\frac{Z_m}{Z_e}=\frac{15}{30}=0.50$", r"$D_{prim}=\frac{Z\,p}{\pi}$"],
    res=["Correa síncrona Paso L · p = 9.525 mm", "Ancho B = 25.4 mm", "Motriz Zm = 15 · Ø45.48 mm", "Conducida Ze = 30 · Ø90.96 mm", "Relación 2:1 · validación CAD en Inventor"],
    status=("VER", "Geometría de poleas consistente"),
    interp="La correa dentada transmite sin deslizamiento y permite alejar el motor del codo; la reducción 2:1 duplica el par disponible.",
    notes="Para el codo usamos una correa síncrona de paso L. La polea motriz de 15 dientes y la conducida de 30 dan relación 2 a 1. Los diámetros primitivos salen de dientes por paso sobre pi. La geometría se validó en Autodesk Inventor. Esta correa luego aparece como la principal fuente de flexibilidad del brazo.")

add(n=35, title="Inercia y fuerzas en el eje A2", tag="BLOQUE 5 · GUÍA 5",
    obj="Calcular el par de frenado en el codo y la fuerza en la correa.",
    fig="f35_A2",
    eq=[r"$I_{A2}=\frac{1}{3}m_2L_2^2+m_pL_2^2$", r"$M_{A2}=I_{A2}\,\alpha_f\qquad F_t=\frac{M_{A2}}{R_{prim}}\qquad V_t=\omega_2R_{prim}$"],
    res=["I_A2 = 0.0797 + 0.3781 = 0.4578 kg·m²", "M_A2 = 22.774 N·m", "Ft = 500.77 N = 51.05 kgf", "Vt = 0.250 m/s · n_A2 = 52.50 rpm"],
    status=("PEND", "ω2 debe ser velocidad relativa de A2"),
    interp="La punta aporta ≈ 83 % de la inercia del codo. La fuerza útil de 500 N en la correa define su tensión y su deformación.",
    notes="Respecto del codo, el eslabón 2 se trata como barra que gira por un extremo, un tercio de m L cuadrado, más la masa de punta. Con la desaceleración de emergencia el par es 22.8 N·m, y dividido por el radio de la polea conducida da 500 N en la correa. La velocidad tangencial es baja. Queda pendiente confirmar que ω2 sea la velocidad relativa de la articulación.")

add(n=36, title="Requerimiento ideal del motor A2", tag="BLOQUE 5 · GUÍA 5",
    obj="Reducir par y velocidad al motor del codo y obtener su potencia.",
    fig="f36_motorA2",
    eq=[r"$M_{mot,A2}=M_{A2}\,i\qquad n_{mot}=\frac{n_{A2}}{i}$", r"$P_{mot,A2}=M_{A2}\,\omega_2$"],
    res=["M_motor = 11.39 N·m", "n_motor = 105 rpm", "P_motor = 125.21 W", "Condicional: si φ absolutos, ω_rel = ω2 − ω1 = 0.4363 rad/s ≈ 4.17 rpm"],
    status=("PEND", "Convención angular A2 · pérdidas de correa"),
    interp="Con la convención absoluta de la cinemática, la velocidad relativa del codo sería mucho menor que 52.5 rpm: debe definirse una sola convención antes de seleccionar el motor.",
    notes="El par del motor es la mitad del par del codo, y su velocidad el doble: 11.4 N·m y 105 rpm, con potencia de 125 W. Señalamos una inconsistencia del modelo: si los ángulos de la cinemática son absolutos, la velocidad relativa del codo sería ω2 menos ω1, unos 4 rpm. Es una ilustración condicional, no un recálculo; la convención debe resolverse antes de cerrar la selección.")

add(n=37, title="Comparación de las motorizaciones A1 y A2", tag="BLOQUE 5 · GUÍA 5",
    obj="Comparar transmisiones, pares, velocidades y potencias ideales.",
    fig="f37_motores",
    table=[["", "A1", "A2"], ["Transmisión", "Planetario", "Correa Paso L"], ["Reducción", "6:1", "2:1"],
           ["Par motor", "37.57 N·m", "11.39 N·m"], ["Velocidad motor", "290 rpm", "105 rpm"], ["Potencia ideal", "1141.08 W", "125.21 W"]],
    status=("PEND", "Faltan η, ciclo de trabajo y térmica"),
    interp="A1 mueve todo el brazo y requiere casi 10 veces la potencia de A2. Ambos valores son ideales y no constituyen todavía una selección comercial.",
    notes="El motor A1 domina la demanda porque acelera y frena todo el brazo con la carga; A2 sólo mueve el eslabón 2 y la punta. Las relaciones de reducción se eligieron para llevar las velocidades a rangos de servomotor. Insistimos en que los valores son de modelo ideal, sin pérdidas ni ciclo térmico.")

# ---------------- BLOQUE 6
add(n=38, title="Selección del actuador Z · Tipo C BSSP Overlap", tag="BLOQUE 6 · GUÍA 6",
    obj="Justificar la solución que combina traslación vertical y rotación de muñeca.",
    fig="f38_actuadorZ",
    res=["Husillo de bolas + guía estriada superpuestos", "Motores A3/A4 dentro del eslabón 2", "Transmisión por correa · servomotores comerciales",
         "Vástago hueco: alimentación neumática interna", "Carrera Z general = 525 mm · carrera de trabajo z = 50 mm"],
    status=("PEND", "Carreras 525 / 50 mm sin unificar"),
    interp="Ubicar los motores en el eslabón 2 reduce la masa móvil en la punta, que es la que más pesa en la inercia. El vástago hueco lleva el aire al gripper sin mangueras externas.",
    notes="Elegimos el actuador tipo C, un husillo de bolas con guía estriada superpuestos, que en un solo vástago permite subir y bajar y además girar. Los motores quedan en el eslabón 2, no en la punta, lo que reduce inercia. El vástago hueco permite llevar la neumática del gripper por dentro. Conservamos la distinción entre la carrera general de 525 mm de los requisitos y la carrera de trabajo de 50 mm usada en la selección.")

add(n=39, title="Desacoplamiento de movimientos A3 / A4", tag="BLOQUE 6 · GUÍA 6",
    obj="Explicar cómo dos motores generan traslación y rotación independientes.",
    fig="f39_desacople",
    res=["Camino A3: motor → correa → tuerca del husillo", "Camino A4: motor → correa → tuerca estriada",
         "Sólo husillo → traslación Z", "Ambas sincronizadas → rotación sin avance"],
    status=("VER", "Principio de funcionamiento"),
    interp="Las dos tuercas trabajan sobre el mismo vástago: la combinación de sus giros define si el vástago sube, gira o hace ambas cosas.",
    notes="El vástago tiene rosca de husillo y estrías. Si gira sólo la tuerca del husillo, el vástago sube o baja sin girar porque la estría lo retiene. Si giran ambas tuercas a la misma velocidad, el vástago gira sin avanzar. Combinando velocidades se obtiene cualquier movimiento helicoidal. Así se desacoplan A3 y A4 con motores fijos al eslabón.")

add(n=40, title="Modelo de rigidez del manipulador", tag="BLOQUE 6 · GUÍA 6",
    obj="Definir la configuración, cargas y fuentes de deformación evaluadas.",
    fig="f40_rigidez",
    res=["θ2 = 0° (extendido) · R_máx = 750 mm", "Árboles SAE 4140 · eslabones de aluminio", "a_z = 4.0 m/s² · frenado α_f",
         "Puntos de evaluación: c (codo) y g (punta)", "Fuentes: torsión A1 y A2, correa, flexión de eslabones"],
    status=("REP", "El mapa termina en 6.1: resultados del borrador"),
    interp="La configuración extendida maximiza los brazos de palanca, por lo que es el peor caso para la deformación en la punta.",
    notes="Para rigidez evaluamos el brazo extendido, que es el caso de mayor voladizo. Cargamos con peso más aceleración vertical y con el frenado de emergencia. Medimos desplazamientos en el codo y en la punta, sumando las contribuciones de los árboles, la correa y los eslabones. A partir de acá los resultados provienen del borrador, porque el mapa de cálculos se interrumpe en la etapa 6.1.")

add(n=41, title="Giros por torsión de árboles y correa", tag="BLOQUE 6 · GUÍA 6",
    obj="Cuantificar el giro angular acumulado en A1 y A2.",
    fig="f41_torsion",
    eq=[r"$\theta_1=\frac{T_1L_{A1}}{G\,J_{A1}}$", r"$\theta_{2,arbol}=\frac{T_2}{G}\sum_i\frac{l_i}{J_i}$"],
    res=["θ1 = 0.1659°", "θ2 árbol = 0.0563°", "θ2 correa = 0.4968° (reportado)", "θ2 total = 0.5531°"],
    status=("REP", "θ2 correa sin derivación documentada"),
    interp="La correa gira casi 9 veces más que el árbol A2: la transmisión flexible domina el giro del codo.",
    notes="El giro por torsión de un árbol es par por longitud sobre módulo de corte por momento polar; para un árbol escalonado se suman tramos. El árbol A1 gira 0.17 grados y el A2 sólo 0.06. La correa, en cambio, aporta 0.5 grados; este valor se conserva como reportado porque su desarrollo no figura en el mapa.")

add(n=42, title="Flechas en el codo y en la punta", tag="BLOQUE 6 · GUÍA 6",
    obj="Presentar los desplazamientos vertical, plano y total en c y g.",
    fig="f42_flechas",
    table=[["Punto", "δZ [mm]", "δXY [mm]", "δ total [mm]"], ["c (codo)", "0.5414", "1.3922", "1.4938"], ["g (punta)", "1.0257", "4.8623", "4.9693"]],
    status=("REP", "Resultados del borrador"),
    interp="En la punta el desplazamiento en el plano es ≈ 5 veces el vertical: el brazo es más flexible en XY, coherente con la arquitectura SCARA y los giros acumulados.",
    notes="Los giros angulares en A1 y A2 se convierten en desplazamientos multiplicados por el brazo de palanca, por eso crecen hacia la punta. En la punta el desplazamiento total es casi 5 mm, dominado por el plano XY. El desplazamiento vertical es del orden de 1 mm. Esto anticipa que la rigidez torsional es el punto débil del diseño.")

add(n=43, title="Diagnóstico de flexibilidad", tag="BLOQUE 6 · GUÍA 6",
    obj="Identificar qué componentes dominan la deformación en XY.",
    fig="f43_diagnostico",
    res=["Correa A2 = 49.0 %", "Árbol A1 = 44.6 %", "Correa + árbol A1 = 93.6 %", "Eslabones (XY) = 0.75 %", "Resto no desglosado en las fuentes"],
    status=("REP", "Porcentajes reportados"),
    interp="Los eslabones casi no influyen: rigidizarlos no mejoraría la precisión. Hay que actuar sobre la correa y el árbol A1.",
    notes="El diagnóstico muestra que la correa y el árbol A1 explican el 93.6 por ciento de la deformación plana; los eslabones de aluminio menos del 1 por ciento. Esta es la información clave para optimizar: no tiene sentido agregar material a los eslabones, sino cambiar la correa y engrosar el árbol.")

add(n=44, title="Propuestas de optimización de rigidez", tag="BLOQUE 6 · GUÍA 6",
    obj="Comparar las dos intervenciones propuestas sobre los componentes críticos.",
    fig="f44_optim",
    res=["Opt. 1: correa HTD 5M / GT2-5M", "alma de acero/Kevlar · objetivo θ2 correa < 0.18°", "Opt. 2: árbol A1 Ø35 → Ø45 mm",
         "Rigidez torsional ×2.73 (consistente con J ∝ d⁴)"],
    status=("OPT", "OPTIMIZACIÓN PROPUESTA · desempeño a confirmar"),
    interp="Ambas intervenciones atacan el 93.6 % de la flexibilidad. Su efecto final debe confirmarse con el recálculo y el análisis modal.",
    notes="La primera propuesta reemplaza la correa paso L por un perfil HTD o GT2 de 5 mm con alma de acero o Kevlar, buscando bajar el giro de la correa por debajo de 0.18 grados. La segunda engrosa el árbol A1 de 35 a 45 mm; como la rigidez torsional crece con la cuarta potencia del diámetro, se multiplica por 2.73. Son propuestas: su desempeño todavía debe confirmarse.")

add(n=45, title="Frecuencias naturales estimadas", tag="BLOQUE 6 · GUÍA 6",
    obj="Comparar las frecuencias del diseño con el criterio modal de la cátedra.",
    fig="f45_modal",
    res=["Criterio: f_n,1 ≥ 25–30 Hz (Rayleigh-Ritz)", "f_n,Z = 17.53 Hz → no cumple", "f_n,Z estructural pura = 28.4 Hz", "f_n,XY = 20.86 Hz → no cumple",
         "f_n,XY con A1 Ø45 = 34.47 Hz (propuesta)"],
    status=("NO", "Diseño inicial NO cumple el criterio modal"),
    interp="Las frecuencias bajas implican riesgo de resonancia con la dinámica del servo. La mejora del árbol A1 llevaría XY sobre la banda, pendiente de validar en Inventor Modal Analysis.",
    notes="Estimamos las frecuencias con Rayleigh-Ritz. En el diseño inicial, tanto el modo vertical como el plano quedan por debajo de 25 Hz. La estructura pura en Z daría 28 Hz, lo que indica que la flexibilidad está en las transmisiones. Con el árbol A1 de 45 mm el modo XY subiría a 34.5 Hz. Ninguno de estos valores reemplaza la validación modal por elementos finitos.")

add(n=46, kind="wide", title="Metodología de validación CAD-FEM (ítems F y G)", tag="BLOQUE 6 · GUÍA 6",
    obj="Definir el procedimiento de contraste estructural y modal pendiente.",
    fig="f46_fem",
    res=["Herramientas: Autodesk Inventor Stress Analysis y Modal Analysis", "Cargas de entrada: Mz, Mv, Fh, Fz y a_z de la Guía 1",
         "Salida esperada: tensiones, desplazamientos y modos para contrastar con el modelo analítico"],
    status=("FEM", "PENDIENTE CAD-FEM · sin resultados todavía"),
    interp="La validación numérica es el paso que cierra el ciclo de diseño: confirma concentraciones de tensión, rigidez global y frecuencias propias.",
    notes="Planteamos los ocho pasos: preparar el CAD, asignar materiales, definir condiciones de borde en la base, aplicar las cargas de la Guía 1, mallar, resolver el caso estático y el modal, y contrastar con los valores analíticos. No presentamos resultados porque la simulación todavía no se realizó; es la principal validación pendiente.")

# ---------------- BLOQUE 7
add(n=47, title="Pieza a manipular y requisitos de agarre", tag="BLOQUE 7 · GUÍA 7",
    obj="Determinar las dimensiones de la pieza y la zona de agarre.",
    fig="f47_pieza", img2="gripper_render",
    eq=[r"$h=\frac{4\,m}{\rho\,\pi\,D^2}$"],
    res=["Cilindro de acero · m = 3.0 kg", "Ø87.5 mm · ρ = 7.83 g/cm³", "h = 63.72 mm", "Zona de agarre: h/3 = 21.24 mm"],
    status=("VER", "Geometría coherente con m, ρ y D"),
    interp="La pieza es compacta y pesada: el gripper debe garantizar sujeción aun ante pérdida de presión, porque su caída sería peligrosa.",
    notes="La pieza es un cilindro de acero de 3 kg y 87.5 mm de diámetro. Con la densidad despejamos la altura, 63.7 mm, y la zona de agarre se fija a un tercio de la altura. El render muestra el gripper sujetando la pieza del Grupo A. El requisito funcional central es la sujeción segura ante fallas.")

add(n=48, title="Mecanismo de sujeción fail-safe", tag="BLOQUE 7 · GUÍA 7",
    obj="Explicar cómo el mecanismo mantiene la pieza sin presión de aire.",
    fig="f48_failsafe", img2="gripper_cortes",
    res=["Mordazas pivotantes + cono de enclavamiento", "β = 10°–12°", "Resorte helicoidal ASTM A228", "F_resorte ≈ 320–380 N", "Diseño en Autodesk Inventor"],
    status=("VER", "Normalmente cerrado: falla segura"),
    interp="Sin presión el resorte empuja el cono y bloquea las mordazas; el ángulo pequeño del cono multiplica la fuerza de cierre y evita que la pieza abra las mordazas.",
    notes="El gripper es normalmente cerrado. El resorte empuja un cono de 10 a 12 grados entre las mordazas pivotantes; por ser un ángulo pequeño, el cono actúa como cuña y multiplica la fuerza de cierre. Para abrir hay que aplicar presión al cilindro, que vence al resorte. Si se corta el aire, el gripper queda cerrado: esa es la condición fail-safe.")

add(n=49, title="Selección y verificación neumática", tag="BLOQUE 7 · GUÍA 7",
    obj="Comparar la presión requerida para abrir con la presión disponible en línea.",
    fig="f49_neumatica",
    eq=[r"$p_{req}=\frac{F_{apertura}}{\eta_c\,A_{ef}}$", r"$FS_p=\frac{p_{linea}}{p_{req}}$"],
    res=["FESTO AEVUZ-50-25-A-P-A · simple efecto a tracción", "A_ef = 1850.40 mm² · ηc = 0.85", "F_apertura ≈ 600 N", "p_req = 3.82 bar · p_línea = 6.0 bar", "FS_p = 1.57"],
    status=("VER", "VERIFICA en el cálculo reportado"),
    interp="Con 6 bar de línea sobra margen para vencer al resorte; el margen de 1.57 cubre variaciones de presión y rozamientos del mecanismo.",
    notes="Elegimos un cilindro compacto FESTO de simple efecto. La fuerza de apertura debe vencer al resorte y al rozamiento, unos 600 N. Dividiendo por el área efectiva y la eficiencia obtenemos 3.82 bar necesarios. La red de 6 bar da un factor de seguridad de 1.57. Verifica en el cálculo reportado.")

# ---------------- BLOQUE 8
add(n=50, kind="table", title="Cuadro maestro de verificaciones", tag="BLOQUE 8 · INTEGRACIÓN",
    obj="Resumir el estado real de cada verificación de las siete guías.",
    table=[["Guía", "Elemento", "Criterio", "Resultado", "FS", "Estado"],
           ["2", "Bulón M8 10.9", "Von Mises vs Sp", "σVM = 27.18 MPa", "30.54", "VERIFICA"],
           ["2", "Agujero de brida", "Kt · aplastamiento", "3.49 / 5.22 MPa", "60.23", "VERIFICA · FEM pend."],
           ["2", "Soldadura (ZAC / aporte)", "Von Mises", "σ' = 6.464 MPa", "32.49 / 61.88", "VERIFICA"],
           ["3", "Juntas D1 / D2", "Estática · fatiga", "—", "132.31·91.63 / 79.07·55.27", "VERIFICA · revisar σf, σe"],
           ["3", "Juntas D1 / D2", "Fricción Mr ≥ Mz", "2597 < 22 981 kgf·mm", "0.113", "NO VERIFICA"],
           ["4", "FAG 32007X / 7204B", "L10h ≥ 20 000 h", "4.16×10⁶ / 38 896 h", "21.09 / 2.76", "VERIFICA"],
           ["4", "FAG 6206 (solar)", "P → 0", "hipótesis", "—", "PENDIENTE"],
           ["5", "Motores A1 / A2", "Modelo ideal", "1141 W / 125 W", "—", "PENDIENTE"],
           ["6", "Rigidez en punta", "—", "δ = 4.9693 mm", "—", "OPTIMIZACIÓN"],
           ["6", "Modal Z / XY", "≥ 25–30 Hz", "17.53 / 20.86 Hz", "—", "NO VERIFICA · FEM pend."],
           ["7", "Neumática gripper", "p_req ≤ p_línea", "3.82 ≤ 6.0 bar", "1.57", "VERIFICA"]],
    notes="Este cuadro resume el estado del proyecto. Verifican con amplio margen la resistencia de bulones, brida, soldadura, tornillos de las juntas, rodamientos y la neumática. No verifican la transmisión de par por fricción de las juntas y el criterio modal del diseño inicial. Quedan pendientes la hipótesis del rodamiento solar, la selección real de motores y toda la validación CAD-FEM. Un mismo componente puede verificar resistencia y no verificar función, como las juntas precargadas.")

add(n=51, kind="table", title="Limitaciones y puntos abiertos", tag="BLOQUE 8 · INTEGRACIÓN",
    obj="Distinguir incertidumbres, limitaciones de modelo e incumplimientos calculados.",
    table=[["Tema", "Tipo", "Consecuencia para el diseño"],
           ["Convención angular A2", "Incertidumbre", "Velocidad y potencia del motor A2 a recalcular"],
           ["Dinámica simplificada", "Límite de modelo", "Sin acoplamiento RR; Fh por suma de módulos"],
           ["Fricción juntas D1/D2", "Incumplimiento", "Aumentar precarga / rediseñar y re-verificar"],
           ["Rodamiento solar 6206", "Hipótesis", "Verificar carga real por desalineación"],
           ["Motores A1/A2", "Límite de modelo", "Incluir η, ciclo de trabajo y térmica"],
           ["Rigidez y modal", "Incumplimiento", "Aplicar optimizaciones y recalcular"],
           ["Carrera Z 525 / 50 mm", "Incertidumbre", "Unificar especificación del actuador"],
           ["Resultados etapa 6–7", "Sin derivación", "Documentar desarrollos (mapa termina en 6.1)"],
           ["CAD-FEM", "Pendiente", "Validación estructural y modal"]],
    notes="No todos los puntos abiertos son fallas. Separamos incertidumbres, como la convención angular o la carrera Z; limitaciones del modelo, como la dinámica simplificada o los motores ideales; e incumplimientos calculados, que son la fricción de las juntas y el criterio modal. Para cada uno indicamos qué consecuencia tiene para el diseño y qué acción corresponde.")

add(n=52, kind="concl", title="Conclusiones generales", tag="BLOQUE 8 · INTEGRACIÓN",
    obj="Estado real del proyecto y próximos pasos de validación.",
    cols=[("Logrado", "VER", ["Geometría, cinemática y cargas críticas de base", "Anclaje, brida y soldadura con FS > 30",
                              "Juntas: precarga, apriete, estática y fatiga", "Rodamientos A1 con L10h > 20 000 h",
                              "Planetario 6:1, correa 2:1 y gripper fail-safe"]),
          ("No verifica", "NO", ["Fricción en juntas D1/D2 (11.3 % de Mz)", "Frecuencias naturales 17.53 / 20.86 Hz < 25 Hz"]),
          ("Próximos pasos", "PEND", ["Rediseñar precarga y re-verificar juntas", "Correa HTD 5M y árbol A1 Ø45",
                                      "Unificar convención angular A2", "Verificar 6206 y seleccionar motores reales",
                                      "Validación CAD-FEM estática y modal"])],
    interp="El robot está dimensionado y la mayoría de sus componentes verifican resistencia, pero el conjunto NO está validado: faltan resolver la fricción en juntas, la rigidez/modal y la simulación CAD-FEM.",
    notes="Para cerrar: dimensionamos el robot completo desde los requisitos y verificamos la resistencia de casi todos sus elementos con márgenes amplios. Pero también encontramos dos incumplimientos reales, la fricción de las juntas y las frecuencias naturales, y varias hipótesis que hay que revisar. Por eso no afirmamos que el robot esté validado: proponemos optimizaciones concretas y la validación CAD-FEM como siguiente paso.")
