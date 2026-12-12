"""E0 por clase de activo para las canastas multi-día de la tanda 2 de ideas baratas (2026-12-12).

Estado: experimental. Pre-registro: docs/research/e0_canastas_t2_20261212/PREREGISTRO.md. Las canastas, las reglas y las clases son
las de la enmienda `docs/research/ideas_baratas_20261212/ENMIENDA_T2_CLASES.md` (PR 224), fijadas antes de medir; este módulo sólo
las convierte en operaciones sobre el panel del banco de tenencia (`banco_tenencia.Panel`) y aplica E0 tal como quedó calibrado ahí
(`banco_tenencia.e0`: placebo de momento por corrimiento circular y t de la suma mensual neta, las dos con α 0,05).

Condiciones: `edgelab/research/catalogo_condiciones.py` (catálogo v1, PR 216), todas conocidas al abrir la sesión d (cierre previo)
o a las 09:30 NY de d (apertura). El sentido de cada regla se fija acá antes de medir:
  ESTIRADO_REV         lejos_media: en contra de cierre(d-1) − media10(d-1)
  RACHA_REV            racha_3: en contra de la racha de tres cierres
  EXTREMO10_TEND       max_10 compra, min_10 vende
  SHOCK_REV            expansion_rango: en contra de cierre(d-1) − apertura(d-1)
  CIERRE_EXTREMO_CONT  cierre_extremo: a favor (10 % superior compra, inferior vende)
  GAP_CONT             gap_grande: en el sentido de 09:30(d) − 16:00(d-1), entra a las 09:30
  FUERA_RANGO_CONT     abre_fuera_rango: en el sentido de la salida del rango de d-1, entra a las 09:30
Entrada: apertura de la sesión d (= frontera «cierre» de d-1 del panel) o 09:30 NY para las dos reglas de apertura; en DAX y CAC la
apertura local es la frontera 0 del día. Salida: frontera 2 (16:00 NY; 17:30 CET en Europa) de la sesión d+k-1. Una posición por
mercado, regla y tenencia, sin superponer. K68: no se opera una ventana con empalme de contrato en d..d+k-1.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab.discovery import banco_tenencia as B
from edgelab.research import catalogo_condiciones as CC

CLASES = {"METALES": ("GC", "SI", "HG"), "ENERGIA": ("CL", "NG"), "YEN": ("USDJPY", "EURJPY", "AUDJPY", "GBPJPY"),
          "EUROPA": ("DAX", "CAC")}
APERTURA_LOCAL = ("DAX", "CAC")          # entran a la frontera 0 del día (apertura local) en vez del cierre del día previo
REGLAS = ("ESTIRADO_REV", "RACHA_REV", "EXTREMO10_TEND", "SHOCK_REV", "CIERRE_EXTREMO_CONT", "GAP_CONT", "FUERA_RANGO_CONT")
DE_APERTURA = ("GAP_CONT", "FUERA_RANGO_CONT")

# Las 29 canastas que pasan la puerta de costo de la enmienda (regla, tenencia, clase), en el orden de su tabla.
CANASTAS = (
    ("ESTIRADO_REV", 10, "METALES"), ("ESTIRADO_REV", 5, "YEN"), ("ESTIRADO_REV", 10, "YEN"), ("ESTIRADO_REV", 3, "EUROPA"),
    ("ESTIRADO_REV", 5, "EUROPA"), ("ESTIRADO_REV", 10, "EUROPA"), ("RACHA_REV", 10, "YEN"), ("RACHA_REV", 5, "EUROPA"),
    ("RACHA_REV", 10, "EUROPA"), ("EXTREMO10_TEND", 10, "METALES"), ("EXTREMO10_TEND", 5, "YEN"), ("EXTREMO10_TEND", 10, "YEN"),
    ("EXTREMO10_TEND", 3, "EUROPA"), ("EXTREMO10_TEND", 5, "EUROPA"), ("EXTREMO10_TEND", 10, "EUROPA"), ("SHOCK_REV", 5, "METALES"),
    ("SHOCK_REV", 10, "METALES"), ("SHOCK_REV", 10, "ENERGIA"), ("SHOCK_REV", 3, "YEN"), ("SHOCK_REV", 5, "YEN"),
    ("SHOCK_REV", 10, "YEN"), ("SHOCK_REV", 3, "EUROPA"), ("SHOCK_REV", 5, "EUROPA"), ("SHOCK_REV", 10, "EUROPA"),
    ("CIERRE_EXTREMO_CONT", 10, "YEN"), ("CIERRE_EXTREMO_CONT", 5, "EUROPA"), ("CIERRE_EXTREMO_CONT", 10, "EUROPA"),
    ("GAP_CONT", 10, "YEN"), ("FUERA_RANGO_CONT", 10, "YEN"),
)
N_PLACEBO = 2000          # con 200 el p mínimo (1/201) no llega al primer umbral de BH con 29 pruebas (0,10/29)
Q_BH = 0.10


def nombre(regla: str, k: int, clase: str) -> str:
    return f"{regla}_K{k}__{clase}"


def senales(S: pd.DataFrame, regla: str) -> pd.Series:
    """Signo (+1 compra, −1 vende, 0 nada) de la regla en cada sesión de S (`catalogo_condiciones.resumen_sesiones`), usando sólo
    lo conocido al abrir la sesión (o a las 09:30 NY para las reglas de apertura)."""
    X = CC.condiciones_mercado(S)
    o, h, l, c = (S[k].to_numpy(float) for k in ("o", "h", "l", "c"))
    prev = CC._previo
    act = lambda nombre_c: np.nan_to_num(X[nombre_c].to_numpy(float)) == 1.0      # noqa: E731
    s = np.zeros(len(S))
    if regla == "ESTIRADO_REV":
        sma = CC._ventana_contigua(c, CC._bloques(S), CC.VENTANA_NIVEL, np.mean)
        s = np.where(act("lejos_media"), -np.sign(prev(c - sma)), 0.0)
    elif regla == "RACHA_REV":
        s = np.where(act("racha_3"), -np.sign(prev(np.r_[np.nan, np.diff(c)])), 0.0)
    elif regla == "EXTREMO10_TEND":
        mx, mn = act("max_10"), act("min_10")
        s = np.where(mx & ~mn, 1.0, np.where(mn & ~mx, -1.0, 0.0))
    elif regla == "SHOCK_REV":
        s = np.where(act("expansion_rango"), -np.sign(prev(c - o)), 0.0)
    elif regla == "CIERRE_EXTREMO_CONT":
        rango = h - l
        pos = prev(np.where(rango > 0, (c - l) / np.where(rango > 0, rango, 1.0), np.nan))
        s = np.where(act("cierre_extremo"), np.where(pos >= 0.9, 1.0, np.where(pos <= 0.1, -1.0, 0.0)), 0.0)
    elif regla == "GAP_CONT":
        s = np.where(act("gap_grande"), np.sign(S["p930"].to_numpy(float) - prev(S["c16"].to_numpy(float))), 0.0)
    elif regla == "FUERA_RANGO_CONT":
        p = S["p930"].to_numpy(float)
        s = np.where(act("abre_fuera_rango"), np.where(p > prev(h), 1.0, np.where(p < prev(l), -1.0, 0.0)), 0.0)
    else:
        raise ValueError(regla)
    return pd.Series(np.nan_to_num(s), index=S.index)


def atr20_previo(S: pd.DataFrame) -> pd.Series:
    """ATR de 20 sesiones conocido al abrir d (rango verdadero con el cierre previo sólo si la previa es contigua), como el catálogo."""
    h, l, c = (S[k].to_numpy(float) for k in ("h", "l", "c"))
    cp = CC._previo(c)
    cont = S["contigua"].to_numpy(bool)
    tr = np.where(cont & np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    return pd.Series(CC._previo(pd.Series(tr).rolling(CC.VENTANA_ATR, min_periods=15).mean().to_numpy()), index=S.index)


def ops_mercado(P: B.Panel, km: int, signo: pd.Series, k: int, apertura: bool, local: bool, roll: set) -> B.Ops:
    """Operaciones sin superponer de un mercado: entrada en d, salida en la frontera 2 de d+k-1; sólo ventanas con todos los tramos
    con dato y sin empalme (K68). `signo` va indexado por fecha YYYYMMDD; `roll` son las fechas con cambio de contrato."""
    pos = {int(f): i for i, f in enumerate(P.fechas)}
    tr = P.tramos[:, km, :].reshape(-1)
    b0s, b1s, ss, cl = [], [], [], []
    libre = 0
    for f, s in signo.items():
        i = pos.get(int(f))
        if i is None or s == 0 or i < libre or i + k - 1 >= P.n_dias:
            continue
        b0 = 4 * i if (apertura or local) else 4 * (i - 1) + 3
        b1 = 4 * (i + k - 1) + 2
        if b0 < 0 or not np.isfinite(tr[b0 + 1:b1 + 1]).all():
            continue
        if any(int(P.fechas[j]) in roll for j in range(i, i + k)):
            continue
        b0s.append(b0); b1s.append(b1); ss.append(float(s)); cl.append(i)
        libre = i + k
    n = len(b0s)
    return B.Ops(np.array(b0s, int), np.array(b1s, int), np.full(n, km, int), np.array(ss, float), np.array(cl, int))


def bh(p: np.ndarray, q: float | None = None) -> np.ndarray:
    return B.bh(np.asarray(p, float), Q_BH if q is None else q)


def medir(P: B.Panel, ops: list, atr: np.ndarray, rng: np.random.Generator, n_placebo: int | None = None) -> dict:
    """E0 de una canasta (lista de Ops, uno por mercado) sobre todos los meses del panel (todos DESC), más los descriptivos: desvíos
    netos por operación y por mes, R neto (R = ATR20 al abrir) por operación y por mes, placebo de dirección (signo invertido) y
    exposición equivalente (la misma ventana siempre comprada). `atr` es [día, mercado]."""
    n_placebo = N_PLACEBO if n_placebo is None else n_placebo
    cum = B._acum(P, np.ones(P.n_dias), None)
    todos = np.arange(P.n_meses)
    res = B.e0(P, ops, cum, "realista", todos, rng, n_placebo=N_PLACEBO if n_placebo is None else n_placebo)
    C = cum[0]
    netos, rr, brutos, largos, meses = [], [], [], [], []
    for o in ops:
        if not len(o):
            continue
        r, c, ok = B.rendimiento(P, o, cum)
        a = atr[o.clave, o.k]
        mov = C[o.k, o.b1 + 1] - C[o.k, o.b0 + 1]
        ok &= np.isfinite(a) & (a > 0)
        netos.append(r[ok] - c[ok]); brutos.append(r[ok])
        rr.append(mov[ok] * o.s[ok] / a[ok] - P.costo_pts[o.k[ok]] / a[ok])
        largos.append(r[ok] / o.s[ok] - c[ok]); meses.append(P.mes[o.clave[ok]])
    cat = (lambda x: np.concatenate(x) if x else np.zeros(0))      # noqa: E731
    neto, R, bruto, largo, mes = cat(netos), cat(rr), cat(brutos), cat(largos), cat(meses).astype(int)
    n = len(neto)
    nm = P.n_meses
    rmes = np.bincount(mes, R, nm) if n else np.zeros(nm)
    dmes = np.bincount(mes, neto, nm) if n else np.zeros(nm)
    activos = np.bincount(mes, None, nm) > 0 if n else np.zeros(nm, bool)
    return dict(p_info=float(res["p_info"]), p_neto=float(res["p_neto"]), gana_e0=bool(res["gana"]),
                p_e0=float(max(res["p_info"], res["p_neto"])), n_ops=int(n), ops_mes=round(n / nm, 3), meses=int(nm),
                desv_neto_op=float(neto.mean()) if n else 0.0, desv_bruto_op=float(bruto.mean()) if n else 0.0,
                desv_neto_mes=float(dmes.mean()), R_neto_op=float(R.mean()) if n else 0.0, R_neto_mes=float(rmes.mean()),
                pct_meses_pos=float((rmes[activos] > 0).mean()) if activos.any() else 0.0,
                placebo_direccion_desv_op=float(-bruto.mean() - (bruto - neto).mean()) if n else 0.0,
                exposicion_larga_desv_op=float(largo.mean()) if n else 0.0)
