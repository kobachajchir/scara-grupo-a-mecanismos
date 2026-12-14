"""Generador histórico v1 de Calculo_Gripper_GrupoA.xlsx.

La versión final requiere aplicar actualizar_planilla_cad.mjs para incorporar
los valores del CAD y corregir la colisión de nombres n_mord/N_mord.

Uso: python build_xlsx.py <pylib> <salida.xlsx> [valores.json]
Si se pasa valores.json (resultado de evaluar con pycel), se escriben como
valores en caché de cada fórmula, para que el archivo se vea sin recalcular.
"""
import sys, json
sys.path.insert(0, sys.argv[1])
import xlsxwriter

OUT = sys.argv[2]
CACHE = json.load(open(sys.argv[3], encoding="utf8")) if len(sys.argv) > 3 else {}

wb = xlsxwriter.Workbook(OUT)
F = {
    "title": wb.add_format({"bold": True, "font_size": 14, "font_color": "#1F3864"}),
    "sub": wb.add_format({"italic": True, "font_color": "#595959"}),
    "sec": wb.add_format({"bold": True, "bg_color": "#D9E1F2", "border": 1}),
    "hdr": wb.add_format({"bold": True, "bg_color": "#1F3864", "font_color": "white", "border": 1, "align": "center"}),
    "lbl": wb.add_format({"border": 1}),
    "sym": wb.add_format({"border": 1, "italic": True, "align": "center"}),
    "in": wb.add_format({"border": 1, "font_color": "#0000FF", "bg_color": "#FFF2CC", "num_format": "0.000"}),
    "in_txt": wb.add_format({"border": 1, "font_color": "#0000FF", "bg_color": "#FFF2CC", "align": "center"}),
    "out": wb.add_format({"border": 1, "num_format": "0.000"}),
    "key": wb.add_format({"border": 1, "bold": True, "bg_color": "#E2EFDA", "num_format": "0.000"}),
    "txt": wb.add_format({"border": 1, "align": "center"}),
    "unit": wb.add_format({"border": 1, "align": "center", "font_color": "#595959"}),
    "note": wb.add_format({"border": 1, "font_color": "#595959", "text_wrap": False}),
    "cell": wb.add_format({"border": 1, "align": "center"}),
    "cellnum": wb.add_format({"border": 1, "align": "center", "num_format": "0.00"}),
}


class Sheet:
    """Hoja de cálculo con filas: Magnitud | Símbolo | Valor | Unidad | Expresión / nota."""

    def __init__(self, name, title, subtitle=""):
        self.name = name
        self.ws = wb.add_worksheet(name)
        self.ws.set_column("A:A", 46)
        self.ws.set_column("B:B", 12)
        self.ws.set_column("C:C", 14)
        self.ws.set_column("D:D", 10)
        self.ws.set_column("E:E", 70)
        self.ws.write("A1", title, F["title"])
        if subtitle:
            self.ws.write("A2", subtitle, F["sub"])
        self.r = 3  # fila 0-based de trabajo
        for c, h in enumerate(["Magnitud", "Símbolo", "Valor", "Unidad", "Expresión / observación"]):
            self.ws.write(self.r, c, h, F["hdr"])
        self.r += 1

    def sec(self, text):
        self.r += 1
        self.ws.merge_range(self.r, 0, self.r, 4, text, F["sec"])
        self.r += 1

    def row(self, label, sym, name, value, unit="", note="", kind="out"):
        """value: número/texto (entrada) o str que empieza con '=' (fórmula)."""
        ws, r = self.ws, self.r
        ws.write(r, 0, label, F["lbl"])
        ws.write(r, 1, sym, F["sym"])
        cell = f"'{self.name}'!$C${r + 1}"
        if isinstance(value, str) and value.startswith("="):
            fmt = F["key"] if kind == "key" else (F["txt"] if kind == "txt" else F["out"])
            cached = CACHE.get(cell.replace("'", "").replace("$", ""), 0)
            ws.write_formula(r, 2, value, fmt, cached)
        else:
            fmt = F["in_txt"] if isinstance(value, str) else F["in"]
            ws.write(r, 2, value, fmt)
        ws.write(r, 3, unit, F["unit"])
        ws.write(r, 4, note, F["note"])
        if name:
            wb.define_name(name, "=" + cell)
        self.r += 1
        return f"C{r + 1}"

    def text(self, text):
        self.ws.write(self.r, 0, text, F["sub"])
        self.r += 1


def cached(sheet, ref):
    return CACHE.get(f"{sheet}!{ref}", 0)


