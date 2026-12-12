#!/usr/bin/env python3
"""FORWARD-EPROCESO: vigilancia con e-proceso (edge y futilidad, válida en todo momento) de las piezas diarias de ETF en el forward.

Item 4 del handoff (docs/research/HANDOFF_PLAN_NICO_20261211.md) y acción 4 del plan de generadores: el forward se mide solo, cada semana,
después del ritual, sobre la fuente diaria sellada (`tools/forward_diario_sellado.py`). Pre-registro (firmado por Nico el 2026-12-11; cuenta cuando se
registra después de calibrar): docs/research/forward_eproceso_20261211/PREREGISTRO.md. Es un runner pre-registrado de HOLDOUT-A4: el único que lee los
diarios ≥ 2026-10-01; no imprime precios ni retornos diarios, sólo estados, e-valores y resúmenes.

Patas (cada una, una serie diaria en exceso de caja):
- MOTOR_V3C: las 10 piezas de la cartera V3-C del año (2026: `motor_v3c_20261208/RESULTADO.json`; 2027: `CARTERA_2027.json`, que escribe
  `tools/motor_v3c_regenerar_20270101.py` el 1 de enero), igual peso, con el mismo generador y motor que el desarrollo
  (`_rules_etf_d1_v2` + `backtest_single_v2`) sobre la serie empalmada: precio ajustado de desarrollo hasta 2026-09-30 + retorno total del
  forward encadenado. Exceso de caja como K66 (r1 − p·rf, rf = letra a 13 semanas del día anterior).
- TESOROS_FIN_MES_LARGO: 50/50 TLT e IEF del cierre del antepenúltimo día hábil al cierre del último (5 pb ida y vuelta), sólo meses completos.
- Las 5 familias de la fábrica de primas de la foto mensual, con su función y parámetros por defecto, SIN las patas CME (el diario sellado
  no trae futuros: desviación declarada) y con la tasa corta del diario sellado.

E-proceso por pata (edgelab/funnel/secuencial.py, vía `regimen_forward.vigilar`): x = retorno diario / σ de desarrollo (DESC+REP), cotas
±b, edge e ≥ 20 (H0: media ≤ 0), futilidad e ≥ 10 (H0: Sharpe ≥ 0,30), corte por drawdown. σ, b y el drawdown salen de `calibrar`, que sólo
usa datos de desarrollo y se congela en CALIBRACION.json ANTES del primer `correr`.

Cartera débil (PR 221, `docs/research/cartera_debil_20261212/RESULTADO_R2.md`): si existe `CARTERA_DEBIL.json` (lo escribe
`cartera_debil_uso.congelar` antes del forward), cada celda se vigila con el freno medido (`cartera_debil_uso.vigilar_celda`, cotas
congeladas) en una sección aparte del resultado, `cartera_debil`; no cambia ninguna pata de arriba ni su pre-registro. Cada celda exige su
propio pre-registro contado (K51) y no publica el valor que rompe una cota. Las celdas de futuros (cartera v2, 2026-12-12) leen velas M1
de `Fuentes.m1_futuro`, armadas con `forward_cartera_r2.m1_de_ticks` desde `<espejo>/ticks_nt8` (ticks del registrador de NT8; el runner
de Kaggle baja ahí la última versión del dataset `edgelab-holdout-sellado`, sólo los contratos de la cartera).

Uso (PC de Nico):
  python tools/forward_eproceso.py calibrar                       # una vez, antes de registrar el pre-registro (sólo desarrollo)
  python tools/forward_eproceso.py correr <HASTA AAAAMMDD> [--espejo C:\\EdgeLab\\sellado]   # cada semana, después del ritual
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib
import inspect
import json
import math
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
# K68: excluye — sólo lee ETF y FX de Yahoo; la cartera V3-C no tiene series CME (motor_v3c_20261208.excluidas_v3c y
# motor_v3c_regenerar_20270101.excluidas_2027); el caché barras_v2 se usa sólo para ETF.
for _p in (ROOT, ROOT / "tools"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import forward_diario_sellado as FD  # noqa: E402

DIR = ROOT / "docs/research/forward_eproceso_20261211"
PRE = "docs/research/forward_eproceso_20261211/PREREGISTRO.md"
CALIB = DIR / "CALIBRACION.json"
INICIO = 20261001
MOTOR_RES = ROOT / "docs/research/motor_v3c_20261208/RESULTADO.json"
MOTOR_2027 = ROOT / "docs/research/motor_v3c_20261208/CARTERA_2027.json"
ESPEJO_DEF = Path(os.environ.get("EDGELAB_SELLADO", r"C:\EdgeLab\sellado"))

E_EDGE, E_FUT = 20.0, 10.0              # α 0,05 y 0,10, como regimen_forward
SHARPE_UTIL = 0.30                      # LECTURA-A1 (lectura_dos_preguntas.SHARPE_UTIL)
COTA_MIN, FACTOR_COTA, FACTOR_DD = 8.0, 1.5, 1.5
TX_TESOROS_BPS = 5.0
FAMILIAS = {   # mismas cinco que forward_mensual.FABRICA_PRIMAS
    "FAM_CALENDARIO_FLUJOS": ("edgelab.fabrica_primas_prop", "generar_familia_calendario"),
    "FAM_ESTAC_METALES_ENERGIA": ("edgelab.fabrica_primas_prop_v2", "generar_estacionalidad_commodities"),
    "FAM_CREDITO_FTQ_ROTACION": ("edgelab.fabrica_primas_prop_v2", "generar_credito_ftq"),
    "FAM_GLOBAL_DUAL_MOM": ("edgelab.fabrica_primas_prop_v2", "generar_global_dual_mom"),
    "FAM_BONOS_METALES_MOM_ACTIVO": ("edgelab.fabrica_frecuente_prop_v4", "generar_bonos_metales_mom_activo"),
}
# Hipótesis aparte, con su propio pre-registro y familia (F-CONNORS-INDICES-SQX; generador ronda 2, PR 211, EVALUADOR_NULLIUS.md):
# reversión corta diaria en índices, canasta SPY+QQQ, dos variantes de Connors prespecificadas, plana el fin de semana.
PRE_IDX = "docs/research/forward_reversion_indices_20261211/PREREGISTRO.md"
IDX_ACTIVOS = ("SPY", "QQQ")
TX_INDICES_BPS = 2.0                    # por lado, ETF líquidos
PATAS = ("MOTOR_V3C", "TESOROS_FIN_MES_LARGO", *FAMILIAS, "IDX_REVERSION_CORTA")
PREREG_DE = {**{p: PRE for p in PATAS}, "IDX_REVERSION_CORTA": PRE_IDX}
CARTERA_DEBIL = DIR / "CARTERA_DEBIL.json"      # cartera_debil_uso.congelar; ausente = sin cartera débil
CARPETA_TICKS = "ticks_nt8"     # <espejo>/ticks_nt8: ticks diarios del registrador de NT8 (dataset edgelab-holdout-sellado)


class EmpalmeError(RuntimeError):
    pass


# ───────────────────────────── fuentes ─────────────────────────────

def _fechas(idx) -> np.ndarray:
    return np.asarray(pd.DatetimeIndex(idx).strftime("%Y%m%d"), dtype=np.int64)


@dataclass
class Fuentes:
    """De dónde sale cada serie. Por defecto, los mismos archivos que usó el desarrollo y el espejo sellado; los tests inyectan otras."""
    dev_motor: Callable[[str], pd.Series]              # sym → precio ajustado indexado por fecha int (< INICIO)
    dev_fabrica: Callable[[str], pd.DataFrame | None]  # sym → DataFrame o,h,l,c (índice de fechas) como cargar_primas_yahoo_limpio
    dev_irx: Callable[[], pd.Series]                   # nivel de la letra a 13 semanas (%) por fecha int
    dev_cboe: Callable[[], pd.DataFrame | None]
    forward: Callable[[str], pd.DataFrame | None]      # filas del diario sellado (None en calibración)
    m1_futuro: Callable[[str], pd.DataFrame | None] | None = None   # velas M1 de futuros desde los ticks de NT8 (cartera débil)


def _dev_motor_archivo(sym: str) -> pd.Series:
    """Igual que datos_v2.load_or_build_bars_v2 para un ETF (caché barras_v2 si existe; si no, data/macro_risk_premia)."""
    from edgelab.metasimu.datos_v2 import BARRAS_V2_DIR
    from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT
    pq = BARRAS_V2_DIR / f"{sym}.parquet"
    if pq.exists():
        B = pd.read_parquet(pq)
        s = pd.Series(B["c"].to_numpy(float), index=B["fecha"].to_numpy(np.int64))
    else:
        raw = pd.read_parquet(ROOT / f"data/macro_risk_premia/{sym}.parquet")
        if raw.index.tz is not None:
            raw.index = raw.index.tz_convert("America/New_York").tz_localize(None)
        v = pd.to_numeric(raw.sort_index()["val"], errors="coerce").dropna()
        v.index = pd.DatetimeIndex(v.index.normalize())
        v = v[~v.index.duplicated(keep="last")]
        v = v[v.index.dayofweek < 5]
        s = pd.Series(v.to_numpy(float), index=_fechas(v.index))
        s = s[(s.index >= 20050101)]
    s = s[s.index < HOLDOUT_PRIMERA_SESION_INT]
    return s.sort_index()


def _dev_fabrica_archivo(sym: str) -> pd.DataFrame | None:
    """Igual que fabrica_primas_prop.cargar_primas_yahoo_limpio y fabrica_primas_prop_v2._cargar_yahoo_v2 (≤ 2026-09-30)."""
    fp = ROOT / "data/fabrica_primas_prop" / f"{sym}.parquet"
    if not fp.exists():
        return None
    df = pd.read_parquet(fp)
    df.index = pd.to_datetime(df.index).tz_localize(None).normalize()
    if "fecha" not in df.columns:
        df["fecha"] = df.index.strftime("%Y%m%d").astype(np.int64)
    return df.loc[df["fecha"] < INICIO, ["o", "h", "l", "c", "v", "fecha"]].sort_index()


def _dev_irx_archivo() -> pd.Series:
    d = pd.read_parquet(ROOT / "data/macro_risk_premia/IDX_IRX.parquet")
    if d.index.tz is not None:
        d.index = d.index.tz_convert("America/New_York").tz_localize(None)
    s = pd.to_numeric(d["val"], errors="coerce").groupby(d.index.normalize()).last().dropna()
    s = pd.Series(s.to_numpy(float), index=_fechas(s.index))
    return s[s.index < INICIO]


def _dev_cboe_archivo() -> pd.DataFrame | None:
    p = ROOT / "data/m1nt8/cboe_volatility_daily.parquet"
    if not p.exists():
        return None
    c = pd.read_parquet(p)
    c.index = pd.to_datetime(c.index).tz_localize(None).normalize()
    return c[c.index < pd.Timestamp(str(INICIO))]


def fuentes_pc(espejo: Path | None) -> Fuentes:
    def fw(sym: str):
        if espejo is None:
            return None
        p = Path(espejo) / FD.CARPETA / f"{sym}.parquet"
        return pd.read_parquet(p) if p.exists() else None
    m1 = None
    if espejo is not None:
        from edgelab.generador_prior.forward_cartera_r2 import lector_m1
        m1 = lector_m1(Path(espejo) / CARPETA_TICKS)
    return Fuentes(_dev_motor_archivo, _dev_fabrica_archivo, _dev_irx_archivo, _dev_cboe_archivo, fw, m1)


# ───────────────────────────── empalme ─────────────────────────────

def empalmar(dev: pd.Series, fw: pd.DataFrame | None, hasta: int | None = None) -> pd.Series:
    """Precio ajustado de desarrollo (< INICIO) + retorno total del forward encadenado desde el mismo cierre ancla."""
    dev = dev.sort_index()
    dev = dev[dev.index < INICIO]
    if fw is None or fw.empty:
        return dev
    if int(dev.index[-1]) != FD.ANCLA:
        raise EmpalmeError(f"el desarrollo termina en {int(dev.index[-1])}, no en el ancla {FD.ANCLA}")
    if int(fw["fecha"].min()) != FD.ANCLA:
        raise EmpalmeError(f"el diario sellado no empieza en el ancla {FD.ANCLA}")
    r = FD.retorno_total(fw)
    r = r[r.index >= INICIO]
    if hasta is not None:
        r = r[r.index <= int(hasta)]
    if not np.isfinite(r.to_numpy()).all():
        raise EmpalmeError("retorno no finito en el diario sellado")
    cont = float(dev.iloc[-1]) * np.cumprod(1.0 + r.to_numpy())
    return pd.concat([dev, pd.Series(cont, index=r.index)])


def _df_etf(c: pd.Series, sym: str) -> pd.DataFrame:
    from edgelab.metasimu.datos_v2 import ETF_FRIC_RT_BPS_V2
    idx = pd.to_datetime(c.index.astype(str), format="%Y%m%d")
    B = pd.DataFrame({"c": c.to_numpy(np.float64)}, index=idx)
    B["fecha"] = c.index.to_numpy(np.int64)
    B["dow"] = idx.dayofweek
    B = B[(B["dow"] < 5) & (B["fecha"] >= 20050101)].copy()
    B["fric_rt_pct"] = float(ETF_FRIC_RT_BPS_V2[sym]) / 10_000.0
    return B


def rf_diaria(irx: pd.Series, cal: np.ndarray) -> np.ndarray:
    """K66, igual que metasimu_v2_holdout.rf_diaria: nivel del día hábil anterior / 100 / 252."""
    s = irx.sort_index()
    u = np.union1d(s.index.to_numpy(np.int64), cal)
    return (s.reindex(u).ffill().reindex(cal).shift(1).fillna(0.0) / 100.0 / 252.0).to_numpy()


def _irx_total(F: Fuentes, hasta: int | None) -> pd.Series:
    s = F.dev_irx()
    fw = F.forward("IRX")
    if fw is not None and not fw.empty:
        f = fw[(fw["fecha"] >= INICIO) & ((fw["fecha"] <= hasta) if hasta else True)]
        s = pd.concat([s, pd.Series(f["c"].to_numpy(float), index=f["fecha"].to_numpy(np.int64))])
    return s[~s.index.duplicated(keep="last")].sort_index()


# ───────────────────────────── patas ─────────────────────────────

def carteras_motor() -> dict[int, list[dict]]:
    out = {2026: json.loads(MOTOR_RES.read_text(encoding="utf-8"))["cartera_vigente_V3C_2026"]}
    if MOTOR_2027.exists():
        out[2027] = json.loads(MOTOR_2027.read_text(encoding="utf-8"))["cartera_vigente_V3C_2027"]
    return out


def pieza_motor(c: pd.Series, sym: str, regla: str, cal: np.ndarray, rf: np.ndarray) -> np.ndarray:
    """Retorno diario en exceso de caja de una pieza V3-C (r1 − p·rf), alineado a `cal` (fechas int)."""
    from edgelab.metasimu.generador_v2 import _rules_etf_d1_v2
    from edgelab.metasimu.motor_v2 import backtest_single_v2
    df = _df_etf(c, sym)
    pos = {s[0]: s[6] for s in _rules_etf_d1_v2(df)}
    if regla not in pos:
        raise KeyError(f"regla {regla} no está en el generador de ETF")
    res = backtest_single_v2(df, pos[regla], pd.to_datetime(cal.astype(str), format="%Y%m%d"), has_ohlc=False)
    return np.nan_to_num(res["r1"].astype(np.float64)) - np.nan_to_num(res["p_daily"].astype(np.float64)) * rf


def pata_motor(F: Fuentes, carteras: dict[int, list[dict]], desde: int, hasta: int | None, piezas: dict | None = None) -> pd.Series:
    """Serie diaria del motor: promedio de las 10 piezas de la cartera vigente de cada año (como metasimu_v2_holdout.serie)."""
    syms = sorted({p["asset_key"] for cs in carteras.values() for p in cs})
    cs = {s: empalmar(F.dev_motor(s), F.forward(s), hasta) for s in syms}
    cal = np.unique(np.concatenate([v.index.to_numpy(np.int64) for v in cs.values()]))
    rf = rf_diaria(_irx_total(F, hasta), cal)
    sel = (cal >= desde) & ((cal <= hasta) if hasta else True)
    out = np.full(len(cal), np.nan)
    for y in sorted(set(cal[sel] // 10000)):
        if int(y) not in carteras:
            raise EmpalmeError(f"FALTA_CARTERA_{int(y)}: correr tools/motor_v3c_regenerar_20270101.py")
        filas = sel & (cal // 10000 == y)
        acc = np.zeros(int(filas.sum()))
        for p in carteras[int(y)]:
            x = pieza_motor(cs[p["asset_key"]], p["asset_key"], p["rule_name"], cal, rf)
            if piezas is not None:
                piezas[p["strat_id"]] = pd.Series(x, index=cal)
            acc += x[filas]
        out[filas] = acc / len(carteras[int(y)])
    return pd.Series(out[sel], index=cal[sel])


def pata_tesoros(F: Fuentes, desde: int, hasta: int | None) -> pd.Series:
    """50/50 TLT e IEF del cierre del antepenúltimo día hábil al cierre del último; sólo meses ya cerrados en los datos."""
    c = pd.DataFrame({s: empalmar(F.dev_motor(s), F.forward(s), hasta) for s in ("TLT", "IEF")}).dropna()
    fechas = c.index.to_numpy(np.int64)
    ym = fechas // 100
    fin = pd.Series(1, index=c.index).groupby(ym).cumcount(ascending=False).to_numpy() + 1   # 1 = último día hábil del mes
    cerrado = ym < ym.max()                          # el último mes de los datos puede no estar completo
    sig = np.where(np.isin(fin, (3, 2)) & cerrado & (fechas >= desde), 0.5, 0.0)   # arranca plano: nada heredado de antes de `desde`
    W = pd.DataFrame({"TLT": sig, "IEF": sig}, index=c.index).shift(1).fillna(0.0)
    R = c.pct_change().fillna(0.0)
    gross = (W * R).sum(axis=1)
    tx = W.diff().abs().fillna(0.0).sum(axis=1) * (TX_TESOROS_BPS / 2.0 / 10_000.0)
    rf = rf_diaria(_irx_total(F, hasta), fechas)
    x = (gross - tx - W.sum(axis=1) * rf).to_numpy()
    ok = (fechas >= desde) & cerrado & ((fechas <= hasta) if hasta else True)
    return pd.Series(x[ok], index=fechas[ok])


def _rsi(c: pd.Series, n: int) -> pd.Series:
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0.0, np.nan))


def senal_reversion(c: pd.Series, variante: str, ultimo_semana: np.ndarray) -> np.ndarray:
    """Posición (0/1) al cierre de cada día, decidida con datos hasta ese cierre. Entra al cierre con la señal, sale al cierre con la
    salida o el último día hábil de la semana (sin fin de semana; la salida forzada cierra la operación). Sólo cierres."""
    v = c.to_numpy(float)
    sma200 = c.rolling(200).mean().to_numpy()
    if variante == "DOBLE7":               # Connors: cierre > SMA200 y mínimo de 7 cierres → entra; máximo de 7 cierres → sale
        mn, mx = c.rolling(7).min().to_numpy(), c.rolling(7).max().to_numpy()
        entra, sale = (v > sma200) & (v <= mn), v >= mx
    elif variante == "RSI2":               # Connors: cierre > SMA200 y RSI(2) < 10 → entra; cierre > SMA5 → sale
        r2, sma5 = _rsi(c, 2).to_numpy(), c.rolling(5).mean().to_numpy()
        entra, sale = (v > sma200) & (r2 < 10), v > sma5
    else:
        raise ValueError(variante)
    pos = np.zeros(len(v))
    dentro = False
    for t in range(len(v)):
        if dentro and sale[t]:
            dentro = False
        elif not dentro and entra[t]:
            dentro = True
        if ultimo_semana[t]:
            dentro = False
        pos[t] = 1.0 if dentro else 0.0
    return pos


def pata_reversion_indices(F: Fuentes, desde: int, hasta: int | None) -> pd.Series:
    """Canasta SPY+QQQ × {DOBLE7, RSI2}, peso 1/4 cada combinación; retorno del día siguiente, costos por lado, exceso de caja."""
    cols = {}
    for s in IDX_ACTIVOS:
        d = F.dev_fabrica(s)
        cols[s] = empalmar(pd.Series(d["c"].to_numpy(float), index=_fechas(d.index)), F.forward(s), hasta)
    c = pd.DataFrame(cols).dropna()
    fechas = c.index.to_numpy(np.int64)
    dt_ = pd.to_datetime(fechas.astype(str), format="%Y%m%d")
    semana = dt_.isocalendar().year.to_numpy() * 100 + dt_.isocalendar().week.to_numpy()
    ultimo = np.r_[semana[1:] != semana[:-1], True]
    W = pd.DataFrame(0.0, index=c.index, columns=c.columns)
    for s in IDX_ACTIVOS:
        for var in ("DOBLE7", "RSI2"):
            W[s] += 0.25 * senal_reversion(c[s], var, ultimo)
    W.loc[fechas < desde] = 0.0           # arranca plano: nada heredado de antes de `desde`
    Wp = W.shift(1).fillna(0.0)          # posición tomada al cierre de ayer
    R = c.pct_change().fillna(0.0)
    gross = (Wp * R).sum(axis=1)
    tx = Wp.diff().abs().fillna(Wp.abs()).sum(axis=1) * (TX_INDICES_BPS / 10_000.0)
    rf = rf_diaria(_irx_total(F, hasta), fechas)
    x = (gross - tx - Wp.sum(axis=1) * rf).to_numpy()
    ok = (fechas >= desde) & ((fechas <= hasta) if hasta else True)
    return pd.Series(x[ok], index=fechas[ok])


def _cboe_total(F: Fuentes, hasta: int | None) -> pd.DataFrame:
    """risk_free_dtb3_prev del desarrollo + la letra a 13 semanas del diario sellado (del día anterior) en el forward."""
    dev = F.dev_cboe()
    irx = _irx_total(F, hasta)
    fw = irx[irx.index >= FD.ANCLA].shift(1)
    fw = fw[fw.index >= INICIO]
    fw.index = pd.to_datetime(fw.index.astype(str), format="%Y%m%d")
    partes = [fw.to_frame("risk_free_dtb3_prev")] if len(fw) else []
    if dev is not None and "risk_free_dtb3_prev" in dev:
        partes.insert(0, dev[["risk_free_dtb3_prev"]])
    return pd.concat(partes) if partes else pd.DataFrame(columns=["risk_free_dtb3_prev"])


def simbolos_fabrica() -> tuple[str, ...]:
    from edgelab.fabrica_frecuente_prop_v4 import TODOS_YAHOO_V4
    from edgelab.fabrica_primas_prop import ETFS_MACRO, FX_PARES
    from edgelab.fabrica_primas_prop_v2 import TODOS_YAHOO_V2
    return tuple(dict.fromkeys((*FX_PARES, *ETFS_MACRO, *TODOS_YAHOO_V2, *TODOS_YAHOO_V4)))


def pata_familia(F: Fuentes, nombre: str, desde: int, hasta: int | None) -> pd.Series:
    mod, fn = FAMILIAS[nombre]
    f = getattr(importlib.import_module(mod), fn)
    bars = {}
    for s in simbolos_fabrica():
        d = F.dev_fabrica(s)
        if d is None or d.empty:
            continue
        dev = pd.Series(d["c"].to_numpy(float), index=_fechas(d.index))
        fw = F.forward(s)
        c = empalmar(dev, fw, hasta)
        idx = pd.to_datetime(c.index.astype(str), format="%Y%m%d")
        cs = pd.Series(c.to_numpy(), index=idx)
        ohl = pd.DataFrame(d[["o", "h", "l"]].to_numpy(float), index=pd.DatetimeIndex(d.index), columns=["o", "h", "l"]).reindex(idx)
        if fw is not None and not fw.empty:     # forward: OHL crudo escalado al mismo ajuste que el cierre empalmado
            g = fw.set_index(pd.to_datetime(fw["fecha"].astype(str), format="%Y%m%d"))
            k = (cs / g["c"].reindex(idx)).where(idx >= pd.Timestamp(str(INICIO)))
            for col in ("o", "h", "l"):
                ohl[col] = ohl[col].fillna(g[col].reindex(idx) * k)
        bars[s] = pd.DataFrame({col: ohl[col].fillna(cs) for col in ("o", "h", "l")}, index=idx).assign(
            c=cs, fecha=c.index.to_numpy(np.int64))
    kw = dict(yahoo_bars=bars, cboe_df=_cboe_total(F, hasta))
    if "cme_bars" in inspect.signature(f).parameters:
        kw["cme_bars"] = {}
    s = f(**kw)["net_1x"]
    s = pd.Series(np.asarray(s, float), index=_fechas(s.index))
    ok = (s.index >= desde) & ((s.index <= hasta) if hasta else True)
    return s[ok].fillna(0.0)


def series_patas(F: Fuentes, desde: int, hasta: int | None, carteras: dict | None = None, piezas: dict | None = None,
                 patas: tuple | None = None) -> dict:
    """{pata: Serie diaria} o {pata: 'ERROR: …'} si la pata no se pudo armar (no frena a las demás)."""
    out = {}
    carteras = carteras_motor() if carteras is None else carteras
    for p in (PATAS if patas is None else patas):
        try:
            if p == "MOTOR_V3C":
                out[p] = pata_motor(F, carteras, desde, hasta, piezas)
            elif p == "TESOROS_FIN_MES_LARGO":
                out[p] = pata_tesoros(F, desde, hasta)
            elif p == "IDX_REVERSION_CORTA":
                out[p] = pata_reversion_indices(F, desde, hasta)
            else:
                out[p] = pata_familia(F, p, desde, hasta)
        except Exception as exc:  # una pata rota se informa; nunca se rellena
            out[p] = f"ERROR: {type(exc).__name__}: {str(exc)[:200]}"
    return out


# ───────────────────────────── calibración y vigilancia ─────────────────────────────

def calibrar_serie(x: pd.Series) -> dict:
    """σ diaria, cotas y drawdown de corte de una pata, sólo con días de desarrollo DESC+REP."""
    v = np.asarray(x, float)
    v = v[np.isfinite(v)]
    sd = float(v.std(ddof=1))
    if not sd > 0:
        raise ValueError("σ de desarrollo nula")
    z = v / sd
    c = np.cumsum(z)
    dd = float((c - np.maximum.accumulate(np.r_[0.0, c])[1:]).min())
    b = max(COTA_MIN, FACTOR_COTA * float(np.abs(z).max()))
    return dict(n_dev=int(len(v)), sigma_diaria=sd, sharpe_dev=round(float(math.sqrt(252) * v.mean() / sd), 3),
                cota=round(b, 3), dd_corte=round(FACTOR_DD * dd, 3), mu_util=round(SHARPE_UTIL / math.sqrt(252), 6))


def calibrar(F: Fuentes | None = None, escribir: bool = True) -> dict:
    from edgelab.metasimu.datos_v2 import mascara_dr_fechas_v2
    F = fuentes_pc(None) if F is None else F
    S = series_patas(F, 20050101, INICIO - 1, carteras={y: carteras_motor()[2026] for y in range(2005, 2027)})
    out = {}
    for k, s in S.items():
        if isinstance(s, str):
            out[k] = dict(error=s)
            continue
        dr = mascara_dr_fechas_v2(s.index.to_numpy(np.int64))
        out[k] = calibrar_serie(s[dr & (s.index.to_numpy() < INICIO)])
    res = dict(creada=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), commit=_commit(), inicio_forward=INICIO,
               nota="sólo días DESC+REP de desarrollo (< 2026-10-01, mascara_dr_fechas_v2); la cartera del motor usada para σ es la de 2026",
               patas=out)
    if escribir:
        if CALIB.exists():
            raise SystemExit(f"{CALIB.relative_to(ROOT)} ya existe: la calibración se congela antes del primer forward")
        DIR.mkdir(parents=True, exist_ok=True)
        CALIB.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v.get("error", f"σ {v.get('sigma_diaria', 0):.2e} cota {v.get('cota')} dd {v.get('dd_corte')}")
                      for k, v in out.items()}, indent=1, ensure_ascii=False))
    return res


def vigilar_pata(x: pd.Series, cal: dict) -> dict:
    from regimen_forward import vigilar
    z = np.asarray(x, float) / cal["sigma_diaria"]
    r = vigilar(z, cal["mu_util"], cal["dd_corte"], (-cal["cota"], cal["cota"]))
    if r["estado"] != "LIMITE_VIOLADO":
        r["sharpe_forward"] = round(float(math.sqrt(252) * z.mean() / z.std(ddof=1)), 3) if len(z) > 2 and z.std(ddof=1) > 0 else None
        r["dias_positivos"] = round(float((z > 0).mean()), 3) if len(z) else None
    else:
        r.pop("valor", None)        # no se publica el valor que rompió la cota (es un retorno del forward)
    r["desde"], r["hasta"] = (int(x.index.min()), int(x.index.max())) if len(x) else (None, None)
    return r


def paridad_motor(piezas: dict, cache: Callable[[], tuple] | None = None, rf_fn: Callable[[np.ndarray], np.ndarray] | None = None,
                  tol: float = 1e-5) -> dict:
    """Las piezas recalculadas sobre la serie empalmada deben dar el mismo r1 − p·rf que el caché del desarrollo en DESC+REP."""
    try:
        import metasimu_v2_holdout as H
        cat, z, f, dr, _ = (cache or H._cache)()
    except Exception as exc:
        return dict(estado="SIN_CACHE", detalle=f"{type(exc).__name__}: {str(exc)[:120]}")
    R1, P = z["r1"].astype(np.float64), z["p_daily"].astype(np.float64)
    rf = (rf_fn or H.rf_diaria)(f)
    sid = cat["strat_id"].astype(str).to_numpy()
    peor = 0.0
    for k, s in piezas.items():
        j = np.flatnonzero(sid == k)
        if not len(j):
            return dict(estado="FALLA", detalle=f"{k} no está en el catálogo")
        ref = pd.Series(np.nan_to_num(R1[:, j[0]]) - np.nan_to_num(P[:, j[0]]) * rf, index=f)[dr & (f < INICIO)]
        mio = s.reindex(ref.index)
        ok = mio.notna()
        peor = max(peor, float(np.abs(mio[ok] - ref[ok]).max()) if ok.any() else 0.0)
    return dict(estado="OK" if peor <= tol else "FALLA", max_dif=peor, tol=tol)


def vigilar_cartera_debil(F: Fuentes, hasta: int, cartera: dict | None = None, exigir: bool = True) -> dict:
    """Freno por celda de la cartera débil congelada. {} si no hay cartera."""
    from edgelab.generador_prior.cartera_debil_uso import vigilar_celda
    if cartera is None:
        if not CARTERA_DEBIL.exists():
            return {}
        cartera = json.loads(CARTERA_DEBIL.read_text(encoding="utf-8"))
    res = {}
    for c in cartera["celdas"]:
        if exigir:
            from registro_global import exigir_contada
            try:
                exigir_contada(c["preregistro"])
            except SystemExit:
                res[c["id"]] = dict(estado="NO_REGISTRADA", detalle=f"{c['preregistro']} no está contado (K51): no se calculó")
                continue
        try:
            x = np.asarray(getattr(importlib.import_module(c["modulo"]), c["funcion"])(F, INICIO, int(hasta)), float)
        except Exception as e:  # noqa: BLE001 — una celda rota no tumba el resto del forward
            res[c["id"]] = dict(estado="ERROR_DATOS", detalle=f"{type(e).__name__}: {e}")
            continue
        res[c["id"]] = dict(vigilar_celda(x, c["piso"], c["techo"]), peso=c["peso"])
    return res


def _commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception:
        return ""


def correr(hasta: int, espejo: Path = ESPEJO_DEF, F: Fuentes | None = None, calib: dict | None = None, escribir: bool = True,
           exigir: bool = True, cache=None) -> dict:
    sin_registro = []
    if exigir:                            # K51 por pre-registro: una pata cuyo pre-registro no está contado no se calcula
        from registro_global import exigir_contada
        exigir_contada(PRE)
        for pre in sorted(set(PREREG_DE.values()) - {PRE}):
            try:
                exigir_contada(pre)
            except SystemExit:
                sin_registro += [p for p, q in PREREG_DE.items() if q == pre]
    calib = json.loads(CALIB.read_text(encoding="utf-8")) if calib is None else calib
    F = fuentes_pc(espejo) if F is None else F
    piezas: dict = {}
    S = series_patas(F, INICIO, int(hasta), piezas=piezas, patas=tuple(p for p in PATAS if p not in sin_registro))
    irx = _irx_total(F, int(hasta))
    par = paridad_motor(piezas, cache, lambda f: rf_diaria(irx, f)) if piezas else dict(estado="SIN_PIEZAS")
    res = {}
    for k, s in S.items():
        c = calib["patas"].get(k, {})
        if isinstance(s, str):
            res[k] = dict(estado="ERROR_DATOS", detalle=s)
        elif "sigma_diaria" not in c:
            res[k] = dict(estado="SIN_CALIBRAR")
        elif k == "MOTOR_V3C" and par["estado"] == "FALLA":
            res[k] = dict(estado="PARIDAD_FALLA", detalle=par)
        else:
            res[k] = vigilar_pata(s, c)
    for k in sin_registro:
        res[k] = dict(estado="NO_REGISTRADA", detalle=f"{PREREG_DE[k]} no está contado (K51): no se calculó")
    sha = {}
    if espejo is not None and (Path(espejo) / FD.CARPETA).exists():
        sha = {p.stem: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((Path(espejo) / FD.CARPETA).glob("*.parquet"))}
    calidad = {}
    for sym in FD.SIMBOLOS:
        try:
            fw = F.forward(sym)
        except Exception:
            fw = None
        if fw is not None and not fw.empty:
            fw = fw[(fw["fecha"] >= INICIO) & (fw["fecha"] <= int(hasta))]
            calidad[sym] = FD.ohlc_incoherente(fw)
    out = dict(hasta=int(hasta), inicio=INICIO, commit=_commit(), paridad_motor=par,
               ohlc_incoherente_forward={k: v for k, v in calidad.items() if v},
               carteras_motor={str(y): [p["strat_id"] for p in cs] for y, cs in carteras_motor().items()},
               desviaciones=["familias de la fábrica sin patas CME", "tasa corta del forward: ^IRX del diario sellado"],
               sha256_diario=sha, resultado=res)
    cd = vigilar_cartera_debil(F, int(hasta), exigir=exigir)
    if cd:
        out["cartera_debil"] = cd
    if escribir:
        DIR.mkdir(parents=True, exist_ok=True)
        (DIR / f"FORWARD_{int(hasta)}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    for k, v in res.items():
        print(f"{k:30s} {v['estado']:22s} n={v.get('n', '—')} e_edge={v.get('e_edge', float('nan')):.2f} "
              f"e_fut={v.get('e_futilidad', float('nan')):.2f}")
    for k, v in out.get("cartera_debil", {}).items():
        print(f"débil {k:24s} {v['estado']:22s} operadas={v.get('operadas', '—')} e_fut={v.get('e_futilidad', float('nan')):.2f}")
    print("paridad del motor:", par.get("estado"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("calibrar")
    c = sub.add_parser("correr")
    c.add_argument("hasta", type=int)
    c.add_argument("--espejo", default=str(ESPEJO_DEF))
    x = ap.parse_args(argv)
    if x.cmd == "calibrar":
        calibrar()
    else:
        correr(x.hasta, Path(x.espejo))


if __name__ == "__main__":
    main()
