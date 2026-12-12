#!/usr/bin/env python3
"""Sondeo de cobertura M1 de Dukascopy (2026-12-11, item 11 del plan): primer día con velas y densidad por trimestre.

No baja series: por instrumento pide pocos archivos diarios BID_candles_min_1.bi5 y cuenta minutos con volumen > 0.
  1) primer día con datos: búsqueda binaria entre --desde-min y 2026-09-30 (días hábiles; supone que, una vez que empieza, no
     hay huecos de meses enteros: el informe marca si la densidad posterior lo desmiente);
  2) densidad: un miércoles por trimestre desde ese día hasta 2026-09-30, minutos con volumen.
Sólo desarrollo: se niega a pedir días >= 2026-10-01 (frontera del holdout, AGENTS.md).

  python tools/dukascopy_sondeo_cobertura.py                       # lista del item 11
  python tools/dukascopy_sondeo_cobertura.py DEUIDXEUR JPNIDXJPY    # sólo esos
Escribe docs/research/dukascopy_cobertura_20261211/sondeo_<fecha>.csv (instrumento, primer_dia, trimestre, minutos).
"""
from __future__ import annotations
import argparse, datetime as dt, lzma, sys, time, urllib.error, urllib.request
from pathlib import Path

URL = "https://datafeed.dukascopy.com/datafeed/{s}/{y:04d}/{m:02d}/{d:02d}/BID_candles_min_1.bi5"
FRONTERA = dt.date(2026, 10, 1)
ULTIMO = dt.date(2026, 9, 30)
UA = "Mozilla/5.0 (X11; Linux x86_64)"
ITEM11 = ["DEUIDXEUR", "JPNIDXJPY", "FRAIDXEUR", "GBRIDXGBP", "HKGIDXHKD", "AUSIDXAUD", "EUSIDXEUR",
          "EURJPY", "GBPJPY", "AUDJPY", "CADJPY", "CHFJPY", "NZDJPY", "USDJPY"]


def minutos(sim: str, d: dt.date) -> int:
    """Minutos con volumen > 0 en el día d (0 si el archivo está vacío o no existe)."""
    if d >= FRONTERA:
        raise SystemExit(f"{d} está del otro lado de la frontera 2026-10-01: no se pide")
    url = URL.format(s=sim, y=d.year, m=d.month - 1, d=d.day)
    for i in range(6):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60).read()
            break
        except urllib.error.HTTPError as e:
            if e.code == 404: return 0
            time.sleep(2 * (i + 1))
        except Exception:
            time.sleep(2 * (i + 1))
    else:
        raise RuntimeError(f"no se pudo bajar {url}")
    if not raw: return 0
    data = lzma.decompress(raw)
    # registros de 24 bytes; el volumen es el float32 big-endian de los bytes 20-23
    import struct
    return sum(1 for k in range(0, len(data) - 23, 24) if struct.unpack(">f", data[k + 20:k + 24])[0] > 0)


def habil(d: dt.date, paso: int) -> dt.date:
    while d.weekday() >= 5: d += dt.timedelta(days=paso)
    return d


def primer_dia(sim: str, desde: dt.date) -> dt.date | None:
    lo, hi = desde, ULTIMO
    if minutos(sim, habil(hi - dt.timedelta(days=7), -1)) == 0:
        return None                                    # sin datos recientes: no se busca
    while (hi - lo).days > 3:
        mid = habil(lo + (hi - lo) // 2, 1)
        if mid >= hi: break
        # se miran 3 días hábiles seguidos para no confundir un feriado con "todavía no empezó"
        tiene = any(minutos(sim, habil(mid + dt.timedelta(days=k), 1)) > 0 for k in range(3))
        if tiene: hi = mid
        else: lo = mid + dt.timedelta(days=1)
    return hi


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("sims", nargs="*", default=ITEM11)
    ap.add_argument("--desde-min", default="2003-01-01")
    ap.add_argument("--salida", default="docs/research/dukascopy_cobertura_20261211")
    a = ap.parse_args()
    out = Path(a.salida); out.mkdir(parents=True, exist_ok=True)
    f = out / f"sondeo_{dt.date.today():%Y%m%d}.csv"
    with f.open("w", encoding="utf-8") as w:
        w.write("instrumento,primer_dia,trimestre,dia_muestra,minutos\n")
        for sim in a.sims:
            p = primer_dia(sim, dt.date.fromisoformat(a.desde_min))
            print(f"{sim}: primer día con velas {p}", flush=True)
            if p is None:
                w.write(f"{sim},,,,0\n"); continue
            q = dt.date(p.year, 3 * ((p.month - 1) // 3) + 1, 1)
            while q <= ULTIMO:
                d = q + dt.timedelta(days=14)
                while d.weekday() != 2: d += dt.timedelta(days=1)    # un miércoles a mitad del primer mes del trimestre
                if d > ULTIMO: break
                w.write(f"{sim},{p},{q:%Y}Q{(q.month - 1) // 3 + 1},{d},{minutos(sim, d)}\n")
                q = dt.date(q.year + (q.month + 3 > 12), (q.month + 2) % 12 + 1, 1)
            w.flush()
    print("escrito", f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