ws_res = wb.add_worksheet("Resumen")

# ---------------------------------------------------------------- Datos
s = Sheet("Datos", "Gripper Robot SCARA — Datos de partida",
          "Guía N°7 (Proyecto Integrador 2026). Celdas amarillas con texto azul = datos de entrada; el resto son fórmulas.")
ws = s.ws
s.sec("Tabla de datos por grupo (Guía N°7)")
grupos = list("ABCDEFGHIJKL")
cargas = [3, 3.5, 4, 4.5, 5, 5.5, 6, 7.5, 8, 8.5, 9, 9.5]
diams = [87.5, 90, 92.5, 95, 97.5, 100, 102.5, 105, 107.5, 115, 117.5, 120]
rt = s.r
ws.write(rt, 0, "Grupo", F["hdr"])
ws.write(rt + 1, 0, "Carga máxima [kg]", F["lbl"])
ws.write(rt + 2, 0, "Diámetro de la carga [mm]", F["lbl"])
ws.write(rt + 3, 0, "Densidad de la carga [g/cm³]", F["lbl"])
for i, gname in enumerate(grupos):
    ws.write(rt, 6 + i, gname, F["hdr"])
    ws.write(rt + 1, 6 + i, cargas[i], F["cellnum"])
    ws.write(rt + 2, 6 + i, diams[i], F["cellnum"])
    ws.write(rt + 3, 6 + i, 7.83, F["cellnum"])
ws.set_column("F:F", 2)
ws.set_column("G:R", 7)
# la tabla va en columnas G..R para no pisar las columnas B..E de las filas de cálculo
tab = lambda rr: f"Datos!$G${rr + 1}:$R${rr + 1}"
hdr_rng = tab(rt)
s.r = rt + 5

s.sec("Selección de grupo")
s.row("Grupo de trabajo", "—", "grupo", "A", "", "Cambiar la letra para recalcular toda la planilla", kind="in")
pick = lambda rr: f"=INDEX({tab(rr)},MATCH(grupo,{hdr_rng},0))"
s.row("Masa de la carga", "m", "m_carga", pick(rt + 1), "kg", "Tabla de la guía")
s.row("Diámetro de la carga", "Ø", "D_carga", pick(rt + 2), "mm", "Tabla de la guía")
s.row("Densidad de la carga", "ρ", "rho_carga", pick(rt + 3), "g/cm³", "Acero")

s.sec("Datos del robot (Parte 2 — Calculo_Dinamico_SCARA_GrupoA.xlsx)")
s.row("Radio máximo de alcance", "Rmáx", "R_max", 750, "mm", "Pose más desfavorable: brazo extendido")
s.row("Velocidad angular eslabón 1", "ω1", "w1_deg", 290, "°/s", "")
s.row("Aceleración angular de operación", "α", "alfa_deg", 950, "°/s²", "")
s.row("Factor de frenado de emergencia", "—", "f_frenado", 3, "—", "αf = 3·α (criterio del proyecto)")
s.row("Masa eje Z + gripper adoptada en Parte 2", "m_Zg", "m_Zgrip", 2, "kg", "Presupuesto de masa a verificar")
s.row("Aceleración de la gravedad", "g", "g_", 9.81, "m/s²", "")
s.row("Aceleración vertical del eje Z (hipótesis D1)", "a_z", "a_z", 10, "m/s²", "La guía no la indica: se adopta ≈1 g (subida con carga). A confirmar con la cátedra")

s.sec("Actuador neumático FESTO AEVUZ-50-25-A-P-A (hoja de datos 157285)")
s.row("Diámetro del pistón", "Dp", "D_piston", 50, "mm", "Hoja de datos FESTO")
s.row("Carrera del cilindro", "c", "carrera_cil", 25, "mm", "Hoja de datos FESTO")
s.row("Fuerza teórica a 6 bar (tracción)", "F6", "F_cil_6bar", 999, "N", "Hoja de datos FESTO (simple efecto, tracción)")
s.row("Presión de trabajo máxima", "pmáx", "p_max_cil", 10, "bar", "Rango 0,8…10 bar")
s.row("Masa del cilindro", "m_cil", "m_cil", "=0.56+0.072*carrera_cil/10", "kg", "560 g base + 72 g cada 10 mm de carrera")
s.row("Fuerza del resorte interno de retorno (hipótesis)", "F_ret", "F_ret_int", 60, "N", "No figura en la hoja de datos; se adopta 60 N (conservador). Empuja en el sentido de bloqueo")
s.row("Rendimiento mecánico del cilindro y guías", "η", "eta_cil", 0.95, "—", "Rozamiento de juntas y guías de mordazas")
s.row("Presión de la red de aire disponible", "p_red", "p_red", 6, "bar", "Red industrial típica")

