"""Pruebas de N8: contraste, tarifas y plazos, costo interno, muestras coherentes con PP6, palabras prohibidas y datos privados."""
import json
import re
import unittest
from pathlib import Path

from ad.tarifas import SERVICIOS, costo_interno, plazo, precio

ROOT = Path(__file__).resolve().parent.parent


def _lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


PARES = {"texto": ("#141821", "#f5f5f2"), "apagado": ("#474d59", "#ffffff"), "apagado en papel": ("#474d59", "#f5f5f2"), "enlace": ("#5a43c8", "#f5f5f2"),
         "enlace en tarjeta": ("#5a43c8", "#ffffff"), "botón activo": ("#ffffff", "#5a43c8"), "héroe": ("#eef1f7", "#101a2b"), "héroe apagado": ("#c3cbda", "#101a2b"),
         "registro": ("#ffc86b", "#101a2b"), "mapa texto": ("#c3cbda", "#172338"), "botón": ("#101a2b", "#ffc86b"),
         "oscuro texto": ("#eef1f6", "#0c1119"), "oscuro tarjeta": ("#eef1f6", "#141a24"), "oscuro apagado": ("#c4cad6", "#141a24"), "oscuro enlace": ("#c7b8ff", "#0c1119"),
         "oscuro enlace tarjeta": ("#c7b8ff", "#141a24"), "oscuro botón activo": ("#141a24", "#c7b8ff"), "oscuro héroe": ("#eef1f7", "#090f1a")}
PROHIBIDAS = re.compile(r"\b(certificad[oa]s?|garantizad[oa]s?|certified|guaranteed)\b", re.I)
PRIVADOS = ("luisfeliz073", "lopezyjeremy321@gmail")


class Contraste(unittest.TestCase):
    def test_tokens(self):
        malos = {k: round(ratio(a, b), 2) for k, (a, b) in PARES.items() if ratio(a, b) < 4.5}
        self.assertFalse(malos, malos)


class Tarifas(unittest.TestCase):
    def test_rangos_del_prompt(self):
        self.assertTrue(6.5 <= SERVICIOS["ad_estandar"]["precio"] <= 10)
        self.assertTrue(12 <= SERVICIOS["ad_extendida"]["precio"] <= 15)
        self.assertTrue(2 <= SERVICIOS["subtitulos_es"]["precio"] <= 5)

    def test_precio_y_volumen(self):
        self.assertEqual(precio("ad_estandar", 10)["total"], 80.0)
        self.assertEqual(precio("ad_estandar", 10, minutos_mes=60)["total"], 72.0)
        self.assertEqual(precio("ad_estandar", 10, minutos_mes=250)["total"], 64.0)

    def test_plazos(self):
        self.assertEqual((plazo(30), plazo(31), plazo(300), plazo(301)), (3, 5, 8, None))

    def test_margen_positivo(self):
        for s in SERVICIOS:
            self.assertGreater(costo_interno(s)["margen"], 0, s)


class Muestras(unittest.TestCase):
    def test_seis_clips_de_2_minutos(self):
        idx = json.loads((ROOT / "web" / "muestras" / "indice.json").read_text(encoding="utf-8"))
        self.assertEqual(len(idx), 6)
        for c in idx:
            self.assertAlmostEqual(c["duracion"], 120, delta=0.5)
            self.assertGreater(c["descripciones"], 10)
            for suf in (".mp4", ".jpg", "-descripciones.vtt", "-subtitulos.vtt", "-guion.txt"):
                self.assertTrue((ROOT / "web" / "muestras" / f"{c['id']}-{c['lang']}{suf}").exists())

    def test_creditos_en_el_guion(self):
        for g in (ROOT / "web" / "muestras").glob("*-guion.txt"):
            self.assertIn("Blender Foundation (CC BY 3.0)", g.read_text(encoding="utf-8"))

    def test_estandar_sin_solapes(self):
        """En los clips estándar ninguna descripción se pisa con un subtítulo de diálogo."""
        def cues(p):
            t = p.read_text(encoding="utf-8")
            s = lambda h, m, x: int(h) * 3600 + int(m) * 60 + float(x)
            return [(s(*m.groups()[:3]), s(*m.groups()[3:])) for m in re.finditer(r"(\d+):(\d+):([\d.]+) --> (\d+):(\d+):([\d.]+)", t)]
        for cid in ("clip1", "clip2"):
            for lang in ("en", "es"):
                d = cues(ROOT / "web" / "muestras" / f"{cid}-{lang}-descripciones.vtt")
                s = cues(ROOT / "web" / "muestras" / f"{cid}-{lang}-subtitulos.vtt")
                self.assertEqual(sum(1 for a, b in d for c, e in s if a < e - 0.05 and c < b - 0.05), 0, (cid, lang))


class Textos(unittest.TestCase):
    def archivos(self):
        for base in ("negocio", "web", "scripts", "ad"):
            for p in (ROOT / base).rglob("*"):
                if p.suffix in (".md", ".csv", ".py", ".js", ".html", ".css", ".txt"):
                    yield p
        yield from (ROOT / x for x in ("README.md", "README.en.md", "AGENTS.md", "DECISIONES.md", "PENDIENTES.md") if (ROOT / x).exists())

    def test_sin_palabras_prohibidas(self):
        malos = [(p.name, m.group(0)) for p in self.archivos() for m in PROHIBIDAS.finditer(p.read_text(encoding="utf-8"))]
        self.assertFalse(malos, malos)

    def test_sin_correos_privados(self):
        for p in self.archivos():
            t = p.read_text(encoding="utf-8").lower()
            for x in PRIVADOS:
                self.assertNotIn(x, t, p.name)


if __name__ == "__main__":
    unittest.main()
