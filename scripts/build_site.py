"""Genera site/: /vendors/audio-description/ (EN, también en /) y /es/audiodescripcion/ (ES, también en /es/), página para SOCIOS
(proveedores de accesibilidad, LSP, productoras), con el mapa de huecos real del clip 1 como firma, capacidades, formatos de entrega,
muestras (3 clips × EN/ES), control de calidad, tarifas, plazos, prueba de capacidad y documentos. Uso: python scripts/muestras.py && python scripts/build_site.py"""
from __future__ import annotations

import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ad.tarifas import SERVICIOS, SLA_DIAS, VOLUMEN  # noqa: E402

SITE = ROOT / "site"
URL = "https://n08-audiodescripcion-subcontratista.vercel.app"
REPO = "https://github.com/lopezyjeremy321-gif/n08-audiodescripcion-subcontratista"
P6 = "https://pp06-audiodescripcion-ia.vercel.app"
MAIL = "jeremy@jeiperdservices.com"
CAL = "https://cal.com/viralclip-studio/15min"
E = html.escape
M = ROOT / "web" / "muestras"
DOCS = [("GUIA-ESTILO.md", "Audio description style guide (EN/ES)", "Guía de estilo de audiodescripción (ES/EN)"), ("CHECKLIST-QA.md", "QA checklist", "Lista de control de calidad"),
        ("ACUERDO-SUBCONTRATACION.md", "Subcontractor agreement (EN/ES)", "Acuerdo de subcontratación (ES/EN)"), ("NDA.md", "NDA (EN/ES)", "NDA (ES/EN)"),
        ("SLA.md", "Turnaround SLA", "SLA de plazos"), ("PRUEBA-CAPACIDAD.md", "Vendor test workflow", "Flujo de la prueba de capacidad")]