# ---------------------------------------------------------------- A
s = Sheet("A_Apriete", "A) Geometría y fuerza de apriete de las mordazas",
          "Condición más desfavorable: frenado de emergencia con brazo extendido + subida del eje Z")
s.sec("Geometría de la carga")
s.row("Volumen de la carga", "V", "V_carga", "=m_carga*1000/rho_carga", "cm³", "V = m/ρ")
s.row("Altura de la carga", "h", "h_carga", "=4*V_carga/(PI()*(D_carga/10)^2)*10", "mm", "h = 4V/(π·Ø²)", kind="key")
s.row("Altura de agarre (tercio superior)", "h/3", "h_agarre", "=h_carga/3", "mm", "Según esquema de la guía", kind="key")

s.sec("Aceleraciones sobre la carga")
s.row("Velocidad angular eslabón 1", "ω1", "w1_rad", "=RADIANS(w1_deg)", "rad/s", "")
s.row("Aceleración angular de frenado", "αf", "alfa_f", "=RADIANS(alfa_deg)*f_frenado", "rad/s²", "αf = 3·α")
s.row("Aceleración normal (centrípeta)", "aₙ", "a_n", "=w1_rad^2*R_max/1000", "m/s²", "aₙ = ω1²·Rmáx")
s.row("Aceleración tangencial de frenado", "aₜ", "a_t", "=alfa_f*R_max/1000", "m/s²", "aₜ = αf·Rmáx")
s.row("Aceleración horizontal resultante", "aₕ", "a_h", "=SQRT(a_n^2+a_t^2)", "m/s²", "aₕ = √(aₙ²+aₜ²)")
s.row("Aceleración vertical total", "a_v", "a_v", "=g_+a_z", "m/s²", "g + a_z (subida del eje Z)")
s.row("Aceleración resultante", "a", "a_res", "=SQRT(a_v^2+a_h^2)", "m/s²", "Horizontal y vertical simultáneas (peor caso)")
s.row("Fuerza a retener por rozamiento", "F_req", "F_req", "=m_carga*a_res", "N", "F_req = m·a", kind="key")

s.sec("Fuerza de apriete")
s.row("Número de mordazas", "n", "n_mord", 2, "—", "Esquema de la guía")
s.row("Coef. de rozamiento mordaza-carga (D2)", "μ", "mu", 0.15, "—", "Acero-acero seco (conservador: superficie con aceite ≈ 0,10)")
s.row("Coeficiente de seguridad de agarre (D4)", "S", "S_agarre", 2, "—", "")
s.row("Fuerza normal de apriete por mordaza", "N", "N_mord", "=S_agarre*F_req/(n_mord*mu)", "N", "N = S·F_req/(n·μ)", kind="key")
s.row("Fuerza de rozamiento disponible", "F_roz", "F_cap", "=n_mord*mu*N_mord", "N", "n·μ·N")

s.sec("Verificación al vuelco (la carga se toma en h/3; su CG queda por debajo)")
s.row("Arco de contacto de la mordaza cóncava", "θc", "arco_contacto", 90, "°", "Cara cóncava R = Ø/2")
s.row("Ancho (cuerda) del contacto", "b", "b_contacto", "=D_carga*SIN(RADIANS(arco_contacto)/2)", "mm", "b = Ø·sen(θc/2)")
s.row("Brazo CG - centro de agarre", "e_v", "e_vuelco", "=h_carga/2-h_agarre/2", "mm", "h/2 − h/6 = h/3")
s.row("Momento de vuelco", "Mv", "M_vuelco", "=m_carga*a_h*e_vuelco/1000", "N·m", "Mv = m·aₕ·e_v")
s.row("Semiancho del contacto", "a_r", "a_rect", "=b_contacto/2", "mm", "")
s.row("Semialto del contacto", "b_r", "b_rect", "=h_agarre/2", "mm", "")
s.row("Radio medio del área de contacto", "r̄", "r_eq",
      "=(2*a_rect*b_rect*SQRT(a_rect^2+b_rect^2)+a_rect^3*LN((b_rect+SQRT(a_rect^2+b_rect^2))/a_rect)+b_rect^3*LN((a_rect+SQRT(a_rect^2+b_rect^2))/b_rect))/(6*a_rect*b_rect)",
      "mm", "Distancia media al centro de un rectángulo b × h/3 (presión uniforme)")
