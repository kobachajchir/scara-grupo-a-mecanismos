"""Catálogo de planos IRAM del robot SCARA: código, denominación, modelo y datos del rótulo."""
from pathlib import Path

H = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor")
G = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Gripper\Gripper_1M\Modelo_3D")
CL, PG, R03, MO = H / "Columna_R01", H / "Planetario_R02", H / "Diseno_R03", H / "Montaje_R01"

ENGR = dict(modo="engranaje")

# (código, denominación, modelo, material, extras)
PIEZAS = [
    # --- Columna (subconjunto CL-00) ---
    ("CL-01", "Tubo de columna", CL / "CL-01_Tubo.ipt", "SAE 1020", {}),
    ("CL-02", "Brida D1 (inferior)", CL / "CL-02_Brida_D1.ipt", "SAE 1045",
     {"notas": ["6 agujeros pasantes equidistantes para M10 x 1,5 cl. 12.9 (junta D1)."]}),
    ("CL-03", "Brida D2 (superior)", CL / "CL-03_Brida_D2.ipt", "SAE 1045",
     {"notas": ["Agujeros para M10 cl. 8.8 DIN 912 con cabeza embutida (junta D2)."]}),
    ("CL-04", "Placa de fundación", CL / "CL-04_Fundacion.ipt", "SAE 1045", {}),
    # --- Reductor planetario (subconjunto PG-00) ---
    ("PG-03", "Solar con eje (z = 13)", PG / "PG-03_Solar_Eje_R02.ipt", "SAE 4340 (400 HB)",
     dict(ENGR, notas=["Dentado recto: m = 2; z = 13; alfa = 20 gr; b = 90; d = 26. Tallado integral con el eje.",
                       "Chavetero para chaveta ISO 2491 A 6 x 4 x 22 en el extremo de acople."])),
    ("PG-04", "Planeta (z = 26)", PG / "PG-04_Planeta_R02.ipt", "SAE 4340 (400 HB)",
     dict(ENGR, notas=["Dentado recto: m = 2; z = 26; alfa = 20 gr; b = 90; d = 52.",
                       "Alojamiento para 3 x INA NA 6903-XL en tándem (ajuste N7)."])),
    ("PG-05", "Corona interna (z = 65)", PG / "PG-05_Corona_R02.ipt", "SAE 4340 (400 HB)",
     dict(ENGR, notas=["Dentado interior recto: m = 2; z = 65; alfa = 20 gr; b = 90; d = 130.",
                       "Se fija por rozamiento entre la carcasa PG-08 y la tapa PG-10 (sin agujeros)."])),
    ("PG-06", "Porta-planetas, placa inferior", PG / "PG-06_Porta_Planetas_R02.ipt", "SAE 4140", {}),
    ("PG-07", "Perno de planeta", PG / "PG-07_Perno_Planeta_R02.ipt", "SAE 4140 LC",
     {"notas": ["Ranuras para anillo de retención DIN 471. Ajuste k6 en las placas."]}),
    ("PG-08", "Carcasa centradora del reductor", PG / "PG-08_Caja_Centradora_R02.ipt", "SAE 1045", {}),
    ("PG-09", "Porta-planetas, placa superior", PG / "PG-09_Porta_Superior_R03.ipt", "SAE 4140", {}),
    ("PG-10", "Tapa del reductor", PG / "PG-10_Tapa_Reductor_R03.ipt", "Al 6061-T6",
     {"notas": ["6 agujeros para M8 que aprietan la corona contra la carcasa."]}),
    ("PG-11", "Puente del porta-planetas", PG / "PG-11_Puente_Porta_R03.ipt", "SAE 4140", {}),
    # --- Brazo (subconjunto BR-00) ---
    ("BR-01", "Eslabón 1", R03 / "BR-01_Eslabon1_R03.ipt", "Al 7075-T6", {}),
    ("BR-02", "Eslabón 2", R03 / "BR-02_Eslabon2_R03.ipt", "Al 7075-T6", {}),
    ("BR-03", "Eje de la articulación A1", MO / "A1_Eje_Estudio.ipt", "SAE 4140", {}),
    ("BR-04", "Eje de la articulación A2", MO / "A2_Perno_Estudio.ipt", "SAE 4140", {}),
    ("BM-01", "Buje de alojamiento del motor A1", R03 / "BM-01_Buje_Motor_R03.ipt", "Al 6061-T6", {}),
    # --- Gripper (subconjunto GR-00) ---
    ("GR-01", "Soporte del gripper", G / "Soporte_Compacto_6061.ipt", "Al 6061-T6", {}),
    ("GR-02", "Tapa brida", G / "Tapa_Brida_Compacta.ipt", "Al 6061-T6", {}),
    ("GR-03", "Guía del resorte", G / "Guia_1L51090.ipt", "Al 6061-T6", {}),
    ("GR-04", "Tope de apertura", G / "Tope_Apertura_6mm.ipt", "Al 6061-T6", {}),
    ("GR-05", "Retén de guía (lado +Y)", G / "Reten_Guia_PosY.ipt", "Al 6061-T6", {}),
    ("GR-06", "Retén de guía (lado -Y)", G / "Reten_Guia_NegY.ipt", "Al 6061-T6", {}),
    ("GR-07", "Mordaza", G / "Mordaza_1L51090_Refuerzo.ipt", "Al 6061-T6", {}),
    ("GR-08", "Zapata de contacto", G / "Zapata_Contacto_Acero.ipt", "SAE 1045", {}),
    ("GR-09", "Lengüeta", G / "Lengueta_Acero.ipt", "SAE 1045", {}),
    ("GR-10", "Cono de bloqueo", G / "Cono_Bloqueo_Compacto.ipt", "SAE 1045", {}),
    ("GR-11", "Cono de desbloqueo", G / "Cono_Desbloqueo_Compacto.ipt", "SAE 1045", {}),
    ("GR-12", "Tirante M8", G / "Tirante_1L51090.ipt", "SAE 1045", {}),
    ("GR-13", "Tuerca de apoyo del cono M8", G / "Tuerca_Apoyo_Cono_M8.ipt", "SAE 1045", {}),
    ("GR-14", "Arandela móvil del resorte", G / "Arandela_1L51090_Refuerzo.ipt", "SAE 1045", {}),
    ("GR-15", "Acople M12 - M8", G / "Acople_M12_M8_Compacto.ipt", "Al 6061-T6", {}),
]

