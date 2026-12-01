"""EXTERNAS-ESCALA (2026-11-30): las estrategias externas de marco ≥ 15 min, re-medidas EN SU ESCALA. Hija de EXTERNAS_A5.

Por qué. EXTERNAS-28 corrió las 114 variantes sobre velas de 1 minuto: la traducción expresa todo en VELAS (ATR, stop y objetivo como
múltiplos del ATR, enfriamiento, salida por tiempo), así que en M1 los stops quedaron en pocos ticks y la fricción se comió > 1 R: 110 de 114
murieron en la fase 0 sin mirar un desenlace. El propio resultado lo acotó: «esa implementación con stops de M1; no la idea en otra escala».
Las de TradingView/QuantConnect con indicadores de tendencia u osciladores se usan en 15 min, 1 h o 4 h; nunca se midieron ahí.

Qué cambia y qué no (para no meter sesgo):
  - NO cambia la lógica: se llama la misma `senales(barras, **params)` de cada estrategia, sin tocar un byte (K41), con los mismos
    parámetros del catálogo (las mismas variantes de EXTERNAS-28).
  - SÓLO cambia la escala de las velas que recibe: M15, H1 o H4 (tres escalas pre-registradas para todas, sin elegir por estrategia).
    Como la traducción está en velas, todo escala junto (ATR del marco, stop/objetivo en ese ATR, enfriamiento y tope de tiempo en velas
    del marco). Las velas se arman con el M1 real dentro de cada tramo de sesión (reloj alineado: hh:00, hh:15...; una vela incompleta
    al corte de sesión cuenta como vela).
  - La EJECUCIÓN sigue en M1 con el motor único (`ejecucion.py`, K40): entrada en la vela M1 siguiente al cierre de la vela del marco que
    decide; stop/objetivo en precio; fin = k + (velas del marco × minutos del marco) o fin del tramo continuo.
Estrategias incluidas (marco de uso ≥ 15 min en su fuente) y excluidas (ya medidas en su escala, o no aplican a velas de futuros): ver
`INCLUIDAS` / `EXCLUIDAS` y el pre-registro docs/research/externas_escala_a5_20261130/PREREGISTRO.md.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.research import analizador as A
from edgelab.research.estrategias import (
    alphatrend_mfi, bollinger_rsi_double, connors_rsi2_atr_mr, donchian_turtle_breakout, dynamic_breakout_ii, fisher_aroon_psar_qc,
    gaussian_supertrend_3r, kalman_zscore_statarb, macd_adx_trend, pmax_explorer, smc_fvg_ob_retest, squeeze_bollinger_keltner,
    ssl_hybrid_nnfx, supertrend_atr, ut_bot_chandelier, wavetrend_lazybear,
)

NOMBRE = "EXTERNAS-ESCALA"
INCLUIDAS = [supertrend_atr, gaussian_supertrend_3r, pmax_explorer, alphatrend_mfi, ut_bot_chandelier, ssl_hybrid_nnfx,
             donchian_turtle_breakout, macd_adx_trend, squeeze_bollinger_keltner, wavetrend_lazybear, fisher_aroon_psar_qc,
             bollinger_rsi_double, connors_rsi2_atr_mr, kalman_zscore_statarb, smc_fvg_ob_retest, dynamic_breakout_ii]
EXCLUIDAS = {  # motivo fijado ANTES de mirar desenlaces (mecanismo o escala de diseño), nunca por resultado
    "EXT-ORB-RVOL": "escala de diseño de minutos (apertura): ya medida en su escala",
    "EXT-LONDON-ASIAN-BREAKOUT": "escala de diseño de minutos (caja de sesión): ya medida en su escala",
    "EXT-INTRADAY-MOM-GAO": "escala de diseño de minutos (30 min de apertura → cierre): ya medida en su escala",
    "EXT-VWAP-STDEV-REBOUND": "VWAP intradía en minutos: ya medida en su escala",
    "EXT-DUAL-THRUST": "ruptura intradía en minutos: ya medida en su escala (bruto real, neto ≈ 0)",
    "EXT-FREQTRADE-BINH-CLUC": "scalper cripto de 1–5 min: ya medida en su escala",
    "EXT-COINRULE-IFTTT": "regla de bot cripto de minutos: ya medida en su escala",
    "EXT-QFL-BASE-CRACK": "escáner cripto de minutos: ya medida en su escala",
    "EXT-AVELLANEDA-STOIKOV": "hacer mercado: necesita libro y posición en la cola, no velas",
    "EXT-GRID-DCA-ENVELOPE": "grilla/martingala: riesgo sin techo, no es una regla de ventaja",
    "EXT-COMPOSER-SYMPHONY": "rotación diaria entre ETF: necesita varios activos",
    "EXT-OA-EXPECTED-MOVE-WALL": "regla de opciones: no aplica al futuro",
}
ESCALAS = (15, 60, 240)                   # minutos: M15, H1, H4
# Calentamiento común (2026-11-30): las `senales()` devuelven vacío con menos de N velas (máximo: 110, Connors RSI2). Es un mínimo de largo,
# no una mirada al futuro, pero hace que una señal en la vela j dependa de cuántas velas hay DESPUÉS en un prefijo corto (el preflight lo
# detectó en datos sintéticos de 60 días en H4). Se ignoran las señales de las primeras 200 velas del marco, igual para todas: en 20 años
# sólo toca el arranque de 2006.
CALENTAMIENTO = 200
EJECUCIONES = [("PRECIOS", "obj", "stop", "fin")]
VARIANTES = [(m, p, tf) for tf in ESCALAS for m in INCLUIDAS for p in A.variantes(m)]
DEFINICIONES = [f"E{tf}V{i:03d}" for i, (_, _, tf) in enumerate(VARIANTES)]
DIR = Path(__file__).resolve().parents[2] / "docs/research/externas_escala_a5_20261130"
_F0 = DIR / "FASE0.json"
ACTIVAS = json.loads(_F0.read_text(encoding="utf-8"))["pasan"] if _F0.exists() else list(DEFINICIONES)


def mapa() -> list[dict]:
    return [dict(definicion=d, estrategia=m.NOMBRE, familia=m.FAMILIA, escala_min=tf, parametros=p)
            for d, (m, p, tf) in zip(DEFINICIONES, VARIANTES)]


def velas(ctx: dict, tf_min: int) -> tuple[pd.DataFrame, np.ndarray]:
    """Velas del marco `tf_min` armadas con el M1 dentro de cada sesión (reloj alineado). Devuelve las velas (ts = cierre, en ms, de la
    última M1 de la vela; la convención del analizador) y, por vela, la M1 `k` en la que la vela ya se SABE cerrada (para el motor):
      - vela completa (su última M1 cierra en el borde de reloj): k = esa M1;
      - vela incompleta (minutos faltantes al final o corte de sesión): recién se sabe cerrada al ver la M1 siguiente, así que k = esa M1
        siguiente si es del mismo tramo de sesión; si no lo es, -1 (la señal se descarta: no hay cómo entrar en el mismo tramo);
      - la ÚLTIMA vela de los datos, si está incompleta, no se confirma todavía y se omite (2026-11-30: el preflight de causalidad lo
        detectó: confirmarla con la última M1 disponible era usar el futuro)."""
    t = np.asarray(ctx["t"], float); ses = np.asarray(ctx["ses"])
    cubo = np.floor((t - 1) / (tf_min * 60)).astype(np.int64)             # t = cierre de la M1: (t-1) cae en el cubo de su apertura
    nuevo = np.r_[True, (cubo[1:] != cubo[:-1]) | (ses[1:] != ses[:-1])]
    ini = np.flatnonzero(nuevo); fin = np.r_[ini[1:], len(t)] - 1
    completa = t[fin] >= (cubo[fin] + 1) * tf_min * 60
    sig = fin + 1
    kdec = np.where(completa, fin, np.where((sig < len(t)) & (ses[np.minimum(sig, len(t) - 1)] == ses[fin]), sig, -1))
    vale = completa | (sig < len(t))                                      # la última vela sólo cuenta si está completa
    ini, fin, kdec = ini[vale], fin[vale], kdec[vale]
    o = np.asarray(ctx["o"], float); h = np.asarray(ctx["h"], float); l = np.asarray(ctx["l"], float)
    c = np.asarray(ctx["c"], float); v = np.asarray(ctx["v"], float)
    hh = np.array([h[a:b + 1].max() for a, b in zip(ini, fin)]) if len(ini) else np.zeros(0)
    ll = np.array([l[a:b + 1].min() for a, b in zip(ini, fin)]) if len(ini) else np.zeros(0)
    vv = np.array([v[a:b + 1].sum() for a, b in zip(ini, fin)]) if len(ini) else np.zeros(0)
    B = pd.DataFrame(dict(ts=(t[fin] * 1000).astype(np.int64), o=o[ini], h=hh, l=ll, c=c[fin], v=vv, ses=ses[ini]))
    return B, kdec


def eventos(ctx: dict, activas=None) -> pd.DataFrame:
    act = [d for d in DEFINICIONES if d in (ACTIVAS if activas is None else activas)]
    c = np.asarray(ctx["c"], float)
    filas, cache = [], {}
    for d, (m, p, tf) in zip(DEFINICIONES, VARIANTES):
        if d not in act: continue
        if tf not in cache: cache[tf] = velas(ctx, tf)
        B, kfin = cache[tf]
        pos = {int(x): i for i, x in enumerate(B.ts.to_numpy())}
        for s in m.senales(B, **p):
            j = pos.get(int(s["available_at"]))
            lado = int(s["dir"]); tp = float(s["target_pts"]); sl = float(s["stop_pts"])
            if j is None or j < CALENTAMIENTO or lado not in (1, -1) or not (tp > 0 and sl > 0) or kfin[j] < 0: continue
            k = int(kfin[j])                                              # M1 en la que la vela del marco ya se sabe cerrada
            stop = c[k] - lado * sl; obj = c[k] + lado * tp
            filas.append(dict(k=k, lado=lado, ref=obj, ext=stop, rg=sl, obj=obj, stop=stop,
                              fin=k + int(s.get("time_stop_min") or 10_000) * tf, **{d: True}))
    cols = ["k", "lado", "ref", "ext", "rg", "obj", "stop", "fin"] + act
    if not filas: return pd.DataFrame(columns=cols)
    E = pd.DataFrame(filas)
    for x in act:
        E[x] = E[x].fillna(False).astype(bool) if x in E else False
    return E[cols].astype({"k": np.int64, "lado": np.int64, "fin": np.int64}).sort_values(["k", "lado"] + act, kind="mergesort").reset_index(drop=True)
