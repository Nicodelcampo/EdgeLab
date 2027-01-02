"""Áreas de zonas LUX-IMB con alejamiento y regreso (la lógica de U1-CRUZADO), con el ancho del área medido en el rango propio de cada mercado. Sólo DESC."""
from __future__ import annotations

import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

from edgelab.research import areas_expansion as AX
from edgelab.sdk import fichas as F
from edgelab.sdk import senales as Q

AQUI = Path(__file__).resolve().parent
ANCHOS, ZONAS_MIN, ALEJAMIENTO = (0.05, 0.10, 0.20), (3, 5), (4.0, 8.0)       # ancho en rangos medios de sesión; U1 usa ≈ 0,1, 3 y 8
CORRIDAS = (-3, -2, 2, 3)                                                    # controles: la misma área corrida estos anchos
VIDA, TENENCIA, TOPE = 500, 240, 3.0
CIERRE, ULTIMA = 1375, 1350                                                  # columnas: 16:55 y 16:30 NY
CFD = {"ES": ("p", "USA500IDXUSD_m1_jforex"), "6E": ("p", "EURUSD_m1_jforex"), "6B": ("p", "GBPUSD_m1_jforex"), "RTY": ("c", "USSC2000IDXUSD-M1-"), "CL": ("c", "LIGHTCMDUSD-M1-")}
MERCADOS = ("NQ", "ES", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "6E", "6B", "ZN", "ZB")


@njit(cache=True)
def zonas(o, h, l, c):
    """Igual que `areas_expansion.detect`, compilada."""
    n = len(c); zi = []; lo = []; hi = []
    for i in range(3, n):
        a, b = min(c[i], o[i]), max(c[i - 1], o[i - 1]); d, e = min(c[i - 1], o[i - 1]), max(c[i], o[i])
        if o[i] > c[i - 1] and h[i - 1] > l[i] and c[i] > c[i - 1] and o[i] > o[i - 1] and h[i - 1] < a: zi.append(i); lo.append(min(a, b)); hi.append(max(a, b))
        if o[i] < c[i - 1] and l[i - 1] < h[i] and c[i] < c[i - 1] and o[i] < o[i - 1] and l[i - 1] > e: zi.append(i); lo.append(min(d, e)); hi.append(max(d, e))
        if l[i] > h[i - 1]: zi.append(i); lo.append(min(a, b)); hi.append(max(a, b))
        if h[i] < l[i - 1]: zi.append(i); lo.append(min(d, e)); hi.append(max(d, e))
    return np.array(zi, np.int64), np.array(lo, np.float64), np.array(hi, np.float64)


@njit(cache=True)
def disparos(m, fin, lo, hi, h, l, c, ah_min):
    """`areas_expansion.disparos_causales` con x = 0,25: (vela, lado, extremo, alejamiento / alto)."""
    H = hi - lo; out = []; ciclo = 0; buscando = True; lado = 0; E = 0.0; alej = hecho = False
    if H <= 0: return out
    for j in range(m + 1, fin):
        if ciclo >= 10: break
        if buscando:
            if not (c[j] > hi or c[j] < lo): continue
            lado = 1 if c[j] > hi else -1; E = h[j] if lado == 1 else l[j]; alej = hecho = buscando = False
        else: E = max(E, h[j]) if lado == 1 else min(E, l[j])
        A, D = (E - hi, c[j] - hi) if lado == 1 else (lo - E, lo - c[j])
        if not alej:
            if A >= H: alej = True
            elif D <= 0: buscando = True
            continue
        if not hecho and D <= 0.25 * A:
            hecho = True
            if A / H >= ah_min: out.append((j, lado, E, A / H))
        if D <= 0: ciclo += 1; buscando = True
    return out


@njit(cache=True)
def salir(j, s, st, tp, o, h, l, c, hasta):
    """Entra en la apertura de `j`; stop y objetivo dentro de la vela, el stop primero; un hueco sale a su precio."""
    for k in range(j, hasta):
        if not np.isfinite(c[k]): continue
        if k > j and (o[k] - st) * s <= 0: return o[k], k
        if (l[k] <= st if s == 1 else h[k] >= st): return st, k
        if k > j and (o[k] - tp) * s >= 0: return tp, k
        if (h[k] >= tp if s == 1 else l[k] <= tp): return tp, k
    k = hasta - 1
    while not np.isfinite(c[k]): k -= 1
    return c[k], k


