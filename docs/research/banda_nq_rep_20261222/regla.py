"""BANDA_NQ_REP_20261222: ruptura de la banda de ruido del Nasdaq con arrastre y freno tras la primera pérdida del día.

K68: excluye nada — cada operación abre y cierra en la misma sesión; el empalme sólo toca el cierre previo que entra en la banda.
La banda usa días anteriores de cualquier bloque como dato pasado; sólo se calculan resultados de los días de `bloques`."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DIR.parents[2]))
from edgelab.costos import friccion_rt_puntos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

DATOS = "E:/EdgeLab-turnos/flujo_20261222/datos/m1nt8_v2/NQ_M1_nonadj_utc.parquet"


@njit
def salir(o, h, l, i, j, s, stop, trail):
    """Entra en la apertura de i; manda el nivel que se toque primero y, en la misma vela, el más lejano; sale en la apertura de j."""
    p = o[i]; ref = p; fijo = p - s * stop
    for k in range(i, j):
        lv = ref - s * trail; toca_f = (l[k] <= fijo) if s > 0 else (h[k] >= fijo); toca_t = (l[k] <= lv) if s > 0 else (h[k] >= lv)
        if toca_f: return ((fijo if k == i else (min(o[k], fijo) if s > 0 else max(o[k], fijo))) - p) * s, k
        if toca_t: return ((min(o[k], lv) if s > 0 else max(o[k], lv)) - p) * s, k
        ref = max(ref, h[k]) if s > 0 else min(ref, l[k])
    return (o[j] - p) * s, j


def operaciones(bloques: tuple[str, ...], freno: bool = True, inst: str = "MNQ") -> pd.DataFrame:
    m = pd.read_parquet(DATOS, columns=["open", "high", "low", "close"], filters=[("datetime", ">=", pd.Timestamp("2016-06-01")), ("datetime", "<", pd.Timestamp("2026-09-30 22:00"))])
    ts = m.index.as_unit("ns").asi8; o, h, l = (m[c].to_numpy(float).copy() for c in ("open", "high", "low"))
    m.index = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    f = m.resample("5min").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna(); f.columns = list("ohlc"); pc = f.c.shift()
    f["atr"] = (np.maximum(f.h, pc) - np.minimum(f.l, pc)).rolling(14).mean(); f["sma"] = f.c.rolling(16).mean(); f["sma3"] = f.sma.shift(3)
    f["hh"] = f.h.shift(1).rolling(8).max(); f["ll"] = f.l.shift(1).rolling(8).min(); f["mi"] = f.index.hour * 60 + f.index.minute; f["dia"] = f.index.normalize()
    r = f[(f.mi >= 570) & (f.mi < 960) & (f.index.dayofweek < 5)].copy(); g = r.groupby("dia"); ab, previo, ultima = g.o.first(), g.c.last().shift(1), g.mi.max()
    r["mov"] = (r.c / r.dia.map(ab) - 1).abs(); sig = r.pivot_table(index="dia", columns="mi", values="mov").rolling(14, min_periods=10).mean().shift(1).stack()
    r["sig"] = sig.reindex(pd.MultiIndex.from_arrays([r.dia, r.mi])).to_numpy(); a, b = r.dia.map(ab), r.dia.map(previo)
    r["ub"], r["lb"] = np.maximum(a, b) * (1 + r.sig), np.minimum(a, b) * (1 - r.sig); c1, c2 = friccion_rt_puntos(inst, "base"), friccion_rt_puntos(inst, "adverso"); out = []
    ns = lambda d, x: (d + pd.Timedelta(minutes=int(x))).tz_localize("America/New_York").tz_convert("UTC").as_unit("ns").value
    for d, x in r.groupby("dia"):
        fecha = int(d.strftime("%Y%m%d")); blq = a5_bloque(fecha)
        if blq not in bloques or not 20180101 <= fecha <= 20260930 or ultima[d] < 955: continue
        rng = np.random.default_rng(fecha); fin = min(np.searchsorted(ts, ns(d, 955)), len(ts) - 1); libre, adentro, perdio = 0, True, False
        def fila(clase, w, lado):
            i = np.searchsorted(ts, ns(d, w.mi + 5)); st = 2 * w.atr; pnl, k = salir(o, h, l, i, fin, lado, st, 3.5 * w.atr)
            out.append((fecha, blq, clase, lado, ts[i], st, pnl / st, c1 / st, (pnl - c1) / st, (pnl - c2) / st, k < fin)); return pnl - c1, ts[k] + 1
        y = x[(x.mi + 5 >= 580) & (x.mi + 5 <= 895) & np.isfinite(x.sig) & np.isfinite(x.atr)]
        for w in x.itertuples():
            if w.lb <= w.c <= w.ub: adentro = True
            if not 580 <= w.mi + 5 <= 895 or not np.isfinite(w.sig) or not np.isfinite(w.atr) or not adentro or ns(d, w.mi + 5) < libre or (freno and perdio): continue
            lado = 1 if w.c > w.ub and w.c > w.sma > w.sma3 and w.c > w.hh else -1 if w.c < w.lb and w.c < w.sma < w.sma3 and w.c < w.ll else 0
            if lado: neto, libre = fila("EVENTO", w, lado); adentro = False; perdio |= neto < 0
        if len(y):                                              # placebo: cuatro entradas por día a hora y lado al azar, con las mismas salidas
            for w in y.iloc[rng.choice(len(y), min(4, len(y)), replace=False)].itertuples(): fila("NADA", w, int(rng.choice([-1, 1])))
    return pd.DataFrame(out, columns=["fecha", "bloque", "clase", "lado", "entrada_ns", "riesgo_pts", "bruto", "costo", "R", "R_adv", "stop"])


def main():
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.sdk import regla_fija as RF
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura de REP es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", RF.ROOT): raise SystemExit("K51: la campaña no está contada")
    L, fam = LibroLord(), "BANDA_RUIDO_INTRADIA"; L.reservar(fam, DIR.name); R = RF.correr(DIR, lambda: {"BANDA_NQ": operaciones(("DESC", "REP"))}, extra=dict(primarias=["BANDA_NQ"]))
    R["lord"] = L.resolver(fam, DIR.name, [("BANDA_NQ", R["REP"]["BANDA_NQ"]["p"] if R["REP"] else 1.0)])
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, indent=1, ensure_ascii=False, default=float))


if __name__ == "__main__": main()