s.row("Momento resistente por rozamiento", "M_roz", "M_cap", "=n_mord*mu*N_mord*r_eq/1000", "N·m", "n·μ·N·r̄")
s.row("Coef. de seguridad combinado (fuerza + vuelco)", "n_comb", "n_comb", "=1/SQRT((F_req/F_cap)^2+(M_vuelco/M_cap)^2)", "—",
      "Interacción elíptica; debe ser > 1", kind="key")
s.row("Presión de contacto media", "p_c", "p_contacto", "=N_mord/(b_contacto*h_agarre)", "MPa", "N/(b·h/3)")

s.sec("Verificación de la mordaza (dedo en voladizo, sección del codo)")
s.row("Brazo de palanca (codo - centro de agarre)", "L_b", "L_brazo", 45, "mm", "A ajustar con el modelo 3D")
s.row("Ancho de la mordaza", "b_m", "b_mordaza", 60, "mm", "≈ cuerda de contacto")
s.row("Espesor de la mordaza en el codo", "e_m", "e_mordaza", 12, "mm", "")
s.row("Tensión de fluencia (SAE 1045 laminado)", "σy", "Sy_mord", 310, "MPa", "")
s.row("Momento flector en el codo", "M_m", "M_mord", "=N_mord*L_brazo/1000", "N·m", "N·L_b")
s.row("Módulo resistente", "W", "W_mord", "=b_mordaza*e_mordaza^2/6", "mm³", "b·e²/6")
s.row("Tensión de flexión", "σ", "sig_mord", "=M_mord*1000/W_mord", "MPa", "")
s.row("Coeficiente de seguridad de la mordaza", "n_m", "n_mordaza", "=Sy_mord/sig_mord", "—", "", kind="key")

# ---------------------------------------------------------------- Cuña
s = Sheet("Cuna", "A/B) Mecanismo de cuña cónica: relación resorte ↔ apriete",
          "Lengüeta de la mordaza en la ranura entre cono de bloqueo y cono de desbloqueo (ambos solidarios al vástago)")
s.sec("Datos de la cuña")
s.row("Ángulo de la ranura respecto del eje (D3)", "β", "beta", 12, "°", "Medido en el esquema ≈15°; se adopta 12° para limitar la presión")
s.row("Coef. de rozamiento en las caras cónicas", "μc", "mu_c", 0.10, "—", "Conos rectificados y engrasados")
s.row("Ángulo de rozamiento", "φc", "phi_c", "=DEGREES(ATAN(mu_c))", "°", "φc = atan(μc)")
s.sec("Fuerzas")
s.row("Fuerza axial para cerrar (sin rozamiento)", "Fs,id", "F_ideal", "=n_mord*N_mord*TAN(RADIANS(beta))", "N", "n·N·tan β")
s.row("Fuerza axial para cerrar (con rozamiento)", "Fs", "F_cierre", "=n_mord*N_mord*TAN(RADIANS(beta+phi_c))", "N", "n·N·tan(β+φc) → precarga mínima del resorte", kind="key")
s.row("¿Cuña autobloqueante?", "β<φc", "autobloqueo", '=IF(beta<phi_c,"Sí","No")', "", "Si es 'No', el resorte debe sostener la retención", kind="txt")
s.row("Fuerza axial para retener", "Fs,ret", "F_reten", "=IF(beta>phi_c,n_mord*N_mord*TAN(RADIANS(beta-phi_c)),0)", "N", "n·N·tan(β−φc)")
s.row("Margen de retención", "F/Fret", "margen_reten", "=IF(F_reten>0,F_cierre/F_reten,999)", "—", "Precarga / fuerza de retención")
s.sec("Carrera")
s.row("Carrera de trabajo del vástago", "s", "s_trabajo", 12, "mm", "≤ carrera del cilindro (25 mm)")
s.row("Apertura radial por mordaza", "Δr", "apertura_radial", "=s_trabajo*TAN(RADIANS(beta))", "mm", "Δr = s·tan β (repetibilidad SCARA ±0,01 mm)", kind="key")
s.row("Verificación de carrera", "s≤c", "chk_carrera", '=IF(s_trabajo<=carrera_cil,"Verifica","NO verifica")', "", "", kind="txt")
s.sec("Estudio paramétrico del ángulo β (μc y N actuales)")
ws = s.ws
r0 = s.r
for c, h in enumerate(["β [°]", "Fs cierre [N]", "Δr con s [mm]", "Fs retención [N]"]):
    ws.write(r0, c, h, F["hdr"])
