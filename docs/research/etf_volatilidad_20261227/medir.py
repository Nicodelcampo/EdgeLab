"""ETF de volatilidad dentro del día, contra el S&P con el mismo riesgo. Uso: medir.py <carpeta con e_*.parquet> → CELDAS.csv, AZAR.json. Sólo DESC.

K68: no aplica — ETF al contado; cada retorno vive dentro de una rueda, así que las divisiones no lo tocan."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR.parents[2]))
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import senales as S  # noqa: E402

VENT = {"09:31→15:55": (1, 385), "09:31→12:00": (1, 150), "12:00→15:55": (150, 385), "14:30→15:55": (300, 385), "10:00→15:55": (30, 385)}


def cargar(c, tk):
    L = [pd.read_parquet(f, filters=[("ticker", "==", tk)], columns=["open", "high", "low", "close", "ses", "m"]) for f in sorted(Path(c).glob("e_*.parquet"))]; d = pd.concat(L); d = d[(d.m >= 570) & (d.m < 960)].drop_duplicates(["ses", "m"]); d["m"] -= 570
    return d.pivot(index="ses", columns="m", values="open").reindex(columns=range(390))


def px(P, m): return P.iloc[:, m:m + 6].bfill(axis=1).iloc[:, 0]


def beta(y, x, n=60):
    """Pendiente con los n días DESC previos, sin el de hoy."""
    q = x.notna() & y.notna(); x, y = x.where(q), y.where(q); c = (x * y).rolling(n, min_periods=30).mean() - x.rolling(n, min_periods=30).mean() * y.rolling(n, min_periods=30).mean(); return (c / x.rolling(n, min_periods=30).var(ddof=0)).shift(1)


def t(x): x = x[np.isfinite(x)]; return x.mean() / x.std() * len(x) ** .5 if len(x) > 40 else np.nan


if __name__ == "__main__":
    P = {k: cargar(sys.argv[1], k) for k in ("SPY", "VXX", "UVXY", "SVXY")}; ses = P["SPY"].index[P["SPY"].notna().sum(axis=1) >= 385]; assert all(a5_bloque(int(s)) == "DESC" for s in ses); P = {k: v.reindex(ses) for k, v in P.items()}
    v = S._cboe().rename(columns={"vix_close": "VIX"}); w = pd.read_parquet(DIR.parents[2] / "data/macro_risk_premia/IDX_VIX3M.parquet"); w.index = w.index.tz_localize(None).normalize(); v["VIX3M"] = w["val"].reindex(v.index); d0 = pd.to_datetime(pd.Series(ses).astype(str)).to_numpy(); prev = lambda s: s.dropna().pipe(lambda z: pd.Series(z.to_numpy()[np.maximum(z.index.searchsorted(d0) - 1, 0)], index=ses)); vix, v3 = prev(v["VIX"]), prev(v["VIX3M"]); vr = prev(v["VIX"].dropna().pct_change())
    C = {"todas": vix > 0, "VIX < VIX3M": vix < v3, "VIX > VIX3M": vix > v3, "VIX bajó": vr < 0, "VIX subió 5 %": vr > .05, "VIX > 25": vix > 25}; fil, col = [], {}
    def costo(k): return (.022 / px(P[k], 1) + .5e-4)
    def suma(fam, k, ven, cond, lado, r, hed, c):
        """r y hed en fracción; hed = lo que habría dado el S&P con el mismo riesgo."""
        b = lado * r; e = b - lado * hed; q = np.isfinite(b) & np.isfinite(e) & np.isfinite(c); b, e, c = b[q] * 1e4, e[q] * 1e4, c[q] * 1e4; n = e - c; y = n.index.to_numpy() // 10000; f = dict(familia=fam, instrumento=k, ventana=ven, condicion=cond, dias=len(n), bruto=b.mean(), costo=c.mean(), neto=(b - c).mean(), t_neto=t((b - c).to_numpy()), exceso_neto=n.mean(), t=t(n.to_numpy()), par=n[y % 2 == 0].mean(), impar=n[y % 2 == 1].mean(), hasta_2017=n[y < 2018].mean(), desde_2018=n[y >= 2018].mean(), peor_dia=(b - c).min()); fil.append(f); col[len(fil) - 1] = n
    for k, l in (("VXX", -1), ("UVXY", -1), ("SVXY", 1)):
        for ven, (a, z) in VENT.items():
            r, s = px(P[k], z) / px(P[k], a) - 1, px(P["SPY"], z) / px(P["SPY"], a) - 1; h = beta(r, s) * s
            for cn, q in C.items(): suma("prima", k, ven, cn, pd.Series(np.where(q, l, np.nan), ses), r, h, costo(k))
    for k in ("VXX", "UVXY", "SVXY"):
        for hn, a in (("10:00", 30), ("11:30", 120), ("13:00", 210), ("15:00", 330)):
            r, s = px(P[k], 385) / px(P[k], a) - 1, px(P["SPY"], 385) / px(P["SPY"], a) - 1; suma("seguir el día", k, hn + "→15:55", "todas", np.sign(px(P[k], a - 1) / px(P[k], 0) - 1).replace(0, np.nan), r, beta(r, s) * s, costo(k))
    for hn, a in (("10:30", 60), ("12:00", 150), ("14:00", 270), ("15:00", 330)):
        r0, s0 = px(P["VXX"], a - 1) / px(P["VXX"], 0) - 1, px(P["SPY"], a - 1) / px(P["SPY"], 0) - 1; l = np.sign(r0 - beta(r0, s0) * s0).replace(0, np.nan); r, s = px(P["VXX"], 385) / px(P["VXX"], a) - 1, px(P["SPY"], 385) / px(P["SPY"], a) - 1
        suma("desacuerdo", "VXX", hn + "→15:55", "todas", l, r, beta(r, s) * s, costo("VXX")); suma("desacuerdo", "SPY", hn + "→15:55", "todas", -l, s, s * 0, costo("SPY"))
    T = pd.DataFrame(fil); T.round(2).to_csv(DIR / "CELDAS.csv", index=False, lineterminator="\n"); B = pd.DataFrame(col).reindex(ses).to_numpy(); g = np.random.default_rng(3); c = B - np.nanmean(B, 0); n = np.isfinite(B).sum(0) ** .5; sd = np.nanstd(B, 0); Z = np.nan_to_num(c); m = np.array([(g.choice([-1, 1], len(Z)) @ Z / n ** 2 / sd * n).max() for _ in range(3000)]); J = dict(celdas=len(T), dias=len(ses), t_mejor=float(T.t.max()), p_mejor=float(np.mean(m >= T.t.max())), liston_95=float(np.quantile(m, .95))); (DIR / "AZAR.json").write_text(json.dumps(J, indent=1) + "\n"); print(J)
    pd.set_option("display.width", 260); pd.set_option("display.max_rows", 200); print(T[(T.ventana == "09:31→15:55") | (T.familia != "prima")].round(1).to_string()); print(T.sort_values("t", ascending=False).head(14).round(1).to_string())
