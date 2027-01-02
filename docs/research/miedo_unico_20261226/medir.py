"""Regla única de miedo contra PÁNICO sola, noches sin aviso y señales de opciones corridas en el tiempo. Uso: medir.py"""
# K68: excluye — ni la sesión del empalme ni la siguiente (el rango de ayer sería de otro contrato).
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab import costos
from edgelab.sdk import senales as Q
from edgelab.sdk.senales import M0, ancho_sesion

AQUI = Path(__file__).resolve().parent; NUCLEO = ("ES", "NQ", "YM", "RTY")


def mercado(s: str) -> pd.DataFrame:
    M = Q.cargar(s); u = ancho_sesion(M); H, L = M.rango(M0, 1019); si = lambda d: np.asarray(d["activa"], bool) & np.asarray(d["valida"], bool); z = M.primera(M.O, 955, 5); D = pd.DataFrame(dict(mercado=s, ses=M.ses, panico=si(Q.panico(M)), v_panico=Q.panico(M)["valida"]))
    for n, k in (("prima", dict(columna="qqq_prima", memoria="serie")), ("sesgo", dict(columna="skew25"))): x = Q.opciones_diarias(M, **k); D[n] = si(x); D["v_" + n] = x["valida"]
    for h in (-330, -300, -240): D[f"b{h}"] = (z - M.primera(M.O, h, 5)) / u
    p = M.ultimo(-330); D["lugar"] = (p - (M.previo(H) + M.previo(L)) / 2) / M.previo(H - L); c = costos.friccion_rt_puntos(s); D["costo"] = c / u; ok = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]] & (M.bloque == "DESC") & np.isfinite(u); return D[ok & D.lugar.notna() & D["b-330"].notna()]


def sh(m: pd.Series) -> float: return float(m.mean() / m.std() * np.sqrt(12))


def linea(n: str, s: pd.Series) -> dict:
    r = lambda a, b: s[(s.index >= a) & (s.index < b)]; t = lambda x: x.mean() / x.std() * np.sqrt(len(x)) if len(x) > 5 else np.nan
    return dict(grupo=n, noches=len(s), neto=s.mean(), t=t(s), gana=(s > 0).mean(), sin_5=s.sort_values().iloc[:-5].mean(), n_2020=len(r(20200101, 1e9)), neto_2020=r(20200101, 1e9).mean(), t_2020=t(r(20200101, 1e9)), neto_2022=r(20220101, 1e9).mean(), peor=s.min())


