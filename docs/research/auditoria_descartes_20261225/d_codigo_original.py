"""El código original de cada descarte, corrido sin tocarlo sobre futuros DESC, por época, y con su defecto corregido al lado (segunda verificación)."""
# K68: ajusta — `nyo` compara el continuo crudo del original contra el mismo con roll_nt8.ajustar; el resto opera dentro de una sesión.
import sys, numpy as np, pandas as pd
from pathlib import Path
sys.path[:0] = [str(Path(__file__).parent), "tools", "tools/kaggle_mini_builder"]
from comun import MIC, IND, costos, tc
from edgelab.holdout import a5_bloque
from edgelab.research import m1_intradia as OR
from edgelab.metasimu.roll_nt8 import ajustar, detectar_rolls


def crudo(m, roll=False):
    D = OR.leer_m1nt8(f"data/m1nt8/{m}_M1_nonadj_utc.parquet"); f = (D.index + pd.Timedelta(hours=6)).strftime("%Y%m%d").astype(int).to_numpy(); b = {x: a5_bloque(int(x)) == "DESC" for x in np.unique(f)}; D = D[np.array([b[x] for x in f])]
    if roll:
        E = D.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT"); E = E[E.index.notna()]; E.index = E.index.tz_convert("UTC").tz_localize(None); E = ajustar(E, detectar_rolls(E, m), "suma"); E.index = E.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); return E
    return D


def linea(n, x, dia, bruto):
    dia = pd.DatetimeIndex(dia).year.to_numpy() * 10000 + pd.DatetimeIndex(dia).dayofyear.to_numpy(); y = dia // 10000; o = [n, len(x)]
    for k in (y > 0, y < 2020, y >= 2020): a, b = tc(np.asarray(bruto)[k], dia[k]), tc(np.asarray(x)[k], dia[k]); o += [f"{a[0]:+.3f} ({a[1]:.1f})", f"{b[0]:+.3f} ({b[1]:.1f})"]
    print(" | ".join(map(str, o)), flush=True)


que = sys.argv[1]; print("regla | n | bruto R (t) | neto R | bruto hasta 2019 | neto | bruto 2020+ | neto")
if que == "m1":
    A = {}
    for m in ("NQ", "ES", "YM", "RTY"):
        D = crudo(m); s = costos.friccion_rt_puntos(MIC[m]); V = OR.vwap_banda(D, s); V = V[V.modo == "REV"]
        for k, g in V.groupby(["k", "obj", "stop"]): A.setdefault(f"VWAPB {k}", []).append(g)
        O = OR.orb(D, s)
        for k, g in O[(O["min"] == 30) & (O.obj == 0)].groupby(["entrada", "stop"]): A.setdefault(f"ORB30 {k}", []).append(g)
        G = OR.gap_apertura(D, s)
        for k, g in G.groupby(["tam", "modo"]): A.setdefault(f"SALTO {k}", []).append(g)
        G = OR.ruptura_previo(D, s)
        for k, g in G.groupby("modo"): A.setdefault(f"PREVIO {k}", []).append(g)
    for k, L in A.items(): g = pd.concat(L); linea(k, g.r_neto, g.dia, g.r_bruto)
if que == "ema":                                      # la EMA de 2 minutos del original usa un cierre que todavía no ocurrió en los minutos pares
    for corr in (False, True):
        L = []
        for m in IND:
            D = crudo(m); D = D[(D.index.hour >= 8) & (D.index.hour < 16)]
            if corr:                                  # misma función con la EMA desplazada: la vela de 2 min se conoce recién al terminar
                res = pd.Series.resample; pd.Series.resample = lambda self, r, **k: res(self, r, label="right", **k) if r == "2min" else res(self, r, **k); D2 = D.copy()
                rei = pd.Series.reindex; pd.Series.reindex = lambda self, ix=None, **k: rei(self, ix + pd.Timedelta(minutes=1), **k) if k.get("method") == "ffill" else rei(self, ix, **k)
                try: O = OR.orb(D2, costos.friccion_rt_puntos(MIC[m]))
                finally: pd.Series.resample, pd.Series.reindex = res, rei
            else: O = OR.orb(D, costos.friccion_rt_puntos(MIC[m]))
            L.append(O[(O["min"] == 30) & (O.obj == 0) & (O.entrada == "EMA20")])
        for st in ("OPUESTO", "MITAD"): g = pd.concat(L); g = g[g.stop == st]; linea(f"EMA20 {st} {'corregida' if corr else 'original'}", g.r_neto, g.dia, g.r_bruto)
if que == "mini":
    import motor_intradia as MI
    A = {}
    for m in IND:
        b = MI.cargar_5m(m, bloques=("DESC",), hasta="2026-09-30"); S = MI.Serie(b.index, b.o, b.h, b.l, b.c, b.v, b.ses, b.blq); d = pd.to_datetime(S.us.astype(str)); fr = costos.friccion_rt_puntos(MIC[m])
        for g, k in MI.gatillos(S).items():
            for sal in ("CIERRE_RTH_s1", "CIERRE_RTH_s2"): r0, r1 = (MI.resultado(S, k, 1 if g.endswith("_L") else -1, sal, x) for x in (0., fr)); q = np.isfinite(r1); A.setdefault((g, sal), []).append((m, r1[q], d[q], r0[q]))
    for k, L in A.items():
        linea(f"{k[0]} {k[1]} 4 índices", np.concatenate([x[1] for x in L]), np.concatenate([x[2] for x in L]), np.concatenate([x[3] for x in L]))
        if k[1].endswith("s1"): [linea(f"{k[0]} {x[0]}", x[1], x[2], x[3]) for x in L]
if que == "nyo":
    import nyo_ruptura_20261203 as NY
    for roll in (False, True):
        for m in ("ES", "YM", "NQ"):
            D = crudo(m, roll); b = D.resample("1h").agg(dict(o="first", h="max", l="min", c="last")).dropna(); b.columns = ["open", "high", "low", "close"]; pc = b.close.shift(1); tr = np.maximum(b.high - b.low, np.maximum((b.high - pc).abs(), (b.low - pc).abs())); b["atr"] = tr.rolling(20).mean(); b["techo"] = b.high.shift(1).rolling(24).max(); b["dia"] = b.index.normalize(); ok = b.index.hour.isin((9, 10, 11)) & b.atr.notna() & b.techo.notna()
            if roll: ok &= ((b.index - pd.Series(b.index, b.index).shift(24)) < pd.Timedelta("5D")).to_numpy() & ((pd.Series(b.index, b.index).shift(-25) - b.index) < pd.Timedelta("5D")).to_numpy()   # nada que cruce un hueco entre tramos
            for nom, k in (("ruptura", b.close > b.techo), ("control", b.close <= b.techo)): S = NY.simular(b, (ok & k).to_numpy(), costos.friccion_rt_puntos(m)); linea(f"NYO {m} {nom} {'ajustado' if roll else 'crudo'}", S.R, S.dia, S.R_bruto)
