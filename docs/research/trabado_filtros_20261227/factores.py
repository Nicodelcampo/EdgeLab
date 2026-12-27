"""Anota los factores conocidos al entrar en cada candidata. Uso: factores.py <sis.parquet> <panel> <diario> <matrices> <cot leg.csv> <salida>."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; RAIZ = AQ.parents[2]; sys.path[:0] = [str(AQ.parent / "picos_mecanismo_20261227")]
import panel as G, fenomeno as E
from amplitud import FAM
FUERA = ("NKD", "ZN", "ZB"); COD = {"ES": "13874A", "NQ": "209742", "YM": "124603", "RTY": "239742", "EMD": "33874A", "6E": "099741", "6B": "096742", "6J": "097741", "GC": "088691", "SI": "084691", "HG": "085692", "CL": "067651", "NG": "023651"}
SIGNO = {"volumen de la noche": 1, "eficiencia de la noche": 1, "retroceso desde el extremo": -1, "última hora a favor": 1, "3 horas a favor": 1, "hueco de apertura a favor": -1, "ayer a favor": -1, "ayer cruzó su media": 1, "rango de ayer": -1, "cierre de ayer a favor": -1, "última media hora de ayer a favor": -1, "más allá del medio de ayer": 1, "fuera del rango de ayer": 1, "falta al extremo de 15": -1, "zona operada": 1, "picos de dos épocas": 1, "tendencia de 60 a favor": 1, "volatilidad propia": 1, "costo sobre ATR": -1, "rango de 5 sesiones": -1, "los otros lo acompañan": 1, "se mueve más que los demás": 1, "rumbo de la familia": 1, "cuántos trabados": 1, "VIX": 1, "VIX contra su media": 1, "cambio del VIX": -1, "VIX9D sobre VIX": 1, "sesgo de SPY": 1, "índice débil": 1, "gamma de SPY": -1, "especuladores cargados": -1, "dato de EE. UU.": 1, "día de la Fed": -1, "semana de vencimiento": -1, "lunes": -1, "viernes": -1, "fin de mes": 0}


def mercado(a):
    s, q, pan, d = a; q = q.reset_index(drop=True); M = G.B.Mkt(s, Path(d)); f = np.searchsorted(M.ses, q.dia); g = q.g.to_numpy(float); u = M.u[f]; H, L, C, O, V, F = (np.asarray(z, float) for z in (M.H, M.L, M.C, M.O, M.V, M.F)); n = len(M.ses); b = G.HOR[q.hora]; r = np.arange(len(q)); px = F[f, b - 1]; X = {}
    cv = np.cumsum(np.nan_to_num(V), 1); vv = np.full(len(q), np.nan); T = pd.read_parquet(pan, filters=[("sym", "==", s)]); T["sym"] = s; T = q[["dia", "hora"]].merge(T, on=["dia", "hora"], how="left"); P = E.orientar(T, g)
    for h in np.unique(b): k = b == h; w = pd.Series(cv[:, h - 1]); m = w.groupby(np.cumsum(~M.cont)).transform(lambda y: y.rolling(20, min_periods=10).mean().shift(1)).to_numpy(); vv[k] = (w.to_numpy() / m)[f[k]]
    X["volumen de la noche"] = vv; ef = np.full(len(q), np.nan); re = ef.copy()
    for t in range(len(q)):
        y = F[f[t], 1:b[t]][::15]; y = np.r_[y, px[t]]; ef[t] = abs(y[-1] - y[0]) / np.nansum(np.abs(np.diff(y))); z = H[f[t], 1:b[t]] if g[t] > 0 else -L[f[t], 1:b[t]]; re[t] = (np.nanmax(z) - g[t] * px[t]) / u[t]
    X["eficiencia de la noche"] = ef; X["retroceso desde el extremo"] = re; X["última hora a favor"] = (T.h1 * g).to_numpy(); X["3 horas a favor"] = (T.h3 * g).to_numpy(); y1 = f - 1
    with np.errstate(all="ignore"): dh, dl = np.nanmax(H, 1), np.nanmin(L, 1)
    cl = F[:, -1]; X["hueco de apertura a favor"] = g * (F[f, 1] - cl[y1]) / u; X["ayer a favor"] = (T.ayer * g).to_numpy(); X["rango de ayer"] = (dh - dl)[y1] / u; X["cierre de ayer a favor"] = g * ((cl - dl) / (dh - dl) - .5)[y1]; X["última media hora de ayer a favor"] = g * (F[y1, 1319] - F[y1, 1290]) / u; me = pd.DataFrame(F).T.rolling(15).mean().T.to_numpy(); sg = np.sign(F - me); cr = (np.abs(np.diff(sg[:, 930:1320], axis=1)) > 1).sum(1); X["ayer cruzó su media"] = cr[y1]; md = ((dh + dl) / 2)[y1]; X["más allá del medio de ayer"] = g * (px - md) / u; X["fuera del rango de ayer"] = g * (px - np.where(g > 0, dh[y1], dl[y1])) / u; X["falta al extremo de 15"] = P["falta al extremo 15 del"]; X["zona operada"] = q.zona; X["picos de dos épocas"] = P["doble (mínimo de los dos)"]; c60 = np.r_[[np.nan] * 61, cl[60:-1] - cl[:-61]]; X["tendencia de 60 a favor"] = g * c60[f] / u; X["volatilidad propia"] = u / px * 1.; X["costo sobre ATR"] = q.costo; X["rango de 5 sesiones"] = T.r5
    pr = np.r_[np.nan, cl[:-1]]; dd = pd.DataFrame({"dia": M.ses, s: (cl - pr) / M.u * np.where(M.cont, 1, np.nan)}).set_index("dia"); return q[["sym", "dia", "h", "hora"]].assign(**{k: np.asarray(v, float) for k, v in X.items()}), dd


def externos(Q, cot):
    d = pd.DataFrame(dict(dia=np.sort(Q.dia.unique()))); d["f"] = pd.to_datetime(d.dia.astype(str)); c = pd.read_parquet(RAIZ / "data/m1nt8/cboe_volatility_daily.parquet"); c = c[c.index < "2026-10-01"]; v = c.vix_close.dropna(); z = pd.DataFrame({"VIX": v, "VIX contra su media": v / v.rolling(10).mean(), "cambio del VIX": v.diff()}); z["VIX9D sobre VIX"] = c.vix9d_close / c.vix_close; o = pd.read_csv(RAIZ / "config/series/opciones_diarias.csv"); o.index = pd.to_datetime(o.fecha.astype(str)); z = z.join(o[["skew25", "gamma_spy"]].rename(columns={"skew25": "sesgo de SPY", "gamma_spy": "gamma de SPY"}), how="left"); z = z.reset_index(names="k").sort_values("k"); d = pd.merge_asof(d, z, left_on="f", right_on="k", allow_exact_matches=False, tolerance=pd.Timedelta(days=6)).drop(columns="k")
    e = pd.read_csv(RAIZ / "config/noticias/calendario_usd_tier1.csv"); e["ny"] = pd.to_datetime(e.ts_utc, utc=True).dt.tz_convert("America/New_York"); e = e[(e.impacto == "tier1") & (e.ny.dt.hour < 16)]; e["dia"] = e.ny.dt.strftime("%Y%m%d").astype(int); d["día de la Fed"] = d.dia.isin(e.dia[e.evento == "FOMC_DECISION"]).astype(float); d["dato de EE. UU."] = d.dia.isin(e.dia[e.evento.isin(("CPI", "NFP_EMPLOYMENT_SITUATION", "PPI", "RETAIL_SALES", "PCE_PERSONAL_INCOME_OUTLAYS", "GDP_RELEASE", "GDP_ADVANCE", "ISM_MANUFACTURING_PMI", "ISM_SERVICES_PMI"))]).astype(float); w = d.f.dt.weekday; d["lunes"] = (w == 0) * 1.; d["viernes"] = (w == 4) * 1.; tv = d.f - pd.to_timedelta(w, unit="D") + pd.Timedelta(days=4); d["semana de vencimiento"] = tv.dt.day.between(15, 21) * 1.; d["fin de mes"] = ((d.f + pd.offsets.BDay(3)).dt.month != d.f.dt.month) * 1.
    k = pd.read_csv(cot, low_memory=False); k["cod"] = k.cftc_contract_market_code.astype(str).str.strip(); L = []
    for s, x in COD.items(): y = k[k.cod == x].copy(); y["f"] = pd.to_datetime(y.report_date_as_yyyy_mm_dd).dt.tz_localize(None).astype("datetime64[ns]") + pd.Timedelta(days=6); y = y.sort_values("f").drop_duplicates("f"); ne = (y.noncomm_positions_long_all - y.noncomm_positions_short_all) / y.open_interest_all; L.append(pd.DataFrame(dict(sym=s, f=y.f, cot=ne.rolling(156, min_periods=52).rank(pct=True) - .5)))
    return d, pd.concat(L).dropna()


if __name__ == "__main__":
    Q = pd.read_parquet(sys.argv[1]).dropna(subset=["n0.5"]); T = Q; Q = Q[Q.h.between(0, 8) & ~Q.sym.isin(FUERA) & (Q.trabp <= .5) & (Q.mov >= .33) & (Q.amp >= .33)].copy(); G.B
    with Pool(4) as p: R = p.map(mercado, [(s, q, sys.argv[2], sys.argv[4]) for s, q in Q.groupby("sym")])
    X = pd.concat([r[0] for r in R], ignore_index=True); Q = Q.merge(X, on=["sym", "dia", "h", "hora"]); D = pd.concat([r[1] for r in R], axis=1).sort_index(); sy = list(D.columns); co = D.rolling(120, min_periods=60).corr().shift(len(sy)); N = T[T.h.between(0, 8) & T.sym.isin(sy)].assign(m=lambda z: z.mov * z.g).pivot_table(index=["dia", "h"], columns="sym", values="m")[sy]; A = {}
    CM = {k: v.to_numpy() for k, v in co.groupby(level=0)}; ix = {k: i for i, k in enumerate(N.index)}; W = N.to_numpy(); ac = np.full(len(Q), np.nan)
    for t, (s, dd, h, g) in enumerate(zip(Q.sym, Q.dia, Q.h, Q.g)):
        i = ix.get((dd, h)); c = CM.get(dd)
        if i is None or c is None: continue
        j = sy.index(s); r = c[j].copy(); r[j] = np.nan; w = W[i]; k = np.isfinite(r) & np.isfinite(w)
        if k.sum() >= 4: ac[t] = g * (r[k] * w[k]).sum() / np.abs(r[k]).sum()
    Q["los otros lo acompañan"] = ac; al = T[T.h.between(0, 8)]; Q = Q.merge(al.groupby(["dia", "h"]).agg(mm=("mov", "mean"), tt=("trabp", "mean")).reset_index(), on=["dia", "h"]); Q["se mueve más que los demás"] = Q.mov - Q.mm; Q["cuántos trabados"] = 1 - Q.tt; al = al.assign(fam=al.sym.map(FAM).fillna("divisas")); gg = al.groupby(["dia", "h", "fam"]).g.agg(["sum", "count"]).reset_index(); Q["fam"] = Q.sym.map(FAM).fillna("divisas"); Q = Q.merge(gg, on=["dia", "h", "fam"], how="left"); Q["rumbo de la familia"] = np.where(Q["count"] > 1, (Q["sum"] - Q.g) * Q.g / (Q["count"] - 1), np.nan)
    d, k = externos(Q, sys.argv[5]); Q = Q.merge(d, on="dia", how="left"); Q["f"] = Q.f.astype("datetime64[ns]"); Q = pd.merge_asof(Q.sort_values("f"), k.sort_values("f"), on="f", by="sym", tolerance=pd.Timedelta(days=21)); Q["especuladores cargados"] = Q.cot * Q.g; M = G.B.Mkt("ES", Path(sys.argv[4])); cl = np.asarray(M.F[:, -1], float); iy = pd.Series((pd.Series(cl).rolling(20).mean().to_numpy() - cl) / M.u, M.ses).rolling(250, min_periods=120).rank(pct=True).shift(1); Q["índice débil"] = Q.dia.map(iy); Q = Q.drop(columns=["mm", "tt", "sum", "count", "cot", "f"]); fal = [c for c in SIGNO if c not in Q]; assert not fal, fal
    Q.sort_values(["sym", "dia", "h"]).to_parquet(sys.argv[6]); print(len(Q)); print(Q[list(SIGNO)].describe().T[["count", "mean", "min", "50%", "max"]].round(3).to_string())
