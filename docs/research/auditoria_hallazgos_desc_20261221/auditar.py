#!/usr/bin/env python3
"""Auditoria forense en SOLO DESC de los hallazgos nuevos del 2026-12-21:
1. SPY_SKEW25 (put25-call25) y SPY_PCR30 (put/call vol) en 18:30-16:35 Y 09:30-15:55 (spread RTH!)
   - Solapamiento con IBS10 y C2_VZ (¿ganan en dias SIN IBS10 ni C2_VZ?)
   - Estabilidad por era (2008-13, 2014-17, 2018-21, 2022-25), sin top-3 meses, y por mercado
   - Sensibilidad al spread horario real medido a las 18:30 ET (ES 1.18, NQ 6.70, MYM 3.27 ticks)
2. Canasta Fed Unificada (PRE_FOMC + FOMC_MINUTES 09:30-13:55 + FED_CHAIR_TESTIMONY 18:30-16:35)
   - Frecuencia, Sharpe, placebo, 2022+, y correlacion con IBS10
3. IBS10 x GEX_LOCAL_NEG vs IBS10 sin filtro (contraste pareado mensual y por era)
4. Prueba dirigida de disparadores intradia (inmediata+enfriamiento, giro, vwap_reclamo, barrida) sobre SPY_SKEW25
5. Canasta intradia consolidada (sin solapamiento de capital: tope 1 R/dia) y matriz de correlacion mensual
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import costos  # noqa: E402
from edgelab.sdk import fichas as F  # noqa: E402
from edgelab.sdk import senales as Q  # noqa: E402
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques  # noqa: E402

DIR = Path(__file__).resolve().parent
OPT_DAILY = ROOT / "docs/research/spy_gex_local_20261221/spy_local_gex_daily.parquet"
SEED = 20261221

# Extra spread medido a las 18:30-20:00 ET vs canonico RTH (ticks), desde costo_1805_indices_20261221
# ES: 1.182 vs 1.09 (+0.09t); NQ: 6.695 vs 3.03 (+3.665t); MYM: 3.269 vs 1.69 (+1.579t); M2K: conservador +1.8t
EXTRA_SPREAD_1830_TICKS = {"ES": 0.09, "NQ": 3.665, "YM": 1.579, "RTY": 1.80}


def _mensual(df: pd.DataFrame, n_mkt: int, col: str = "R") -> pd.Series:
    e = df[df.clase == "EVENTO"]
    m_all = pd.Index(sorted((df.fecha // 100).unique()))
    return e.groupby(e.fecha // 100)[col].sum().div(n_mkt).reindex(m_all).fillna(0.0)


def _metricas_ext(df: pd.DataFrame, n_mkt: int, extra_1830: bool = False) -> dict[str, Any]:
    e = df[df.clase == "EVENTO"].copy()
    if len(e) < 10:
        return dict(ops=int(len(e)))
    # Ajuste por spread real de 18:30 ET cuando entra de noche
    if extra_1830:
        extra_r = []
        for row in e.itertuples(index=False):
            inst = Q.MICRO.get(row.mercado, row.mercado)
            dt_pts = EXTRA_SPREAD_1830_TICKS.get(row.mercado, 0.0) * costos.tick_size(inst)
            # En fichas.py riesgo = unidad * stop_atr (estimamos ratio costo/fric_base)
            fric_b = costos.friccion_rt_puntos(inst, "base")
            riesgo_est = fric_b / max(row.costo, 1e-9)
            extra_r.append(dt_pts / riesgo_est)
        e["R_1830"] = e["R"].to_numpy(float) - np.array(extra_r)
    else:
        e["R_1830"] = e["R"].to_numpy(float)

    m_all = pd.Index(sorted((df.fecha // 100).unique()))
    m = e.groupby(e.fecha // 100).R.sum().div(n_mkt).reindex(m_all).fillna(0.0)
    m_real = e.groupby(e.fecha // 100).R_1830.sum().div(n_mkt).reindex(m_all).fillna(0.0)
    sh, ic = sharpe_ic90_bloques(m.to_numpy(float), seed=SEED)
    sh_r, _ = sharpe_ic90_bloques(m_real.to_numpy(float), seed=SEED)
    top3 = m.nlargest(3).index
    m_no3 = m.drop(index=top3)
    sh_no3, _ = sharpe_ic90_bloques(m_no3.to_numpy(float), seed=SEED)

    eras = {}
    for nm, a, b in (("2008-2013", 20080101, 20131231), ("2014-2017", 20140101, 20171231),
                     ("2018-2021", 20180101, 20211231), ("2022-2026", 20220101, 20261231)):
        sub = e[(e.fecha >= a) & (e.fecha <= b)]
        eras[nm] = dict(ops=int(len(sub)), neto=round(float(sub.R.mean()), 4) if len(sub) else None,
                        neto_1830=round(float(sub.R_1830.mean()), 4) if len(sub) else None)

    por_m = {k: dict(ops=int(len(g)), neto=round(float(g.R.mean()), 4), neto_1830=round(float(g.R_1830.mean()), 4))
             for k, g in e.groupby("mercado")}

    return dict(
        ops=int(len(e)),
        dias=int(e.fecha.nunique()),
        dias_mes=round(float(e.fecha.nunique() / len(m_all)), 2),
        bruto=round(float(e.bruto.mean()), 4),
        costo=round(float(e.costo.mean()), 4),
        neto=round(float(e.R.mean()), 4),
        neto_1830=round(float(e.R_1830.mean()), 4),
        R_mes=round(float(m.mean()), 4),
        sharpe=round(float(sh), 2),
        sharpe_1830=round(float(sh_r), 2),
        ic90=[round(float(v), 2) for v in ic],
        p=round(float(bootstrap_p_mensual(m.to_numpy(float), seed=SEED)), 4),
        p_1830=round(float(bootstrap_p_mensual(m_real.to_numpy(float), seed=SEED)), 4),
        sin_top3_R_mes=round(float(m_no3.mean()), 4),
        sin_top3_sharpe=round(float(sh_no3), 2),
        eras=eras,
        por_mercado=por_m,
    )


def main() -> int:
    opt = pd.read_parquet(OPT_DAILY)

    def _spy_sig(M: Q.Mercado, col: str = "skew25", desde: float = 0.80, sin_ibs: bool = False):
        x = Q._de_la_vispera(M, opt[col])
        q = Q._rango_previo(x, 252)
        val = np.isfinite(x) & np.isfinite(q)
        act = q >= desde
        if sin_ibs:
            ib = Q.ibs(M, tope=0.10)
            act = act & ~ib["activa"]
        return Q._r(act, val, 1)

    def _ibs_gex(M: Q.Mercado, positivo: bool = False):
        ib = Q.ibs(M, tope=0.10)
        g = Q._de_la_vispera(M, opt["gex_2_30"])
        val = ib["valida"] & np.isfinite(g)
        return Q._r(ib["activa"] & ((g > 0) if positivo else (g < 0)), val, 1)

    Q.SENALES["_AUD_SPY"] = Q.Senal(_spy_sig, Q.INDICES, Q.M0, "audit SPY skew/pcr")
    Q.SENALES["_AUD_IBS_GEX"] = Q.Senal(_ibs_gex, Q.INDICES, Q.M0, "audit IBS x GEX")

    fichas = [
        # Referencias
        {"id": "IBS10_SES_S15", "senal": "IBS10", "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
        {"id": "IBS10_SES_SIN", "senal": "IBS10", "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"]},
        {"id": "IBS10_RTH_SIN", "senal": "IBS10", "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "15:55"]},
        {"id": "C2VZ_SES_S10", "senal": "C2_VZ", "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.0},
        {"id": "PRE_FOMC_DEC", "senal": "PRE_FOMC", "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "13:55"], "stop_atr": 1.5},
        # SPY SKEW25: sesion, RTH, sin dias IBS, umbrales vecinos (p75/p80/p85) y disparadores
        {"id": "SKEW25_SES_P80_S15", "senal": "_AUD_SPY", "parametros": {"col": "skew25", "desde": 0.80}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
        {"id": "SKEW25_SES_P80_SIN", "senal": "_AUD_SPY", "parametros": {"col": "skew25", "desde": 0.80}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"]},
        {"id": "SKEW25_SES_P75_S15", "senal": "_AUD_SPY", "parametros": {"col": "skew25", "desde": 0.75}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
        {"id": "SKEW25_SES_P85_S15", "senal": "_AUD_SPY", "parametros": {"col": "skew25", "desde": 0.85}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
        {"id": "SKEW25_RTH_P80_S10", "senal": "_AUD_SPY", "parametros": {"col": "skew25", "desde": 0.80}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "15:55"], "stop_atr": 1.0},
        {"id": "SKEW25_RTH_P80_SIN", "senal": "_AUD_SPY", "parametros": {"col": "skew25", "desde": 0.80}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "15:55"]},
        {"id": "SKEW25_SES_SIN_IBS", "senal": "_AUD_SPY", "parametros": {"col": "skew25", "desde": 0.80, "sin_ibs": True}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
        {"id": "SKEW25_SES_REENT10", "senal": "_AUD_SPY", "parametros": {"col": "skew25", "desde": 0.80}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.0, "entrada": {"disparador": "inmediata", "disparos": 3, "enfriamiento": 0}},
        {"id": "SKEW25_SES_GIRO10", "senal": "_AUD_SPY", "parametros": {"col": "skew25", "desde": 0.80}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.0, "entrada": {"disparador": "giro", "parametros": {"atr": 0.5, "memoria": 120}, "disparos": 3}},
        # SPY PCR30: sesion, RTH, sin dias IBS, umbrales vecinos
        {"id": "PCR30_SES_P80_S15", "senal": "_AUD_SPY", "parametros": {"col": "pcr_30", "desde": 0.80}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
        {"id": "PCR30_SES_P75_S15", "senal": "_AUD_SPY", "parametros": {"col": "pcr_30", "desde": 0.75}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
        {"id": "PCR30_SES_P85_S15", "senal": "_AUD_SPY", "parametros": {"col": "pcr_30", "desde": 0.85}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
        {"id": "PCR30_RTH_P80_S10", "senal": "_AUD_SPY", "parametros": {"col": "pcr_30", "desde": 0.80}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "15:55"], "stop_atr": 1.0},
        {"id": "PCR30_RTH_P80_SIN", "senal": "_AUD_SPY", "parametros": {"col": "pcr_30", "desde": 0.80}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "15:55"]},
        {"id": "PCR30_SES_SIN_IBS", "senal": "_AUD_SPY", "parametros": {"col": "pcr_30", "desde": 0.80, "sin_ibs": True}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
        # Fed Calendar
        {"id": "FOMC_MIN_RTH_S10", "senal": "CALENDARIO_FLUJO", "parametros": {"tipo": "fomc_minutes", "lado": 1}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "13:55"], "stop_atr": 1.0},
        {"id": "FOMC_MIN_RTH_SIN", "senal": "CALENDARIO_FLUJO", "parametros": {"tipo": "fomc_minutes", "lado": 1}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "13:55"]},
        {"id": "FED_TEST_SES_S15", "senal": "CALENDARIO_FLUJO", "parametros": {"tipo": "fed_testimony", "lado": 1}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"], "stop_atr": 1.5},
        {"id": "FED_TEST_RTH_S10", "senal": "CALENDARIO_FLUJO", "parametros": {"tipo": "fed_testimony", "lado": 1}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "15:55"], "stop_atr": 1.0},
        # IBS x GEX local
        {"id": "IBS_GEX_NEG_SES_SIN", "senal": "_AUD_IBS_GEX", "parametros": {"positivo": False}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["18:30", "16:35"]},
        {"id": "IBS_GEX_NEG_RTH_SIN", "senal": "_AUD_IBS_GEX", "parametros": {"positivo": False}, "mercados": ["ES", "NQ", "YM", "RTY"], "ventana": ["09:30", "15:55"]},
    ]

    try:
        ops = F.operaciones(fichas, ("DESC",), procesos=1)
        by_id = {f["id"]: f for f in fichas}
        res = {}
        series_m = {}
        for fid, df in ops.items():
            es_1830 = by_id[fid]["ventana"][0] == "18:30"
            res[fid] = _metricas_ext(df, 4, extra_1830=es_1830)
            series_m[fid] = _mensual(df, 4)

        # Solapamiento de dias con IBS10 y C2_VZ
        d_ibs = set(ops["IBS10_SES_S15"][ops["IBS10_SES_S15"].clase == "EVENTO"].fecha.unique())
        d_c2 = set(ops["C2VZ_SES_S10"][ops["C2VZ_SES_S10"].clase == "EVENTO"].fecha.unique())
        d_fomc = set(ops["PRE_FOMC_DEC"][ops["PRE_FOMC_DEC"].clase == "EVENTO"].fecha.unique())
        solap = {}
        for fid in ("SKEW25_SES_P80_S15", "PCR30_SES_P80_S15", "FOMC_MIN_RTH_S10", "FED_TEST_SES_S15"):
            df_e = ops[fid][ops[fid].clase == "EVENTO"]
            ds = set(df_e.fecha.unique())
            solap[fid] = dict(
                dias=len(ds),
                solap_ibs=round(len(ds & d_ibs) / max(len(ds), 1), 3),
                solap_c2vz=round(len(ds & d_c2) / max(len(ds), 1), 3),
                solap_fomc=round(len(ds & d_fomc) / max(len(ds), 1), 3),
                dias_nuevos_sin_ibs_c2=len(ds - d_ibs - d_c2),
            )

        # Matriz de correlacion mensual
        keys_corr = ["IBS10_SES_S15", "C2VZ_SES_S10", "PRE_FOMC_DEC", "SKEW25_SES_P80_S15", "PCR30_SES_P80_S15", "FOMC_MIN_RTH_S10", "FED_TEST_SES_S15"]
        M_df = pd.DataFrame({k: series_m[k] for k in keys_corr}).fillna(0.0)
        corr = M_df.corr().round(3).to_dict()

        # Canasta Fed Unificada (PRE_FOMC_DEC + FOMC_MIN_RTH_S10 + FED_TEST_SES_S15) y Canasta Intradia 5P (tope 1 R/dia por union de fechas)
        def _canasta_diaria(fids: list[str]) -> dict[str, Any]:
            partes = []
            for fid in fids:
                e = ops[fid][ops[fid].clase == "EVENTO"].copy()
                partes.append(e[["fecha", "mercado", "R"]])
            cat = pd.concat(partes, ignore_index=True)
            # Promedio por (fecha, mercado) para no apilar > 1 R/dia si coinciden dos senales
            dm = cat.groupby(["fecha", "mercado"], as_index=False)["R"].mean()
            dia = dm.groupby("fecha")["R"].sum() / 4.0
            m_all = M_df.index
            mm = dia.groupby(dia.index // 100).sum().reindex(m_all).fillna(0.0)
            sh, ic = sharpe_ic90_bloques(mm.to_numpy(float), seed=SEED)
            mm22 = mm[mm.index >= 202201]
            sh22, _ = sharpe_ic90_bloques(mm22.to_numpy(float), seed=SEED) if len(mm22) >= 6 else (0.0, (0.0, 0.0))
            top3 = mm.nlargest(3).index
            sh_no3, _ = sharpe_ic90_bloques(mm.drop(index=top3).to_numpy(float), seed=SEED)
            return dict(
                dias=int(len(dia)),
                dias_mes=round(float(len(dia) / len(m_all)), 2),
                R_mes=round(float(mm.mean()), 4),
                sharpe=round(float(sh), 2),
                ic90=[round(float(v), 2) for v in ic],
                p=round(float(bootstrap_p_mensual(mm.to_numpy(float), seed=SEED)), 4),
                sin_top3_sharpe=round(float(sh_no3), 2),
                R_mes_2022=round(float(mm22.mean()), 4) if len(mm22) else None,
                sharpe_2022=round(float(sh22), 2) if len(mm22) >= 6 else None,
                peor_mes=round(float(mm.min()), 4),
            )

        canastas = dict(
            IBS10_SOLO=_canasta_diaria(["IBS10_SES_S15"]),
            FED_UNIFICADA=_canasta_diaria(["PRE_FOMC_DEC", "FOMC_MIN_RTH_S10", "FED_TEST_SES_S15"]),
            FED_NUEVAS_SOLO=_canasta_diaria(["FOMC_MIN_RTH_S10", "FED_TEST_SES_S15"]),
            SPY_OPCIONES=_canasta_diaria(["SKEW25_SES_P80_S15", "PCR30_SES_P80_S15"]),
            INTRADIA_4P_SIN_C2VZ=_canasta_diaria(["IBS10_SES_S15", "PRE_FOMC_DEC", "FOMC_MIN_RTH_S10", "FED_TEST_SES_S15", "SKEW25_SES_P80_S15"]),
            INTRADIA_COMPLETA_5P=_canasta_diaria(["IBS10_SES_S15", "C2VZ_SES_S10", "PRE_FOMC_DEC", "FOMC_MIN_RTH_S10", "FED_TEST_SES_S15", "SKEW25_SES_P80_S15", "PCR30_SES_P80_S15"]),
            RTH_PURO_SIN_NOCHE=_canasta_diaria(["IBS10_RTH_SIN", "FOMC_MIN_RTH_SIN", "SKEW25_RTH_P80_SIN", "PCR30_RTH_P80_SIN"]),
        )

        # Contraste pareado mensual IBS_GEX_NEG_SES_SIN vs IBS10_SES_SIN
        d_gex = (series_m["IBS_GEX_NEG_SES_SIN"] - series_m["IBS10_SES_SIN"].reindex(series_m["IBS_GEX_NEG_SES_SIN"].index).fillna(0.0)).to_numpy(float)
        contraste_gex = dict(
            dif_R_mes=round(float(d_gex.mean()), 4),
            p=round(float(bootstrap_p_mensual(d_gex, seed=SEED)), 4),
        )

        out = dict(
            lote="auditoria_hallazgos_desc_20261221",
            bloque="DESC",
            fichas=res,
            solapamiento=solap,
            correlacion_mensual=corr,
            canastas=canastas,
            contraste_ibs_gex=contraste_gex,
        )
        (DIR / "AUDITORIA.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

        print("=== FICHAS AUDITADAS (DESC) ===")
        for k, v in res.items():
            if "sharpe" not in v:
                continue
            e22 = v["eras"]["2022-2026"]["neto"]
            e08 = v["eras"]["2008-2013"]["neto"]
            print(f"  {k:22s} d/m={v['dias_mes']:4.2f} neto={v['neto']:+.3f} (1830:{v['neto_1830']:+.3f}) Sh={v['sharpe']:+.2f} (1830:{v['sharpe_1830']:+.2f}) no3={v['sin_top3_sharpe']:+.2f} p={v['p']:.3f} 08-13={e08} 22+={e22}")
        print("\n=== SOLAPAMIENTO ===")
        print(json.dumps(solap, indent=1))
        print("\n=== CANASTAS (tope 1 R/dia, DESC) ===")
        for k, v in canastas.items():
            print(f"  {k:24s} d/m={v['dias_mes']:5.2f} R/m={v['R_mes']:+.3f} Sh={v['sharpe']:+.2f} no3={v['sin_top3_sharpe']:+.2f} p={v['p']:.3f} 22+Sh={v['sharpe_2022']} peor={v['peor_mes']:+.2f}")
        print("\n=== CORR vs IBS10_SES_S15 ===")
        print(corr["IBS10_SES_S15"])
        return 0
    finally:
        Q.SENALES.pop("_AUD_SPY", None)
        Q.SENALES.pop("_AUD_IBS_GEX", None)


if __name__ == "__main__":
    raise SystemExit(main())