if __name__ == "__main__":
    pd.set_option("display.width", 230, "display.max_columns", 40)
    with ProcessPoolExecutor(3) as ex: D = pd.concat(ex.map(mercado, (*NUCLEO, "EMD")), ignore_index=True)
    D["neto"] = D["b-330"] - D.costo; D["opc"] = D.prima | D.sesgo; D["abajo"] = D.lugar < 0; D["cuantas"] = D[["panico", "prima", "sesgo"]].sum(axis=1); todo = D; T = D[D.v_panico & D.v_prima & D.v_sesgo]; print("sesiones con las tres señales:", {s: (len(g), int(g.ses.min()), int(g.ses.max())) for s, g in T.groupby("mercado")}, "costo mediano", D.groupby("mercado").costo.median().round(3).to_dict())
    N, E = T[T.mercado != "EMD"], T[T.mercado == "EMD"]; noche = lambda d, c="neto": d.groupby("ses")[c].mean(); u = N[N.abajo & (N.panico | N.opc)]; p = N[N.abajo & N.panico]
    G = {"REGLA ÚNICA": u, "PÁNICO sola, abajo": p, "PÁNICO sola, sin mirar el lugar": N[N.panico], "agregadas por opciones (sin PÁNICO)": N[N.abajo & ~N.panico & N.opc], "  sólo prima": N[N.abajo & ~N.panico & N.prima & ~N.sesgo], "  sólo skew": N[N.abajo & ~N.panico & ~N.prima & N.sesgo], "  prima y skew": N[N.abajo & ~N.panico & N.prima & N.sesgo], "PÁNICO con opciones": p[p.opc], "PÁNICO sin opciones": p[~p.opc], "abajo, sin ningún aviso": N[N.abajo & ~N.panico & ~N.opc], "arriba, con aviso": N[~N.abajo & (N.panico | N.opc)], "arriba, sin aviso": N[~N.abajo & ~N.panico & ~N.opc]}
    for k in (1, 2, 3): G[f"abajo, {k} avisos"] = N[N.abajo & (N.cuantas == k)]
    e = E[E.abajo]; G |= {"EMD: regla única": e[e.panico | e.opc], "EMD: agregadas por opciones": e[~e.panico & e.opc], "EMD: abajo, sin aviso": e[~e.panico & ~e.opc]}
    R = [linea(k, noche(g)) for k, g in G.items()]; a = N[N.abajo & ~N.panico & N.opc]
    for h, n in ((-300, "19:00"), (-240, "20:00")):
        for g, x in (("única", u), ("agregadas", a)): R.append(linea(f"{g}, entra {n}", noche(x.assign(neto=x[f"b{h}"] - x.costo).dropna(subset=["neto"]))))
    for k in (-0.25, -0.1, 0.1, 0.25): R.append(linea(f"agregadas, lugar < {k}", noche(N[(N.lugar < k) & ~N.panico & N.opc])))
    for s in NUCLEO: R.append(linea(f"única en {s}", noche(u[u.mercado == s]))); R.append(linea(f"agregadas en {s}", noche(a[a.mercado == s])))
    R = pd.DataFrame(R); R.to_csv(AQUI / "medidas.csv", index=False, float_format="%.4f"); print(R.round(3).to_string(index=False))
    meses = np.unique(N.ses // 100); mes = lambda d: noche(d).groupby(lambda x: x // 100).sum().reindex(meses, fill_value=0.0); A, B = mes(u), mes(p); print(f"\n{len(meses)} meses. Sharpe mensual: única {sh(A):.2f}, PÁNICO {sh(B):.2f}; desde 2020: {sh(A[A.index >= 202001]):.2f} y {sh(B[B.index >= 202001]):.2f}; noches por mes {noche(u).size / len(meses):.1f} y {noche(p).size / len(meses):.1f}; t mensual única {A.mean() / A.std() * np.sqrt(len(A)):.2f}, PÁNICO {B.mean() / B.std() * np.sqrt(len(B)):.2f}")
    r = np.random.default_rng(1); ix = r.integers(0, len(meses), (4000, len(meses))); a_, b_ = A.to_numpy()[ix], B.to_numpy()[ix]; d = (a_.mean(1) / a_.std(1) - b_.mean(1) / b_.std(1)) * np.sqrt(12); print(f"diferencia de Sharpe sorteando meses: {np.quantile(d, .05):+.2f} a {np.quantile(d, .95):+.2f}; mayor que cero {np.mean(d > 0):.0%}")
    dias = np.unique(N.ses); O = N.groupby("ses").opc.max().reindex(dias).to_numpy(); n = N.assign(i=np.searchsorted(dias, N.ses)); real, real_a = sh(A), noche(a).mean(); f = []
    for k in r.integers(60, len(dias) - 60, 500): o = np.roll(O, k)[n.i]; x, y = n[n.abajo & (n.panico | o)], n[n.abajo & ~n.panico & o]; f.append((sh(mes(x)), noche(y).mean()))
    f = np.array(f); print(f"señales de opciones corridas en el tiempo, 500 veces: Sharpe de la unión p50 {np.median(f[:, 0]):.2f}, p95 {np.quantile(f[:, 0], .95):.2f}, real {real:.2f} (le gana a {np.mean(f[:, 0] < real):.1%}); neto de las agregadas p50 {np.median(f[:, 1]):+.3f}, p95 {np.quantile(f[:, 1], .95):+.3f}, real {real_a:+.3f} (le gana a {np.mean(f[:, 1] < real_a):.1%})")
    print(pd.DataFrame(dict(unica=noche(u).groupby(lambda x: x // 10000).agg("sum"), panico=noche(p).groupby(lambda x: x // 10000).agg("sum"), agregadas=noche(a).groupby(lambda x: x // 10000).agg("sum"), n_agregadas=noche(a).groupby(lambda x: x // 10000).size())).round(2).T.to_string())
    todo.drop(columns=["b-300", "b-240"]).query("mercado != 'EMD' and abajo and (panico or opc)").to_csv(AQUI / "operaciones.csv.gz", index=False, float_format="%.5f")
