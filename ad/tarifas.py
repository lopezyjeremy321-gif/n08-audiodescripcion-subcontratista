"""Tarifas de N8 para socios (proveedores de accesibilidad, LSP, productoras) y calculadora interna de costo por minuto.
Precios [inferencia] dentro de los rangos del prompt N8: audiodescripción estándar US$6,50–10/min, extendida US$12–15/min,
subtítulos en español US$2–5/min. El tiempo de máquina por minuto (256,4 s) está MEDIDO en PP6; los minutos de trabajo humano
por minuto de video son ESTIMADOS (PP6 delegó la revisión y no midió el tiempo humano)."""
from __future__ import annotations

SERVICIOS = {
    "ad_estandar": {"precio": 8.0, "en": "Audio description, standard (fits dialogue gaps)", "es": "Audiodescripción estándar (en los huecos del diálogo)", "min_humanos": 12},
    "ad_extendida": {"precio": 13.0, "en": "Audio description, extended (picture pauses when needed)", "es": "Audiodescripción extendida (la imagen se pausa cuando hace falta)", "min_humanos": 16},
    "subtitulos_es": {"precio": 3.0, "en": "Spanish subtitles / captions (native-reviewed)", "es": "Subtítulos en español revisados por un nativo", "min_humanos": 5},
    "traduccion_subs": {"precio": 4.0, "en": "Subtitle translation EN → ES", "es": "Traducción de subtítulos EN → ES", "min_humanos": 6},
}
VOLUMEN = [(200, 0.20), (60, 0.10)]          # minutos al mes → descuento para socios
SEGUNDOS_MAQUINA_POR_MIN = 256.4             # medido en PP6 (verificacion/resultados.json de pp06)
SLA_DIAS = [(30, 3), (120, 5), (300, 8)]     # hasta N minutos → días hábiles


def precio(servicio: str, minutos: float, minutos_mes: float = 0) -> dict:
    p = SERVICIOS[servicio]["precio"]
    desc = next((d for umbral, d in VOLUMEN if minutos_mes >= umbral), 0.0)
    bruto = round(p * minutos, 2)
    return {"por_minuto": p, "descuento": desc, "total": round(bruto * (1 - desc), 2)}


def plazo(minutos: float) -> int | None:
    """Días hábiles de entrega; None = a acordar (más de 300 minutos)."""
    return next((d for tope, d in SLA_DIAS if minutos <= tope), None)


def costo_interno(servicio: str, tarifa_hora: float = 25.0, api_por_min: float = 0.03, comision: float = 0.05) -> dict:
    s = SERVICIOS[servicio]
    trabajo = s["min_humanos"] / 60 * tarifa_hora
    neto = s["precio"] * (1 - comision)
    return {"servicio": servicio, "precio": s["precio"], "trabajo": round(trabajo, 2), "api": api_por_min, "margen": round(neto - trabajo - api_por_min, 2),
            "hora_efectiva": round((neto - api_por_min) / (s["min_humanos"] / 60), 2), "maquina_s": SEGUNDOS_MAQUINA_POR_MIN if servicio.startswith("ad") else None}