for i, b in enumerate(range(8, 17)):
    rr = r0 + 1 + i
    ws.write(rr, 0, b, F["cell"])
    ws.write_formula(rr, 1, f"=n_mord*N_mord*TAN(RADIANS(A{rr+1}+phi_c))", F["cellnum"], cached("Cuna", f"B{rr+1}"))
    ws.write_formula(rr, 2, f"=s_trabajo*TAN(RADIANS(A{rr+1}))", F["cellnum"], cached("Cuna", f"C{rr+1}"))
    ws.write_formula(rr, 3, f"=IF(A{rr+1}>phi_c,n_mord*N_mord*TAN(RADIANS(A{rr+1}-phi_c)),0)", F["cellnum"], cached("Cuna", f"D{rr+1}"))
s.r = r0 + 11

# ---------------------------------------------------------------- B
s = Sheet("B_Resorte", "B) Resorte de bloqueo (helicoidal de compresión)",
          "Método Teoría Clase 5: Wahl, deformación, estabilidad, fatiga (Soderberg), frecuencia crítica")
s.sec("Cargas de trabajo")
s.row("Precarga (gripper cerrado)", "F1", "F_1", "=F_cierre", "N", "Fuerza de bloqueo = fuerza axial de cierre de la cuña", kind="key")
s.sec("Material: alambre Si-Cr templado en aceite (EN 10270-2 VDSiCr)")
s.row("Constante de resistencia", "A", "A_mat", 2005, "MPa·mm^m", "Sut = A/d^m (Shigley, tabla 10-4)")
s.row("Exponente", "m", "m_mat", 0.108, "—", "")
s.row("Módulo transversal", "G", "G_mat", 78500, "MPa", "Igual al Generador de resortes de Inventor")
s.row("Densidad", "ρ", "rho_mat", 7850, "kg/m³", "")
s.sec("Geometría adoptada")
s.row("Diámetro del alambre", "d", "d_alambre", 6.5, "mm", "")
s.row("Diámetro medio", "D", "D_resorte", 40, "mm", "")
s.row("Espiras activas", "Na", "Na_resorte", 11.5, "—", "")
s.row("Espiras extremas (escuadrados y amolados)", "ne", "ne_resorte", 2, "—", "Extremos cerrados y amolados")
s.row("Espiras totales", "nt", "nt_resorte", "=Na_resorte+ne_resorte", "—", "")
s.row("Diámetro exterior", "De", "De_resorte", "=D_resorte+d_alambre", "mm", "", kind="key")
s.row("Diámetro interior", "Di", "Di_resorte", "=D_resorte-d_alambre", "mm", "")
s.row("Índice del resorte", "C", "C_resorte", "=D_resorte/d_alambre", "—", "Recomendado 4 ≤ C ≤ 12")
s.row("Coeficiente de Wahl", "Kw", "Kw", "=(4*C_resorte-1)/(4*C_resorte-4)+0.615/C_resorte", "—", "Kw = (4C−1)/(4C−4) + 0,615/C")
s.sec("Rigidez, fuerzas y longitudes")
s.row("Constante del resorte", "k", "k_resorte", "=G_mat*d_alambre^4/(8*D_resorte^3*Na_resorte)", "N/mm", "k = G·d⁴/(8·D³·Na)", kind="key")
s.row("Flecha de precarga", "δ1", "delta1", "=F_1/k_resorte", "mm", "")
s.row("Fuerza máxima (desbloqueado)", "F2", "F_2", "=F_1+k_resorte*s_trabajo", "N", "F2 = F1 + k·s", kind="key")
s.row("Flecha máxima", "δ2", "delta2", "=F_2/k_resorte", "mm", "")
s.row("Longitud a bloque", "Ls", "Ls_resorte", "=nt_resorte*d_alambre", "mm", "Ls = nt·d")
s.row("Longitud libre adoptada", "L0", "L0_resorte", "=CEILING(Ls_resorte+1.1*delta2,1)", "mm", "L0 ≥ Ls + 1,1·δ2 (criterio de la cátedra)", kind="key")
s.row("Longitud instalada (gripper cerrado)", "L1", "L1_resorte", "=L0_resorte-delta1", "mm", "", kind="key")
s.row("Longitud comprimida (gripper abierto)", "L2", "L2_resorte", "=L0_resorte-delta2", "mm", "")
s.row("Paso", "p", "paso_resorte", "=(L0_resorte-2*d_alambre)/Na_resorte", "mm", "Extremos amolados")
s.row("Fuerza a bloque", "Fsol", "F_sol", "=k_resorte*(L0_resorte-Ls_resorte)", "N", "")
s.sec("Tensiones y verificación estática")
s.row("Tensión de rotura del alambre", "Sut", "Sut", "=A_mat/d_alambre^m_mat", "MPa", "")
s.row("Tensión de fluencia en corte", "Ssy", "Ssy", "=0.5*Sut", "MPa", "Ssy = 0,50·Sut (Si-Cr, sin asentamiento)")
s.row("Tensión de corte con F1", "τ1", "tau_1", "=Kw*8*F_1*D_resorte/(PI()*d_alambre^3)", "MPa", "τ = Kw·8·F·D/(π·d³)")
s.row("Tensión de corte con F2", "τ2", "tau_2", "=Kw*8*F_2*D_resorte/(PI()*d_alambre^3)", "MPa", "")
s.row("Tensión de corte a bloque", "τs", "tau_sol", "=Kw*8*F_sol*D_resorte/(PI()*d_alambre^3)", "MPa", "")
s.row("Coef. de seguridad estático (F2)", "n_e", "n_est", "=Ssy/tau_2", "—", "", kind="key")
s.row("Coef. de seguridad a bloque", "n_s", "n_sol", "=Ssy/tau_sol", "—", "Debe ser ≥ 1,2")
s.sec("Estabilidad (pandeo)")
s.row("Relación L0/D", "L0/D", "esbeltez", "=L0_resorte/D_resorte", "—", "")
s.row("Límite de estabilidad absoluta", "2,63", "lim_estab", 2.63, "—", "Extremos planos y paralelos (Clase 5)")
s.row("Condición de montaje", "—", "estab", '=IF(esbeltez<lim_estab,"Estable sin guía","Requiere guía (tornillo/buje)")', "", "", kind="txt")
s.sec("Fatiga (criterio de Soderberg, Clase 5)")
s.row("Tensión alternante", "τa", "tau_a", "=(tau_2-tau_1)/2", "MPa", "Cicla entre F1 (cerrado) y F2 (abierto)")
s.row("Tensión media", "τm", "tau_m", "=(tau_2+tau_1)/2", "MPa", "")
s.row("Límite de fatiga de la probeta", "Se'", "Se_p", "=IF(Sut<1373,0.5*Sut,686.5)", "MPa", "0,5·Sut si Sut < 140 kgf/mm²; si no 70 kgf/mm²")
s.row("Factor de superficie (trefilado)", "Ka", "Ka", "=4.51*Sut^(-0.265)", "—", "Ka = 4,51·Sut^−0,265")
s.row("Factor de tamaño", "Kb", "Kb", "=1.24*d_alambre^(-0.107)", "—", "")
s.row("Factor de carga (corte)", "Kc", "Kc", 0.5, "—", "Clase 5")
s.row("Factor de temperatura", "Kd", "Kd", 1, "—", "20 °C")
s.row("Factor de confiabilidad (99,9 %)", "Ke", "Ke", 0.753, "—", "")
s.row("Factor varios (granallado)", "Kf", "Kf", 1.2, "—", "Clase 5")
s.row("Límite de fatiga de diseño", "Se", "Se", "=Ka*Kb*Kc*Kd*Ke*Kf*Se_p", "MPa", "")
s.row("Coef. de seguridad a fatiga", "n_f", "n_fat", "=1/(tau_a/Se+tau_m/Ssy)", "—", "1/n = τa/Se + τm/Ssy", kind="key")
s.sec("Frecuencia crítica y masa")
s.row("Masa de las espiras activas", "m_a", "m_act", "=rho_mat*PI()*d_alambre^2/4*PI()*D_resorte*Na_resorte*1E-9", "kg", "")
s.row("Frecuencia natural", "fn", "fn", "=0.5*SQRT(k_resorte*1000/m_act)", "Hz", "Extremos fijos; ≫ frecuencia de ciclado (≈1 Hz)")
s.row("Masa total del resorte", "m_r", "m_resorte", "=rho_mat*PI()^2*d_alambre^2*D_resorte*nt_resorte/4*1E-9", "kg", "")
s.row("Longitud del alambre", "l", "l_alambre", "=PI()*D_resorte*nt_resorte", "mm", "")

