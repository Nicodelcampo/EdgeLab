"""Medidor común sobre el panel 5 min (sólo DESC). Todo en ATR20 previo por operación; canasta = promedio diario repartido entre los mercados que
existen ese día. Una regla es una matriz sesión × mercado con pesos (+1 compra, −1 venta, 0 nada) y una ventana [a, b)."""
import json, warnings
from pathlib import Path
import numpy as np
import pandas as pd
from edgelab import holdout
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual
warnings.filterwarnings("ignore")
AQUI = Path(__file__).resolve().parent
IDX = ["ES", "NQ", "YM", "RTY"]; TODOS = ["ES", "NQ", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B", "6J", "NKD"]
def mi(h): m = int(h[:2]) * 60 + int(h[3:]); return m - 1440 if m >= 1080 else m
def bin5(h): return (mi(h) + 360) // 5

class Panel:
    def __init__(s, syms=TODOS):
        s.syms = list(syms); Z = {k: dict(np.load(AQUI / "panel" / f"{k}.npz")) for k in s.syms}
        s.ses = np.unique(np.concatenate([z["ses"] for z in Z.values()])); n, m = len(s.ses), len(s.syms)
        assert all(holdout.a5_bloque(int(f)) == "DESC" for f in s.ses)
        g = lambda: np.full((276, n, m), np.nan, "f4")
        s.O, s.H, s.L, s.V = g(), g(), g(), g(); s.atr = np.full((n, m), np.nan); s.ok = np.zeros((n, m), bool); s.c1, s.c2 = np.zeros(m), np.zeros(m); s.cont = np.zeros((n, m), bool)
        for j, k in enumerate(s.syms):
            z = Z[k]; i = np.searchsorted(s.ses, z["ses"])
            for a in "OHLV": getattr(s, a)[:, i, j] = z[a].T
            s.atr[i, j] = z["atr"]; e = z["empalme"]; s.ok[i, j] = z["contigua"] & ~e & ~np.r_[False, e[:-1]]; s.cont[i, j] = z["contigua"]; s.c1[j], s.c2[j] = z["c1"], z["c2"]
        s.t = pd.to_datetime(s.ses.astype(str), format="%Y%m%d"); s.mes = s.ses // 100
    def px(s, h, tol=2):
        """Primera apertura en la casilla de `h` o las `tol` siguientes."""
        k = bin5(h); x = s.O[k].copy()
        for d in range(1, tol + 1): x = np.where(np.isfinite(x), x, s.O[min(k + d, 275)])
        return x.astype(float)
    def ult(s, h, tol=6):
        """Último precio ya conocido 5 minutos antes de `h` (nada simultáneo con la entrada)."""
        k = bin5(h) - 1; x = s.O[k].copy()
        for d in range(1, tol + 1): x = np.where(np.isfinite(x), x, s.O[max(k - d, 0)])
        return x.astype(float)
    def r(s, a, b): return np.where(s.ok, (s.px(b) - s.px(a)) / s.atr, np.nan)           # retorno de una ventana ya cerrada
    def rs(s, a, b): return np.where(s.ok, (s.ult(b) - s.px(a)) / s.atr, np.nan)         # señal conocida antes de b
    def previo(s, x):
        y = np.full(x.shape, np.nan)
        for j in range(x.shape[1]):
            i = np.flatnonzero(np.isfinite(s.O[bin5("09:30"):bin5("16:00"), :, j]).any(0)); y[i[1:], j] = x[i[:-1], j]
        return np.where(s.ok, y, np.nan)
    def media(s, x, w):
        """Media de las w sesiones anteriores del mismo mercado, sin cruzar huecos de bloque (span ≤ 1,7·w+6 días)."""
        y = np.full(x.shape, np.nan); t = s.t.to_numpy()
        for j in range(x.shape[1]):
            i = np.flatnonzero(np.isfinite(x[:, j])); v = pd.Series(x[i, j]).rolling(w).agg(["mean", "std"]); z = (v["mean"] / v["std"] * w ** .5).to_numpy()
            pos = np.searchsorted(i, np.arange(len(t))) - 1; ok = pos >= w - 1; q = np.where(ok, pos, 0)
            span = (t - t[i[np.maximum(q - w + 1, 0)]]) / np.timedelta64(1, "D"); y[:, j] = np.where(ok & (span <= 1.7 * w + 6), z[q], np.nan)
        return y
    def pct(s, x, w=250):
        """Percentil causal contra los w valores previos."""
        return np.column_stack([pd.Series(x[:, j]).rolling(w + 1, min_periods=61).rank(pct=True).to_numpy() for j in range(x.shape[1])])

class Libro:
    def __init__(s, P): s.P, s.F, s.D = P, {}, {}; s.ibs = None
    def ops(s, W, a, b, stop=None, syms=None):
        P = s.P; j = [P.syms.index(k) for k in (syms or P.syms)]; pe = P.px(a); ps = P.px(b); w = np.where(np.isfinite(W), W, 0.0); hay = P.ok & np.isfinite(pe) & np.isfinite(ps) & np.isfinite(P.atr) & (P.atr > 0)
        if stop:
            g = np.sign(w); ka, kb = bin5(a), bin5(b); out = ps.copy(); vivo = np.ones(w.shape, bool); niv = pe - g * stop * P.atr
            for k in range(ka, kb):
                o, lo = P.O[k], np.where(g > 0, P.L[k], P.H[k]); t = vivo & (g != 0) & np.isfinite(lo) & (g * lo <= g * niv)
                out = np.where(t, np.where((k > ka) & (g * o < g * niv), o, niv), out); vivo &= ~t
            ps = out
        m = np.zeros(len(P.syms), bool); m[j] = True; hay &= m; w = np.where(hay, w, 0.0)
        bru = np.where(hay, w * (ps - pe) / P.atr, 0.0); cos = np.where(hay, np.abs(w) * P.c1 / P.atr, 0.0); return w, hay, bru, cos, np.where(hay, np.abs(w) * P.c2 / P.atr, 0.0)
    def medir(s, nombre, W, a, b, stop=None, syms=None, placebo=0, detalle=False, familia=""):
        P = s.P; w, hay, bru, cos, adv = s.ops(W, a, b, stop, syms); n = np.maximum(hay.sum(1), 1); d = (bru - cos).sum(1) / n; act = w != 0; k = act.sum()
        if k < 60: s.F[nombre] = dict(ops=int(k)); return
        M = lambda x, f=None: pd.Series(x if f is None else x[f]).groupby(P.mes if f is None else P.mes[f]).sum().to_numpy()
        primero = P.ses[act.any(1)][0]; f = P.ses >= primero; m = M(d, f); sh = lambda x: float(x.mean() / x.std(ddof=1) * 12 ** .5) if len(x) > 5 and x.std() > 0 else np.nan
        f22 = P.ses >= 20220101; r = dict(familia=familia, ops=int(k), dias_mes=round(act.any(1)[f].sum() / len(m), 1), bruto=round(bru[act].sum() / k, 4), costo=round(cos[act].sum() / k, 4), neto=round((bru - cos)[act].sum() / k, 4), adverso=round((bru - adv)[act].sum() / k, 4),
            bruto22=round(bru[f22][act[f22]].mean(), 4), neto22=round((bru - cos)[f22][act[f22]].mean(), 4), sh=round(sh(m), 2), sh_bruto=round(sh(M(bru.sum(1) / n, f)), 2), sh22=round(sh(M(d, f22)), 2), sh_sin3=round(sh(np.sort(m)[:-3]), 2), p=float(bootstrap_p_mensual(m, seed=1)),
            merc_pos=f"{sum((bru - cos)[:, j][act[:, j]].sum() > 0 for j in range(w.shape[1]) if act[:, j].any())}/{sum(act[:, j].any() for j in range(w.shape[1]))}", largo=round(float((w > 0).sum() / k), 2))
        if s.ibs is not None: x = pd.concat([pd.Series(d).groupby(P.mes).sum(), pd.Series(s.ibs).groupby(P.mes).sum()], axis=1); r["corr_ibs"] = round(float(x.corr().iloc[0, 1]), 2)
        if placebo:
            rng = np.random.default_rng(7); o = (bru - cos).sum() / k; g = np.where(hay, np.nan_to_num((P.px(b) - P.px(a)) / P.atr), 0.0) if not stop else None; pl = []
            for q in rng.integers(15, len(d) - 15, placebo):
                w2 = np.roll(w, int(q), 0) * hay
                x = (w2 * g - np.abs(w2) * np.where(hay, P.c1 / P.atr, 0)).sum() if not stop else sum(z.sum() * u for z, u in zip(s.ops(w2, a, b, stop, syms)[2:4], (1, -1)))
                pl.append(x / max((w2 != 0).sum(), 1))
            r["p_placebo"] = round((1 + (np.array(pl) >= o).sum()) / (placebo + 1), 3); r["neto_placebo"] = round(float(np.mean(pl)), 4)
        if detalle:
            y = pd.Series(d).groupby(P.ses // 10000).sum(); y = y[y != 0]; r["anios_pos"] = f"{(y > 0).sum()}/{len(y)}"; r["por_mercado"] = {P.syms[j]: round(float((bru - cos)[:, j][act[:, j]].mean()), 3) for j in range(w.shape[1]) if act[:, j].any()}
        s.F[nombre] = r; s.D[nombre] = d
    def cerrar(s, archivo, mostrar=25):
        T = pd.DataFrame(s.F).T; c = T.p.notna() if "p" in T else []; T.loc[c, "q"] = np.round(bh_fdr(T.p[c].astype(float).to_numpy(), .10)[1], 3)
        (AQUI / archivo).write_text(json.dumps({"variantes": len(T), "filas": json.loads(T.to_json(orient="index"))}, indent=0, ensure_ascii=False), encoding="utf-8")
        pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400); T = T.drop(columns=[x for x in ("familia", "por_mercado", "adverso") if x in T]); print(len(T), "variantes"); print(T.sort_values("sh", ascending=False).head(mostrar).to_string()); return T
def ibs_sesion(P, syms=IDX):
    a, b = bin5("09:30"), bin5("15:55"); h, l, c = np.nanmax(P.H[a:b], 0), np.nanmin(P.L[a:b], 0), P.px("15:55"); x = P.previo(np.where(h > l, (c - l) / (h - l), np.nan)); return x
