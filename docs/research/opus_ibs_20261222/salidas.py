"""Paso 6: salida «primer cierre con ganancia» (GANA) contra la original (IBS > 0,5), en futuros con vecinos y, sin elegir nada, en 11 ETF (DESC). Uso: python salidas.py <carpeta_temporal>"""
import sys, json, contextlib, io, os
from pathlib import Path
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()): import swing as W
from edgelab import holdout
from edgelab.sdk.stats import bootstrap_p_mensual, mdd_acumulado, bloques_contiguos
E = {}
for s in ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "EFA", "EEM"):
    r = Path(os.environ["EDGELAB_DATOS"]) / "fabrica_primas_prop" / f"{s}.parquet"; f = pd.read_parquet(r, columns=["fecha"]).fecha.unique(); ok = [int(x) for x in f if int(x) < 20261001 and holdout.a5_bloque(int(x)) == "DESC"]
    d = pd.read_parquet(r, columns=["fecha", "h", "l", "c"], filters=[("fecha", "in", ok)]).sort_values("fecha").reset_index(drop=True); b = bloques_contiguos(d.fecha.to_numpy(np.int64), np.array(["DESC"] * len(d)))
    E[s] = dict(f=d.fecha.to_numpy(), b=b, c=d.c.to_numpy(float), ibs=((d.c - d.l) / (d.h - d.l).where(d.h > d.l)).to_numpy(), u=(d.h - d.l).rolling(20, min_periods=15).mean().shift(1).to_numpy())
F = {}
for s in W.IND:
    d = W.X[s]; malo = (~d.contigua | d.empalme).to_numpy(); F[s] = dict(f=d.ses.to_numpy(), b=np.cumsum(malo), c=d.c.to_numpy(), ibs=d.ibs.to_numpy(), u=d.u.to_numpy(), k=W.costos.friccion_rt_puntos(W.MICRO[s], "base"), ka=W.costos.friccion_rt_puntos(W.MICRO[s], "adverso"))
R = dict(ORIG=lambda i, g: i > .5, GANA=lambda i, g: g > 0, O=lambda i, g: (i > .5) | (g > 0), Y=lambda i, g: (i > .5) & (g > 0))
def corre(U, t, regla, tope):
    T = []
    for s, x in U.items():
        c, i_, u, b, n = x["c"], x["ibs"], x["u"], x["b"], len(x["c"]); lib = 0
        for i in np.flatnonzero((i_ < t) & np.isfinite(u)):
            if i < lib or i + tope >= n or b[i + tope] != b[i]: continue
            j = next((j for j in range(i + 1, i + tope) if np.isfinite(c[j]) and R[regla](i_[j], c[j] - c[i])), i + tope)
            if not np.isfinite(c[j]): continue
            k, ka = (x["k"], x["ka"]) if "k" in x else (.0002 * c[i], .0005 * c[i]); g = c[j] - c[i]; T.append((s, x["f"][j], j - i, g / u[i], (g - k) / u[i], (g - ka) / u[i])); lib = j
    return pd.DataFrame(T, columns=["m", "fs", "dias", "bruto", "neto", "adv"])
out = {}; f3 = lambda x: round(float(x), 3)
for nom, U in (("FUT", F), ("ETF", E)):
    meses = np.unique(np.concatenate([x["f"] for x in U.values()]) // 100); nm = np.array([sum((x["f"] // 100 == a).any() for x in U.values()) for a in meses])
    for t in (.10, .15, .20, .25):
        for tope in (3, 5, 8):
            M = {}
            for g in R if tope == 5 else ("ORIG", "GANA"):
                T = corre(U, t, g, tope); m = M[g] = T.assign(me=T.fs // 100).groupby("me").neto.sum().reindex(meses, fill_value=0).to_numpy() / nm
                z = out[f"{nom}_IBS{int(t*100)}_T{tope}_{g}"] = dict(ops=len(T), dias=f3(T.dias.mean()), bruto=f3(T.bruto.mean()), neto=f3(T.neto.mean()), adv=f3(T.adv.mean()), R_mes=f3(m.mean()), sharpe=f3(W.sh(m)), sh22=f3(W.sh(m[meses >= 202201])), mdd=f3(mdd_acumulado(m)), peor=f3(m.min()), peor_op=f3(T.neto.min()), acierto=f3((T.neto > 0).mean()))
                if g != "ORIG": z["dif_vol"] = f3((m / m.std() * M["ORIG"].std() - M["ORIG"]).mean()); z["p_dif"] = round(bootstrap_p_mensual(m / m.std() * M["ORIG"].std() - M["ORIG"]), 3)
Path(__file__).with_name("RESULTADOS_SALIDAS.json").write_text(json.dumps(out, indent=0), encoding="utf-8"); pd.set_option("display.width", 220); print(pd.DataFrame(out).T.to_string())
