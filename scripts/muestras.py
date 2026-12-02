"""Muestras para proveedores: 3 clips de 2 minutos en inglés y español (6 en total) cortados de la audiodescripción de PP6
sobre «Sintel» (© Blender Foundation, CC BY 3.0). Por clip: video con la pista mezclada (640 px), descripciones WebVTT,
subtítulos WebVTT y guion de las descripciones en texto. Uso: python scripts/muestras.py (necesita ffmpeg y ../pp06-audiodescripcion-ia)

Clips: 1 = estándar 0:00–2:00 · 2 = estándar 2:00–4:00 · 3 = extendida 0:00–2:00 (la imagen se congela cuando el diálogo no deja hueco)."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P6 = ROOT.parent / "pp06-audiodescripcion-ia" / "site" / "media"
DEST = ROOT / "web" / "muestras"
CLIPS = [  # (id, inicio, modo)
    ("clip1", 0, "estandar"),
    ("clip2", 120, "estandar"),
    ("clip3", 0, "extendida"),
]
DUR = 120


def fuentes(lang: str, modo: str) -> tuple[Path, Path, Path]:
    if modo == "estandar":
        return P6 / f"ad_{lang}.mp4", P6 / f"descripciones_{lang}_estandar.vtt", P6 / f"subtitulos_{lang}_estandar.vtt"
    return P6 / f"ext_{lang}.mp4", P6 / f"descripciones_{lang}_extendida.vtt", P6 / f"subtitulos_{lang}_ext_{lang}.vtt"


def _seg(t: str) -> float:
    h, m, s = t.split(":") if t.count(":") == 2 else ("0", *t.split(":"))
    return int(h) * 3600 + int(m) * 60 + float(s)


def _fmt(s: float) -> str:
    return f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{s % 60:06.3f}"


def recortar_vtt(origen: Path, inicio: float, dur: float) -> tuple[str, list[str]]:
    """Corta un WebVTT a [inicio, inicio+dur) y lo desplaza a 0. Devuelve el VTT y la lista de textos (para el guion)."""
    bloques = origen.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n\n")
    out, textos, n = ["WEBVTT", ""], [], 0
    for b in bloques:
        m = re.search(r"(\d[\d:.]+)\s+-->\s+(\d[\d:.]+)", b)
        if not m:
            continue
        a, z = _seg(m.group(1)), _seg(m.group(2))
        if z <= inicio or a >= inicio + dur:
            continue
        a2, z2 = max(0.0, a - inicio), min(dur, z - inicio)
        texto = b[m.end():].strip()
        n += 1
        out += [str(n), f"{_fmt(a2)} --> {_fmt(z2)}", texto, ""]
        textos.append(f"[{_fmt(a2)[3:8]}] {texto}")
    return "\n".join(out), textos


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    indice = []
    for cid, ini, modo in CLIPS:
        for lang in ("en", "es"):
            video, desc, subs = fuentes(lang, modo)
            base = DEST / f"{cid}-{lang}"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ini), "-i", str(video), "-t", str(DUR), "-vf", "scale=640:-2", "-c:v", "libx264", "-crf", "31",
                            "-preset", "slow", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", f"{base}.mp4"], check=True)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "4", "-i", f"{base}.mp4", "-frames:v", "1", "-q:v", "5", f"{base}.jpg"], check=True)
            vtt_d, guion = recortar_vtt(desc, ini, DUR)
            vtt_s, _ = recortar_vtt(subs, ini, DUR)
            Path(f"{base}-descripciones.vtt").write_text(vtt_d, encoding="utf-8")
            Path(f"{base}-subtitulos.vtt").write_text(vtt_s, encoding="utf-8")
            cab = (f"Sintel © Blender Foundation (CC BY 3.0) · {cid} · {'estándar' if modo == 'estandar' else 'extendida'} · {lang.upper()} · "
                   f"desde {ini // 60}:{ini % 60:02d} · audiodescripción: Jeremy López (CC BY 3.0)")
            Path(f"{base}-guion.txt").write_text(cab + "\n\n" + "\n".join(guion) + "\n", encoding="utf-8")
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{base}.mp4"], capture_output=True, text=True).stdout)
            indice.append({"id": cid, "lang": lang, "modo": modo, "inicio": ini, "duracion": round(dur, 2), "descripciones": len(guion), "kb": round(Path(f"{base}.mp4").stat().st_size / 1024)})
            print(indice[-1])
    (DEST / "indice.json").write_text(json.dumps(indice, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
