"""Sorpresas de datos económicos contra 15 futuros, según DISENO.md. Uso: medir.py calendario.csv carpeta.

K68: excluye — los tramos de velas se cortan en cada cambio de contrato."""
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path[:0] = [str(DIR.parents[2]), str(DIR.parent / "lux_campanas_20261226")]
import motor as M  # noqa: E402

INDICES = ("ES", "NQ", "YM", "RTY", "EMD", "NKD"); DIVISAS = {"6E": "EUR", "6B": "GBP", "6J": "JPY"}; EN_CONTRA = ("ZN", "ZB", "GC", "SI"); CICLO = ("CL", "HG"); SYMS = (*INDICES, *DIVISAS, *EN_CONTRA, *CICLO, "NG"); INFLA = re.compile(r"CPI|PPI|PCE|Price|Earnings|Inflation|Labor Cost|Employment Cost", re.I); STOCK = {"CL": "Crude Oil Inventories", "NG": "Natural Gas Storage"}
OFICIAL = {"Non-Farm Employment Change": "NFP_EMPLOYMENT_SITUATION", "Unemployment Rate": "NFP_EMPLOYMENT_SITUATION", "Average Hourly Earnings m/m": "NFP_EMPLOYMENT_SITUATION", **{f"{c}CPI {k}": "CPI" for c in ("", "Core ") for k in ("m/m", "y/y")}, **{f"{c}PPI m/m": "PPI" for c in ("", "Core ")}, **{f"{c}Retail Sales m/m": "RETAIL_SALES" for c in ("", "Core ")}, **{f"{c} GDP q/q": "GDP_RELEASE" for c in ("Advance", "Prelim", "Final")}}
HOR = (30, 60, 180, 999)


