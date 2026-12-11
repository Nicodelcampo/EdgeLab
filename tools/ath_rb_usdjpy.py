#!/usr/bin/env python3
"""RB-USDJPY (pre-registro docs/research/ath_plantillas_20261209/PREREGISTRO.md): ruptura del rango de 180 M1 que cierra a las 06:00
servidor (NY + 7 h), OCO buy stop (ask >= máximo) / sell stop (bid <= mínimo), stop en el lado opuesto, cierre y vencimiento a las 18:00
servidor. CFD USDJPY Dukascopy bid/ask M1 (2016–2022 JForex + 2023–2026-09 Kaggle). Máscara A5 (sólo DESC/REP).
Llenados: con hueco a la apertura de la vela; si la vela de entrada o una posterior toca el stop, cuenta el stop (conservador).
Costos ESTIMADOS declarados (no hay canónico para CFD): base 0,7 pip comisión + 0,2 pip slippage por pata; adverso 1,4 + 0,2.
R = ancho del rango. Placebo: mismo esquema con la hora de cálculo del rango al azar (300 réplicas).

  python tools/ath_rb_usdjpy.py --bloque DESC
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
from edgelab.holdout import HOLDOUT_APERTURA_UTC_NS, a5_bloque  # noqa: E402
import ath_plantillas as AP  # noqa: E402

FUENTES = [Path("E:/dukascopy_parquet_dev/USDJPY/USDJPY_m1.parquet"), Path("E:/dukascopy_parquet_dev/USDJPY_kaggle/USDJPY_m1.parquet")]
PIP = 0.01
COSTO = {"base": (0.7 + 0.4) * PIP, "adverso": (1.4 + 0.4) * PIP}
RNG = np.random.default_rng(20261211)


def cargar() -> pd.DataFrame:
    cols = ["time_utc_ns", "bid_open", "bid_high", "bid_low", "bid_close", "ask_open", "ask_high", "ask_low", "ask_close"]
    d = pd.concat([pd.read_parquet(f, columns=cols) for f in FUENTES]).drop_duplicates("time_utc_ns").sort_values("time_utc_ns")
    d = d[d.time_utc_ns < HOLDOUT_APERTURA_UTC_NS]
    t = pd.to_datetime(d.time_utc_ns, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None) + pd.Timedelta(hours=7)
    d.index = pd.DatetimeIndex(t.to_numpy()); d["dia"] = d.index.normalize(); d["minuto"] = d.index.hour * 60 + d.index.minute
    return d


def un_dia(g: pd.DataFrame, m0: int):
    """Rango con las 180 velas que abren en [m0-180, m0); órdenes desde m0 hasta 1080. Devuelve (lado, entrada, salida, ancho) o None."""
    mi = g.minuto.to_numpy()
    rg = (mi >= m0 - 180) & (mi < m0)
    if rg.sum() < 150: return None
    hi = g.bid_high.to_numpy()[rg].max(); lo = g.bid_low.to_numpy()[rg].min(); w = hi - lo
    if not w > 0: return None
    ve = (mi >= m0) & (mi < 1080)
    if not ve.any(): return None
    x = g[ve]
    ah, ao, bl, bo = x.ask_high.to_numpy(), x.ask_open.to_numpy(), x.bid_low.to_numpy(), x.bid_open.to_numpy()
    bh, al = x.bid_high.to_numpy(), x.ask_low.to_numpy()
    for i in range(len(x)):
        up, dn = ah[i] >= hi, bl[i] <= lo
        if up and dn: return (1, max(hi, ao[i]), lo, w)                          # ambos en la misma vela: cuenta perdedor
        if up or dn:
            lado = 1 if up else -1
            ent = max(hi, ao[i]) if up else min(lo, bo[i])
            for j in range(i, len(x)):
                if lado == 1 and bl[j] <= lo: return (1, ent, min(lo, bo[j]) if j > i else lo, w)
                if lado == -1 and ah[j] >= hi: return (-1, ent, max(hi, ao[j]) if j > i else hi, w)
            sal = x.bid_close.to_numpy()[-1] if lado == 1 else x.ask_close.to_numpy()[-1]
            return (lado, ent, sal, w)
    return None


def correr(d: pd.DataFrame, bloque: str, m0: int = 360, dias=None):
    filas = []
    for dia, g in d.groupby("dia", sort=True):
        if dias is not None and dia not in dias: continue
        if a5_bloque(int(dia.strftime("%Y%m%d"))) != bloque: continue
        r = un_dia(g, m0)
        if r is None: continue
        lado, e, s, w = r; bruto = lado * (s - e) / w
        filas.append(dict(entrada=dia, lado=lado, ancho=w, R_bruto=bruto, R=bruto - COSTO["base"] / w, R_adverso=bruto - COSTO["adverso"] / w))
    return pd.DataFrame(filas)


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--bloque", choices=AP.PERMITIDOS, required=True); ap.add_argument("--placebos", type=int, default=300)
    a = ap.parse_args()
    d = cargar(); ops = correr(d, a.bloque)
    ops["codigo"] = 0
    dias = set(ops.entrada); plac = []
    for k in range(a.placebos):
        m0 = int(RNG.integers(240, 900))                                       # hora del rango al azar con >= 3 h de órdenes
        plac.append(correr(d, a.bloque, m0, dias).R.mean())
    res = AP.resumen(ops, np.array(plac)); res["costos_pips_base_adverso"] = [1.1, 1.8]
    out = AP.OUT; ops.to_csv(out / f"OPS_RB-USDJPY_{a.bloque}.csv.gz", index=False)
    (out / f"RESULTADO_RB-USDJPY_{a.bloque}.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("n", "ops_por_mes", "R_neto", "R_bruto", "R_adverso", "IC90", "p_unilateral", "MDE",
                                          "placebo_media", "p_vs_placebo", "por_periodo", "meses_positivos")}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
