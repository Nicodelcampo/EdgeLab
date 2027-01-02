"""Pistas 1 (reversión de día) y 2 (devolución del cierre), reglas congeladas. Control en NQ/ES/YM/RTY y medición en índices de afuera (M1, su propia rueda) y ETF de EE. UU. hasta 2005 (diario, media regla).
INTA=<paneles de intradia_nuevas_indices_20261224> python indices.py <carpeta temporal>"""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from comun import AQUI, RAIZ, desc, fila

sys.path[:0] = [str(AQUI.parent / "intradia_nuevas_indices_20261224")]
import base as B  # noqa: E402

_s = importlib.util.spec_from_file_location("devuelve", AQUI.parent / "devuelve_vs_panico_20261224/medir.py"); DV = importlib.util.module_from_spec(_s); _s.loader.exec_module(DV)
TMP = Path(sys.argv[1]); U = .14; c = B.col
EXT = dict(DAX=("DEUIDXEUR", "Europe/Berlin", 540, 1050), CAC=("FRAIDXEUR_m1", "Europe/Paris", 540, 1050), SMI=("CHEIDXCHF_m1_jforex", "Europe/Zurich", 540, 1040), FTSE=("GBRIDXGBP_m1", "Europe/London", 480, 990), NIK=("JPNIDXJPY_m1", "Asia/Tokyo", 540, 900), ASX=("AUSIDXAUD_m1", "Australia/Sydney", 600, 960))


class Base(B.P):
    """Mismos métodos que el panel original; cambia de dónde salen los datos."""
    def __init__(s): pass

    def fin(s):
        s.n = len(s.fe); s.dt = pd.to_datetime(pd.Series(s.fe).astype(str)); s.dow = s.dt.dt.dayofweek.to_numpy(); g = np.r_[99, np.diff(s.dt.to_numpy()).astype("timedelta64[D]").astype(int)]; s.contig = g <= 5; s.emp = np.zeros(s.n, bool)

    def rango(s, h, l, cl):
        cp = np.where(s.contig, np.r_[np.nan, cl[:-1]], np.nan); s.atr = pd.Series(np.fmax(h, cp) - np.fmin(l, cp)).rolling(20, min_periods=15).mean().shift(1).to_numpy()


def crudo(arch, zona):
    """Velas M1 con fecha y minuto locales, sólo DESC. Medio entre compra y venta; `sp` horquilla."""
    P = []
    def corta(ns, q, sp):
        t = pd.DatetimeIndex(pd.to_datetime(ns, unit="ns", utc=True)).tz_convert(zona); f = (t.year * 10000 + t.month * 100 + t.day).to_numpy(np.int64); k = desc(f) & (t.dayofweek < 5); P.append(pd.DataFrame(dict(f=f, m=(t.hour * 60 + t.minute).to_numpy(np.int16), **{a: v.astype(np.float32) for a, v in q.items()}, sp=np.float32(sp)))[k])
    if arch == "DEUIDXEUR":
        for d in pd.read_csv(RAIZ / f"data/m1dk/{arch}-M1-.csv", chunksize=800000):
            d = d[desc(d.Date)]; t = pd.to_datetime(d.Date.astype(str) + " " + d.Time, format="%Y%m%d %H:%M:%S").to_numpy("datetime64[ns]").astype(np.int64)
            if len(d): corta(t, {a: d[b].to_numpy(float) for a, b in zip("ohlc", ("Open", "High", "Low", "Close"))}, np.nan)
    else:
        f = pq.ParquetFile(RAIZ / f"data/dukascopy_m1/{arch}.parquet"); W = ("open", "high", "low", "close")
        for L in np.array_split(np.arange(f.num_row_groups), min(f.num_row_groups, 6)):
            d = f.read_row_groups(L.tolist(), columns=["time_utc_ns"] + [f"{a}_{b}" for a in ("bid", "ask") for b in W]).to_pandas(); d = d[d.time_utc_ns < 1_790_805_600_000_000_000]; corta(d.time_utc_ns.to_numpy(), {a: ((d["bid_" + b] + d["ask_" + b]) / 2).to_numpy() for a, b in zip("ohlc", W)}, (d.ask_open - d.bid_open).to_numpy())
    return pd.concat(P).sort_values(["f", "m"], kind="stable").drop_duplicates(["f", "m"])


