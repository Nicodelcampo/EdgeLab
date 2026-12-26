"""Rehace la regla del gas desde el parquet crudo de un minuto (sin panel), con regla_fija.medir, placebo de los otros días, excursión adversa y stop de protección por vela de un minuto."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from edgelab import costos, holdout
from edgelab.sdk.datos import raiz_datos
from edgelab.sdk.regla_fija import medir, por_epoca
S = sys.argv[1] if len(sys.argv) > 1 else "NG"; LIQ = {"NG": "14:30", "CL": "14:30", "GC": "13:30", "SI": "13:25"}[S]
M = pd.read_parquet(raiz_datos() / "m1nt8" / f"{S}_M1_nonadj_utc.parquet"); t = pd.DatetimeIndex(M.pop("datetime") if "datetime" in M else M.index).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
f = (t + pd.Timedelta(hours=6)).strftime("%Y%m%d").astype(int).to_numpy(); B = {int(x): holdout.a5_bloque(int(x)) for x in np.unique(f)}; ok = np.array([B[int(x)] == "DESC" for x in f]); M = M[ok]; M.index = t[ok]; M["f"] = f[ok]
g = dict(list(M.groupby("f"))); F = sorted(g); filas = []; prevs = []
def antes(x, h):                                                        # último cierre conocido a la hora h (velas marcadas por su apertura)
    y = x[x.index < pd.Timestamp(str(x.f.iloc[0]) + " " + h)]; return y.close.iloc[-1] if len(y) else np.nan
rng_, mov = {}, {}
for d in F: x = g[d]; rng_[d] = x.high.max() - x.low.min(); mov[d] = antes(x, "16:55") - antes(x, LIQ)
for i, d in enumerate(F):
    if i < 61: continue
    p = F[i - 1]; dias = (pd.Timestamp(str(d)) - pd.Timestamp(str(p))).days; atr = np.mean([rng_[q] for q in F[i - 20:i]]); atrp = np.mean([rng_[q] for q in F[i - 21:i - 1]]); sd = np.std([mov[q] / np.mean([rng_[r] for r in F[max(0, j - 20):j]] or [np.nan]) for j, q in zip(range(i - 61, i - 1), F[i - 61:i - 1]) if j > 20 and np.isfinite(mov[q])] or [np.nan])
    x = g[d]; salto = abs(x.open.iloc[0] - g[p].close.iloc[-1]) / atr
    if dias > 4 or salto > 1.0 or not np.isfinite(mov[p]): continue        # empalmes: salto de reapertura mayor que un rango medio (criterio propio, distinto del panel)
    z_ = mov[p] / atrp / sd; ev = abs(z_) > .8; lado = np.sign(mov[p]) or 1; w = x[(x.index >= pd.Timestamp(str(d)) - pd.Timedelta(hours=5, minutes=30)) & (x.index < pd.Timestamp(str(d) + " 14:25"))]
    if len(w) < 30: continue
    en, sa = w.open.iloc[0], w.close.iloc[-1]; adv = ((w.low.min() - en) if lado > 0 else (en - w.high.max())) / atr; b = lado * (sa - en) / atr; c = costos.friccion_rt_puntos(S)
    filas.append(dict(fecha=d, bloque="DESC", clase="EVENTO" if ev else "NADA", lado=lado, bruto=b, costo=c / atr, R=b - c / atr, R_adv=b - costos.friccion_rt_puntos(S, "adverso") / atr, stop=False, adv=adv, usd=(b * atr - c) / costos.tick_size(S) * costos.tick_value_usd(S), atr_usd=atr / costos.tick_size(S) * costos.tick_value_usd(S)))
O = pd.DataFrame(filas); print(S, medir(O, "EVENTO", "DESC")); E = O[O.clase == "EVENTO"]; print(por_epoca(E))
print("excursión adversa (ATR) p50/p90/p95/peor", E.adv.quantile([.5, .1, .05, 0]).round(2).tolist(), "| USD por contrato", round(E.usd.mean(), 1), "| ATR en USD mediana 2022+", round(E[E.fecha > 20220000].atr_usd.median()))
for s in (.5, .75, 1., 1.5): r = np.where(E.adv <= -s, -s - 1.5 * E.costo, E.R); m = pd.Series(r).groupby(E.fecha.to_numpy() // 100).sum(); print(f"stop {s} ATR: neto {r.mean():+.4f}  t mensual {m.mean() / m.std() * len(m) ** .5:.2f}  tocados {(E.adv <= -s).mean():.2f}")
