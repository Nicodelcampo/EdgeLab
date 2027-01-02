"""Mide las 32 variantes de LECTURA.md. Uso: python medir.py <carpeta temporal> [placebos]. Sólo días DESC; toda ventana hacia atrás exige días DESC seguidos."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

A = Path(__file__).resolve().parent; ROOT = A.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.holdout import a5_bloque  # noqa: E402

T = Path(sys.argv[1]) / "datos"; DD = pd.date_range("2017-08-01", "2026-09-30"); DD = DD[[a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC" for d in DD]]
H = pd.DatetimeIndex((DD.values[:, None] + (np.arange(24) * np.timedelta64(1, "h"))[None]).ravel()); UN = pd.Timedelta(days=1); COSTO = np.array([6e-4, 6e-4]); S = ("BTC", "ETH")
EXC = set("AAPL AMZN BUSD BZ CL COIN DRAM EUR EWY FDUSD GBP GLD GOOGL HOOD INTC JPY KORU META MSFT MSTR MU NVDA PAXG PLTR QQQ SKHYNIX SLV SNDK SOXL SPCX SPX TSLA TUSD USDC USDP USO XAG XAU BTCDOM DEFI".split())
lee = lambda n: pd.read_parquet(T / f"{n}.parquet")
sh = lambda x, n=365: float(x.mean() / x.std() * n ** .5) if len(x) > 20 and x.std() > 0 else np.nan


def horas(s): return {k: lee(f"bn_{s}")[k].reindex(H).to_numpy().reshape(-1, 24) for k in "ohlc"}


B = {s: horas(s) for s in S}; tramo = np.cumsum(np.r_[True, np.diff(DD.values) != np.timedelta64(1, "D")])
pos_en = pd.Series(np.arange(len(DD)), DD); FIN = np.r_[tramo[1:] != tramo[:-1], True]


def atras(n): j = np.arange(len(DD)) - n; ok = (j >= 0); ok[ok] = tramo[j[ok]] == tramo[ok]; return np.where(ok, j, -1)


def ventana(x, n):
    """Media de los n días DESC seguidos que terminan AYER (por fila = día en que se opera)."""
    m = np.full(len(DD), np.nan); s = pd.DataFrame(x).mean(axis=1, skipna=True).to_numpy(); j = atras(n)
    for i in np.flatnonzero(j >= 0): m[i] = np.nanmean(s[j[i]:i]) if np.isfinite(s[j[i]:i]).sum() >= .8 * n else np.nan
    return m


def cierre(s): return B[s]["c"][:, 23]


def retro(c, n):
    """Retorno de los últimos n días vistos a las 00:00 del día i: cierre de ayer contra cierre de hace n+1 (o apertura del primer día)."""
    j = atras(n); o = np.where(j >= 0, c["o"][j, 0], np.nan); return np.where(j >= 0, np.r_[np.nan, c["c"][:-1, 23]] / o - 1, np.nan)


def vol(s, n=7):
    r = np.log(B[s]["c"] / B[s]["o"]); return np.sqrt(ventana(r ** 2, n) * 24 * 365)


def fondeo(s):
    f = pd.read_parquet(ROOT / f"data/crypto_binance_pit_1d/{s}USDT_1d_funding.parquet", columns=["funding"], filters=None).funding; f.index = f.index.tz_localize(None) if f.index.tz else f.index
    return f[f.index.isin(DD)].reindex(DD).to_numpy()


F = {s: fondeo(s) for s in S}; RET = {s: B[s]["c"][:, 23] / B[s]["o"][:, 0] - 1 for s in S}
LO = {s: np.nanmin(B[s]["l"], 1) / B[s]["o"][:, 0] - 1 for s in S}; HI = {s: np.nanmax(B[s]["h"], 1) / B[s]["o"][:, 0] - 1 for s in S}


def cuenta(W, R, FU, c, L=None, U=None):
    """W: peso por día y activo decidido a las 00:00. Devuelve bruto, neto, mínimo del día y rotación. Cierra al final de cada tramo DESC."""
    W = np.where(np.isfinite(R), np.nan_to_num(W), 0.0); R = np.nan_to_num(R); P = np.vstack([np.zeros(W.shape[1]), W[:-1]]); P[np.r_[True, tramo[1:] != tramo[:-1]]] = 0
    d = np.abs(W - P); ex = np.where(FIN[:, None], np.abs(W), 0.0); g = (W * R).sum(1); fu = (np.where(np.isfinite(FU), W * np.nan_to_num(FU), np.abs(W) * 3e-4)).sum(1); co = (d * c).sum(1); n = g - fu - co - (ex * c).sum(1)
    lo = None if L is None else np.minimum(np.minimum(n, 0), np.minimum(np.where(W > 0, W * np.nan_to_num(L), W * np.nan_to_num(U)), 0).sum(1) - co)
    return g, n, lo, (d + ex).sum(1)


def mayores(sig, piso=None):
    """sig[s]: señal en {-1..1}; mitad del capital en cada una."""
    W = np.column_stack([.5 * sig[s] for s in S]); return W


def modo(x, m): y = np.where(np.isfinite(x), np.sign(x), 0.0); return y if m == "LS" else np.maximum(y, 0)


def alts():
    u = pd.read_csv(ROOT / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv"); u = u[(u.mes <= "2026-09") & (u.rango <= 25)]; u = u[[(s.isascii() and s[:-4] not in EXC and s not in ("BTCUSDT",)) for s in u.simbolo]]
    u = u.sort_values(["mes", "rango"]).groupby("mes").head(10); sy = sorted(set(u.simbolo)); K = {}
    for s in sy:
        f = ROOT / f"data/crypto_binance_pit_1d/{s}_1d_funding.parquet"
        if not f.exists(): continue
        x = pd.read_parquet(f, columns=["open", "high", "low", "close", "funding"]); x.index = x.index.tz_localize(None) if x.index.tz else x.index; K[s] = x[x.index.isin(DD)].reindex(DD)
    sy = sorted(K); M = pd.DataFrame(1.0, index=pd.MultiIndex.from_frame(u[["mes", "simbolo"]]), columns=["x"]).x.unstack().reindex(columns=sy).reindex(DD.strftime("%Y-%m")).notna().to_numpy()
    c = lambda k: np.column_stack([K[s][k] for s in sy]); return sy, M, c("close") / c("open") - 1, c("low") / c("open") - 1, c("high") / c("open") - 1, c("funding")


def lunes(x):
    """Señal que sólo cambia los lunes (o al primer día con señal del tramo)."""
    y = np.zeros(len(x)); a = 0.0
    for i in range(len(x)):
        if i == 0 or tramo[i] != tramo[i - 1]: a = 0.0
        if DD[i].dayofweek == 0 or a == 0: a = x[i] if np.isfinite(x[i]) else 0.0
        y[i] = a
    return y


def senales():
    """nombre -> (pesos, tablero). Tablero 'M' = BTC y ETH; 'G' = alts y BTC."""
    o = {}; usdt = lee("cb_USDT").c.reindex(H); usdc = 1 / lee("bn_USDC").c.reindex(H); u = usdt.where(usdt.index >= "2021-05-01", usdc).to_numpy().reshape(-1, 24)
    pr = {s: np.clip(lee(f"cb_{s}").c.reindex(H).to_numpy().reshape(-1, 24) / (B[s]["c"] * u) - 1, -.02, .02) for s in S}
    st = lee("stable").reindex(DD).sum(axis=1, min_count=1); L = np.log(st.where(st > 0)).to_numpy(); dv = {s: lee(f"dvol_{s}").c.reindex(H).to_numpy().reshape(-1, 24)[:, 23] / 100 for s in S}
    for n in (7, 14):
        j1, j2 = atras(1), atras(n + 1); g = np.where(j2 >= 0, L[j1] - L[j2], np.nan) / n - 5e-4
        for m in ("LS", "LF"):
            o[f"A PREMIO {n}d {m}"] = mayores({s: modo(ventana(pr[s], 1) - ventana(pr[s], n), m) for s in S}); o[f"B EMISION {n}d {m}"] = mayores({s: modo(g, m) for s in S})
    for k in (1.2, 1.5):
        for m in ("LS", "LF"): o[f"C MIEDO {k} {m}"] = mayores({s: modo(np.where(atras(1) >= 0, np.r_[np.nan, dv[s][:-1]], np.nan) / vol(s) - k, m) for s in S})
    for n in (10, 20):
        for m in ("LS", "LF"): o[f"E TENDENCIA {n}d {m}"] = mayores({s: modo(retro(B[s], n), m) * np.minimum(1, .4 / vol(s)) for s in S})
    for n in (7, 14):
        x = np.sign(retro(B["ETH"], n) - retro(B["BTC"], n)); x = np.nan_to_num(x)
        for k, y in (("diario", x), ("lunes", lunes(x))): o[f"F ETH-BTC {n}d {k}"] = np.column_stack([-.5 * y, .5 * y])
    f3 = {s: ventana(F[s], 3) - 3e-4 for s in S}
    for m in ("LS", "LF"): o[f"H APALANC nivel {m}"] = mayores({s: modo(-f3[s], m) for s in S})
    for n in (3, 7): o[f"H APALANC sube {n}d LF"] = mayores({s: np.where((f3[s] <= 1e-9) & (retro(B[s], n) > 0), 1.0, 0.0) for s in S})
    return o


def alts_btc(D):
    sy, M, R, Lo, Hi, Fu = D; W0 = np.where(M & np.isfinite(R), 1.0, 0.0); W0 /= np.maximum(W0.sum(1, keepdims=True), 1); rel = (W0 * np.nan_to_num(R)).sum(1) - RET["BTC"]; hay = W0.sum(1) > 0; o = {}
    X = (np.column_stack([RET["BTC"], R]), np.column_stack([F["BTC"], Fu]), np.r_[6e-4, np.full(len(sy), 1e-3)], np.column_stack([LO["BTC"], Lo]), np.column_stack([HI["BTC"], Hi]))
    for n in (7, 14):
        x = np.nan_to_num(np.sign(ventana(np.where(hay, rel, np.nan), n)))
        for k, y in (("diario", x), ("lunes", lunes(x))): o[f"G ALTS-BTC {n}d {k}"] = np.column_stack([-.5 * y, .5 * y[:, None] * W0])
    return o, X


def vence():
    """D: con velas de 1 h, por evento. Se anota en el día de salida para el neto. Mié 08 -> vie 08 contra 5 días; vie 08 -> sáb 08 a favor de 24 h."""
    o = {}; P = {s: pd.Series(B[s]["o"].ravel(), H) for s in S}; ix = pos_en
    for q in ("antes", "despues"):
        for w in ("todos", "mensual"):
            W = np.zeros((len(DD), 2)); g = np.zeros(len(DD)); n = np.zeros(len(DD)); lo = np.zeros(len(DD)); ro = np.zeros(len(DD)); act = np.zeros(len(DD), bool)
            for v in DD[DD.dayofweek == 4]:
                if w == "mensual" and (v + 7 * UN).month == v.month: continue
                h8 = pd.Timedelta(hours=8); e, x, r = (v - 2 * UN + h8, v + h8, v - 7 * UN + h8) if q == "antes" else (v + h8, v + UN + h8, v - UN + h8)
                a, b, z = (ix.get(t.normalize()) for t in (r, e, x))
                if a is None or z is None or tramo[a] != tramo[z]: continue
                for k, s in enumerate(S):
                    p0, p1, p2 = P[s].get(r), P[s].get(e), P[s].get(x)
                    if not np.isfinite([p0 or np.nan, p1 or np.nan, p2 or np.nan]).all(): continue
                    d = np.sign(p1 / p0 - 1) * (-1 if q == "antes" else 1); y = .5 * d * (p2 / p1 - 1); nd = (x - e).days; fu = np.nansum(np.nan_to_num(F[s][b:z], nan=3e-4 * d) * d * .5)
                    g[z] += y; n[z] += y - fu - 6e-4; act[z] = True; W[z, k] = .5 * d; ro[z] += 1.0; lo[z] += min(0, y - 6e-4)
            o[f"D VENC {q} {w}"] = (g, n, lo, ro, act)
    return o


def corre_todo():
    o = {}; X = (np.column_stack([RET[s] for s in S]), np.column_stack([F[s] for s in S]), COSTO, np.column_stack([LO[s] for s in S]), np.column_stack([HI[s] for s in S]))
    for k, W in senales().items(): o[k] = (W, X)
    a, Y = alts_btc(alts())
    for k, W in a.items(): o[k] = (W, Y)
    return o


def ficha(k, g, n, ro, act, W, X, npl):
    d = pd.DataFrame(dict(g=g, n=n, a=act), index=DD); v = d.index >= "2022-01-04"; m = d.n[v].groupby(d.index[v].to_period("M")).sum(); y = d.n[v].groupby(d.index[v].year); hay = d.a.to_numpy()
    prim = DD[hay][0] if hay.any() else DD[0]; pre = (d.index < "2022-01-01") & (d.index >= prim); sin3 = d.n[v & ~pd.Series(d.index.to_period("M"), d.index).isin(m.nlargest(3).index).to_numpy()]
    par = d.index.year % 2 == 0; s = sh(d.n[v]); t = s * (v.sum() / 365) ** .5
    r = dict(regla=k, dias=int((hay & v).sum()), rota_mes=round(ro[v].sum() / (v.sum() / 30.4), 1), bruto_pb=round(d.g[v & hay].mean() * 1e4, 1), neto_pb=round(d.n[v & hay].mean() * 1e4, 1), sharpe_bruto=round(sh(d.g[v]), 2), sharpe=round(s, 2), t=round(t, 2),
             sin3=round(sh(sin3), 2), anios=f"{int((y.sum() > 0).sum())}/{y.ngroups}", pares=round(sh(d.n[v & par]), 2), impares=round(sh(d.n[v & ~par]), 2), previo=round(sh(d.n[pre]), 2), dias_previo=int((hay & pre).sum()), previo_desde=str(prim.date()))
    if npl and W is not None:                                              # misma señal corrida de fecha, dentro de 2022+
        i0 = np.flatnonzero(v)[0]; rng = np.random.default_rng(3); L = len(DD) - i0; q = []
        for j in rng.integers(30, L - 30, npl):
            Z = W.copy(); Z[i0:] = np.roll(W[i0:], j, 0)
            if Z.shape[1] > 2: s0 = np.sign(W[:, 0]); z0 = s0.copy(); z0[i0:] = np.roll(s0[i0:], j); base = np.where(M_G, 1.0, 0.0) / np.maximum(M_G.sum(1, keepdims=True), 1); Z = np.column_stack([.5 * z0, -.5 * z0[:, None] * base])
            q.append(sh(cuenta(Z, *X)[1][v]))
        r |= dict(placebo=round(float(np.mean(q)), 2), p_placebo=round((1 + sum(z >= s for z in q)) / (1 + npl), 3))
    return r


M_G = None
if __name__ == "__main__":
    from math import erf
    npl = int(sys.argv[2]) if len(sys.argv) > 2 else 300; D = alts(); M_G = D[1] & np.isfinite(D[2]); R, SER = [], {}
    for k, (W, X) in corre_todo().items():
        g, n, lo, ro = cuenta(W, *X); R.append(ficha(k, g, n, ro, np.abs(W).sum(1) > 0, W, X, npl)); SER[k] = (g, n, lo)
    for k, (g, n, lo, ro, act) in vence().items(): R.append(ficha(k, g, n, ro, act, None, None, 0)); SER[k] = (g, n, lo)
    r = pd.DataFrame(R).sort_values("regla"); p = np.array([.5 * (1 - erf(x / 2 ** .5)) for x in r.t.fillna(-9)]); o = np.argsort(p); q = np.empty(len(p)); q[o] = np.minimum.accumulate((p[o] * len(p) / np.arange(1, len(p) + 1))[::-1])[::-1]
    r["p"] = p.round(3); r["q"] = np.minimum(q, 1).round(2); r.to_csv(A / "VARIANTES.csv", index=False); pd.to_pickle({k: pd.DataFrame(dict(bruto=a, neto=b, minimo=c), index=DD) for k, (a, b, c) in SER.items()}, Path(sys.argv[1]) / "ser.pkl")
    pd.set_option("display.width", 260, "display.max_columns", 40); print(len(r)); print(r.to_string(index=False))