class Externo(Base):
    """La rueda local se corre para que su cierre caiga a las 16:00: las ventanas del cierre quedan iguales a las congeladas."""
    def __init__(s, sym):
        arch, z, ab, ci = EXT[sym]; s.sym = sym; d = crudo(arch, z); cie = np.where((sym == "NIK") & (d.f >= 20241105), 930, ci); d = d[(d.m >= ab) & (d.m < cie)].assign(j=lambda x: x.m - cie[(d.m >= ab) & (d.m < cie)] + 960)
        s.fe, i = np.unique(d.f, return_inverse=True); j = ((d.j - 1080) % 1440).to_numpy(); s.fin(); s.ini = ab - np.where((sym == "NIK") & (s.fe >= 20241105), 930, ci) + 960
        for A, k in (("O", "o"), ("H", "h"), ("L", "l"), ("C", "c"), ("SP", "sp")): X = np.full((s.n, 1440), np.nan, np.float32); X[i, j] = d[k]; setattr(s, A, X)
        s.Cf = pd.DataFrame(s.C).ffill(axis=1).to_numpy(); s.entera = np.isfinite(s.O[:, c("15:45"):c("16:00")]).sum(1) >= 8; s.rango(np.nanmax(s.H, 1), np.nanmin(s.L, 1), s.Cf[:, c("16:00") - 1].astype(float))

    def opera(s):
        """Entrada 1 minuto después de abrir (o los 3 siguientes), salida 5 antes del cierre; costo 1,25 x horquilla + 0,6 pb."""
        i = np.arange(s.n); k = (s.ini + 1 - 1080) % 1440; a = s.O[i, k].astype(float)
        for q in (1, 2, 3): a = np.where(np.isfinite(a), a, s.O[i, k + q])
        b = s.px("15:55"); x = c("15:55"); sp = (np.nanmean(s.SP[i[:, None], k[:, None] + np.arange(4)], 1) + np.nanmean(s.SP[:, x:x + 4], 1)) / 2 if s.sym != "DAX" else .0094 * s.atr
        return a, b, 1.25 * sp + .6e-4 * a


class Futuro(B.P):
    def opera(s): a = s.px("09:31"); return a, s.px("15:55"), np.full(s.n, s.cost)


def senales(p, mi):
    ca, _, _ = DV.caida(p); C, M = p.prev(ca), p.prev(mi); k0 = c("09:30") if isinstance(p, Futuro) else 0; k = slice(k0, c("15:55")); h, l = (g(np.where(np.isfinite(A[:, k]), A[:, k], x), 1) for g, A, x in ((np.max, p.H, -1e9), (np.min, p.L, 1e9)))
    ibs = p.prev(np.where(p.entera, (p.sig("15:55") - l) / (h - l), np.nan)); hm = DV.h; v = p.prev(np.where(p.entera, (np.mean([p.sig(hm(b)) for b in range(945, 956)], 0) - np.mean([p.sig(hm(b)) for b in range(925, 936)], 0)) / p.atr, np.nan)); return (ibs < .1) | ((C >= 2) & (M >= 1)), v


def tabla(p, lado):
    a, b, co = p.opera(); lado = np.nan_to_num(lado); g = (b - a) / p.atr; ok = (lado != 0) & np.isfinite(g) & np.isfinite(co) & (p.atr > 0) & p.entera & ~p.emp; x = pd.DataFrame(dict(sym=p.sym, f=p.fe, lado=lado, bruto=lado * g, neto=lado * g - co / p.atr, pb=1e4 * (lado * (b - a) - co) / a))[ok]; return x.assign(neto_epoca=x.neto)


def m1(clase, syms, vol):
    R = {k: [] for k in ("reversion", "sobreventa", "cierre", "devuelve", "todos")}
    for s in syms:
        p = clase(s); S, v = senales(p, vol(p)); hay = np.isfinite(v)
        for k, l in (("reversion", (S & (v < -U)) * 1.), ("sobreventa", (S & hay & (v >= -U)) * 1.), ("cierre", (~S & (v < -U)) * 1.), ("devuelve", -np.sign(np.nan_to_num(v)) * (np.abs(v) > U)), ("todos", hay * 1.)): R[k].append(tabla(p, l))
        print(s, p.n, p.fe.min(), p.fe.max(), "ops posibles", len(R["todos"][-1]), "costo ATR", round((R["todos"][-1].bruto - R["todos"][-1].neto).mean(), 3), flush=True); del p
    return {k: pd.concat(v) for k, v in R.items()}


def yahoo(sym, a="1990-01-01", b="2005-12-31"):
    """Diario ajustado por dividendo y división, sólo DESC. `px`: precio sin ajustar (para el costo en centavos)."""
    f = TMP / f"y_{sym.replace('^', '_')}.parquet"
    if not f.exists():
        t = lambda x: int(pd.Timestamp(x).timestamp()); r = subprocess.run(["curl", "-s", "-f", "-m", "25", "-A", "Mozilla/5.0", f"https://query1.finance.yahoo.com/v8/finance/chart/{sym.replace('^', '%5E')}?period1={t(a)}&period2={t(b)}&interval=1d&events=div"], capture_output=True).stdout; r = json.loads(r)["chart"]["result"][0]; q = r["indicators"]["quote"][0]; d = pd.DataFrame({k: q[k] for k in ("open", "high", "low", "close")}, dtype=float); aj = np.array(r["indicators"].get("adjclose", [{"adjclose": q["close"]}])[0]["adjclose"], float)
        d["px"] = d.close; d["f"] = (pd.to_datetime(np.array(r["timestamp"]) + r["meta"]["gmtoffset"], unit="s")).strftime("%Y%m%d").astype(int); d[["open", "high", "low", "close"]] = d[["open", "high", "low", "close"]].mul(aj / d.close, axis=0); d = d[desc(d.f)].dropna().drop_duplicates("f"); d.to_parquet(f)
    return pd.read_parquet(f)