def una_sesion(col, X, Y, u, tick):
    """X = velas del sensor sin vacíos con sus columnas `col`; Y = velas del futuro [minuto]. Filas de operaciones."""
    o, h, l, c = X; zi, lo, hi = zonas(o, h, l, c)
    if len(zi) < 3: return []
    zf = np.searchsorted(col, col[zi] + VIDA, side="right"); W = np.array(ANCHOS) * u
    m, alo, ahi, en, ew, off, mem = AX._eventos_nb(zi, lo, hi, zf, col.astype(float), np.array(ZONAS_MIN, np.int64), W, 0.1 * W[1], float(VIDA)); filas = []
    for i in range(len(m)):
        fin = min(len(c), int(zf[mem[off[i]:off[i + 1]]].max()))
        for q in (0, *CORRIDAS):
            d = q * W[ew[i]]; L0, H0 = alo[i] + d, ahi[i] + d
            for k, lado, E, ah in disparos(int(m[i]), fin, L0, H0, h, l, c, ALEJAMIENTO[0]):
                t = int(col[k]); e = t + 1; s = -lado
                if e >= ULTIMA or not np.isfinite(Y[3][t]) or not np.isfinite(Y[0][e]): continue
                base = Y[3][t] - c[k]; pe = Y[0][e]; tp = round(((L0 if lado == 1 else H0) + base) / tick) * tick; st = E + base - s * tick
                if abs(pe - st) > TOPE * abs(tp - pe): st = pe - s * TOPE * abs(tp - pe)
                if (tp - pe) * s < tick or (pe - st) * s < tick: continue
                x, z = salir(e, s, st, tp, *Y, min(CIERRE, e + TENENCIA)); filas.append((q, ew[i], en[i], ah, e, z, s, (x - pe) * s, abs(pe - st), abs(tp - pe)))
    return filas


def sensor_cfd(sym, M):
    """Velas del CFD en la grilla [sesión, minuto] del futuro, con el corrimiento de minutos que más se parece al futuro."""
    tipo, a = CFD[sym]
    if tipo == "p":
        d = pd.read_parquet(Q.raiz_datos() / "dukascopy_m1" / f"{a}.parquet", columns=["time_utc_ns", "bid_open", "bid_high", "bid_low", "bid_close"]); d.columns = ["t", *"ohlc"]; t = pd.DatetimeIndex(pd.to_datetime(d.t.to_numpy())).tz_localize("UTC")
    else:
        d = pd.read_csv(Q.raiz_datos() / "m1dk" / f"{a}.csv", header=0, names=["f", "h_", *"ohlc", "v"]); t = pd.DatetimeIndex(pd.to_datetime(d.f.astype(str) + d.h_, format="%Y%m%d%H:%M:%S")).tz_localize("UTC")
    t = t.tz_convert("America/New_York").tz_localize(None); mejor = None; plano = pd.Series(M.C[-400:].ravel()).pct_change(fill_method=None).to_numpy()
    for lag in (-60, -1, 0, 1, 2, 60):
        x = t + pd.Timedelta(minutes=360 + lag); f = x.normalize(); s = f.year * 10000 + f.month * 100 + f.day; j = x.hour * 60 + x.minute; i = np.searchsorted(M.ses, s); v = (i < len(M.ses)) & (j < 1380); v[v] = M.ses[i[v]] == s[v]
        X = []
        for k in "ohlc": Z = np.full(M.C.shape, np.nan); Z[i[v], j[v]] = d[k].to_numpy(float)[v]; X.append(Z)
        r = pd.Series(X[3][-400:].ravel()).pct_change(fill_method=None).to_numpy(); g = np.isfinite(r) & np.isfinite(plano); r_ = np.corrcoef(r[g], plano[g])[0, 1] if g.sum() > 5000 else -1
        if mejor is None or r_ > mejor[0]: mejor = (r_, lag, X)
    if mejor[0] < 0.85 or mejor[1] != 0: raise ValueError(f"{sym}: el CFD no está alineado con el futuro (corr {mejor[0]:.2f}, corrimiento {mejor[1]})")
    return mejor


