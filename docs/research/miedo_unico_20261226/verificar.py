"""Contraste con las operaciones registradas de PÁNICO y con velas crudas, y la forma «PÁNICO o dos avisos». Uso: verificar.py"""
# K68: excluye — hereda las sesiones ya filtradas de medir.py.
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from edgelab import costos, holdout
from edgelab.sdk import senales as Q

AQUI = Path(__file__).resolve().parent

if __name__ == "__main__":
    O = pd.read_csv(AQUI / "operaciones.csv.gz"); O["y"] = O["b-330"]; T = O[O.v_panico & O.v_prima & O.v_sesgo]; assert {holdout.a5_bloque(int(x)) for x in O.ses.unique()} == {"DESC"}
    R = pd.read_csv(AQUI.parents[1] / "estrategias" / "PANICO.csv.gz"); e = pd.to_datetime(R.entra_ny); R["ses"] = (e + pd.Timedelta(hours=6)).dt.strftime("%Y%m%d").astype(int); R["pts"] = R.precio_salida - R.precio_entrada; O["u"] = O.mercado.map({s: costos.friccion_rt_puntos(s) for s in O.mercado.unique()}) / O.costo; J = O[O.panico].merge(R, on=["mercado", "ses"], how="left"); print(f"PÁNICO: {O.panico.sum()} operaciones, {J.pts.notna().sum()} están en el registro; correlación con sus puntos en rangos {np.corrcoef(J.y[J.pts.notna()], (J.pts / J.u)[J.pts.notna()])[0, 1]:.3f}")
    M = Q.cargar("NQ"); g = O[O.mercado == "NQ"].sample(8, random_state=2); mal = 0                                   # a mano, sin las funciones del SDK
    for r in g.itertuples(): i = int(np.flatnonzero(M.ses == r.ses)[0]); H = np.nanmax(M.H[i - 1, :1379]); L = np.nanmin(M.L[i - 1, :1379]); w = [np.nanmax(M.H[k, :1379]) - np.nanmin(M.L[k, :1379]) for k in range(max([i - 20] + [k for k in range(i - 20, i + 1) if not M.contigua[k]]), i)]; j = 30 + int(np.flatnonzero(np.isfinite(M.O[i, 30:36]))[0]); q = 1315 + int(np.flatnonzero(np.isfinite(M.O[i, 1315:1321]))[0]); y, l = (M.O[i, q] - M.O[i, j]) / np.mean(w), (M.C[i, :30][np.isfinite(M.C[i, :30])][-1] - (H + L) / 2) / (H - L); mal += abs(l - r.lugar) > 1e-3 or abs(y - r.y) > 0.02; print(r.ses, f"lugar {l:+.3f} {r.lugar:+.3f} | bruto {y:+.4f} {r.y:+.4f}")
    print("diferencias:", mal); d = pd.read_csv(Path("config/series/opciones_diarias.csv")); d.index = pd.to_datetime(d.fecha.astype(str)); q = d.qqq_prima.dropna().rolling(252, min_periods=126).rank(pct=True); ses = pd.to_datetime(T.ses.astype(str)); ant = q.index.to_numpy()[np.searchsorted(q.index.to_numpy(), ses.to_numpy(), side="left") - 1]; print("prima recalculada con el dato de un día estrictamente anterior: coincide", f"{np.mean((q.loc[ant].to_numpy() > 0.8) == T.prima.to_numpy()):.1%}")
    meses = np.unique(T.ses // 100); n98 = 98; no = lambda x: x.groupby("ses").neto.mean()
    for n, x in {"PÁNICO": T[T.panico], "PÁNICO o prima+skew": T[T.panico | (T.prima & T.sesgo)], "2 o más avisos": T[T.cuantas >= 2], "única": T, "única, tamaño por avisos": T.assign(neto=T.neto * T.cuantas)}.items():
        s = no(x); m = s.groupby(lambda k: k // 100).sum().to_numpy(); m = np.r_[m, np.zeros(n98 - len(m))]; r = s[s.index >= 20200101]; z = s[s.index >= 20220101]; print(f"{n:26s} noches {len(s):3d} neto {s.mean():+.3f} t {s.mean() / s.std() * len(s) ** .5:+.1f} | 2020+ {r.mean():+.3f} (t {r.mean() / r.std() * len(r) ** .5:+.1f}) | 2022+ {z.mean():+.3f} ({len(z)}) | Sharpe mensual {m.mean() / m.std(ddof=1) * 12 ** .5:.2f}, t {m.mean() / m.std(ddof=1) * n98 ** .5:.2f}, por mes {m.mean():+.3f}")
