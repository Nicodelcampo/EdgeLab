"""Controles duros de la pista del yen: (1) nulo de selección: elegir en impares los 2 mejores días del mes entre los 31 y medir en el resto; (2) feriados japoneses y días sin fix; (3) la misma ventana a otras horas del día."""
import warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from flujos import *
from yen2 import pagos, reg, costo
p = panel("usdjpy"); an = p.ses // 10000; fix = p.hora("Asia/Tokyo", 9, 55); g = -(p.px(120) - p.px(fix)) / p.u; ok = np.isfinite(g) & np.isfinite(p.u); imp = (an % 2 == 1) & (an <= 2019)
# (1) por día del mes (con corrimiento al viernes); 0 = último
M = {("último" if a == 0 else str(a)): pagos(p, () if a == 0 else (a,), a == 0) for a in range(0, 29)}
T = pd.DataFrame({k: dict(elec=g[m & ok & imp].mean(), prueba=g[m & ok & ~imp].mean(), t_elec=g[m & ok & imp].mean() / g[m & ok & imp].std() * (m & ok & imp).sum() ** .5, t_prueba=g[m & ok & ~imp].mean() / g[m & ok & ~imp].std() * (m & ok & ~imp).sum() ** .5) for k, m in M.items()}).T
T.round(4).to_csv(AQUI / "T13_YEN_DIA_DEL_MES.csv"); print(T.sort_values("elec", ascending=False).head(8).round(3).to_string()); print("puesto en la prueba:", T.prueba.rank(ascending=False)[["25", "último"]].to_dict(), "de", len(T))
# (2) permutación: 2 días de cada mes al azar, 5.000 veces
rng = np.random.default_rng(7); mes = p.ses // 100; idx = np.flatnonzero(ok); grupos = [idx[mes[idx] == m] for m in np.unique(mes[idx])]; K = pagos(p, (25,), True) & ok; real = g[K].mean(); n = [int(K[x].sum()) for x in grupos]
z = np.array([np.concatenate([rng.choice(x, k, replace=False) for x, k in zip(grupos, n) if k]).tolist() for _ in range(5000)]); az = g[z].mean(1); print("real", round(real, 4), "azar medio", round(az.mean(), 4), "máximo de 5.000", round(az.max(), 4), "p", (np.sum(az >= real) + 1) / 5001)
# (3) misma duración, otras horas de entrada
dur = np.nanmedian(120 - fix); F = {}
for h in range(-355, 700, 60): d = op(p, h, h + dur, np.where(K, -1, 0)); F[f"{h // 60 % 24:02d}:{h % 60:02d}"] = (round(d.g.mean(), 3), round(d.g.mean() / d.g.std() * len(d) ** .5, 1))
print("a otras horas de NY, misma duración:", F)
# (4) feriados de Tokio aproximados por actividad: movimiento de 08:55 a 10:55 contra lo normal
act = np.nanmean(np.abs(np.diff(p.P[:, 115:175], axis=1)), 1) / p.u; q = np.nanquantile(act[K], [.33, .67]); print("bruto según actividad de la mañana de Tokio (se conoce tarde; descriptivo):", [round(np.nanmean(g[K & (act <= q[0])]), 3), round(np.nanmean(g[K & (act > q[0]) & (act <= q[1])]), 3), round(np.nanmean(g[K & (act > q[1])]), 3)])
pre = (p.px(fix) - p.px(p.hora("Asia/Tokyo", 8, 0))) / p.u; print("según lo subido antes del fix (08:00-09:54; se conoce al entrar): subió", round(np.nanmean(g[K & (pre > 0)]), 3), "bajó", round(np.nanmean(g[K & (pre <= 0)]), 3))
