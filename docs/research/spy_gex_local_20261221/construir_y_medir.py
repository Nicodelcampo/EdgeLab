#!/usr/bin/env python3
"""Front D: SPY_options.parquet (24.68M filas, 2008-2025, 0 usos previos en FACTORES.jsonl).

1) Construye tabla diaria causal (foto cierre D-1 16:00 ET) < 2026-10-01:
   - gex_local_2pct_30d: gamma neta de dealers (call - put) dentro de +-2% del spot, DTE <= 30
   - gex_local_1pct_7d: gamma neta local +-1% del spot, DTE <= 7
   - iv_atm_30d, iv_atm_7d, skew_25d (put25 - call25), pcr_vol_30d
2) Evalua en SOLO DESC sobre ES, NQ, YM, RTY (sesiones CME 18:30-16:35 y RTH 09:30-15:55):
   - Pata corta intradia bajo GEX local profundamente negativo + cierre debil
   - IBS10 filtrado por GEX local positivo vs negativo
   - Prima de volatilidad SPY (IV30^2 - RV20, 2008-2025 incl. 2008-2010 aparte!)
   - Inversion de plazo IV7/IV30 y skew extremo en SPY
"""
from __future__ import annotations

import gc
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.sdk import fichas as F  # noqa: E402
from edgelab.sdk import senales as Q  # noqa: E402
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques  # noqa: E402

DIR = Path(__file__).resolve().parent
OPT_PATH = Path(r"E:\options_data\SPY_options.parquet")
SPY_PATH = Path(r"E:\EdgeLab-rev1206\data\fabrica_primas_prop\SPY.parquet")
OUT_PARQUET = DIR / "spy_local_gex_daily.parquet"


