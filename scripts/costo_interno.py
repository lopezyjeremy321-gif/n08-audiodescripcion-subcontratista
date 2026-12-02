"""Calculadora INTERNA de costo por minuto (no se publica). Usa ad/tarifas.py: minutos humanos por minuto de video (ESTIMADOS),
tiempo de máquina (MEDIDO en PP6: 256,4 s por minuto), costo de API y comisión de cobro.

Uso: python scripts/costo_interno.py [--tarifa-hora 25] [--api-por-min 0.03] [--comision 0.05] [--json]"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ad.tarifas import SERVICIOS, costo_interno  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description="Costo interno por minuto terminado (N8)")
    ap.add_argument("--tarifa-hora", type=float, default=25.0)
    ap.add_argument("--api-por-min", type=float, default=0.03)
    ap.add_argument("--comision", type=float, default=0.05)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    filas = [costo_interno(s, a.tarifa_hora, a.api_por_min, a.comision) for s in SERVICIOS]
    if a.json:
        print(json.dumps(filas, ensure_ascii=False, indent=1))
        return
    print(f"Tarifa objetivo US${a.tarifa_hora:g}/h · API US${a.api_por_min:g}/min · comisión {a.comision:.0%} · minutos humanos ESTIMADOS")
    for f in filas:
        aviso = "  ⚠ por debajo de la tarifa objetivo" if f["margen"] < 0 else ""
        maq = f" · máquina {f['maquina_s']} s/min (medido en PP6)" if f["maquina_s"] else ""
        print(f"{f['servicio']:16s} precio US${f['precio']:>5.2f} · trabajo US${f['trabajo']:>5.2f} · margen US${f['margen']:>5.2f} · hora efectiva US${f['hora_efectiva']}{maq}{aviso}")


if __name__ == "__main__":
    main()
