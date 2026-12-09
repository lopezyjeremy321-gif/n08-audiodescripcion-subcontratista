# N8 · Audiodescripción y subtítulos ES/EN como subcontratista

> **¿Lo quieres hecho en tu negocio?** Este repositorio es la demo de un servicio de Jeiperd Solutions:
> [Todos los servicios](https://jeiperd-servicios.vercel.app/es/todos-los-servicios/) · [English](https://jeiperd-servicios.vercel.app/all-services/)

Negocio de Jeremy como **subcontratista de marca blanca** para proveedores de accesibilidad, agencias de localización (LSP) y productoras de video educativo de EE. UU.: audiodescripción en español e inglés (estándar y extendida), subtítulos en español y traducción de subtítulos EN→ES. Se apoya en la prueba técnica **PP6** (`pp06-audiodescripcion-ia`).

Página para socios: https://n08-audiodescripcion-subcontratista.vercel.app/es/audiodescripcion/ · English: https://n08-audiodescripcion-subcontratista.vercel.app/vendors/audio-description/

> **Muestras:** «Sintel» © Blender Foundation, durian.blender.org, CC BY 3.0. Descripciones: Jeremy López, CC BY 3.0.

![Página, modo oscuro](docs/capturas/pagina-oscuro.png)
![Muestras](docs/capturas/muestras.png)

## Qué incluye
- **Mapa de huecos real** en la cabecera: diálogo y descripciones del clip 1 dibujados a escala (SVG generado de los WebVTT).
- **Muestras:** 3 clips de 2 minutos × inglés y español (estándar 0:00–2:00, estándar 2:00–4:00, extendida 0:00–2:00), cada uno con video y pista mezclada, descripciones WebVTT, subtítulos WebVTT y guion. Un reproductor con selector de clip e idioma y descargas del clip elegido.
- **Documentos para el alta como proveedor:** guía de estilo ES/EN, lista de control de calidad, acuerdo de subcontratación y NDA ES/EN, SLA de plazos, flujo de la prueba de capacidad.
- **Negocio:** tarifas (`ad/tarifas.py`), calculadora interna de costo (`scripts/costo_interno.py`), **17 proveedores y LSP investigados en fuentes públicas** con su ruta de registro (`negocio/PROVEEDORES.md`), mensajes de presentación y perfil para portales (borradores), CRM.

## Resultados medidos (`verificacion/resultados.json`)
| Medición | Resultado |
|---|---|
| Muestras | 6 clips de 120 s (24, 18 y 24 descripciones por idioma) |
| Descripciones encima del diálogo en los clips estándar | 0 (test sobre los WebVTT) |
| Selector en el navegador (clip 2, español) | cambia video, pistas y descargas; el video carga (120 s) |
| Mapa de huecos | mismas cantidades que los WebVTT del clip 1 (3 líneas de diálogo, 24 descripciones, 0 solapes) |
| Margen con los supuestos por defecto | positivo en los 4 servicios (minutos humanos estimados; máquina 256,4 s/min medido en PP6) |
| Accesibilidad (axe, EN y ES, claro y oscuro) | 0 violaciones |
| Móvil 390 px sin scroll horizontal | sí |
| Pruebas | 10/10 OK |

## Cómo correrlo
```
pip install -r requirements.txt
python scripts/muestras.py        # necesita ffmpeg y ../pp06-audiodescripcion-ia
python scripts/build_site.py
python scripts/verify_site.py     # usa Edge para reproducir los mp4
python scripts/costo_interno.py
python -m unittest discover -s tests -t .
```

Autor: Jeremy López · Jeiperd Solutions · English: [README.en.md](README.en.md) · Código MIT; muestras CC BY 3.0
