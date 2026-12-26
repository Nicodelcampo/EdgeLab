"""¿El flujo de órdenes mejora a T, R, Z, V, A20, S, ORB_NQ y RUPTURA_PREVIA? Filtro, tamaño, demora, salida antes, sumar y reentrar. Sólo DESC. Uso: mejoras.py <carpeta con T.pkl … S.pkl> <carpeta de salida>
Dos flujos: el real por minuto (ticks, desde 2025-07) y uno estimado con la vela de un minuto, que llega hasta 2018. Todo se decide con minutos ya cerrados y se ejecuta en la apertura del siguiente.
K68: excluye — cada operación entra y sale en la misma sesión y contrato."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.costos import friccion_rt_puntos
from edgelab.holdout import a5_bloque
from edgelab.sdk import senales as Q
from edgelab.sdk import ticks

RAIZ = Path(__file__).resolve().parents[3]; MODULOS = ("T", "R", "Z", "V", "A20", "S"); PROPIAS = ("ORB_NQ", "RUPTURA_PREVIA"); IND = ("NQ", "ES", "YM", "RTY"); FIN = 1315          # columna de las 15:55
ac = lambda X: np.c_[np.zeros(len(X)), np.nancumsum(np.nan_to_num(X), 1)]


def estimado(M): r = M.H - M.L; return np.nan_to_num(M.V * np.where(r > 0, (M.C - M.O) / np.where(r > 0, r, 1), 0))


def real(s, ses, ncol):
    d = pd.read_parquet(RAIZ / "data" / ("zonas_ticks" if s in ("ES", "NQ") else "flujo_60s") / f"{s}__60s.parquet", columns=["session_date", "contract", "bucket_utc_ns", "volume", "trades", "signed_volume", "bid_ticks", "ask_ticks"])
    d["f"] = d.session_date.astype(str).str.replace("-", "").astype(int); c = ticks.sesiones(s).query("usable")[["ses", "contract"]].rename(columns=dict(ses="f")); d["contract"] = d.contract.astype(str).str.replace("_", " "); d = d.merge(c, on=["f", "contract"])          # contrato y sesiones del catálogo: decididos la víspera, sin roll
    t = pd.to_datetime(d.bucket_utc_ns, utc=True).dt.tz_convert("America/New_York"); c = ((t.dt.hour * 60 + t.dt.minute - 1080) % 1440).to_numpy(); q = np.isin(d.f, ses) & (c < ncol); d, c = d[q], c[q]; i = np.searchsorted(ses, d.f); R = {}
    for k, x in dict(F=d.signed_volume, V=d.volume, N=d.trades, S=d.ask_ticks - d.bid_ticks).items(): X = np.full((len(ses), ncol), np.nan); X[i, c] = x; R[k] = X
    return R


def operaciones(car, M):
    L = []; ny = lambda x: pd.to_datetime(x, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    for k in MODULOS: d = pd.read_pickle(Path(car) / f"{k}.pkl"); L.append(pd.DataFrame(dict(regla=k, s=d.side.astype(int), e=ny(d.entry_time_utc) - pd.Timedelta("1min"), x=ny(d.exit_time_utc) - pd.Timedelta("1min"), pe=d.entry_price, px=d.exit_price)))          # el módulo nombra la vela por su final
    for k in PROPIAS: d = pd.read_csv(RAIZ / f"docs/estrategias/{k}.csv.gz"); L.append(pd.DataFrame(dict(regla=k, s=np.where(d.lado == "COMPRA", 1, -1), e=pd.to_datetime(d.entra_ny), x=pd.to_datetime(d.sale_ny), pe=d.precio_entrada, px=d.precio_salida)))
    T = pd.concat(L, ignore_index=True); T["ses"] = (T.e + pd.Timedelta("6h")).dt.strftime("%Y%m%d").astype(int); T = T[T.ses.isin(M.ses) & (T.ses >= 20180101) & (T.ses.map(a5_bloque) == "DESC")].reset_index(drop=True); T["i"] = np.searchsorted(M.ses, T.ses)
    for a in "ex": T["c" + a] = (T[a].dt.hour * 60 + T[a].dt.minute - 1080) % 1440
    T["U"] = M.S.atr.to_numpy(float)[T.i]; T = T[(T.ce >= 30) & (T.cx >= T.ce) & (T.cx <= FIN + 65) & np.isfinite(T.U)].reset_index(drop=True); T["costo"] = friccion_rt_puntos("MNQ", "base") / T.U; T["y"] = T.s * (T.px - T.pe) / T.U - T.costo; return T


def t(v, d): v = np.asarray(v, float); q = np.isfinite(v); v, d = v[q], np.asarray(d)[q]; g = pd.Series(v - 0).groupby(d).sum(); return (np.nan, np.nan, len(v)) if len(v) < 15 else (v.mean(), g.sum() / np.sqrt((g ** 2).sum()) if (g ** 2).sum() else 0, len(v))


def rasgos(T, M, F, V, otros, extra):
    """Todo a favor de la operación y con minutos anteriores a la entrada."""
    i, e, s, u = T.i.to_numpy(), T.ce.to_numpy(), T.s.to_numpy(), T.U.to_numpy(); aF, aV = ac(F), ac(V); w = lambda A, n: A[i, e] - A[i, np.maximum(e - n, 0)]; X = {}; C = pd.DataFrame(M.C).ffill(axis=1).to_numpy(); p = lambda n: s * (C[i, e - 1] - C[i, np.maximum(e - 1 - n, 0)]) / u
    parte = lambda n: np.where(w(aV, n) > 0, s * w(aF, n) / np.where(w(aV, n) > 0, w(aV, n), 1), np.nan)
    for n in (1, 5, 15, 60): X[f"flujo {n}m"] = parte(n)
    X["flujo sesión"] = parte(1380); X["precio 5m"], X["precio 15m"] = p(5), p(15); r = lambda z: pd.Series(z).groupby(T.regla.to_numpy()).rank(pct=True).to_numpy()
    X["flujo menos precio 15m"] = r(X["flujo 15m"]) - r(X["precio 15m"]); hab = pd.DataFrame(np.lib.stride_tricks.sliding_window_view(np.c_[np.zeros((len(aV), 15)), aV], 16, 1)[:, :, [0, 15]] @ np.array([-1, 1])).shift(1).rolling(20, min_periods=8).mean().to_numpy(); X["volumen relativo 15m"] = w(aV, 15) / np.where(hab[i, e] > 0, hab[i, e], np.nan)
    aA = ac(np.abs(np.diff(C, axis=1, prepend=C[:, :1]))); X["volumen por recorrido 15m"] = w(aV, 15) / np.maximum(w(aA, 15) / u, 1e-6); L = []
    for G, W in otros: a, b = ac(G), ac(W); L.append(s * w(a, 15) / np.where(w(b, 15) > 0, w(b, 15), np.nan))
    X["flujo 15m de ES, YM y RTY"] = np.nanmean(L, 0)
    if extra is not None: X["tamaño medio 15m"] = w(ac(extra["V"]), 15) / w(ac(extra["N"]), 15); X["spread 15m"] = w(ac(extra["S"]), 15) / 15
    return {k: np.where(np.nan_to_num(w(aV, 15)) > 0, v, np.nan) for k, v in X.items()}


def acciones(T, M, F, V):
    """Lo que cambia por operación (en ATR, con su costo) contra la original. `flujo` usa el flujo; `precio` es el mismo cambio decidido sólo con precio; `reloj`, a ciegas."""
    n = len(T); i, e, x, s, u, k, y, pe, px = (T[c].to_numpy() for c in ("i", "ce", "cx", "s", "U", "costo", "y", "pe", "px")); O = pd.DataFrame(M.O).bfill(axis=1).to_numpy(); C = pd.DataFrame(M.C).ffill(axis=1).to_numpy(); aF, aV = ac(F), ac(V); N = O.shape[1]; R = {}
    hay = aV[i, e] - aV[i, np.maximum(e - 15, 0)] > 0
    fl = lambda a, b: np.where(aV[i, b] - aV[i, a] > 0, s * (aF[i, b] - aF[i, a]) / np.maximum(aV[i, b] - aV[i, a], 1), 0); sal = lambda c: s * (px - O[i, c]) / u          # desde la apertura de c hasta la salida original
    def demora(cond, tope, obligada):
        c = np.full(n, -1)
        for m in range(1, tope + 1): b = np.minimum(e + m, N - 1); q = (c < 0) & (b < x) & cond(b, m); c[q] = b[q]
        if obligada: b = np.minimum(e + tope, N - 1); q = (c < 0) & (b < x); c[q] = b[q]
        return np.where(c >= 0, sal(np.maximum(c, 0)) - k, 0.) - y
    for m in (1, 3, 5, 10): R[f"demora fija {m}m", "reloj"] = demora(lambda b, j, m=m: np.full(n, j == m), m, True)
    for tope in (10, 30):
        for ob in (True, False): z = f"espera hasta {tope}m" + ("" if ob else ", si no llega no opera"); R[z, "flujo"] = demora(lambda b, j: fl(b - np.minimum(3, j), b) > .05, tope, ob); R[z, "precio"] = demora(lambda b, j: s * (C[i, b - 1] - C[i, b - 1 - np.minimum(3, j)]) > 0, tope, ob)
        z = f"espera retroceso con apoyo {tope}m"; atras = lambda b: s * (C[i, b - 1] - pe) / u < -.02; R[z, "flujo"] = demora(lambda b, j: atras(b) & (fl(b - np.minimum(3, j), b) > .05), tope, True); R[z, "precio"] = demora(lambda b, j: atras(b), tope, True)
    for m in (5, 15, 30, 60):
        b = np.minimum(e + m, N - 1); viva = b < x; fue = s * (O[i, b] - pe) / u; f = fl(e, b); p = s * (C[i, b - 1] - pe) / u; cortar = lambda q: np.where(viva & q, -sal(b), 0.); mas = lambda q: np.where(viva & q, sal(b) - k, 0.)
        z = f"cortar a los {m}m si va en contra"; R[z, "flujo"] = cortar(f < 0); R[z, "precio"] = cortar(p < 0); R[z, "los dos"] = cortar((p < 0) & (f < 0)); R[f"cortar a los {m}m si el precio avanzó sin flujo", "flujo"] = cortar((p > 0) & (f < 0))
        z = f"sumar a los {m}m si va a favor"; R[z, "flujo"] = mas(f > 0); R[z, "precio"] = mas(p > 0); R[z, "los dos"] = mas((p > 0) & (f > 0)); R[f"sumar a los {m}m si perdió y el flujo lo apoya", "flujo"] = mas((p < 0) & (f > 0))
    d0 = np.abs(px - pe); perdio = (y < 0) & (x < FIN - 60) & (d0 > .02 * u)
    def reentrar(cond):
        g = np.zeros(n)
        for j in np.flatnonzero(perdio):
            for b in range(x[j] + 2, min(x[j] + 61, FIN - 30)):
                if not cond(j, b): continue
                en = O[i[j], b]; st = en - s[j] * d0[j]; mal = (M.L[i[j], b:FIN] <= st) if s[j] > 0 else (M.H[i[j], b:FIN] >= st); h = b + int(np.argmax(mal)) if mal.any() else -1; sa = O[i[j], FIN] if h < 0 else (min(st, M.O[i[j], h]) if s[j] > 0 else max(st, M.O[i[j], h])) if np.isfinite(M.O[i[j], h]) else st; g[j] = s[j] * (sa - en) / u[j] - k[j]; break
        return g
    fj = lambda j, b, m: s[j] * (aF[i[j], b] - aF[i[j], b - m]) / max(aV[i[j], b] - aV[i[j], b - m], 1); R["reentrar tras perder", "flujo"] = reentrar(lambda j, b: b >= x[j] + 5 and fj(j, b, 5) > .08); R["reentrar tras perder", "precio"] = reentrar(lambda j, b: b >= x[j] + 5 and s[j] * (C[i[j], b - 1] - C[i[j], b - 6]) / u[j] > .02); R["reentrar tras perder", "reloj"] = reentrar(lambda j, b: b == x[j] + 5)
    R["reentrar si recupera la entrada", "precio"] = reentrar(lambda j, b: s[j] * (C[i[j], b - 1] - pe[j]) > 0); R["reentrar si recupera la entrada", "flujo"] = reentrar(lambda j, b: s[j] * (C[i[j], b - 1] - pe[j]) > 0 and fj(j, b, 5) > .05)
    return {a: np.where(hay, v, np.nan) for a, v in R.items()}


if __name__ == "__main__":
    M = {s: Q.cargar_con_pasado(s, ("DESC",)) for s in IND}; A = M["NQ"]; T = operaciones(sys.argv[1], A); nc = A.O.shape[1]; E = {}
    for s, m in M.items(): f = pd.Series(range(len(m.ses)), m.ses).reindex(A.ses).to_numpy(); q = np.isfinite(f); E[s] = [np.zeros(A.O.shape), np.zeros(A.O.shape)]; E[s][0][q] = estimado(m)[f[q].astype(int)]; E[s][1][q] = np.nan_to_num(m.V)[f[q].astype(int)]
    G = {s: real(s, A.ses, nc) for s in IND}; con = np.flatnonzero(np.nansum(G["NQ"]["V"], 1) > 0); a, b = np.nan_to_num(G["NQ"]["F"])[con, 840:1315], E["NQ"][0][con, 840:1315]
    print("sesiones con ticks", len(con), "| parecido entre flujo real y estimado:", {n: round(np.corrcoef(a[:, :len(a[0]) // n * n].reshape(len(a), -1, n).sum(2).ravel(), b[:, :len(a[0]) // n * n].reshape(len(a), -1, n).sum(2).ravel())[0, 1], 2) for n in (1, 5, 15, 60)})
    tk = np.isin(T.i, con); viejo = ~tk; ses = T.ses.to_numpy(); print(T.assign(tk=tk).groupby("regla").agg(ops=("y", "size"), neto=("y", "mean"), con_ticks=("tk", "sum")).join(T[tk].groupby("regla").y.mean().rename("neto_ticks")).round(4).to_string())
    XR = rasgos(T, A, G["NQ"]["F"], np.nan_to_num(G["NQ"]["V"]), [(G[s]["F"], np.nan_to_num(G[s]["V"])) for s in IND[1:]], G["NQ"]); XE = rasgos(T, A, *E["NQ"], [E[s] for s in IND[1:]], None); L = []; y, reg = T.y.to_numpy(), T.regla.to_numpy(); G2 = {**{r: reg == r for r in dict.fromkeys(reg)}, "TODAS": np.ones(len(T), bool), "RUPTURAS (T, ORB, previa)": np.isin(reg, ["T", *PROPIAS])}
    media = {r: (y[reg == r].mean()) for r in dict.fromkeys(reg)}; yc = y - np.array([media[r] for r in reg])
    for nom in XR:
        fila = dict(cambio="tamaño: más con " + nom, segun="flujo" if "precio 5" not in nom and "precio 15m" != nom else "precio")
        for z, X, q in (("ticks", XR, tk), ("est_mismos", XE, tk), ("est_2018", XE, viejo)):
            if nom not in X: continue
            for g, h in G2.items():
                w = q & h & np.isfinite(X[nom]); r = pd.Series(X[nom][w]).groupby(reg[w]).rank(pct=True).to_numpy(); v = np.where(r > .5, 1, -1) * yc[w]; L.append({**fila, "grupo": g, "datos": z, **dict(zip(("suma", "t", "n"), t(v, ses[w])))})
    for z, Fl, q in (("ticks", (np.nan_to_num(G["NQ"]["F"]), np.nan_to_num(G["NQ"]["V"])), tk), ("est_mismos", E["NQ"], tk), ("est_2018", E["NQ"], viejo)):
        for (c, seg), v in acciones(T, A, *Fl).items():
            for g, h in G2.items(): w = q & h; L.append(dict(cambio=c, segun=seg, grupo=g, datos=z, **dict(zip(("suma", "t", "n"), t(v[w], ses[w])))))
    W = pd.DataFrame(L).pivot_table(index=["cambio", "segun", "grupo"], columns="datos", values=["suma", "t", "n"], sort=False); W.columns = [f"{a}_{b}" for a, b in W.columns]; W = W.reset_index(); W.round(5).to_csv(Path(sys.argv[2]) / "MEJORAS.csv", index=False, lineterminator="\n")
    pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 200, "display.max_colwidth", 60); cols = ["cambio", "segun", "grupo", "suma_ticks", "t_ticks", "n_ticks", "suma_est_2018", "t_est_2018", "n_est_2018"]
    print("variantes", len(W), "| t>2 con ticks", int((W.t_ticks > 2).sum()), "| t>2 en 2018-25", int((W.t_est_2018 > 2).sum()), "| t<-2 en 2018-25", int((W.t_est_2018 < -2).sum())); print(W[W.grupo == "TODAS"][cols].round(4).to_string(index=False))
    z = W[(W.grupo != "TODAS") & (W.t_est_2018 > 1.5) & (W.suma_ticks.fillna(0) > 0)]; print("\nA favor en los dos períodos\n", z.sort_values("t_est_2018", ascending=False)[cols].head(45).round(4).to_string(index=False))