# ---------------------------------------------------------------- C
s = Sheet("C_Cilindro", "C) Presión del cilindro neumático para desbloquear",
          "FESTO AEVUZ-50-25 (simple efecto, tracción): el aire retrae el vástago y comprime el resorte")
s.sec("Área efectiva")
s.row("Área efectiva del fabricante", "A_ef", "A_ef", "=F_cil_6bar/0.6", "mm²", "F(6 bar)/0,6 MPa")
s.row("Diámetro equivalente del vástago", "d_v", "d_vastago", "=SQRT(D_piston^2-4*A_ef/PI())", "mm", "Deducido del área anular")
s.sec("Fuerzas a vencer al final de la carrera de desbloqueo")
s.row("Resorte de bloqueo comprimido", "F2", "F2c_", "=F_2", "N", "")
s.row("Resorte interno de retorno del cilindro", "F_ret", "F_ret_c", "=F_ret_int", "N", "")
s.row("Fuerza requerida en el pistón", "F_cil", "F_cil_req", "=(F_2+F_ret_int)/eta_cil", "N", "(F2 + F_ret)/η", kind="key")
s.row("Fuerza al inicio del desbloqueo", "F_ini", "F_inicio", "=(F_1-F_reten+F_ret_int)/eta_cil", "N", "La reacción de la cuña (β > φc) ayuda a abrir: no es crítico")
s.sec("Presión")
s.row("Presión mínima de desbloqueo", "p_min", "p_min", "=F_cil_req/A_ef*10", "bar", "p = F/A", kind="key")
s.row("Verificación con la red", "p≤p_red", "chk_p", '=IF(p_min<=p_red,"Verifica","NO verifica")', "", "", kind="txt")
s.row("Verificación con el cilindro", "p≤pmáx", "chk_pmax", '=IF(p_min<=p_max_cil,"Verifica","NO verifica")', "", "")
s.row("Presión de regulación recomendada", "p_reg", "p_reg", "=MIN(p_max_cil,CEILING(p_min*1.1,0.5))", "bar", "+10 % de margen, redondeado a 0,5 bar", kind="key")
s.row("Margen de fuerza a p_reg", "F/F", "margen_p", "=(p_reg/10*A_ef*eta_cil-F_ret_int)/F_2", "—", "Fuerza disponible / F2")

