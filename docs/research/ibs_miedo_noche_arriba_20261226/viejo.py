"""Examen de los dos arreglos en SPY, DIA y QQQ diarios 1993-2005, que no eligieron nada. Sólo días DESC; el resto entra como pasado del indicador.
Escrito antes de mirar. Noche = cierre a apertura; día = apertura a cierre; compra al cierre del día de señal y sale al cierre (el diario no tiene 18:05). Costo 2 puntos básicos.
Se repite si: (1) NOCHE_ARRIBA con la mitad o más de los índices avisando gana más por día que cuando avisa uno solo (desde 1999-06, con los tres ETF); (2) IBS_CON_MIEDO con salida 0,7
gana más por día que con 0,5; (3) NOCHE_ARRIBA con el VIX sobre su media gana más que con el VIX debajo. Uso: viejo.py <carpeta con SPY.json, DIA.json, QQQ.json, VIX.json de Yahoo>."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from analizar import t_sem
from edgelab.holdout import a5_bloque


def leer(p):
    r = json.loads(Path(p).read_text())["chart"]["result"][0]; q = r["indicators"]["quote"][0]; f = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y%m%d").astype(int)
    d = pd.DataFrame({k: q[k] for k in ("open", "high", "low", "close")}, index=f).dropna(); d["aj"] = pd.Series(r["indicators"]["adjclose"][0]["adjclose"], index=f).reindex(d.index); return d[~d.index.duplicated()]


def main():
    C = Path(sys.argv[1]); v = leer(C / "VIX.json").close; rel = v / v.rolling(10, min_periods=6).mean(); X = {}
    for s in ("SPY", "DIA", "QQQ"):
        d = leer(C / f"{s}.json"); k = d.aj / d.close; pc = d.close.shift(1) * k.shift(1) / k; tr = np.maximum(d.high, pc) - np.minimum(d.low, pc); u = tr.rolling(20).mean().shift(1)
        X[s] = pd.DataFrame(dict(c=d.aj, a=d.open * k, u=u * k, ibs=(d.close - d.low) / (d.high - d.low).replace(0, np.nan), noche=(d.open - pc) / u, dia=(d.close - d.open) / u, vix=rel.reindex(d.index), desc=[a5_bloque(i) == "DESC" for i in d.index]), index=d.index)
    avisa = pd.concat([((x.noche > .3) & (x.dia < -.3)).astype(float) for x in X.values()], axis=1); cuantos = avisa.sum(axis=1).where(avisa.notna().all(axis=1) & (avisa.index >= 19990601))
    def corre(act, thr, tope=5, manana=False):
        o = []
        for s, x in X.items():
            a = act(x, cuantos.reindex(x.index)).to_numpy(bool); b = x.ibs.to_numpy(); q = x.desc.to_numpy(); c = x.c.to_numpy(); u = x.u.to_numpy(); libre = 0
            for i in np.flatnonzero(a & np.isfinite(u)):
                if i < libre or i + tope >= len(x) or not q[i:i + tope + 1].all(): continue
                j = next((j for j in range(i + 1, i + tope) if b[j] > thr), i + tope); libre = j; o.append((x.index[i], s, (c[j] - (x.a.to_numpy()[i + 1] if manana else c[i])) / u[i] - 2e-4 * c[i] / u[i], j - i))
        return pd.DataFrame(o, columns=["fecha", "s", "R", "dias"])
    N = lambda x: (x.noche > .3) & (x.dia < -.3); I = lambda x: (x.ibs < .3) & (x.vix >= 1.1); m = lambda n: (lambda x, k: N(x) & n(k)); out = []
    for n, a, h in (("NOCHE base", lambda x, k: N(x), .7), ("NOCHE desde 1999-06", m(lambda k: k >= 1), .7), ("  avisan 2 o 3", m(lambda k: k >= 2), .7), ("  avisa uno solo", m(lambda k: k == 1), .7), ("NOCHE vix>=media", lambda x, k: N(x) & (x.vix >= 1), .7), ("NOCHE vix<media", lambda x, k: N(x) & (x.vix < 1), .7), ("misma caída, noche no subió", lambda x, k: (x.noche <= 0) & (x.dia < -.3), .7),
                    ("IBS miedo salida .5", lambda x, k: I(x), .5), ("IBS miedo salida .7", lambda x, k: I(x), .7), ("IBS sin miedo salida .5", lambda x, k: (x.ibs < .3) & (x.vix < 1), .5), ("IBS sin miedo salida .7", lambda x, k: (x.ibs < .3) & (x.vix < 1), .7), ("cualquier día", lambda x, k: x.vix > 0, .7)):
        o = corre(a, h); g = o.groupby("fecha").R.mean(); out.append(dict(regla=n, ops=len(o), dias=len(g), neto_dia=g.mean(), t=t_sem(g), por_op=o.R.mean(), hasta1999=g[g.index < 20000000].mean(), desde2000=g[g.index >= 20000000].mean()))
    for n, a in (("NOCHE base, entra a la apertura siguiente", lambda x, k: N(x)), ("NOCHE vix>=media, apertura siguiente", lambda x, k: N(x) & (x.vix >= 1))): o = corre(a, .7, manana=True); g = o.groupby("fecha").R.mean(); out.append(dict(regla=n, ops=len(o), dias=len(g), neto_dia=g.mean(), t=t_sem(g), por_op=o.R.mean(), hasta1999=g[g.index < 20000000].mean(), desde2000=g[g.index >= 20000000].mean()))
    g = corre(lambda x, k: N(x), .7).groupby("fecha").R.mean(); a = (rel.reindex(g.index) >= 1).to_numpy(); r = g.to_numpy(); dif = lambda q: r[q].mean() - r[~q].mean(); rng = np.random.default_rng(1); print(f"VIX sobre su media menos debajo: {dif(a):+.3f}, p {np.mean([dif(rng.permutation(a)) >= dif(a) for _ in range(10000)]):.3f}")
    T = pd.DataFrame(out).round(3); print(T.to_string(index=False)); T.to_csv(Path(__file__).parent / "VIEJO.csv", index=False, lineterminator="\n")


if __name__ == "__main__": main()
