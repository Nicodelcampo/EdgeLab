"""Mitad del rango de ayer, regla por regla, y rango angosto de ayer en el oro de madrugada contra horas vecinas. Uso: dos_pistas.py <carpeta T_*> <carpeta X_*>"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk import senales as Q
from edgelab.sdk.senales import M0, ancho_sesion


def resumen(neto, dia) -> str:
    s = pd.Series(np.asarray(neto)).groupby(np.asarray(dia)).mean(); return f"{len(neto):5d} ops {len(s):4d} días {s.mean():+.3f} t {s.mean() / s.std() * np.sqrt(len(s)):+.1f}" if len(s) > 5 else f"{len(neto):5d} ops"


if __name__ == "__main__":
    c, x = Path(sys.argv[1]), Path(sys.argv[2]); syms = sorted(f.stem[2:] for f in c.glob("T_*.parquet")); une = lambda d, p: pd.concat([pd.read_parquet(d / f"{p}_{s}.parquet") for s in syms], ignore_index=True); T, X = une(c, "T"), une(x, "X"); T["neto"] = T.bruto - T.costo; T["mitad"] = X["rango_1:centro"]; T["ancho"] = X["rango_1:ancho_area"]
    d = T[T.tipo.ne("generica") & T.familia.eq("noche o varios días") & T.mitad.notna()]; print("--- mitad del rango de ayer, a favor de la operación: abajo | arriba")
    for r, h in d.groupby("regla"):
        if len(h) >= 60: b = h.mitad < 0; n = h.ses >= 20200101; print(f"{r:22s} {b.mean():4.0%} abajo |", resumen(h.neto[b], h.ses[b]), "|", resumen(h.neto[~b], h.ses[~b]), "| desde 2020", resumen(h.neto[b & n], h.ses[b & n]), "|", resumen(h.neto[~b & n], h.ses[~b & n]))
    o = T[T.regla.eq("ORO_MADRUGADA") & T.ancho.notna()]; print("--- oro de madrugada por ancho de ayer (rangos medios)")
    for k in (0.4, 0.5, 0.6, 0.7, 0.8, 9): a = o.ancho < k; n = o.ses >= 20200101; print(f"< {k}:", resumen(o.neto[a], o.ses[a]), "| el resto", resumen(o.neto[~a], o.ses[~a]), "| desde 2020", resumen(o.neto[a & n], o.ses[a & n]), "| por lado", o.neto[a & (o.lado > 0)].mean().round(3), o.neto[a & (o.lado < 0)].mean().round(3))
    print("--- placebo: seguir en el oro (y la plata) el movimiento de las 6 horas previas y tenerlo 8 horas, entrando a otras horas; bruto con ayer angosto | ayer ancho")
    for s in ("GC", "SI"):
        M = Q.cargar(s); u = ancho_sesion(M); H, L = M.rango(M0, 1019); an = M.previo(H - L) / u * 0.7; ok = M.contigua & ~M.empalme
        for h in range(-60, 481, 60):
            p, a, z = M.primera(M.O, h, 10), M.primera(M.O, h - 300, 10), M.primera(M.O, h + 480, 10); m = (p - a) / u; sale = np.sign(m) * (z - p) / u; q = ok & np.isfinite(sale) & np.isfinite(an) & (np.abs(m) > 0.25); g = np.nanmedian(an[ok]); e = q & (an < g); f = q & (an >= g); print(f"{s} {h // 60 % 24:02d}:00", resumen(sale[e], M.ses[e]), "|", resumen(sale[f], M.ses[f]))
