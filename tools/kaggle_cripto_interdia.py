#!/usr/bin/env python3
"""Arma el script autocontenido que mide en Kaggle las 7 estrategias cripto interdía del pre-registro CRIPTO_INTERDIA_20261212.

Pre-registro: docs/research/cripto_interdia_20261212/PREREGISTRO.md. Definición congelada: el texto CUERPO de este archivo (señal,
entrada, salida, costo, funding y E0 de cada estrategia) más las constantes de abajo; VERSION la identifica en la salida.

Datos: archivo público de Binance (data.binance.vision), velas diarias (UTC) y funding de perpetuos USDT-M, bajados DENTRO de Kaggle por la
cuenta nicobuttaro (la única con internet real). Sólo se piden los meses que tienen días DESC y cada fila se filtra por la lista de
días DESC (calculada acá con `a5_bloque`) antes de usarse; un assert corta si entra una fila de otro bloque. Nada se baja a la nube de
Duet: la salida es un resumen por estrategia impreso en el log.

Universo: docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv (sólo volumen y fecha de cotización de los 30 días previos al mes, nunca
retornos), rango ≤ 20, sin activos tradicionales ni estables (lista de tools/cripto_pit_v2.py más SKHYNIX y SNDK) ni símbolos no ASCII.

Uso: python tools/kaggle_cripto_interdia.py > /tmp/cripto_interdia_desc.py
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

VERSION = "cripto_interdia_20261212_v1"
PRE = "docs/research/cripto_interdia_20261212/PREREGISTRO.md"
VEDADAS = re.compile(r"hold\s*out|termina[l]|sellad", re.I)
TOP = 20
EXCLUIR = {
    "CLUSDT", "BZUSDT", "MUUSDT", "INTCUSDT", "SOXLUSDT", "EWYUSDT", "KORUUSDT", "XAUUSDT", "XAGUSDT", "PAXGUSDT", "SPCXUSDT",
    "DRAMUSDT", "USDCUSDT", "BUSDUSDT", "FDUSDUSDT", "TUSDUSDT", "USDPUSDT", "EURUSDT", "GBPUSDT", "JPYUSDT", "NVDAUSDT", "TSLAUSDT",
    "AAPLUSDT", "AMZNUSDT", "GOOGLUSDT", "METAUSDT", "MSFTUSDT", "COINUSDT", "MSTRUSDT", "HOODUSDT", "PLTRUSDT", "SPXUSDT",
    "QQQUSDT", "SLVUSDT", "GLDUSDT", "USOUSDT", "SKHYNIXUSDT", "SNDKUSDT", "BTCDOMUSDT", "DEFIUSDT",
}


def dias_desc(desde=dt.date(2021, 1, 1), hasta=dt.date(2026, 9, 30)) -> list[int]:
    """Días DESC: la misma definición que `tools/kaggle_cripto_intradia.py` (importada, no copiada)."""
    import importlib.util
    sp = importlib.util.spec_from_file_location("kaggle_cripto_intradia", ROOT / "tools" / "kaggle_cripto_intradia.py")
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m.dias_desc(desde, hasta)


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
NOC = 10_000.0                       # USD por operación (por moneda); en D5 la pata de BTC es |β| × NOC
N_PLACEBO = 2000
ALFA = 0.05
Q_BH = 0.10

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
    b = bajar(f"{VIS}/klines/{sym}/1d/{sym}-1d-{ym}.zip")
    if b is None: return None
    r = csv_zip(b)
    if not str(r.iloc[0, 0]).strip().isdigit(): r = r.iloc[1:]
    r = r.iloc[:, :11].astype(float)
    r.columns = ["t", "o", "h", "l", "c", "v", "tc", "qv", "n", "tbv", "tbq"]
    t = r.t.astype("int64"); t = t.where(t < 10**14, t // 1000)
    r.index = pd.to_datetime(t, unit="ms", utc=True)
    r = r[dia_int(r.index).isin(PERMS)]                                  # filtro de días DESC antes de cualquier uso
    return r[["o", "h", "l", "c", "qv"]]

def funding(sym, ym):
    b = bajar(f"{VIS}/fundingRate/{sym}/{sym}-fundingRate-{ym}.zip")
    if b is None: return None
    r = csv_zip(b)
    if not str(r.iloc[0, 0]).strip().isdigit(): r = r.iloc[1:]
    t = r.iloc[:, 0].astype("int64"); t = t.where(t < 10**14, t // 1000)
    s = pd.Series(r.iloc[:, -1].astype(float).values, index=pd.DatetimeIndex(pd.to_datetime(t.values, unit="ms", utc=True)))
    s = s[dia_int(s.index).isin(PERMS)]
    return s.groupby(s.index.floor("D")).sum()                           # funding liquidado en cada día UTC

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

# panel diario de días DESC; bloques contiguos (nada mira ni se sostiene a través de un hueco)
D = pd.DatetimeIndex(pd.to_datetime(pd.Series(sorted(PERMS)).astype(str), utc=True))
ND = len(D)
BLQ = np.asarray((pd.Series(D).diff() != pd.Timedelta(days=1)).cumsum().values)
MESI = np.searchsorted(np.array(MESES), np.asarray(D.strftime("%Y-%m")))
COLS = sorted(VS)
J = {s: j for j, s in enumerate(COLS)}
def panel(col): return pd.DataFrame({s: d[col] for s, d in VS.items()}).reindex(D)[COLS]
O, Hh, Lo, C, QV = (panel(c) for c in ("o", "h", "l", "c", "qv"))
FD = pd.DataFrame(FS).reindex(index=D, columns=COLS).fillna(0.0)
EN_U = pd.DataFrame(False, index=D, columns=COLS)
for m in MESES:
    cols = [s for s in UNI[m] if s in COLS]; EN_U.loc[np.asarray(D.strftime("%Y-%m")) == m, cols] = True

def gb(df): return df.groupby(BLQ)
def roll(df, w, f, mp=None): return gb(df).transform(lambda x: getattr(x.rolling(w, min_periods=mp or w), f)())
def prev(df): return gb(df).shift(1)
LR = np.log(C).groupby(BLQ).diff()
SIG20 = prev(roll(LR, 20, "std", 15))                                    # conocido al cierre del día anterior
ADV = prev(roll(QV, 20, "mean", 10))
CA, FA, BLA = C.to_numpy(float), FD.to_numpy(float), BLQ

def costo_rt(j, e, noc):
    """Costo ida y vuelta en fracción del nocional, perfil binance_taker (taker 5 pb, medio spread por ADV, impacto con σ diaria)."""
    a, sd = ADV.iat[e, j], SIG20.iat[e, j]
    if not (a > 0) or not np.isfinite(sd): return np.nan
    hs = 3.0 * min(max(math.sqrt(5e7 / a), 0.5), 4.0)
    imp = min(1e4 * 0.15 * sd * math.sqrt(noc / a), 150.0)
    return 2 * (5.0 + hs + imp) / 1e4

def precio(e, k, patas):
    """Retorno de precio (fracción de NOC) de una operación que entra al cierre del día e y sale al cierre del día e+k."""
    if e < 0 or e + k >= ND or BLA[e] != BLA[e + k]: return np.nan
    r = 0.0
    for j, w in patas:
        c0, c1 = CA[e, j], CA[e + k, j]
        if not (np.isfinite(c0) and np.isfinite(c1)): return np.nan
        r += w * (c1 / c0 - 1)
    return r

def fund_pagado(e, k, patas):
    return float(sum(w * FA[e + 1:e + k + 1, j].sum() for j, w in patas))

OPS = {}
def evento(nombre, e, k, patas):
    """patas = [(columna, peso con signo)], peso 1 = NOC. Devuelve True si la operación es válida (ventana dentro del bloque)."""
    p = precio(e, k, patas)
    if not np.isfinite(p): return False
    cs = [costo_rt(j, e, abs(w) * NOC) for j, w in patas]
    if not all(np.isfinite(cs)): return False
    c = float(sum(abs(w) * x for (j, w), x in zip(patas, cs)))
    OPS.setdefault(nombre, []).append((e, k, tuple(patas), p, c, fund_pagado(e, k, patas)))
    return True

def por_moneda(nombre, larga, corta, k, syms=None):
    """Una posición por moneda a la vez; la señal del cierre del día e entra a ese cierre."""
    for s in (syms or COLS):
        j = J[s]; libre = -1
        L = larga[s].fillna(False).to_numpy(bool) if larga is not None else np.zeros(ND, bool)
        S = corta[s].fillna(False).to_numpy(bool) if corta is not None else np.zeros(ND, bool)
        for e in np.flatnonzero(L | S):
            if e < libre: continue
            if evento(nombre, int(e), k, [(j, 1.0 if L[e] else -1.0)]): libre = e + k

R1 = C / prev(C) - 1
U = EN_U
# D1 / D2: caída y subida diaria de más de 2,5 desvíos de 20 días
por_moneda("D1_CAIDA_DIARIA_REV", U & (R1 < -2.5 * SIG20), None, 3)
por_moneda("D2_SUBIDA_DIARIA_CONT", U & (R1 > 2.5 * SIG20), None, 3)

# D3: fin de semana movido (sábado + domingo UTC, z > 1,5 con σ·√2) → en contra desde el cierre del domingo, 2 días
DOW = np.asarray(D.dayofweek)
R2 = C / gb(C).shift(2) - 1
DOM = pd.DataFrame(np.repeat((DOW == 6)[:, None], len(COLS), 1), index=D, columns=COLS)
Z_FS = R2 / (SIG20 * math.sqrt(2))
por_moneda("D3_FINDE_REV", U & DOM & (Z_FS < -1.5), U & DOM & (Z_FS > 1.5), 2)

# D4: compresión (rango de 5 días / cierre en el decil bajo de sus 60 días previos) y cierre fuera del rango de 5 días previo → sigue 5 días
HI5, LO5 = prev(roll(Hh, 5, "max")), prev(roll(Lo, 5, "min"))
RG5 = (HI5 - LO5) / prev(C)
Q10 = prev(gb(RG5).transform(lambda x: x.rolling(60, min_periods=60).quantile(0.10)))
COMP = (RG5 <= Q10)
por_moneda("D4_COMPRESION_RUPTURA_D", U & COMP & (C > HI5), U & COMP & (C < LO5), 5)

# D5: día fuerte de BTC (|r| > 2 σ20) → las 4 alts de U con residuo más atrasado en esa dirección, cubiertas con β de 60 días, 2 días
jb = J["BTCUSDT"]; RB = R1["BTCUSDT"]
BETA = prev(gb(R1).transform(lambda x: x.rolling(60, min_periods=40).cov(RB.loc[x.index]) / RB.loc[x.index].rolling(60, min_periods=40).var()))
for e in np.flatnonzero((RB.abs() > 2 * SIG20["BTCUSDT"]).fillna(False).to_numpy(bool)):
    d = float(np.sign(RB.iat[e]))
    el = [s for s in COLS if s != "BTCUSDT" and U.iat[e, J[s]] and np.isfinite(BETA.iat[e, J[s]]) and np.isfinite(R1.iat[e, J[s]])]
    if len(el) < 8: continue
    res = pd.Series({s: d * (R1.iat[e, J[s]] - BETA.iat[e, J[s]] * RB.iat[e]) for s in el}).sort_values()
    for s in res.index[:4]:
        b = BETA.iat[e, J[s]]
        evento("D5_ALT_REZAGO_BTC", int(e), 2, [(J[s], d), (jb, -d * b)])

# D6: volumen extremo (> 3 × media de 20 días previa) con cierre en el 10 % alto (bajo) del rango del día → sigue 3 días
POS = (C - Lo) / (Hh - Lo).where(Hh > Lo)
VX = QV > 3 * ADV
por_moneda("D6_VOLUMEN_EXTREMO_CONT", U & VX & (POS >= 0.9), U & VX & (POS <= 0.1), 3)

# D7: tres semanas UTC completas (lunes a domingo) seguidas al alza (a la baja) → largo (corto) 7 días desde el cierre del domingo
RW = C / gb(C).shift(7) - 1
W1, W2, W3 = RW, gb(RW).shift(7), gb(RW).shift(14)
por_moneda("D7_RACHA_SEMANAL", U & DOM & (W1 > 0) & (W2 > 0) & (W3 > 0), U & DOM & (W1 < 0) & (W2 < 0) & (W3 < 0), 7)

NOMBRES = ["D1_CAIDA_DIARIA_REV", "D2_SUBIDA_DIARIA_CONT", "D3_FINDE_REV", "D4_COMPRESION_RUPTURA_D", "D5_ALT_REZAGO_BTC",
           "D6_VOLUMEN_EXTREMO_CONT", "D7_RACHA_SEMANAL"]
NM = len(MESES)
def t_sf(t, df):
    from math import lgamma
    x = df / (df + t * t)
    # cola superior de la t de Student con la beta incompleta regularizada (fracción continua)
    def betacf(a, b, x):
        qab, qap, qam = a + b, a + 1, a - 1; c, d = 1.0, 1 - qab * x / qap; d = 1 / d if abs(d) > 1e-30 else 1e30; h = d
        for m in range(1, 300):
            m2 = 2 * m; aa = m * (b - m) * x / ((qam + m2) * (a + m2)); d = 1 + aa * d; d = 1e-30 if abs(d) < 1e-30 else d; c = 1 + aa / c
            c = 1e-30 if abs(c) < 1e-30 else c; d = 1 / d; h *= d * c; aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2)); d = 1 + aa * d
            d = 1e-30 if abs(d) < 1e-30 else d; c = 1 + aa / c; c = 1e-30 if abs(c) < 1e-30 else c; d = 1 / d; de = d * c; h *= de
            if abs(de - 1) < 3e-12: break
        return h
    a, b = df / 2, 0.5
    bt = math.exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    ib = bt * betacf(a, b, x) / a if x < (a + 1) / (a + b + 2) else 1 - bt * betacf(b, a, 1 - x) / b
    return 0.5 * ib if t > 0 else 1 - 0.5 * ib

def mensual(ops, sh=0, con_fund=True):
    """Suma mensual neta (fracción de NOC) de las operaciones corridas sh días (corrimiento circular sobre los días DESC)."""
    S = np.zeros(NM); n = 0
    for (e, k, patas, p, c, f) in ops:
        e2 = (e + sh) % ND if sh else e
        p2 = p if not sh else precio(e2, k, patas)
        if not np.isfinite(p2): continue
        f2 = f if not sh else fund_pagado(e2, k, patas)
        S[MESI[e2]] += p2 - (f2 if con_fund else 0.0) - c; n += 1
    return S, n

rng = np.random.default_rng(20261212)
RES, MENS = {}, {}
for nombre in NOMBRES:
    ops = OPS.get(nombre, [])
    if not ops:
        RES[nombre] = dict(n=0, puerta=False, decision="SIN_OPERACIONES"); continue
    p = np.array([o[3] for o in ops]); c = np.array([o[4] for o in ops]); f = np.array([o[5] for o in ops])
    b = p - f; neto = b - c
    S, _ = mensual(ops); MENS[nombre] = S
    obs, sd = S.mean(), S.std(ddof=1)
    t = obs / (sd / math.sqrt(NM)) if sd > 0 else 0.0
    p_neto = t_sf(t, NM - 1)
    plac = np.empty(N_PLACEBO)
    for i in range(N_PLACEBO):
        plac[i] = mensual(ops, int(rng.integers(20, ND - 20)))[0].mean()
    p_info = float((1 + (plac >= obs).sum()) / (1 + N_PLACEBO))
    act = np.bincount(MESI[[o[0] for o in ops]], minlength=NM) > 0
    pos = S[act] > 0
    top2 = float(np.sort(S)[::-1][:2].sum() / S[S > 0].sum()) if (S > 0).any() else None
    giro = np.array([sum(abs(w) for _, w in o[2]) for o in ops])
    RES[nombre] = dict(n=int(len(ops)), por_mes=round(len(ops) / NM, 1), dias_medios=round(float(np.mean([o[1] for o in ops])), 1),
                       precio_pb=round(1e4 * p.mean(), 2), funding_pagado_pb=round(1e4 * f.mean(), 2), bruto_pb=round(1e4 * b.mean(), 2),
                       costo_pb=round(1e4 * c.mean(), 2), neto_pb=round(1e4 * neto.mean(), 2), puerta=bool(b.mean() >= 2 * c.mean()),
                       t_mes=round(float(t), 3), p_neto=round(p_neto, 4), p_info=round(p_info, 4),
                       gana_e0=bool(p_info <= ALFA and p_neto <= ALFA), p_e0=round(max(p_info, p_neto), 4),
                       meses_pos=round(float(pos.mean()), 2) if act.any() else None, top2_meses=round(top2, 2) if top2 is not None else None,
                       neto_mes_pb=round(1e4 * obs, 1), neto_20pb=round(1e4 * (b.mean() - giro.mean() * 20e-4), 2),
                       neto_40pb=round(1e4 * (b.mean() - giro.mean() * 40e-4), 2),
                       placebo_mes_pb=round(1e4 * float(plac.mean()), 1), simbolos=int(len({o[2][0][0] for o in ops})))

# BH q 0,10 sobre la familia de 7 (p_e0; las que no pasan la puerta cuentan con p = 1)
pv = np.array([RES[n]["p_e0"] if RES[n].get("puerta") else 1.0 for n in NOMBRES])
orden = np.argsort(pv); m = len(pv); ok = np.zeros(m, bool)
for r, i in enumerate(orden, 1):
    if pv[i] <= Q_BH * r / m: ok[orden[:r]] = True
for n, b_ in zip(NOMBRES, ok):
    r = RES[n]; r["bh"] = bool(b_)
    if not r.get("puerta"): r["decision"] = r.get("decision", "DESCARTADA_COSTO")
    elif r["gana_e0"] and b_ and (r["meses_pos"] or 0) >= 0.5 and (r["top2_meses"] or 1) < 0.6: r["decision"] = "GANA_DESC"
    elif r["p_neto"] <= 0.20: r["decision"] = "PISTA"
    else: r["decision"] = "NO_GANA"
M = pd.DataFrame(MENS)
ev = np.clip(np.linalg.eigvalsh(M.corr().fillna(0.0).values), 0, None) if M.shape[1] > 1 else np.array([1.0])
N_EF = float(ev.sum() ** 2 / (ev ** 2).sum()) if ev.sum() > 0 else None
print("RESULTADO_JSON " + json.dumps(dict(version=VERSION, meses_desc=NM, dias_desc=ND, simbolos=len(COLS), n_efectivo=N_EF,
                                          estrategias=RES), ensure_ascii=True))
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
    cab = (f"# EdgeLab {VERSION}: 7 estrategias cripto interdía, sólo días DESC (pre-registro {PRE}).\n"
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
