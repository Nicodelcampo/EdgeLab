#!/usr/bin/env python3
"""Spread de CFD de índices de EE. UU. (Dukascopy, ask-bid) por hora de Nueva York, en una muestra de días DESC/REP de A5.

  python tools/spread_cfd_indices_20261216.py     # -> docs/research/spread_cfd_indices_20261216/RESULTADO.json

Es una medición de costo, sin retornos: no cuenta pruebas. Muestra fija: uno de cada 4 días de lunes a jueves con bloque DESC o REP, 2019-01 a
2026-08. US30, US500 y US100 salen de las velas M1 bid+ask que baja nt8_tools/jforex/HD_USA.java en JForex; US2000, de los ticks locales.
Si falta algún índice, se detiene: no se publica una tabla parcial."""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT), str(ROOT / "tools")):
    if _p not in sys.path: sys.path.insert(0, _p)

from dukascopy_descarga import leer_jforex_bin  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

OUT = ROOT / "docs/research/spread_cfd_indices_20261216"; BASE = Path("E:/dukascopy_desarrollo"); TICKS = BASE / "USSC2000IDXUSD/ticks"; MIN_DIAS = 200
SIM = {"US30": "USA30IDXUSD", "US500": "USA500IDXUSD", "US100": "USATECHIDXUSD"}
HORAS = {"15:59": 959, "16:30": 990, "18:05": 1085, "18:15": 1095, "18:30": 1110}


def dias() -> list[dt.date]:
    d, o = dt.date(2019, 1, 1), []
    while d < dt.date(2026, 9, 1):
        if d.weekday() < 4 and a5_bloque(int(d.strftime("%Y%m%d"))) in ("DESC", "REP"): o.append(d)
        d += dt.timedelta(1)
    return o[::4]


def medir(t_ns, bid, ask, d) -> list[dict]:
    """Última cotización de los 5 minutos que terminan en cada hora (inclusive ese minuto), en pb del precio medio."""
    t = pd.to_datetime(np.asarray(t_ns, np.int64), unit="ns", utc=True).tz_convert("America/New_York"); m = np.asarray(t.hour * 60 + t.minute)
    ok = np.asarray(t.date) == d; o = []
    for h, x in HORAS.items():
        i = np.flatnonzero(ok & (m <= x) & (m > x - 5))
        if len(i): b, a = float(bid[i[-1]]), float(ask[i[-1]]); o.append(dict(dia=d.isoformat(), hora=h, pb=(a - b) / (0.5 * (a + b)) * 1e4, puntos=a - b))
    return o


def main() -> int:
    D = dias(); filas = []
    for n, s in SIM.items():
        # 18:30 NY es 22:30 o 23:30 UTC: alcanza con el archivo del día UTC de la fecha
        ar = [(d, BASE / s / "m1" / f"{d.isoformat()}.csv") for d in D]; ar = [(d, p) for d, p in ar if p.exists()]
        if len(ar) < MIN_DIAS: raise SystemExit(f"{n}: hay {len(ar)} de {len(D)} días de la muestra en {BASE / s / 'm1'}; bajar con nt8_tools/jforex/HD_USA.java")
        for d, p in ar:
            x = pd.read_csv(p, usecols=["t", "bc", "ac"]); filas += [dict(act=n, **f) for f in medir(x.t.to_numpy(np.int64) * 10**9, x.bc.to_numpy(float), x.ac.to_numpy(float), d)]
        print(n, sum(f["act"] == n for f in filas), flush=True)
    for d in D:
        p = TICKS / f"{d.isoformat()}.bin"
        if p.exists():
            x = leer_jforex_bin(p); filas += [dict(act="US2000", **f) for f in medir(x.time_utc_ns, x.bid.to_numpy(float), x.ask.to_numpy(float), d)]
    F = pd.DataFrame(filas); F["anio"] = F.dia.str[:4]; F.round(4).to_csv(OUT / "MUESTRA.csv.gz", index=False)
    g = lambda G: dict(n=int(len(G)), mediana=round(float(G.pb.median()), 2), p90=round(float(G.pb.quantile(.9)), 2), media=round(float(G.pb.mean()), 2))
    R = dict(dias=len(D), unidad="pb del precio, ask-bid completo", por_hora={a: {h: g(G) for h, G in A.groupby("hora")} for a, A in F.groupby("act")},
             mediana_1805_por_anio={a: {y: round(float(v), 2) for y, v in A[A.hora == "18:05"].groupby("anio").pb.median().items()} for a, A in F.groupby("act")})
    R["ida_y_vuelta_pb"] = {a: round(0.5 * (R["por_hora"][a]["18:05"]["media"] + R["por_hora"][a]["15:59"]["media"]), 2) for a in R["por_hora"]}
    (OUT / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, indent=1)); return 0


if __name__ == "__main__":
    raise SystemExit(main())