def construir_diario() -> pd.DataFrame:
    if OUT_PARQUET.exists():
        return pd.read_parquet(OUT_PARQUET)

    spy = pd.read_parquet(SPY_PATH)
    # SPY.parquet tiene precio ajustado; usamos paridad put-call / delta=0.5 de las propias opciones para el spot nominal real!
    pf = pq.ParquetFile(OPT_PATH)
    cols = ["date", "expiration", "strike", "type", "open_interest", "volume", "implied_volatility", "delta", "gamma", "bid", "ask"]
    acum: dict[pd.Timestamp, list[pd.DataFrame]] = {}

    print(f"Leyendo SPY_options.parquet ({pf.num_row_groups} row groups)...", flush=True)
    rows_out = []
    # Procesamos por bloques de 5 row groups y agregamos por fecha
    buf = []
    for rg in range(pf.num_row_groups):
        df = pf.read_row_group(rg, columns=cols).to_pandas()
        df["date"] = pd.to_datetime(df["date"]).dt.tz_localize(None)
        df = df[df["date"] < pd.Timestamp("2026-10-01")]
        if len(df) == 0:
            continue
        # Excluir strikes ajustados OCC (no multiplos de 0.5)
        df = df[np.isclose((df["strike"] * 2) % 1, 0.0, atol=1e-4)]
        df["expiration"] = pd.to_datetime(df["expiration"]).dt.tz_localize(None)
        df["dte"] = (df["expiration"] - df["date"]).dt.days
        df = df[(df["dte"] >= 1) & (df["dte"] <= 45)]
        buf.append(df)
        if len(buf) >= 5 or rg == pf.num_row_groups - 1:
            big = pd.concat(buf, ignore_index=True)
            buf.clear()
            for dt_val, g in big.groupby("date", sort=True):
                # Spot nominal real desde llamadas ATM (delta mas cercano a 0.50 en DTE <= 30)
                calls = g[(g["type"] == "call") & (g["delta"].between(0.35, 0.65)) & (g["implied_volatility"] > 0.01) & (g["implied_volatility"] < 3.0)]
                if len(calls) == 0:
                    continue
                atm_idx = (calls["delta"] - 0.5).abs().idxmin()
                spot = float(calls.loc[atm_idx, "strike"])
                if not np.isfinite(spot) or spot <= 0:
                    continue

                sgn = np.where(g["type"].to_numpy() == "call", 1.0, -1.0)
                oi = np.nan_to_num(g["open_interest"].to_numpy(float))
                gam = np.nan_to_num(g["gamma"].to_numpy(float))
                vol = np.nan_to_num(g["volume"].to_numpy(float))
                dist = np.abs(g["strike"].to_numpy(float) - spot) / spot
                dte = g["dte"].to_numpy(float)

                gex_all = sgn * oi * gam * (spot ** 2) * 100.0
                m2_30 = (dist <= 0.02) & (dte <= 30)
                m1_7 = (dist <= 0.01) & (dte <= 7)
                m5_30 = (dist <= 0.05) & (dte <= 30)

                gex_2_30 = float(gex_all[m2_30].sum())
                gex_1_7 = float(gex_all[m1_7].sum()) if m1_7.any() else np.nan
                gex_5_30 = float(gex_all[m5_30].sum())

                # Put/call volumen en DTE <= 30
                v_put = float(vol[(g["type"].to_numpy() == "put") & (dte <= 30)].sum())
                v_call = float(vol[(g["type"].to_numpy() == "call") & (dte <= 30)].sum())
                pcr = v_put / v_call if v_call > 0 else np.nan

                # IV ATM 7d y 30d + Skew 25d (DTE 15..45)
                def _iv_dte(d_lo: int, d_hi: int, delta_t: float, tp: str) -> float:
                    sub = g[(g["type"] == tp) & (g["dte"].between(d_lo, d_hi)) & (g["implied_volatility"] > 0.01) & (g["implied_volatility"] < 3.0) & (g["delta"].notna())]
                    if len(sub) == 0:
                        return np.nan
                    ix = (sub["delta"] - delta_t).abs().idxmin()
                    return float(sub.loc[ix, "implied_volatility"]) if abs(float(sub.loc[ix, "delta"]) - delta_t) < 0.15 else np.nan

                iv30 = _iv_dte(20, 40, 0.50, "call")
                iv7 = _iv_dte(3, 12, 0.50, "call")
                p25 = _iv_dte(15, 45, -0.25, "put")
                c25 = _iv_dte(15, 45, 0.25, "call")
                skew25 = p25 - c25 if (np.isfinite(p25) and np.isfinite(c25)) else np.nan

                rows_out.append(dict(
                    date=dt_val, spot=spot, gex_2_30=gex_2_30, gex_1_7=gex_1_7, gex_5_30=gex_5_30,
                    pcr_30=pcr, iv30=iv30, iv7=iv7, skew25=skew25,
                ))
            del big
            gc.collect()

    out = pd.DataFrame(rows_out).drop_duplicates("date").sort_values("date").set_index("date")
    out.to_parquet(OUT_PARQUET)
    print(f"Guardado {OUT_PARQUET.name}: {len(out)} dias ({out.index.min().date()} .. {out.index.max().date()})", flush=True)
    return out


