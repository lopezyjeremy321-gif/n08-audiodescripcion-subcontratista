"""Verificación de N8: axe (WCAG 2.2 AA + buenas prácticas) en EN y ES, claro y oscuro; móvil sin scroll horizontal; el selector
de muestras usado de verdad (clip 2 en español: video, pistas y enlaces de descarga cambian y el video carga); el mapa de huecos
dibuja el diálogo y las descripciones reales del clip 1; documentos servidos. Salida: verificacion/sitio.json y resultados.json"""
import functools
import io
import json
import re
import subprocess
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]
PAGINAS = ("/vendors/audio-description/", "/es/audiodescripcion/")


class Q(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def guess_type(self, path):
        return "text/javascript" if str(path).endswith(".js") else super().guess_type(path)

    def send_head(self):
        rng = self.headers.get("Range")
        path = Path(self.translate_path(self.path))
        if not rng or not path.is_file():
            return super().send_head()
        datos = path.read_bytes()
        a, _, b = rng.replace("bytes=", "").partition("-")
        a, b = int(a or 0), int(b) if b else len(datos) - 1
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Content-Range", f"bytes {a}-{b}/{len(datos)}")
        self.send_header("Content-Length", str(b - a + 1))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        return io.BytesIO(datos[a:b + 1])


def main():
    s = ThreadingHTTPServer(("127.0.0.1", 4500), functools.partial(Q, directory=str(ROOT / "site")))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:4500"
    out = {"axe": {}}
    axe = Axe()
    shots = ROOT / "docs" / "capturas"
    shots.mkdir(parents=True, exist_ok=True)
    errores = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        for scheme in ("light", "dark"):
            ctx = b.new_context(color_scheme=scheme, viewport={"width": 1280, "height": 900})
            pg = ctx.new_page()
            for path in PAGINAS:
                pg.goto(base + path)
                v = axe.run(pg, options={"runOnly": {"type": "tag", "values": TAGS}}).response["violations"]
                out["axe"][f"{path} {scheme}"] = [{"id": x["id"], "n": len(x["nodes"]), "target": x["nodes"][0]["target"]} for x in v]
            pg.goto(base + PAGINAS[1])
            pg.screenshot(path=str(shots / f"pagina-{'oscuro' if scheme == 'dark' else 'claro'}.png"), full_page=(scheme == "light"))
            if scheme == "light":
                pg.screenshot(path=str(ROOT / "web" / "og.png"), clip={"x": 0, "y": 0, "width": 1200, "height": 630})
            ctx.close()
        ctx = b.new_context(viewport={"width": 1280, "height": 900})
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errores.append(str(e)))
        pg.on("console", lambda m: errores.append(m.text) if m.type == "error" else None)
        pg.goto(base + PAGINAS[0])
        mapa = pg.evaluate("({dialogo: document.querySelectorAll('.mapa rect.dlg').length, descripciones: document.querySelectorAll('.mapa rect.ad').length})")
        pg.click('[data-clip="clip2"]')
        pg.click('[data-lang="es"]')
        pg.wait_for_function("(() => { const v = document.getElementById('muestra'); return v.src.endsWith('clip2-es.mp4') && v.readyState >= 1; })()", timeout=15000)
        sel = pg.evaluate("""(() => { const v = document.getElementById('muestra');
            return {src: v.src.split('/').pop(), duracion: Math.round(v.duration), pistas: [...v.querySelectorAll('track')].map(t => t.getAttribute('src').split('/').pop()),
                    enlaces: [...document.querySelectorAll('[data-ext]')].map(a => a.getAttribute('href').split('/').pop())}; })()""")
        pg.locator(".reproductor").scroll_into_view_if_needed()
        pg.screenshot(path=str(shots / "muestras.png"))
        archivos = {}
        for f in ["/docs/" + x for x in ("GUIA-ESTILO.md", "CHECKLIST-QA.md", "ACUERDO-SUBCONTRATACION.md", "NDA.md", "SLA.md", "PRUEBA-CAPACIDAD.md")] + ["/muestras/" + x for x in sel["enlaces"]]:
            r = pg.request.get(base + f)
            archivos[f] = r.status == 200 and len(r.body()) > 200
        ctx.close()
        m = b.new_context(viewport={"width": 390, "height": 844}, color_scheme="dark")
        pg = m.new_page()
        for path in PAGINAS:
            pg.goto(base + path)
            out[f"movil_sin_scroll_horizontal {path}"] = pg.evaluate("document.documentElement.scrollWidth <= innerWidth")
        pg.goto(base + PAGINAS[1])
        pg.screenshot(path=str(shots / "movil-oscuro.png"))
        b.close()
    s.shutdown()
    out.update({"mapa": mapa, "selector": sel, "archivos": archivos, "errores_js": errores})
    out["axe_total"] = sum(sum(x["n"] for x in v) for v in out["axe"].values())
    (ROOT / "verificacion" / "sitio.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    cuenta = lambda f: len(re.findall(r"-->", (ROOT / "web" / "muestras" / f).read_text(encoding="utf-8")))
    pruebas = subprocess.run([sys.executable, "-X", "utf8", "-m", "unittest", "discover", "-s", "tests", "-t", ".", "-v"], cwd=ROOT, capture_output=True, text=True)
    n = re.search(r"Ran (\d+) tests", pruebas.stderr)
    res = {"fecha": "2026-12-02", "muestras": json.loads((ROOT / "web" / "muestras" / "indice.json").read_text(encoding="utf-8")), "mapa_clip1": mapa, "selector": sel,
           "axe_violaciones_total": out["axe_total"], "paginas_x_modos": len(out["axe"]), "errores_js": len(errores),
           "movil_sin_scroll_horizontal": all(v for k, v in out.items() if k.startswith("movil_")),
           "pruebas": {"ejecutadas": int(n.group(1)) if n else 0, "ok": pruebas.returncode == 0, "saltadas": pruebas.stderr.count("skipped")}}
    res["criterios"] = {
        "mapa_con_datos_reales": mapa["dialogo"] == cuenta("clip1-en-subtitulos.vtt") and mapa["descripciones"] == cuenta("clip1-en-descripciones.vtt"),
        "selector_cambia_clip_e_idioma": sel["src"] == "clip2-es.mp4" and sel["duracion"] == 120 and sel["pistas"] == ["clip2-es-subtitulos.vtt", "clip2-es-descripciones.vtt"],
        "descargas_del_clip_elegido": sorted(sel["enlaces"]) == sorted(["clip2-es.mp4", "clip2-es-descripciones.vtt", "clip2-es-subtitulos.vtt", "clip2-es-guion.txt"]),
        "documentos_y_archivos_servidos": all(archivos.values()),
        "axe_0": out["axe_total"] == 0, "movil_ok": res["movil_sin_scroll_horizontal"], "sin_errores_js": not errores, "pruebas_ok": res["pruebas"]["ok"],
    }
    (ROOT / "verificacion" / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res["criterios"], ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in out["axe"].items() if v}, ensure_ascii=False))


if __name__ == "__main__":
    main()