T = {
    "en": {"path": "/vendors/audio-description/", "other": "/es/audiodescripcion/", "ol": "Español", "title": "Audio description and Spanish subtitles · subcontractor for accessibility vendors",
           "desc": "Subcontractor for accessibility providers, localization companies and video producers: audio description in English and Spanish (standard and extended), Spanish subtitles and subtitle translation, white-label, with WebVTT descriptions, mixed tracks and scripts.",
           "skip": "Skip to content", "tag": "N8 · For vendors", "reg": "WCAG 2.1 AA · 1.2.5 Audio Description (Prerecorded)",
           "h1": "Spanish audio description is hard to source. I deliver it, and English too, under your brand.",
           "hero": "I'm a subcontractor for accessibility providers, localization companies and educational video producers. AI drafts and voices; I'm a native Spanish speaker and I review every description against the picture and the dialogue. You get WebVTT descriptions, a mixed track and the script, in your format.",
           "cta": "Watch the samples", "cta2": "Request a free vendor test",
           "mapa_h": "Where the descriptions go: clip 1, first 2 minutes (real data)", "mapa_dlg": "Dialogue", "mapa_ad": "Descriptions", "mapa_nota": "{d} descriptions placed in the gaps of {s} dialogue lines; none overlaps the dialogue.",
           "cap_h": "What I deliver", "cap": [("Languages", "English and Spanish (Latin American by default; Spain on request). Spanish audio description is the gap most vendors can't fill."),
                                            ("Audio description", "Standard (fits dialogue gaps) and extended (the picture pauses when there's no room). Synthetic voice by default; human-recorded on request."),
                                            ("Formats", "WebVTT description track, mixed audio track and full video, the script (TXT/DOCX), and SRT/VTT subtitles. Your templates and file naming."),
                                            ("Accessible PDFs (ADA Title II)", "Remediation to PDF/UA-1 with human review, US$300–900 per 20 documents. In P18, 20 of 20 remediated PDFs passed veraPDF (0 of 20 originals did)."),
                                            ("White label", "Your brand, your client relationship. I never contact your clients.")],
           "muestras_h": "Samples", "muestras_p": "“Sintel” (© Blender Foundation, CC BY 3.0), described with my P6 pipeline. Choose a clip and a language. Turn on “Descriptions (text)” to read the descriptions while you watch.",
           "clips": {"clip1": "Clip 1 · standard · 0:00–2:00", "clip2": "Clip 2 · standard · 2:00–4:00", "clip3": "Clip 3 · extended · 0:00–2:00"},
           "dl": "Files of this clip", "f": {"mp4": "Video with mixed track", "descripciones": "Descriptions (WebVTT)", "subtitulos": "Subtitles (WebVTT)", "guion": "Script (TXT)"},
           "qa_h": "Quality control", "qa": ["Every description is checked against the frame it describes and the dialogue around it: no description overlaps speech in the standard version.", "Style guide in English and Spanish (what to describe, tense, names, on-screen text, what not to interpret).", "QA checklist signed per delivery; corrections within 5 business days are included.", "Proof of process: in P6, 66 of 66 descriptions reviewed, 0 seconds over dialogue."],
           "precio_h": "Partner rates (per finished minute)", "vol": "Volume: {a} min/month or more −{p}%.", "sla_h": "Turnaround", "sla_l": "Up to {m} minutes: {d} business days.", "sla_mas": "More than 300 minutes: agreed per project.",
           "test_h": "Free vendor test", "test": "Send me the test file you give new vendors: I return it in your format and timeline, with the QA checklist. That's how I'd like to be evaluated.",
           "docs_h": "Documents for vendor onboarding", "caso": "Full case study: audio description with AI and human review (P6)",
           "foot": "Jeremy López · Jeiperd Solutions · Dominican Republic (UTC-4)", "credito": "Samples: Sintel © Blender Foundation, durian.blender.org, CC BY 3.0. Descriptions: Jeremy López, CC BY 3.0."},
    "es": {"path": "/es/audiodescripcion/", "other": "/vendors/audio-description/", "ol": "English", "title": "Audiodescripción y subtítulos en español · subcontratista para proveedores de accesibilidad",
           "desc": "Subcontratista para proveedores de accesibilidad, agencias de localización y productoras de video: audiodescripción en español e inglés (estándar y extendida), subtítulos en español y traducción de subtítulos, con su marca, en WebVTT, pista mezclada y guion.",
           "skip": "Saltar al contenido", "tag": "N8 · Para proveedores", "reg": "WCAG 2.1 AA · 1.2.5 Audiodescripción (grabada)",
           "h1": "La audiodescripción en español es difícil de conseguir. Yo la entrego, y en inglés también, con su marca.",
           "hero": "Soy subcontratista de proveedores de accesibilidad, agencias de localización y productoras de video educativo. La IA hace el borrador y la voz; yo soy hispanohablante nativo y reviso cada descripción contra la imagen y el diálogo. Recibe descripciones en WebVTT, la pista mezclada y el guion, en su formato.",
           "cta": "Vea las muestras", "cta2": "Pida una prueba de proveedor gratis",
           "mapa_h": "Dónde van las descripciones: clip 1, primeros 2 minutos (datos reales)", "mapa_dlg": "Diálogo", "mapa_ad": "Descripciones", "mapa_nota": "{d} descripciones colocadas en los huecos de {s} líneas de diálogo; ninguna se pisa con el diálogo.",
           "cap_h": "Qué entrego", "cap": [("Idiomas", "Español e inglés (español latino por defecto; de España si lo pide). La audiodescripción en español es el hueco que casi ningún proveedor cubre."),
                                           ("Audiodescripción", "Estándar (en los huecos del diálogo) y extendida (la imagen se pausa cuando no hay espacio). Voz sintética por defecto; grabada por una persona si lo pide."),
                                           ("Formatos", "Pista de descripciones WebVTT, pista de audio mezclada y video completo, el guion (TXT/DOCX) y subtítulos SRT/VTT. Con sus plantillas y su forma de nombrar archivos."),
                                           ("PDF accesibles (ADA Title II)", "Remediación a PDF/UA-1 con revisión humana, US$300–900 por 20 documentos. En P18, 20 de 20 PDF remediados pasaron veraPDF (de los originales, 0 de 20)."),
                                           ("Marca blanca", "Su marca y su relación con el cliente. Nunca contacto a sus clientes.")],
           "muestras_h": "Muestras", "muestras_p": "«Sintel» (© Blender Foundation, CC BY 3.0), audiodescrito con mi pipeline de P6. Elija clip e idioma. Active «Descripciones (texto)» para leer las descripciones mientras mira.",
           "clips": {"clip1": "Clip 1 · estándar · 0:00–2:00", "clip2": "Clip 2 · estándar · 2:00–4:00", "clip3": "Clip 3 · extendida · 0:00–2:00"},
           "dl": "Archivos de este clip", "f": {"mp4": "Video con pista mezclada", "descripciones": "Descripciones (WebVTT)", "subtitulos": "Subtítulos (WebVTT)", "guion": "Guion (TXT)"},
           "qa_h": "Control de calidad", "qa": ["Cada descripción se comprueba contra el fotograma que describe y el diálogo de alrededor: en la versión estándar ninguna se pisa con el diálogo.", "Guía de estilo en español e inglés (qué describir, tiempo verbal, nombres, texto en pantalla, qué no interpretar).", "Lista de control de calidad firmada en cada entrega; las correcciones en los 5 días hábiles siguientes están incluidas.", "Prueba del proceso: en P6, 66 de 66 descripciones revisadas, 0 segundos encima del diálogo."],
           "precio_h": "Tarifas para socios (por minuto terminado)", "vol": "Volumen: {a} min/mes o más −{p} %.", "sla_h": "Plazos", "sla_l": "Hasta {m} minutos: {d} días hábiles.", "sla_mas": "Más de 300 minutos: se acuerda por proyecto.",
           "test_h": "Prueba de proveedor gratis", "test": "Envíeme el archivo de prueba que da a sus proveedores nuevos: se lo devuelvo en su formato y plazo, con la lista de control de calidad. Así es como me gustaría que me evaluaran.",
           "docs_h": "Documentos para darme de alta como proveedor", "caso": "Caso completo: audiodescripción con IA y revisión humana (P6)",
           "foot": "Jeremy López · Jeiperd Solutions · República Dominicana (UTC-4)", "credito": "Muestras: Sintel © Blender Foundation, durian.blender.org, CC BY 3.0. Descripciones: Jeremy López, CC BY 3.0."},
}