def correr(tarea):
    sym, fuente = tarea; M = Q.cargar(sym); Y = [M.O, M.H, M.L, M.C]; nota = ""
    if fuente == "CFD": r, lag, X = sensor_cfd(sym, M); nota = f"corr {r:.2f} corrimiento {lag}"
    else: X = Y
    u = Q.ancho_sesion(M); dif = np.diff(np.unique(M.C[-60:][np.isfinite(M.C[-60:])])); tick = float(dif[dif > 1e-9].min()); f = []
    for i in np.flatnonzero(np.isfinite(u) & ~M.empalme):
        col = np.flatnonzero(np.isfinite(X[3][i]))
        if len(col) < 300: continue
        f += [(M.ses[i], u[i], *x) for x in una_sesion(col, [x[i][col] for x in X], [y[i] for y in Y], u[i], tick)]
    d = pd.DataFrame(f, columns="ses u corrida w n ah entra sale lado puntos riesgo dist".split()); costo = float(F.costo_puntos(F._contrato(sym, {"contrato": "micro"}), "base"))
    d["bruto"] = d.puntos / d.u; d["neto"] = (d.puntos - costo) / d.u; d["R"] = (d.puntos - costo) / d.riesgo; d["sym"] = sym; d["fuente"] = fuente
    return d, f"{sym} {fuente}: {len(np.unique(d.ses))} sesiones, tick {tick:g}, costo {costo:g} {nota}"


def t_dia(x, ses):
    y = x.groupby(ses).sum(); return float(y.mean() / y.std() * len(y) ** 0.5) if len(y) > 2 else np.nan


if __name__ == "__main__":
    tareas = [(s, "CFD") for s in CFD] + [(s, "PROPIO") for s in MERCADOS]
    if sys.argv[2:]: tareas = [x for x in tareas if "-".join(x) in sys.argv[2:]]                 # rehacer sólo esas y dejar el resto como está
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(correr, tareas))
    print("\n".join(x[1] for x in R)); d = pd.concat([x[0] for x in R]); guardado = Path(sys.argv[1])
    if sys.argv[2:]: v = pd.read_pickle(guardado); d = pd.concat([v[~(v.sym + "-" + v.fuente).isin(sys.argv[2:])], d])
    d.to_pickle(guardado); filas = []
    for (sym, fu), g in d.groupby(["sym", "fuente"]):
        for w in range(3):
            for n in range(2):
                for a in ALEJAMIENTO:
                    z = g[(g.w == w) & (g.n == n) & (g.ah >= a)]; x, k = z[z.corrida == 0], z[z.corrida != 0]
                    if len(x) < 30: continue
                    y = x[x.ses >= 20200101]; filas.append(dict(sym=sym, fuente=fu, ancho=ANCHOS[w], zonas=ZONAS_MIN[n], alejamiento=a, n=len(x), bruto=x.bruto.mean(), neto=x.neto.mean(), R=x.R.mean(), t=t_dia(x.neto, x.ses), bruto_control=k.bruto.mean(), bruto_2020=y.bruto.mean(), neto_2020=y.neto.mean(), n_2020=len(y), gana=(x.puntos > 0).mean()))
    T = pd.DataFrame(filas); T.to_csv(AQUI / "celdas.csv", index=False, float_format="%.5f"); print(len(T), "celdas; netas > 0:", int((T.neto > 0).sum()))
    T["dif"] = T.bruto - T.bruto_control; print("por fuente\n", T.groupby("fuente")[["bruto", "bruto_control", "dif", "neto", "R"]].mean().round(4))
    print("por mercado\n", T.groupby(["fuente", "sym"])[["n", "bruto", "bruto_control", "neto", "R", "neto_2020"]].mean().round(4).to_string()); print("por perilla\n", T.groupby(["ancho", "zonas", "alejamiento"])[["n", "bruto", "bruto_control", "neto", "R"]].mean().round(4))
    e = d[(d.w == 1) & (d.n == 0) & (d.ah >= 8)]; print("la celda más parecida a U1 (0,1; 3; 8)")
    for nombre, a, b in (("2006-2019", 0, 20200101), ("2020-2024", 20200101, 20250101), ("2025-2026", 20250101, 99999999)):
        for fu in ("CFD", "PROPIO"):
            for G, q in (("NQ", ["NQ"]), ("índices", ["NQ", "ES", "YM", "RTY", "EMD"]), ("resto", [x for x in MERCADOS if x not in ("NQ", "ES", "YM", "RTY", "EMD")])):
                z = e[(e.ses >= a) & (e.ses < b) & (e.fuente == fu) & e.sym.isin(q)]; x, k = z[z.corrida == 0], z[z.corrida != 0]
                if len(x) > 20: print(f"{nombre} {fu:7}{G:8} n {len(x):5} bruto {x.bruto.mean():+.4f} control {k.bruto.mean():+.4f} neto {x.neto.mean():+.4f} t {t_dia(x.neto, x.ses):+.1f} gana {(x.puntos > 0).mean():.2f} R {x.R.mean():+.3f}")
    e = d[d.corrida == 0]; print("operaciones reales", len(e), "| t del bruto con todo junto", round(t_dia(e.bruto, e.ses), 2)); print("mejores\n", T.sort_values("t", ascending=False).head(12).round(4).to_string())