class Diario(Base):
    def __init__(s, sym): d = yahoo(sym); s.sym = sym; s.fe = d.f.to_numpy(np.int64); s.fin(); s.o, h, l, s.c, s.px_ = (d[k].to_numpy(float) for k in ("open", "high", "low", "close", "px")); s.H, s.L = h[:, None], l[:, None]; s.rango(h, l, s.c); s.ibs = (s.c - l) / np.where(h > l, h - l, np.nan)
    def sig(s, t): return s.c


def diario(syms):
    V = yahoo("^VIX").set_index("f"); mi = ((V.close / V.close.rolling(10).mean() > 1.1).astype(int) + ((V.close - V.low) / (V.high - V.low) > .9)); R, T = [], []
    for s in syms:
        p = Diario(s); ca, _, _ = DV.caida(p); S = (p.prev(p.ibs) < .1) | ((p.prev(ca) >= 2) & (p.prev(mi.reindex(p.fe).to_numpy(float)) >= 1)); hay = np.isfinite(p.prev(p.ibs)) & (p.atr > 0); a, b = p.o, p.c; ep = np.where(p.fe < 20010409, .125, .01) / p.px_ + np.where(p.fe < 20010409, 0, 2e-4)
        x = pd.DataFrame(dict(sym=s, f=p.fe, lado=1., bruto=(b - a) / p.atr, neto=(b - a - 2e-4 * a) / p.atr, neto_epoca=(b - a - ep * a) / p.atr, pb=1e4 * (b / a - 1))); R.append(x[S & hay]); T.append(x[hay])
    return pd.concat(R), pd.concat(T)


def main():
    pd.set_option("display.width", 270, "display.max_columns", 40, "display.max_colwidth", 110); T = []; miedo = lambda p: DV.miedo(pd.DatetimeIndex(p.dt)); G = []
    F = m1(Futuro, ("NQ", "ES", "YM", "RTY"), miedo); print("CONTROL reversión publicada 481 ops, neto +0,151, t 2,7"); T += [fila("control 1 (elegido)", F["reversion"], F["todos"]), fila("control 2 (elegido)", F["devuelve"], F["todos"])]; G += [F[k].assign(dato=k + "_ELEGIDO") for k in ("reversion", "devuelve")]
    X = m1(Externo, tuple(EXT), miedo); uu = X["todos"]; r = X["reversion"]; d = X["devuelve"]; nu = lambda q, L: q[q.sym.isin(L)]
    T += [fila("1 PRINCIPAL: seis de afuera, regla entera", r, uu), fila("1 Europa", nu(r, ("DAX", "CAC", "SMI", "FTSE")), uu), fila("1 Asia", nu(r, ("NIK", "ASX")), uu), fila("1 parte: sobreventa sin caída al cierre", X["sobreventa"], uu), fila("1 parte: caída al cierre sin sobreventa", X["cierre"], uu), fila("todos los días", uu)]
    T += [fila("2 PRINCIPAL: DAX + SMI", nu(d, ("DAX", "SMI")), uu), fila("2 repetición: CAC, FTSE, Nikkei, ASX", nu(d, ("CAC", "FTSE", "NIK", "ASX")), uu), fila("2 los seis, compras", d[d.lado > 0], uu), fila("2 los seis, ventas", d[d.lado < 0], uu)]; G += [r.assign(dato="reversion_AFUERA"), d.assign(dato="devuelve_AFUERA")]
    ind = ("SPY", "MDY", "DIA", "QQQ", "IWM"); sec = tuple("XLB XLE XLF XLI XLK XLP XLU XLV XLY".split()); a, u = diario(ind + sec); T += [fila("1 media regla: 5 ETF de índice hasta 2005", nu(a, ind), nu(u, ind)), fila("1 media regla: 9 ETF de sector hasta 2005", nu(a, sec), nu(u, sec)), fila("ETF de índice hasta 2005, todos los días", nu(u, ind))]; G.append(a.assign(dato="media_regla_ETF_2005"))
    a, u = pd.concat([F["reversion"], F["sobreventa"]]), F["todos"]; T.append(fila("control: media regla en los cuatro elegidos", a, u))
    R = pd.DataFrame(T); print(R.to_string()); R.to_csv(AQUI / "TABLA_1_2_INDICES.csv", index=False); pd.concat(G)[["dato", "sym", "f", "lado", "bruto", "neto", "neto_epoca", "pb"]].round(4).to_csv(AQUI / "OPS_1_2_INDICES.csv", index=False)


if __name__ == "__main__":
    main()
