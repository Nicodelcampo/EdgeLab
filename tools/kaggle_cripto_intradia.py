#!/usr/bin/env python3
"""Arma el script autocontenido que mide en Kaggle las 9 estrategias cripto intradía del pre-registro CRIPTO_INTRADIA_20261212.

Pre-registro: docs/research/cripto_intradia_20261212/PREREGISTRO.md. Definición congelada: el texto CUERPO de este archivo (señal,
entrada, salida, stop, costo y funding de cada estrategia) más las constantes de abajo; VERSION la identifica en la salida.

Datos: archivo público de Binance (data.binance.vision), velas de 1 h y funding de perpetuos USDT-M, bajados DENTRO de Kaggle por la
cuenta nicobuttaro (la única con internet real). Sólo se piden los meses que tienen días DESC y cada fila se filtra por la lista de
días DESC (calculada acá con `a5_bloque`) antes de usarse; un assert corta si entra una fila de otro bloque. Nada se baja a la nube de
Duet: la salida es un resumen por estrategia impreso en el log.

Universo: docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv (sólo volumen y fecha de cotización de los 30 días previos al mes, nunca
retornos), rango ≤ 20, sin activos tradicionales ni estables (lista de tools/cripto_pit_v2.py más SKHYNIX y SNDK) ni símbolos no ASCII.

Uso: python tools/kaggle_cripto_intradia.py > /tmp/cripto_intradia_desc.py
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque  # noqa: E402

VERSION = "cripto_intradia_20261212_v1"
PRE = "docs/research/cripto_intradia_20261212/PREREGISTRO.md"
VEDADAS = re.compile(r"hold\s*out|termina[l]|sellad", re.I)
TOP = 20
EXCLUIR = {
    "CLUSDT", "BZUSDT", "MUUSDT", "INTCUSDT", "SOXLUSDT", "EWYUSDT", "KORUUSDT", "XAUUSDT", "XAGUSDT", "PAXGUSDT", "SPCXUSDT",
    "DRAMUSDT", "USDCUSDT", "BUSDUSDT", "FDUSDUSDT", "TUSDUSDT", "USDPUSDT", "EURUSDT", "GBPUSDT", "JPYUSDT", "NVDAUSDT", "TSLAUSDT",
    "AAPLUSDT", "AMZNUSDT", "GOOGLUSDT", "METAUSDT", "MSFTUSDT", "COINUSDT", "MSTRUSDT", "HOODUSDT", "PLTRUSDT", "SPXUSDT",
    "QQQUSDT", "SLVUSDT", "GLDUSDT", "USOUSDT", "SKHYNIXUSDT", "SNDKUSDT", "BTCDOMUSDT", "DEFIUSDT",
}


def dias_desc(desde=dt.date(2021, 1, 1), hasta=dt.date(2026, 9, 30)) -> list[int]:
    out, d = [], desde
    while d <= hasta:
        f = int(d.strftime("%Y%m%d"))
        if f < HOLDOUT_PRIMERA_SESION_INT and a5_bloque(f) == "DESC":
            out.append(f)
        d += dt.timedelta(days=1)
    return out


def universo(dias: list[int]) -> dict[str, list[str]]:
    meses = sorted({str(d)[:4] + "-" + str(d)[4:6] for d in dias})
    u = pd.read_csv(ROOT / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv")
    u = u[(u.rango <= TOP) & u.mes.isin(meses) & ~u.simbolo.isin(EXCLUIR) & u.simbolo.map(lambda s: str(s).isascii())]
    return {m: sorted(g.simbolo) for m, g in u.groupby("mes")}


CUERPO = r'''
import concurrent.futures as cf, io, json, math, time, urllib.request, zipfile
import numpy as np, pandas as pd
PERMS = set(DIAS)
VIS = "https://data.binance.vision/data/futures/um/monthly"
NOC = 10_000.0                       # USD por operación de evento; 2.500 por pata en las carteras transversales
H = pd.Timedelta(hours=1)

def bajar(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except Exception: pass
        time.sleep(1 + i)
    return None

def csv_zip(b):
    z = zipfile.ZipFile(io.BytesIO(b)); return pd.read_csv(z.open(z.namelist()[0]), header=None)

def dia_int(ts): return ts.strftime("%Y%m%d").astype(int)

def velas(sym, ym):
    b = bajar(f"{VIS}/klines/{sym}/1h/{sym}-1h-{ym}.zip")
    if b is None: return None
    r = csv_zip(b)
    if not str(r.iloc[0, 0]).strip().isdigit(): r = r.iloc[1:]
    r = r.iloc[:, :11].astype(float)
    r.columns = ["t", "o", "h", "l", "c", "v", "tc", "qv", "n", "tbv", "tbq"]
    t = r.t.astype("int64"); t = t.where(t < 10**14, t // 1000)
    r.index = pd.to_datetime(t, unit="ms", utc=True)
    r = r[dia_int(r.index).isin(PERMS)]                                  # filtro de días DESC antes de cualquier uso
    return r[["o", "h", "l", "c", "qv", "n", "tbq"]]

def funding(sym, ym):
    b = bajar(f"{VIS}/fundingRate/{sym}/{sym}-fundingRate-{ym}.zip")
    if b is None: return None
    r = csv_zip(b)
    if not str(r.iloc[0, 0]).strip().isdigit(): r = r.iloc[1:]
    t = r.iloc[:, 0].astype("int64"); t = t.where(t < 10**14, t // 1000)
    s = pd.Series(r.iloc[:, -1].astype(float).values, index=pd.DatetimeIndex(pd.to_datetime(t.values, unit="ms", utc=True)).floor("h"))
    return s[dia_int(s.index).isin(PERMS)]

MESES = sorted(UNI)
SYMS = sorted(set(s for m in MESES for s in UNI[m]) | {"BTCUSDT", "ETHUSDT"})
trab = [(s, m) for s in SYMS for m in MESES]
with cf.ThreadPoolExecutor(24) as ex:
    V = list(ex.map(lambda a: velas(*a), trab))
    F = list(ex.map(lambda a: funding(*a), trab))
VS, FS = {}, {}
for (s, m), v, f in zip(trab, V, F):
    if v is not None and len(v): VS.setdefault(s, []).append(v)
    if f is not None and len(f): FS.setdefault(s, []).append(f)
VS = {s: pd.concat(p).sort_index().loc[lambda d: ~d.index.duplicated()] for s, p in VS.items()}
FS = {s: pd.concat(p).sort_index().loc[lambda d: ~d.index.duplicated()] for s, p in FS.items()}
for s, d in VS.items(): assert set(dia_int(d.index)) <= PERMS, s
for s, d in FS.items(): assert set(dia_int(d.index)) <= PERMS, s

# grilla horaria de días DESC y bloques contiguos (nada mira ni se sostiene a través de un hueco)
dd = pd.to_datetime(pd.Series(sorted(PERMS)).astype(str), utc=True)
blq_dia = (dd.diff() != pd.Timedelta(days=1)).cumsum().values
G = pd.DatetimeIndex([d + k * H for d in dd for k in range(24)])
BLQ = pd.Series(np.repeat(blq_dia, 24), index=G)
MES = pd.Series(G.strftime("%Y-%m"), index=G)
def panel(col): return pd.DataFrame({s: d[col] for s, d in VS.items()}).reindex(G)
C, Hh, Lo, QV, N, TBQ = (panel(c) for c in ("c", "h", "l", "qv", "n", "tbq"))
FR = pd.DataFrame(FS).reindex(G).fillna(0.0)                          # funding liquidado al inicio de cada hora
EN_U = pd.DataFrame(False, index=G, columns=C.columns)
for m in MESES:
    cols = [s for s in UNI[m] if s in EN_U.columns]; EN_U.loc[MES.values == m, cols] = True

def gb(df): return df.groupby(BLQ.values)
def roll(df, w, f, mp=None): return gb(df).transform(lambda x: getattr(x.rolling(w, min_periods=mp or w), f)())
def adelante(df, k): return gb(df).shift(-k)
LR = np.log(C).groupby(BLQ.values).diff()
SIG72 = roll(LR, 72, "std", 48)
ADV = roll(QV, 480, "mean", 24) * 24
SIGD = roll(LR, 72, "std", 24) * math.sqrt(24)

def costo_rt(sym, t, noc=NOC):
    """Costo ida y vuelta en fracción, perfil binance_taker de edgelab/cripto_simulador.py (taker 5 pb, medio spread por ADV, impacto)."""
    a, sd = ADV.at[t, sym], SIGD.at[t, sym]
    if not (a > 0) or not np.isfinite(sd): return np.nan
    hs = 3.0 * min(max(math.sqrt(5e7 / a), 0.5), 4.0)
    imp = min(1e4 * 0.15 * sd * math.sqrt(noc / a), 150.0)
    return 2 * (5.0 + hs + imp) / 1e4

def fund(sym, t0, t1, lado):
    """Funding pagado (positivo = costo) por una posición abierta al cierre t0 y cerrada al cierre t1: liquidaciones en (t0, t1)."""
    f = FR[sym]; m = (f.index > t0) & (f.index < t1)
    return float(lado * f[m].sum())

OPS = {}
def evento(nombre, sym, t, k, lado, extra_ret=0.0, extra_costo=0.0, extra_fund=0.0, noc=NOC):
    """Entra al cierre de la vela t (hora t+1h), sale al cierre de la vela t+k. Bruto, costo y funding en fracción del nocional."""
    c0, c1 = C.at[t, sym], C[sym].shift(-k).get(t, np.nan)
    if not np.isfinite(c0) or not np.isfinite(c1) or BLQ.get(t + k * H, -1) != BLQ[t]: return False
    cr = costo_rt(sym, t, noc)
    if not np.isfinite(cr): return False
    b = lado * (c1 / c0 - 1) + extra_ret
    OPS.setdefault(nombre, []).append((t, sym, lado, b, cr + extra_costo, fund(sym, t + H, t + (k + 1) * H, lado) + extra_fund))
    return True

def eventos_sin_solape(nombre, señal_larga, señal_corta, k, syms=None):
    cols = syms or list(C.columns)
    for s in cols:
        if s not in C.columns: continue
        libre = None
        idx_l = set(señal_larga.index[señal_larga[s].fillna(False).values]) if señal_larga is not None else set()
        idx_c = set(señal_corta.index[señal_corta[s].fillna(False).values]) if señal_corta is not None else set()
        for t in sorted(idx_l | idx_c):
            if libre is not None and t < libre: continue
            lado = 1 if t in idx_l else -1
            if evento(nombre, s, t, k, lado): libre = t + k * H

# S3 / S4: liquidación y euforia horaria con volumen
R1 = C / C.groupby(BLQ.values).shift(1) - 1
VSP = QV > 3 * roll(QV, 72, "mean").groupby(BLQ.values).shift(1)
eventos_sin_solape("S3_LIQUIDACION_REBOTE", EN_U & (R1 < -4 * SIG72.groupby(BLQ.values).shift(1)) & VSP, None, 6)
eventos_sin_solape("S4_EUFORIA_FADE", None, EN_U & (R1 > 4 * SIG72.groupby(BLQ.values).shift(1)) & VSP, 6)

# S5: funding alrededor de la liquidación. Señal = tasa liquidada anterior (causal); entra 2 h antes y sale 1 h después
for s in C.columns:
    f = FS.get(s)
    if f is None: continue
    ant = f.shift(1)
    for T, r_prev in ant.dropna().items():
        t = T - 3 * H                                                    # vela cuyo cierre es T-2h
        if t not in EN_U.index or not EN_U.at[t, s] or abs(r_prev) <= 0.0005: continue
        evento("S5_FUNDING_HORA", s, t, 3, -1 if r_prev > 0 else 1)

# S6: BTC lidera; 4 alts más atrasadas en la dirección de BTC, cubiertas con beta de BTC, 2 h
RB = R1["BTCUSDT"]
BETA = gb(R1).transform(lambda x: x.rolling(72, min_periods=72).cov(RB.loc[x.index]) / RB.loc[x.index].rolling(72, min_periods=72).var())
BETA = BETA.groupby(BLQ.values).shift(1)
for t in RB.index[(RB.abs() > 0.015).values]:
    d = np.sign(RB[t]); el = [s for s in C.columns if s not in ("BTCUSDT",) and EN_U.at[t, s] and np.isfinite(BETA.at[t, s]) and np.isfinite(R1.at[t, s])]
    if len(el) < 8: continue
    res = pd.Series({s: R1.at[t, s] - BETA.at[t, s] * RB[t] for s in el})
    for s in (res.sort_values() if d > 0 else -res).sort_values().index[:4]:
        b = BETA.at[t, s]; cb, cb1 = C.at[t, "BTCUSDT"], C["BTCUSDT"].shift(-2).get(t, np.nan)
        if not np.isfinite(cb1): continue
        cobertura = -d * b * (cb1 / cb - 1)
        evento("S6_BTC_LIDERA_ALTS", s, t, 2, int(d), extra_ret=cobertura, extra_costo=abs(b) * costo_rt("BTCUSDT", t),
               extra_fund=fund("BTCUSDT", t + H, t + 3 * H, -int(d) * b))

# S7: ruptura del rango 00-08 UTC en BTC y ETH, entre 08 y 16 UTC; sale 23:59 UTC o si cierra del otro lado del medio
for s in ("BTCUSDT", "ETHUSDT"):
    for dia_ in sorted(PERMS):
        d0 = pd.Timestamp(str(dia_), tz="UTC"); rng = pd.date_range(d0, periods=8, freq="h")
        if not all(x in C.index for x in rng) or C.loc[rng, s].isna().any(): continue
        hi, lo = Hh.loc[rng, s].max(), Lo.loc[rng, s].min(); mid = (hi + lo) / 2
        for k in range(8, 16):
            t = d0 + k * H; c = C.at[t, s]
            if not np.isfinite(c): continue
            lado = 1 if c > hi else (-1 if c < lo else 0)
            if lado == 0: continue
            sal = 23 - k
            for j in range(1, 23 - k + 1):
                cj = C.at[t + j * H, s]
                if np.isfinite(cj) and lado * (cj - mid) < 0: sal = j; break
            evento("S7_RUPTURA_ASIA_MAYORES", s, t, sal, lado); break

# S8: compresión (rango 24 h en el decil bajo de sus 14 días) y ruptura del máximo/mínimo de 24 h; 12 h
HI24 = roll(Hh, 24, "max"); LO24 = roll(Lo, 24, "min"); RG = (HI24 - LO24) / C
Q10 = gb(RG).transform(lambda x: x.rolling(336, min_periods=336).quantile(0.10))
COMP = (RG <= Q10).groupby(BLQ.values).shift(1).fillna(False).astype(bool)
eventos_sin_solape("S8_COMPRESION_RUPTURA", EN_U & COMP & (C > HI24.groupby(BLQ.values).shift(1)),
                   EN_U & COMP & (C < LO24.groupby(BLQ.values).shift(1)), 12)

# S9: flujo agresor de 4 h extremo en BTC y ETH (z contra 7 días) → sigue 4 h
TB4 = roll(TBQ, 4, "sum") / roll(QV, 4, "sum")
Z9 = (TB4 - roll(TB4, 168, "mean").groupby(BLQ.values).shift(1)) / roll(TB4, 168, "std").groupby(BLQ.values).shift(1)
eventos_sin_solape("S9_OFI_TS_MAYORES", Z9 > 2, Z9 < -2, 4, ["BTCUSDT", "ETHUSDT"])

# S1 / S2: carteras transversales dólar-neutrales, 4 largos y 4 cortos de U(m), pesos ±0,25, costo por cambio de peso
TBF = roll(TBQ, 24, "sum") / roll(QV, 24, "sum") - 0.5
EF = (C - C.groupby(BLQ.values).shift(24)) / roll((C - C.groupby(BLQ.values).shift(1)).abs(), 24, "sum")
CNT = roll(N, 24, "sum") / (roll(N, 168, "sum") / 7)
EFC = EF * np.log(CNT)
CSH = {k: C.shift(-k) for k in (4, 8)}
CART = {}
def cartera(nombre, señal, horas, per):
    w_ant = pd.Series(0.0, index=C.columns); filas = []
    for t in G[G.hour.isin(horas)]:
        el = señal.loc[t][EN_U.loc[t]].dropna()
        c1 = CSH[per].loc[t] if BLQ.get(t + per * H, -1) == BLQ[t] else None
        w = pd.Series(0.0, index=C.columns)
        if c1 is not None and len(el) >= 8:
            o = el.sort_values(); w[o.index[-4:]] = 0.25; w[o.index[:4]] = -0.25
        r = (c1 / C.loc[t] - 1).fillna(0.0) if c1 is not None else pd.Series(0.0, index=C.columns)
        ow = {s: costo_rt(s, t, 2500.0) / 2 for s in w.index[(w != 0) | (w_ant != 0)]}
        dw = (w - w_ant).abs()
        costo = float(sum(dw[s] * ow[s] for s in ow if np.isfinite(ow[s])))
        bruto = float((w * r).sum())
        fpag = float(sum(fund(s, t + H, t + (per + 1) * H, w[s]) for s in w.index[w != 0]))
        if (w != 0).any() or (w_ant != 0).any(): filas.append((t, bruto, costo, fpag, float(dw.sum())))
        w_ant = w if c1 is not None else pd.Series(0.0, index=C.columns)
    CART[nombre] = pd.DataFrame(filas, columns=["t", "b", "c", "f", "giro"]).set_index("t")
cartera("S1_XS_FLUJO_TAKER_8H", TBF, (0, 8, 16), 8)
cartera("S2_XS_EFICIENCIA_4H", EFC, (0, 4, 8, 12, 16, 20), 4)

# placebo de momento: misma moneda, misma hora del día, mismo bloque, horas sin señal, mismo lado y tenencia (20 sorteos)
rng_ = np.random.default_rng(20261212)
def placebo(nombre, ops, k_de):
    out = []
    for (t, s, lado, b, c, f) in ops:
        k = k_de(t, s)
        cand = G[(BLQ.values == BLQ[t]) & (G.hour == t.hour) & (G != t)]
        if len(cand) == 0: continue
        for x in rng_.choice(cand, size=min(20, len(cand)), replace=False):
            x = pd.Timestamp(x); c1 = C[s].shift(-k).get(x, np.nan)
            if BLQ.get(x + k * H, -1) == BLQ[x] and np.isfinite(c1) and np.isfinite(C.at[x, s]): out.append(lado * (c1 / C.at[x, s] - 1))
    return float(np.mean(out)) if out else None
K_FIJO = {"S3_LIQUIDACION_REBOTE": 6, "S4_EUFORIA_FADE": 6, "S5_FUNDING_HORA": 3, "S6_BTC_LIDERA_ALTS": 2, "S8_COMPRESION_RUPTURA": 12, "S9_OFI_TS_MAYORES": 4, "S7_RUPTURA_ASIA_MAYORES": 8}

def t_dia(serie_por_dia):
    x = np.asarray(serie_por_dia, float); x = x[np.isfinite(x)]
    return float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))) if len(x) > 2 and x.std(ddof=1) > 0 else None

RES, DIARIA = {}, {}
def resumir(nombre, df, por_op):
    df = df.copy(); df["bp"] = df.b; df["b"] = df.bp - df.f; df["n_"] = df.b - df.c      # bruto = precio + funding cobrado
    dia = df.groupby(df.index.strftime("%Y%m%d")).agg(b=("b", "sum"), c=("c", "sum"), n=("n_", "sum"))
    DIARIA[nombre] = dia.n
    mes = df.groupby(df.index.strftime("%Y-%m")).n_.sum()
    meses_desc = len(MESES)
    giro = df.giro.mean() if "giro" in df else 2.0
    r = dict(n=int(len(df)), por_mes=round(len(df) / meses_desc, 1), precio_pb=round(1e4 * df.bp.mean(), 2), bruto_pb=round(1e4 * df.b.mean(), 2), costo_pb=round(1e4 * df.c.mean(), 2),
             funding_pb=round(1e4 * df.f.mean(), 2), neto_pb=round(1e4 * df.n_.mean(), 2),
             puerta=bool(df.b.mean() >= 2 * df.c.mean()), t_neto=t_dia(dia.n), t_bruto=t_dia(dia.b),
             meses_pos=round(float((mes > 0).mean()), 2), top2_meses=round(float(mes.sort_values(ascending=False).head(2).sum() / mes[mes > 0].sum()), 2) if (mes > 0).any() else None,
             neto_20pb=round(1e4 * (df.b.mean() - giro / 2 * 20e-4), 2), neto_40pb=round(1e4 * (df.b.mean() - giro / 2 * 40e-4), 2),
             neto_por_mes_pb=round(1e4 * mes.mean(), 1))
    RES[nombre] = r

for nombre, ops in OPS.items():
    df = pd.DataFrame(ops, columns=["t", "s", "lado", "b", "c", "f"]).set_index("t").sort_index()
    resumir(nombre, df, True)
    k_de = (lambda t, s, n=nombre: K_FIJO[n])
    RES[nombre]["placebo_momento_pb"] = (lambda v: round(1e4 * v, 2) if v is not None else None)(placebo(nombre, ops[:400], k_de))
    RES[nombre]["simbolos"] = int(df.s.nunique())
for nombre, df in CART.items():
    resumir(nombre, df, False)
    # placebo: ranking al azar con el mismo universo y la misma hora (20 sorteos), bruto medio por período
    pb = []
    for _ in range(20):
        al = pd.DataFrame(rng_.standard_normal(C.shape), index=G, columns=C.columns)
        sub = df.index[::5]
        for t in sub:
            el = al.loc[t][EN_U.loc[t]].dropna(); per = 8 if nombre.startswith("S1") else 4
            if len(el) < 8 or BLQ.get(t + per * H, -1) != BLQ[t]: continue
            o = el.sort_values(); r = CSH[per].loc[t] / C.loc[t] - 1
            pb.append(0.25 * (r[o.index[-4:]].sum() - r[o.index[:4]].sum()))
    RES[nombre]["placebo_azar_pb"] = round(1e4 * float(np.nanmean(pb)), 2) if pb else None

# número efectivo de pruebas con la correlación de las series diarias netas (días con operación de alguna)
M = pd.DataFrame(DIARIA).fillna(0.0)
ev = np.clip(np.linalg.eigvalsh(M.corr().fillna(0.0).values), 0, None)
N_EF = float(ev.sum() ** 2 / (ev ** 2).sum()) if ev.sum() > 0 else None
print("RESULTADO_JSON " + json.dumps(dict(version=VERSION, meses_desc=len(MESES), dias_desc=len(PERMS), simbolos=len(VS),
                                          n_efectivo=N_EF, estrategias=RES), ensure_ascii=True))
'''


def script() -> str:
    dias = dias_desc()
    uni = universo(dias)
    tramos, ini = [], None                                               # días DESC como tramos contiguos (texto corto)
    for i, d in enumerate(dias):
        if ini is None: ini = d
        sig = dias[i + 1] if i + 1 < len(dias) else None
        f0 = dt.datetime.strptime(str(d), "%Y%m%d").date()
        if sig is None or dt.datetime.strptime(str(sig), "%Y%m%d").date() != f0 + dt.timedelta(days=1):
            tramos.append(f"{ini}-{d}"); ini = None
    u = {m: " ".join(x[:-4] for x in v) for m, v in uni.items()}
    cab = (f"# EdgeLab {VERSION}: 9 estrategias cripto intradía, sólo días DESC (pre-registro {PRE}).\n"
           f"import datetime as _d\nVERSION = {VERSION!r}\nTRAMOS = {json.dumps(' '.join(tramos))}\nU = {json.dumps(u)}\n"
           "DIAS = []\nfor _t in TRAMOS.split():\n    _a, _b = (_d.datetime.strptime(x, '%Y%m%d').date() for x in _t.split('-'))\n"
           "    while _a <= _b: DIAS.append(int(_a.strftime('%Y%m%d'))); _a += _d.timedelta(days=1)\n"
           "UNI = {m: [x + 'USDT' for x in v.split()] for m, v in U.items()}\n"
           f"assert len(DIAS) == {len(dias)} and sum(map(len, UNI.values())) == {sum(map(len, uni.values()))}\n")
    s = cab + CUERPO
    assert not VEDADAS.search(s), "texto con palabras que el puente rechaza"
    return s


if __name__ == "__main__":
    sys.stdout.write(script())