def num(s):
    x = s.astype(str).str.replace(",", "").str.extract(r"^\s*([<>]?)(-?[\d.]+)\s*([KMBT%]?)")
    return pd.to_numeric(x[1], errors="coerce") * x[2].map({"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}).fillna(1)


def calendario(ruta):
    """Sorpresas con hora de Nueva York reparada. `hora_ok` dice si sirve para intradía."""
    d = pd.read_csv(ruta); d = d[d.DateTime < "2026-10"]; d["local"] = pd.to_datetime(d.DateTime.str[:19]); d["ny"] = pd.to_datetime(d.DateTime, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    d["sin_hora"] = (d.local.dt.hour == 0) & (d.local.dt.minute == 0); d["min"] = d.ny.dt.hour * 60 + d.ny.dt.minute; d["anio"] = d.ny.dt.year; H = {}
    for (c, e), x in d[~d.sin_hora].groupby(["Currency", "Event"]):
        for a in range(2007, 2026):
            y = x["min"][(x.anio - a).abs() <= 1]
            if len(y) >= 4: v = y.mode()[0]; H[c, e, a] = (v, (((y - v).abs() == 60) | (y == v)).mean(), (y == v).mean())
    h = [H.get(k, (np.nan, 0, 0)) for k in zip(d.Currency, d.Event, d.anio)]; mo, fi = np.array([q[0] for q in h]), np.array([q[1] for q in h]); hora = (d["min"] - mo).abs() == 60
    usa = (d.sin_hora | hora) & (fi >= .95); d["hora_ok"] = usa | (~d.sin_hora & ~hora); d["dia"] = np.where(d.sin_hora, d.local.dt.normalize(), d.ny.dt.normalize()); d["dia"] = pd.to_datetime(d.dia); d["min"] = np.where(usa, mo, np.where(d.sin_hora, 959, d["min"]))
    o = pd.read_csv(DIR.parents[2] / "config" / "noticias" / "calendario_usd_tier1.csv"); q = pd.to_datetime(o.ts_utc, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None); o = {(e, x.normalize()): x.hour * 60 + x.minute for e, x in zip(o.evento, q)}
    m = np.array([o.get((OFICIAL.get(e), x), np.nan) if c == "USD" else np.nan for e, x, c in zip(d.Event, d.dia, d.Currency)]); d["min"] = np.where(np.isfinite(m), m, d["min"]); d["hora_ok"] |= np.isfinite(m); d["t"] = d.dia + pd.to_timedelta(d["min"], unit="m")
    ef = d.Detail.astype(str).str.extract(r"Usual Effect: ([^;|]*)")[0].fillna(""); d["sg"] = np.where(ef.str.contains("greater than|hawkish"), 1, np.where(ef.str.contains("less than"), -1, 0)); d["raw"] = num(d.Actual) - num(d.Forecast); d = d[d.raw.notna() & (d.sg != 0)].sort_values("t"); d = d.drop_duplicates(["Currency", "Event", "dia"])
    g = d.groupby(["Currency", "Event"]).raw; d["sd"] = g.transform(lambda x: np.sqrt((x ** 2).expanding(12).mean()).shift(1)); d["z"] = (d.raw / d.sd).clip(-4, 4) * d.sg; d = d[np.isfinite(d.z)]; d["stock"] = d.Event.isin(STOCK.values()); d["infla"] = d.Event.str.contains(INFLA)
    return d[(d.Impact.str.contains("High|Medium")) | d.stock][["Currency", "Event", "Impact", "t", "dia", "z", "infla", "stock", "hora_ok"]]


def senal(d, sym):
    """Sorpresa con el signo de compra del mercado, una por evento."""
    u = (d.Currency == "USD") & ~d.stock; w = np.zeros(len(d))
    if sym in INDICES: w = np.where(u, np.where(d.infla, -1, 1), 0)
    elif sym in DIVISAS: w = np.where(d.Currency == DIVISAS[sym], 1, np.where(u, -1, 0))
    elif sym in EN_CONTRA: w = np.where(u, -1, 0)
    elif sym in CICLO: w = np.where(u & ~d.infla, 1, 0)
    if sym in STOCK: raw = d.Event == STOCK[sym]; w = np.where(raw, 2, w)      # el archivo ya marca signo -1 en inventarios; ver sg_stock
    return w


def uno(a):
    sym, ruta = a; d = calendario(ruta); B = M.velas(sym); fr = M.costos.friccion_rt_puntos(sym); w = senal(d, sym); d = d.assign(x=np.sign(w) * d.z)[w != 0]; sale = M.bordes(B)[2]; mt = B["t"] // 60_000_000_000; E = []
    for t, y in d[d.hora_ok].groupby("t"):
        q = pd.Timestamp(t).tz_localize("America/New_York", ambiguous=True, nonexistent="shift_forward").value // 60_000_000_000; k = np.searchsorted(mt, q)
        if k + 5 >= len(mt) or mt[k] != q or not B["desc"][k] or not np.isfinite(B["atr"][k]) or B["tramo"][k] != B["tramo"][max(k - 1, 0)]: continue
        e = np.searchsorted(mt, q + 5)
        if mt[e] != q + 5 or e >= sale[k] - 5: continue
        s = y.x.sum() / len(y) ** .5; o, A = B["o"], B["atr"][k]; r = dict(sym=sym, fecha=int(B["fecha"][k]), hm=t.strftime("%H:%M"), s=s, golpe=(o[e] - o[k]) / A, costo=fr / A, stock=bool(y.stock.any()))
        for h in HOR: z = min(np.searchsorted(mt, q + 5 + h), sale[k]); r[f"r{h}"] = (o[z] - o[e]) / A
        E.append(r)
    fin = np.flatnonzero(np.r_[B["ses"][1:] != B["ses"][:-1], True]); r = np.arange(len(mt)); ses, prim = np.unique(B["ses"], return_index=True); c16 = np.minimum(np.array([p + np.searchsorted(B["min"][p:f + 1], 360 + 960) for p, f in zip(prim, fin)]), fin)
    P = pd.DataFrame(dict(sym=sym, fecha=B["fecha"][c16], p=B["o"][c16], tr=B["tramo"][c16], atr=B["atr"][c16], desc=B["desc"][c16])); P["r"] = (P.p.shift(-1) - P.p) / P.atr; P.loc[(P.tr.shift(-1) != P.tr) | ~P.desc | ~P.desc.shift(-1, fill_value=False), "r"] = np.nan; P["costo"] = fr / P.atr
    dd = pd.to_datetime(P.fecha.astype(str)).to_numpy(); t = d.t.to_numpy(); q = np.searchsorted(dd + np.timedelta64(16 * 60 - 5, "m"), t); d = d.assign(q=q)[(q < len(P)) & (t >= dd[0])]; v = np.bincount(d.q, d.x, len(P)); P = P.assign(v=v)
    return pd.DataFrame(E), P


def t_dias(v, dia):
    m = v.mean(); s = pd.Series(np.asarray(v - m)).groupby(np.asarray(dia)).sum(); return m / (np.sqrt((s ** 2).sum()) / len(v))


def indice(v, vida):
    y = pd.Series(v).ewm(halflife=vida, adjust=False).mean(); return (y / np.sqrt((y ** 2).expanding(120).mean())).clip(-2, 2).to_numpy() / 2


if __name__ == "__main__":
    dest = Path(sys.argv[2])
    if not (dest / "E.pkl").exists():
        with ProcessPoolExecutor(3) as ex: R = list(ex.map(uno, [(s, sys.argv[1]) for s in SYMS]))
        pd.concat([r[0] for r in R]).to_pickle(dest / "E.pkl"); pd.concat([r[1] for r in R]).to_pickle(dest / "P.pkl")
    E, P = pd.read_pickle(dest / "E.pkl"), pd.read_pickle(dest / "P.pkl"); g = np.random.default_rng(5); L = []; E["gr"] = E.sym.map(lambda s: "indices" if s in INDICES else "divisas" if s in DIVISAS else "bonos" if s in ("ZN", "ZB") else "metales" if s in ("GC", "SI", "HG") else "energia")
    print("reacción de los primeros 5 minutos (en costos) y su t"); E["gol"] = np.sign(E.s) * E.golpe; print(E[E.s.abs() >= 1].groupby(["sym", "stock"]).apply(lambda x: pd.Series(dict(n=len(x), en_costos=(x.gol / x.costo).mean(), t=t_dias(x.gol, x.fecha), corr=x.s.corr(x.golpe)))).round(2).to_string())
    for stock, F in E.groupby("stock"):
        for grupo in ("sym", "gr"):
            for k, x in F.groupby(grupo):
                for cor in (0, 1):
                    for rea in ("todas", "a_favor", "en_contra"):
                        y = x[(x.s.abs() >= cor) & (x.s != 0)]; y = y if rea == "todas" else y[(y.gol > 0) == (rea == "a_favor")]
                        if len(y) < 60: continue
                        for h in HOR:
                            b = np.sign(y.s) * y[f"r{h}"]; L.append(dict(parte="intradia", grupo=k, inventario=stock, corte=cor, reaccion=rea, sale=h, n=len(y), bruto=b.mean(), costo=y.costo.mean(), neto=(b - y.costo).mean(), t=t_dias(b - y.costo, y.fecha), t_bruto=t_dias(b, y.fecha), neto20=(b - y.costo)[y.fecha >= 20200101].mean()))
    C = []
    for s, x in P.groupby("sym"):
        r, c = x.r.to_numpy(), x.costo.to_numpy(); ok = np.isfinite(r) & np.isfinite(c); ok &= (x.fecha >= 20080601).to_numpy() & (x.fecha < 20250401).to_numpy()
        for vida in (10, 40):
            p = np.nan_to_num(indice(x.v.to_numpy(), vida)); ca = np.abs(np.diff(p, prepend=0)) * np.nan_to_num(c) / 2; n = (p * r - ca)[ok]; b = (p * r)[ok]; pl = [np.mean((np.roll(p, int(k)) * r)[ok]) for k in g.integers(60, 1500, 300)]
            C.append(pd.DataFrame(dict(sym=s, vida=vida, fecha=x.fecha.to_numpy()[ok], n=n, b=b))); L.append(dict(parte="dias", grupo=s, sale=vida, n=len(n), bruto=b.mean(), costo=ca[ok].mean(), neto=n.mean(), t=n.mean() / n.std() * len(n) ** .5, sharpe=n.mean() / n.std() * 252 ** .5, p_placebo=np.mean(np.array(pl) >= b.mean()), neto20=n[x.fecha.to_numpy()[ok] >= 20200101].mean()))
    C = pd.concat(C); T = C.groupby(["vida", "fecha"]).n.mean().reset_index()
    for v, x in T.groupby("vida"): L.append(dict(parte="dias", grupo="CARTERA_15", sale=v, n=len(x), neto=x.n.mean(), t=x.n.mean() / x.n.std() * len(x) ** .5, sharpe=x.n.mean() / x.n.std() * 252 ** .5, neto20=x.n[x.fecha >= 20200101].mean()))
    L = pd.DataFrame(L).round(4); L.to_csv(DIR / "TABLA.csv", index=False, lineterminator="\n"); I = L[L.parte == "intradia"]; print("intradía:", len(I), "medidas; neto>0:", (I.neto > 0).sum(), "t>2:", (I.t > 2).sum()); print(I.sort_values("t", ascending=False).head(16).dropna(axis=1).to_string()); print(I[I.grupo.isin(["indices", "divisas", "bonos", "metales", "energia"]) & (I.reaccion == "todas") & (I.corte == 1)].dropna(axis=1).to_string()); print(L[L.parte == "dias"].dropna(axis=1, how="all").drop(columns="parte").to_string())