def main() -> int:
    opt = construir_diario()

    # Registramos senales temporales en Q.SENALES para usar el motor oficial de fichas (solo DESC!)
    def _spy_gex_corto(M: Q.Mercado, col: str = "gex_2_30", pct: float = 0.20, con_caida: bool = True, lado: int = -1):
        g = Q._de_la_vispera(M, opt[col])
        q = Q._rango_previo(g, 252)
        c = M.S.c16.to_numpy(float)
        r = M.previo(c / M.previo(c) - 1)
        r[M.empalme] = np.nan
        cond = (q <= pct) if pct <= 0.5 else (q >= pct)
        if con_caida:
            cond = cond & (r < 0)
        val = np.isfinite(g) & np.isfinite(q) & (np.isfinite(r) if con_caida else True)
        return Q._r(cond, val, lado)

    def _spy_ibs_gex(M: Q.Mercado, positivo: bool = True):
        ibs_q = Q.ibs(M, tope=0.10)
        g = Q._de_la_vispera(M, opt["gex_2_30"])
        cond_g = (g > 0) if positivo else (g < 0)
        val = ibs_q["valida"] & np.isfinite(g)
        return Q._r(ibs_q["activa"] & cond_g, val, 1)

    def _spy_prima(M: Q.Mercado, medida: str = "prima", desde: float = 0.80):
        iv = Q._de_la_vispera(M, opt["iv30"])
        c = M.S.c16.to_numpy(float)
        r = np.log(c / M.previo(c))
        r[M.empalme] = np.nan
        rv = M.previo((pd.Series(r) ** 2).rolling(20, min_periods=15).mean().to_numpy() * 252)
        if medida == "prima":
            x = iv ** 2 - rv
        elif medida == "pendiente":
            iv7 = Q._de_la_vispera(M, opt["iv7"])
            x = iv7 / iv
        elif medida == "skew25":
            x = Q._de_la_vispera(M, opt["skew25"])
        else:
            x = Q._de_la_vispera(M, opt["pcr_30"])
        q = Q._rango_previo(x, 252)
        val = np.isfinite(x) & np.isfinite(q)
        return Q._r(q >= desde, val, 1)

    Q.SENALES["_SPY_GEX_CORTO"] = Q.Senal(_spy_gex_corto, Q.INDICES, Q.M0, "Front D: GEX local SPY")
    Q.SENALES["_SPY_IBS_GEX"] = Q.Senal(_spy_ibs_gex, Q.INDICES, Q.M0, "Front D: IBS x GEX local SPY")
    Q.SENALES["_SPY_PRIMA"] = Q.Senal(_spy_prima, Q.INDICES, Q.M0, "Front D: prima/pendiente/skew SPY options")

    fichas = [
        # 1. Patas CORTAS bajo GEX local negativo (llenando hueco bajista!)
        {"id": "GEX_NEG_CORTO_RTH_S10", "senal": "_SPY_GEX_CORTO", "parametros": {"col": "gex_2_30", "pct": 0.20, "con_caida": True, "lado": -1}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "15:55"], "stop_atr": 1.0},
        {"id": "GEX_NEG_CORTO_SES_S15", "senal": "_SPY_GEX_CORTO", "parametros": {"col": "gex_2_30", "pct": 0.20, "con_caida": True, "lado": -1}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
        {"id": "GEX_NEG_SOLO_CORTO_RTH", "senal": "_SPY_GEX_CORTO", "parametros": {"col": "gex_2_30", "pct": 0.20, "con_caida": False, "lado": -1}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "15:55"], "stop_atr": 1.0},
        {"id": "GEX_NEG_LARGO_RTH_CTRL", "senal": "_SPY_GEX_CORTO", "parametros": {"col": "gex_2_30", "pct": 0.20, "con_caida": True, "lado": 1}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "15:55"], "stop_atr": 1.0},
        {"id": "GEX_1PCT7D_CORTO_RTH", "senal": "_SPY_GEX_CORTO", "parametros": {"col": "gex_1_7", "pct": 0.20, "con_caida": True, "lado": -1}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "15:55"], "stop_atr": 1.0},
        {"id": "GEX_NEG_CORTO_REENT_RTH", "senal": "_SPY_GEX_CORTO", "parametros": {"col": "gex_2_30", "pct": 0.20, "con_caida": True, "lado": -1}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "15:55"], "stop_atr": 0.75, "entrada": {"disparador": "inmediata", "disparos": 3, "enfriamiento": 15}},
        # 2. IBS10 condicionado a GEX local positivo vs negativo
        {"id": "IBS10_GEX_POS_SES", "senal": "_SPY_IBS_GEX", "parametros": {"positivo": True}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"]},
        {"id": "IBS10_GEX_NEG_SES", "senal": "_SPY_IBS_GEX", "parametros": {"positivo": False}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"]},
        {"id": "IBS10_GEX_POS_RTH", "senal": "_SPY_IBS_GEX", "parametros": {"positivo": True}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "15:55"]},
        {"id": "IBS10_GEX_NEG_RTH", "senal": "_SPY_IBS_GEX", "parametros": {"positivo": False}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "15:55"]},
        # 3. Prima SPY IV30^2 - RV20 (2008-2025), pendiente IV7/IV30, Skew 25d, PCR
        {"id": "SPY_PRIMA_SES_S15", "senal": "_SPY_PRIMA", "parametros": {"medida": "prima", "desde": 0.80}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
        {"id": "SPY_PRIMA_SES_SIN", "senal": "_SPY_PRIMA", "parametros": {"medida": "prima", "desde": 0.80}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"]},
        {"id": "SPY_PENDIENTE_SES_S15", "senal": "_SPY_PRIMA", "parametros": {"medida": "pendiente", "desde": 0.80}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
        {"id": "SPY_SKEW25_SES_S15", "senal": "_SPY_PRIMA", "parametros": {"medida": "skew25", "desde": 0.80}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
        {"id": "SPY_PCR30_SES_S15", "senal": "_SPY_PRIMA", "parametros": {"medida": "pcr", "desde": 0.80}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
    ]

    try:
        ops = F.operaciones(fichas, ("DESC",), procesos=1)
        med = {k: F.medir_canasta(v) for k, v in ops.items()}
        # Corte 2008-2010 aparte para SPY_PRIMA_SES_S15
        d_pr = ops["SPY_PRIMA_SES_S15"]
        e0810 = d_pr[(d_pr.clase == "EVENTO") & (d_pr.fecha >= 20080101) & (d_pr.fecha <= 20101231)]
        e22 = d_pr[(d_pr.clase == "EVENTO") & (d_pr.fecha >= 20220101)]
        extra = dict(
            spy_prima_2008_2010=dict(ops=int(len(e0810)), neto=round(float(e0810.R.mean()), 4) if len(e0810) else None),
            spy_prima_2022_2025=dict(ops=int(len(e22)), neto=round(float(e22.R.mean()), 4) if len(e22) else None),
        )
        out = dict(lote="spy_gex_local_20261221", bloque="DESC", medidas=med, extra=extra)
        (DIR / "MEDIDAS.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        lines = [
            "Estado: GENERADO (docs/research/spy_gex_local_20261221/construir_y_medir.py)",
            "",
            "Sólo DESC, 15 variantes sobre SPY_options.parquet (2008–2025). Nada confirmado.",
            "",
            "| Ficha | Días/mes | Bruto | Costo | Neto | Sin señal | R/mes | Sharpe | p | p placebo | Mercados + | Últimos años |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for k, x in med.items():
            if "p" not in x:
                lines.append(f"| {k} | — | pocas ({x['ops']}) | | | | | | | | | |")
                continue
            lines.append(
                f"| {k} | {x['dias_mes']} | {x['bruto']:+.3f} | {x['costo']:.3f} | {x['neto']:+.3f} | "
                f"{'—' if x['sin_senal'] is None else format(x['sin_senal'], '+.3f')} | {x['R_mes']:+.3f} | "
                f"{x['sharpe']:.2f} | {x['p']:.3f} | {x['p_placebo']:.3f} | {x['mercados_pos']} | "
                f"{list(x['por_epoca'].values())[-1]:+.3f} |"
            )
        (DIR / "TABLA.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        print("\n".join(lines))
        print("EXTRA:", json.dumps(extra))
        return 0
    finally:
        for k in ("_SPY_GEX_CORTO", "_SPY_IBS_GEX", "_SPY_PRIMA"):
            Q.SENALES.pop(k, None)


if __name__ == "__main__":
    raise SystemExit(main())