def cues(vtt: Path) -> list[tuple[float, float]]:
    out = []
    for m in re.finditer(r"(\d{2}):(\d{2}):(\d{2}\.\d{3})\s+-->\s+(\d{2}):(\d{2}):(\d{2}\.\d{3})", vtt.read_text(encoding="utf-8")):
        a = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
        b = int(m[4]) * 3600 + int(m[5]) * 60 + float(m[6])
        out.append((a, b))
    return out


def mapa(t) -> tuple[str, dict]:
    """SVG del clip 1 (EN): diálogo arriba, descripciones abajo, a escala sobre 120 s. Atributos SVG (no estilos en línea: la CSP los bloquea)."""
    dlg, ad = cues(M / "clip1-en-subtitulos.vtt"), cues(M / "clip1-en-descripciones.vtt")
    solapes = sum(1 for a, b in ad for c, d in dlg if a < d and c < b)
    W, ESC = 1000, 1000 / 120
    rect = lambda a, b, y, cls: f'<rect class="{cls}" x="{a * ESC:.1f}" y="{y}" width="{max(1.5, (b - a) * ESC):.1f}" height="22" rx="3"/>'
    marcas = "".join(f'<text class="eje" x="{s * ESC:.0f}" y="108">{s // 60}:{s % 60:02d}</text>' for s in range(0, 121, 30))
    svg = (f'<svg class="mapa" viewBox="-24 0 1048 114" role="img" aria-labelledby="mapa-t"><title id="mapa-t">{E(t["mapa_h"])}</title>'
           f'<text class="lbl" x="0" y="12">{E(t["mapa_dlg"])}</text><text class="lbl" x="0" y="58">{E(t["mapa_ad"])}</text>'
           f'<g transform="translate(0,18)">{"".join(rect(a, b, 0, "dlg") for a, b in dlg)}</g><g transform="translate(0,64)">{"".join(rect(a, b, 0, "ad") for a, b in ad)}</g>'
           f'<line class="base" x1="0" y1="92" x2="{W}" y2="92"/>{marcas}</svg>')
    return svg, {"dialogo": len(dlg), "descripciones": len(ad), "solapes": solapes}