# Comerciales (no llevan plano propio: se designan por norma/catálogo en la lista de piezas).
COMERCIALES = {
    "FAG_32007X_Envolvente.ipt": ("Rodamiento de rodillos cónicos 32007X", "FAG", "-"),
    "FAG_6206_Envolvente.ipt": ("Rodamiento rígido de bolas 6206", "FAG", "-"),
    "FAG_7204B_Envolvente.ipt": ("Rodamiento de contacto angular 7204B", "FAG", "-"),
    "INA_NA6903_Envolvente.ipt": ("Rodamiento de agujas NA 6903-XL", "INA", "-"),
    "Z-00_BNS2525_Referencia.iam": ("Husillo de bolas con estriado BNS 2525", "THK", "-"),
    "Z-01_BNS2525_Eje_simplificado.ipt": ("Eje BNS 2525", "THK", "-"),
    "Z-02_BNS2525_Tuerca_husillo_envolvente.ipt": ("Tuerca de husillo BNS 2525", "THK", "-"),
    "Z-03_BNS2525_Tuerca_estriada_envolvente.ipt": ("Tuerca estriada BNS 2525", "THK", "-"),
    "AEVUZ_50_25_Cuerpo_Compacto.ipt": ("Cilindro compacto AEVUZ-50-25 (cuerpo)", "FESTO", "-"),
    "AEVUZ_50_25_Vastago_Compacto.ipt": ("Cilindro AEVUZ-50-25 (vástago)", "FESTO", "-"),
    "Envolvente_1L51090.ipt": ("Resorte de matriz 1L51090", "ISO 10243 / Bordignon", "Cr-Si"),
    "Envolvente_1L51090_Documental.ipt": ("Resorte de matriz 1L51090", "ISO 10243 / Bordignon", "Cr-Si"),
    "Racor_Codo_G1_8_6.ipt": ("Racor codo G1/8 - tubo 6", "FESTO", "-"),
    "Manguera_PU_6x4.ipt": ("Manguera PU 6 x 4", "-", "PU"),
    "Contratuerca_M8.ipt": ("Contratuerca M8", "ISO 4035", "Acero 04"),
    "Tornillo_M3x25.ipt": ("Tornillo M3 x 25", "ISO 4762", "Acero 8.8"),
    "Tornillo_M4x12.ipt": ("Tornillo M4 x 12", "ISO 4762", "Acero 8.8"),
    "Tornillo_M4x14.ipt": ("Tornillo M4 x 14", "ISO 4762", "Acero 8.8"),
    "Tornillo_M5x25.ipt": ("Tornillo M5 x 25", "ISO 4762", "Acero 8.8"),
    "Tornillo_M8x85.ipt": ("Tornillo M8 x 85", "ISO 4762", "Acero 8.8"),
    "Tuerca_M5.ipt": ("Tuerca M5", "ISO 4032", "Acero 8"),
    "Tuerca_M8.ipt": ("Tuerca M8", "ISO 4032", "Acero 8"),
    "Arandela_M4.ipt": ("Arandela 4", "ISO 7089", "Acero"),
    "A2-01_Envolventes_PolyChain_640.ipt": ("Correa y poleas Poly Chain GT Carbon 8MGT-640-36", "Gates", "-"),
    "Carga_GrupoA.ipt": ("Pieza a manipular (referencia, 3 kg)", "-", "Acero"),
    "CL-05_Cordon.ipt": ("Cordón de soldadura en filete 6 mm", "E7018 (AWS A5.1)", "-"),
}