# ---------------------------------------------------------------- Parametros (Inventor)
ws = wb.add_worksheet("Parametros")
ws.set_column("A:A", 22); ws.set_column("B:B", 12); ws.set_column("C:C", 8); ws.set_column("D:D", 60)
for c, h in enumerate(["Nombre", "Valor", "Unidad", "Comentario"]):
    ws.write(0, c, h, F["hdr"])
params = [
    ("D_carga", "=D_carga", "mm", "Diámetro de la carga"),
    ("h_carga", "=h_carga", "mm", "Altura de la carga"),
    ("h_agarre", "=h_agarre", "mm", "Altura de contacto de la mordaza (h/3)"),
    ("R_contacto", "=D_carga/2", "mm", "Radio de la cara cóncava de la mordaza"),
    ("arco_contacto", "=arco_contacto", "deg", "Arco de contacto de la mordaza"),
    ("b_mordaza", "=b_mordaza", "mm", "Ancho de la mordaza"),
    ("e_mordaza", "=e_mordaza", "mm", "Espesor de la mordaza en el codo"),
    ("L_brazo", "=L_brazo", "mm", "Codo de la mordaza → centro de agarre"),
    ("beta", "=beta", "deg", "Ángulo de la ranura cónica respecto del eje"),
    ("carrera_vastago", "=s_trabajo", "mm", "Carrera de trabajo del vástago"),
    ("apertura_radial", "=apertura_radial", "mm", "Recorrido radial de cada mordaza"),
    ("d_alambre", "=d_alambre", "mm", "Resorte: diámetro del alambre"),
    ("D_resorte", "=D_resorte", "mm", "Resorte: diámetro medio"),
    ("De_resorte", "=De_resorte", "mm", "Resorte: diámetro exterior (alojamiento)"),
    ("Na_resorte", "=Na_resorte", "ul", "Resorte: espiras activas"),
    ("nt_resorte", "=nt_resorte", "ul", "Resorte: espiras totales"),
    ("L0_resorte", "=L0_resorte", "mm", "Resorte: longitud libre"),
    ("L1_resorte", "=L1_resorte", "mm", "Resorte: longitud instalada (cerrado)"),
    ("L2_resorte", "=L2_resorte", "mm", "Resorte: longitud comprimida (abierto)"),
    ("Ls_resorte", "=Ls_resorte", "mm", "Resorte: longitud a bloque"),
    ("d_tornillo", 8, "mm", "Tornillo de precarga M8 (guía del resorte)"),
]
for i, (n, v, u, c) in enumerate(params):
    r = i + 1
    ws.write(r, 0, n, F["lbl"])
    if isinstance(v, str):
        ws.write_formula(r, 1, v, F["out"], cached("Parametros", f"B{r+1}"))
    else:
        ws.write(r, 1, v, F["in"])
    ws.write(r, 2, u, F["unit"])
    ws.write(r, 3, c, F["note"])