def head(lang, t):
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(t["title"])}</title><meta name="description" content="{E(t["desc"])}"><link rel="canonical" href="{URL}{t["path"]}">
<link rel="alternate" hreflang="en" href="{URL}/vendors/audio-description/"><link rel="alternate" hreflang="es" href="{URL}/es/audiodescripcion/"><meta property="og:title" content="{E(t["title"])}"><meta property="og:description" content="{E(t["desc"])}">
<meta property="og:image" content="{URL}/og.png"><meta name="theme-color" content="#101a2b"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/site.css">"""


def page(lang: str) -> str:
    t, es = T[lang], lang == "es"
    svg, cifras = mapa(t)
    nota = t["mapa_nota"].format(d=cifras["descripciones"], s=cifras["dialogo"])
    cap = "".join(f'<div class="cap"><h3>{E(a)}</h3><p>{E(b)}</p></div>' for a, b in t["cap"])
    opciones = "".join(f'<button type="button" data-clip="{c}" aria-pressed="{"true" if c == "clip1" else "false"}">{E(n)}</button>' for c, n in t["clips"].items())
    idiomas = "".join(f'<button type="button" data-lang="{l}" aria-pressed="{"true" if l == lang else "false"}">{"English" if l == "en" else "Español"}</button>' for l in ("en", "es"))
    base = f"/muestras/clip1-{lang}"
    archivos = "".join(f'<li><a data-ext="{k}" href="{base}{"" if k == "mp4" else "-" + k}{".mp4" if k == "mp4" else ".txt" if k == "guion" else ".vtt"}">{E(v)}</a></li>' for k, v in t["f"].items())
    pr = "".join(f'<tr><th scope="row">{E(s[lang])}</th><td>US${s["precio"]:.2f}</td></tr>' for s in SERVICIOS.values())
    if es:
        pr = re.sub(r"US\$(\d+)\.(\d\d)", r"US$\1,\2", pr)
    vol = " ".join(t["vol"].format(a=a, p=int(p * 100)) for a, p in VOLUMEN[::-1])
    sla = "".join(f"<li>{E(t['sla_l'].format(m=m, d=d))}</li>" for m, d in SLA_DIAS) + f"<li>{E(t['sla_mas'])}</li>"
    docs = "".join(f'<li><a href="/docs/{f}">{E(es_n if es else en_n)}</a></li>' for f, en_n, es_n in DOCS)
    textos = {"descripciones": "Descripciones (texto)" if es else "Descriptions (text)", "subtitulos": "Subtítulos" if es else "Subtitles"}
    return head(lang, t) + f"""</head><body><a class="skip" href="#main">{t["skip"]}</a>
<header class="hallmark"><div class="bar"><span class="tag">{t["tag"]}</span><a href="{t["other"]}" hreflang="{"es" if lang == "en" else "en"}" lang="{"es" if lang == "en" else "en"}">{t["ol"]}</a></div>
<div class="hero"><p class="registro">{t["reg"]}</p><h1>{E(t["h1"])}</h1><p>{E(t["hero"])}</p>
<p class="acciones"><a class="cta" href="#muestras">{t["cta"]}</a><a class="cta sec" href="mailto:{MAIL}?subject={"Prueba%20de%20proveedor" if es else "Vendor%20test"}">{t["cta2"]}</a></p>
<figure class="mapa-fig">{svg}<figcaption>{E(nota)}</figcaption></figure></div></header>
<main id="main" class="wrap">
<section aria-labelledby="h-cap"><h2 id="h-cap">{t["cap_h"]}</h2><div class="caps">{cap}</div></section>
<section id="muestras" aria-labelledby="h-m"><h2 id="h-m">{t["muestras_h"]}</h2><p class="lead">{E(t["muestras_p"])}</p>
<div class="reproductor" data-textos="{E(json.dumps(textos, ensure_ascii=False))}"><div class="sel" role="group" aria-label="Clip">{opciones}</div><div class="sel" role="group" aria-label="{"Idioma" if es else "Language"}">{idiomas}</div>
<video id="muestra" controls preload="metadata" playsinline width="640" height="272" poster="{base}.jpg" src="{base}.mp4"><track kind="captions" src="{base}-subtitulos.vtt" srclang="{lang}" label="{textos["subtitulos"]}" default><track kind="captions" src="{base}-descripciones.vtt" srclang="{lang}" label="{textos["descripciones"]}"></video>
<p id="muestra-estado" class="sr" aria-live="polite"></p><h3>{t["dl"]}</h3><ul class="archivos">{archivos}</ul></div>
<p><a href="{P6}{"/es/" if es else "/"}">{t["caso"]}</a></p></section>
<section aria-labelledby="h-qa"><h2 id="h-qa">{t["qa_h"]}</h2><ul class="note">{"".join(f"<li>{E(x)}</li>" for x in t["qa"])}</ul></section>
<section aria-labelledby="h-pr"><h2 id="h-pr">{t["precio_h"]}</h2><div class="tabla"><table><tbody>{pr}</tbody></table></div><p>{E(vol)}</p>
<h3>{t["sla_h"]}</h3><ul>{sla}</ul></section>
<section aria-labelledby="h-test"><h2 id="h-test">{t["test_h"]}</h2><p class="lead">{E(t["test"])}</p><p><a class="cta" href="mailto:{MAIL}?subject={"Prueba%20de%20proveedor" if es else "Vendor%20test"}">{t["cta2"]}</a> <a href="{CAL}">15 min</a></p></section>
<section aria-labelledby="h-docs"><h2 id="h-docs">{t["docs_h"]}</h2><ul>{docs}</ul></section>
</main><footer class="wrap"><p>{t["foot"]} · <a href="{REPO}">GitHub</a></p><p class="credito">{E(t["credito"])}</p></footer><script src="/muestras.js"></script></body></html>"""