ws.write(len(params) + 2, 0, "Inventor: Administrar → Parámetros → Vincular, celda inicial A2. Valores en mm/deg.", F["sub"])

# ---------------------------------------------------------------- Resumen (primera hoja visible al abrir)
ws = ws_res
ws.set_column("A:A", 48); ws.set_column("B:B", 14); ws.set_column("C:C", 10); ws.set_column("D:D", 20)
ws.write("A1", "Gripper Robot SCARA — Resumen de resultados", F["title"])
ws.write("A2", '="Grupo "&grupo&" — carga "&TEXT(m_carga,"0.0")&" kg, Ø "&TEXT(D_carga,"0.0")&" mm"', F["sub"])
for c, h in enumerate(["Resultado", "Valor", "Unidad", "Estado"]):
    ws.write(3, c, h, F["hdr"])
res = [
    ("A — Altura de la carga", "=h_carga", "mm", ""),
    ("A — Aceleración resultante (peor caso)", "=a_res", "m/s²", ""),
    ("A — Fuerza a retener", "=F_req", "N", ""),
    ("A — Fuerza de apriete por mordaza", "=N_mord", "N", ""),
    ("A — Coef. de seguridad combinado fuerza + vuelco", "=n_comb", "—", '=IF(n_comb>1,"Verifica","NO verifica")'),
    ("A — Coef. de seguridad de la mordaza", "=n_mordaza", "—", '=IF(n_mordaza>2,"Verifica","NO verifica")'),
    ("A — Ángulo de cuña β", "=beta", "°", '="Autobloqueante: "&autobloqueo'),
    ("A — Apertura radial por mordaza", "=apertura_radial", "mm", "=chk_carrera"),
    ("B — Precarga del resorte (bloqueo) F1", "=F_1", "N", ""),
    ("B — Fuerza máxima del resorte F2", "=F_2", "N", ""),
    ("B — Constante del resorte k", "=k_resorte", "N/mm", ""),
    ("B — Resorte d × D × Na", '=TEXT(d_alambre,"0.0")&" × "&TEXT(D_resorte,"0")&" × "&TEXT(Na_resorte,"0.0")', "mm", ""),
    ("B — Longitud libre L0 / instalada L1", '=TEXT(L0_resorte,"0")&" / "&TEXT(L1_resorte,"0.0")', "mm", "=estab"),
    ("B — Coef. de seguridad estático", "=n_est", "—", '=IF(n_est>1.2,"Verifica","NO verifica")'),
    ("B — Coef. de seguridad a fatiga (Soderberg)", "=n_fat", "—", '=IF(n_fat>1.2,"Verifica","NO verifica")'),
    ("C — Presión mínima de desbloqueo", "=p_min", "bar", "=chk_p"),
    ("C — Presión de regulación recomendada", "=p_reg", "bar", ""),
    ("Masa: cilindro + resorte (resto según modelo 3D)", "=m_cil+m_resorte", "kg", '="Presupuesto Parte 2: "&m_Zgrip&" kg (eje Z + gripper)"'),
]
for i, (lbl, f, u, st) in enumerate(res):
    r = 4 + i
    ws.write(r, 0, lbl, F["lbl"])
    ws.write_formula(r, 1, f, F["key"] if not lbl.startswith("B — Resorte") and "L0" not in lbl else F["txt"],
                     cached("Resumen", f"B{r+1}"))
    ws.write(r, 2, u, F["unit"])
    if st:
        ws.write_formula(r, 3, st, F["txt"], cached("Resumen", f"D{r+1}"))
    else:
        ws.write(r, 3, "", F["txt"])
ws.write_formula("A2", '="Grupo "&grupo&" — carga "&TEXT(m_carga,"0.0")&" kg, Ø "&TEXT(D_carga,"0.0")&" mm"', F["sub"],
                 cached("Resumen", "A2"))
ws.activate()
wb.close()
print("ok", OUT)