def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    for d in ("es/audiodescripcion", "vendors/audio-description", "docs"):
        (SITE / d).mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "web" / "fonts", SITE / "fonts")
    shutil.copytree(M, SITE / "muestras")
    for f in ("site.css", "muestras.js", "favicon.svg", "vercel.json"):
        shutil.copy(ROOT / "web" / f, SITE / f)
    for f, *_ in DOCS:
        shutil.copy(ROOT / "negocio" / f, SITE / "docs" / f)
    if (ROOT / "web" / "og.png").exists():
        shutil.copy(ROOT / "web" / "og.png", SITE / "og.png")
    for lang, rutas in (("en", ("", "vendors/audio-description")), ("es", ("es", "es/audiodescripcion"))):
        for r in rutas:
            (SITE / r / "index.html").write_text(page(lang), encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n", encoding="utf-8")
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                      + "".join(f"<url><loc>{URL}{p}</loc></url>" for p in ("/vendors/audio-description/", "/es/audiodescripcion/")) + "</urlset>\n", encoding="utf-8")
    print("site/ listo:", sum(1 for _ in SITE.rglob("*") if _.is_file()), "archivos", mapa(T["es"])[1])


if __name__ == "__main__":
    main()
    import seo  # SEO: og/twitter/JSON-LD que falten (scripts/seo.py)
    print("SEO completado en", seo.completar(ROOT), "páginas")
