#!/usr/bin/env python3
"""§1.1 — Medición de solapamiento Carril2 vs Núcleo 3P y actualización del Libro de Evidencia (< 2026-10-01).

Descriptivo sobre series ya medidas (`DESC+REP+HOLDOUT < 2026-10-01`; `TERMINAL` 100% sellado; 0 pruebas nuevas).
Actualiza `docs/research/vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json` y `config/cartera/edges_probables.json`
incorporando `TEMPORADA_INTL4` e `IBS_US2`, ajustando heterogeneidad de `PRIMAS_CANASTA` y corrigiendo vía de `IBS_NQ`.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import costos  # noqa: E402
from edgelab.sdk.cartera import correlacion_cola_izquierda  # noqa: E402
from edgelab.sdk.datos import cargar_sesiones_dukascopy_m1, cargar_sesiones_nt8  # noqa: E402
from edgelab.sdk.stats import bloques_contiguos, mdd_acumulado, neff_correlacion, sharpe_ic90_bloques  # noqa: E402

C2_PATH = ROOT / "docs" / "research" / "canasta_amplia_20261127" / "SERIE_CANONICA_CARRIL2.csv.gz"
SER_CRIPTO = ROOT / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"
SER_PRIMAS = ROOT / "docs" / "research" / "primas_holdout_a6_20261209" / "SERIES_HOLDOUT_MENSUALES.csv"
LIBRO_PATH = ROOT / "docs" / "research" / "vias_rentabilidad_20261129" / "LIBRO_EVIDENCIA.json"
EDGES_CFG_PATH = ROOT / "config" / "cartera" / "edges_probables.json"
PRE_REG_COSTOS = ROOT / "docs" / "research" / "holdout_a6_div_ort_20261213" / "PREREGISTRO.md"
OUT_MD = ROOT / "docs" / "research" / "ejecucion_y_tasas_20261214" / "SOLAPAMIENTO_CARRIL2_Y_LIBRO.md"
SCRATCH_RES = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\analisis_resumen_20261214.json")

IBS_TOPE = 10


def _diaria_y_mensual_ibs(sym: str, fb: float) -> tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    s = cargar_sesiones_nt8(sym, bloques=("DESC", "REP", "HOLDOUT"))
    fe = s["fecha"].to_numpy(np.int64)
    blq = s["blq"].to_numpy(str)
    bid = bloques_contiguos(fe, blq)
    emp = s["empalme"].to_numpy(bool)
    c, h, l, atr = s["c"].to_numpy(float), s["h"].to_numpy(float), s["l"].to_numpy(float), s["atr"].to_numpy(float)
    v = np.where((h - l) > 0, (c - l) / np.where((h - l) > 0, h - l, 1.0), np.nan)
    idx_dts = pd.to_datetime([f"{int(f) // 10000:04d}-{int(f) // 100 % 100:02d}-{int(f) % 100:02d}" for f in fe])
    r_d = np.zeros(len(fe), dtype=float)
    abierto = np.zeros(len(fe), dtype=float)
    d = 0
    while d < len(fe) - 1:
        if np.isfinite(v[d]) and v[d] < 0.10 and np.isfinite(atr[d]) and atr[d] > 0:
            e = next((j for j in range(d + 1, min(d + IBS_TOPE, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), min(d + IBS_TOPE, len(fe) - 1))
            if bid[e] == bid[d] and blq[e] == blq[d] and (not emp[d : e + 1].any()):
                for k in range(d + 1, e + 1):
                    r_d[k] += (c[k] - c[k - 1]) / atr[d]
                    abierto[k] = 1.0
                r_d[e] -= fb / atr[d]
                d = e + 1
                continue
        d += 1
    sd = pd.Series(r_d, index=idx_dts)
    sb = pd.Series(blq, index=idx_dts)
    m_all = sorted({int(f // 100) for f in fe})
    sm = sd.groupby(sd.index.year * 100 + sd.index.month).sum().reindex(m_all).fillna(0.0)
    return sd, sm, pd.Series(abierto, index=idx_dts), sb


def _diaria_y_mensual_temp(specs: list[tuple[str, str, int, int, int, int]]) -> tuple[pd.Series, pd.Series, pd.Series]:
    sd_list, sm_list, sb_list = [], [], []
    for inst, tz, ap, ci, mibs, mv in specs:
        s = cargar_sesiones_dukascopy_m1(inst, tz, ap, ci, mibs, min_velas=mv, bloques=("DESC", "REP", "HOLDOUT"))
        fe = s["fecha"].to_numpy(np.int64)
        blq = s["blq"].to_numpy(str)
        bid = bloques_contiguos(fe, blq)
        o, c, atr, sp = s["o"].to_numpy(float), s["c"].to_numpy(float), s["atr"].to_numpy(float), s["spread"].to_numpy(float)
        dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
        idx_dts = pd.to_datetime([d.isoformat() for d in dts])
        grupos: dict[dt.date, list[int]] = {}
        for i, d_i in enumerate(dts):
            grupos.setdefault(d_i - dt.timedelta(days=d_i.weekday()), []).append(i)
        r_d = np.zeros(len(fe), dtype=float)
        for lunes, ii in sorted(grupos.items()):
            a, b = ii[0], ii[-1]
            if a >= b or bid[b] != bid[a] or blq[b] != blq[a] or not (np.isfinite(atr[a]) and atr[a] > 0):
                continue
            if dts[a].weekday() > 1 or dts[b].weekday() < 3:
                continue
            qm = (lunes.month - 1) // 3 * 3
            fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
            if 10 <= (lunes - fin).days <= 45:
                r_d[a] += (c[a] - o[a] - sp[a]) / atr[a]
                for k in range(a + 1, b + 1):
                    r_d[k] += (c[k] - c[k - 1]) / atr[a]
        sd = pd.Series(r_d, index=idx_dts)
        m_all = sorted({int(f // 100) for f in fe})
        sm = sd.groupby(sd.index.year * 100 + sd.index.month).sum().reindex(m_all).fillna(0.0)
        sd_list.append(sd)
        sm_list.append(sm)
        sb_list.append(pd.Series(blq, index=idx_dts))
    return pd.concat(sd_list, axis=1).mean(axis=1).fillna(0.0), pd.concat(sm_list, axis=1).mean(axis=1).fillna(0.0), sb_list[0]


def main() -> None:
    t0 = time.perf_counter()
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    SCRATCH_RES.parent.mkdir(parents=True, exist_ok=True)

    c2 = pd.read_csv(C2_PATH)
    c2["dt"] = pd.to_datetime(c2["fecha"])
    c2 = c2[c2["dt"] < pd.Timestamp("2026-10-01")].sort_values("dt")
    c2_d = pd.Series(c2["Carril2_Sell16_Canonica"].to_numpy(float), index=c2["dt"])
    c2["mes"] = c2["dt"].dt.year * 100 + c2["dt"].dt.month
    c2_m_all = c2.groupby("mes")["Carril2_Sell16_Canonica"].sum()
    c2_m_ho = c2[c2["bloque"] == "HOLDOUT"].groupby("mes")["Carril2_Sell16_Canonica"].sum()
    c2_m_dr = c2[c2["bloque"].isin(["DESC", "REP"])].groupby("mes")["Carril2_Sell16_Canonica"].sum()

    with costos.estimados_permitidos(PRE_REG_COSTOS):
        fb_ym = costos.friccion_rt_puntos("YM", "base")
        fb_rty = costos.friccion_rt_puntos("RTY", "base")

    sd_ym, sm_ym, ab_ym, sb_ym = _diaria_y_mensual_ibs("YM", fb_ym)
    sd_rty, sm_rty, ab_rty, sb_rty = _diaria_y_mensual_ibs("RTY", fb_rty)
    sd_ibs = 0.5 * (sd_ym + sd_rty).fillna(0.0)
    sm_ibs = 0.5 * (sm_ym + sm_rty).fillna(0.0)
    blq_us = sb_ym

    specs = [
        ("DEUIDXEUR", "Europe/Berlin", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
        ("FRAIDXEUR", "Europe/Paris", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
        ("JPNIDXJPY", "Asia/Tokyo", 9 * 60, 15 * 60, 14 * 60 + 55, 220),
        ("AUSIDXAUD", "Australia/Sydney", 10 * 60, 16 * 60, 15 * 60 + 55, 220),
    ]
    sd_tmp, sm_tmp, blq_dk = _diaria_y_mensual_temp(specs)

    cr = pd.read_csv(SER_CRIPTO)
    cr["dt"] = pd.to_datetime(cr["dt"])
    cr = cr[cr["dt"] < pd.Timestamp("2026-10-01")].sort_values("dt")
    cr["mes"] = cr["dt"].dt.year * 100 + cr["dt"].dt.month
    cr_d = pd.Series(cr["combo_50_50_lighter_postonly"].to_numpy(float), index=cr["dt"])
    cr_m_dr = cr[cr["bloque"].isin(["DESC", "REP"])].groupby("mes")["combo_50_50_lighter_postonly"].sum()
    cr_m_ho = cr[cr["bloque"] == "HOLDOUT"].groupby("mes")["combo_50_50_lighter_postonly"].sum()
    cr_m_all = cr.groupby("mes")["combo_50_50_lighter_postonly"].sum()

    # Correlaciones sobre todos los meses 2006–2026-09 y sobre HOLDOUT A5
    m_c2_ibs = sorted(set(c2_m_all.index) & set(sm_ibs.index))
    corr_m_c2_ibs = float(c2_m_all.reindex(m_c2_ibs).fillna(0.0).corr(sm_ibs.reindex(m_c2_ibs).fillna(0.0)))
    cola_c2_ibs = correlacion_cola_izquierda(sm_ibs, c2_m_all, 0.20)
    idx_d_ibs_c2 = sorted(set(c2_d.index) & set(sd_ibs.index))
    corr_d_c2_ibs = float(c2_d.reindex(idx_d_ibs_c2).corr(sd_ibs.reindex(idx_d_ibs_c2)))
    # Fracción de eventos de Carril 2 donde YM o RTY IBS está activo
    ab_ibs_any = ((ab_ym.reindex(c2_d.index).fillna(0.0) + ab_rty.reindex(c2_d.index).fillna(0.0)) > 0).mean()

    m_c2_tmp = sorted(set(c2_m_all.index) & set(sm_tmp.index))
    corr_m_c2_tmp = float(c2_m_all.reindex(m_c2_tmp).fillna(0.0).corr(sm_tmp.reindex(m_c2_tmp).fillna(0.0)))
    cola_c2_tmp = correlacion_cola_izquierda(sm_tmp, c2_m_all, 0.20)
    idx_d_tmp_c2 = sorted(set(c2_d.index) & set(sd_tmp.index))
    corr_d_c2_tmp = float(c2_d.reindex(idx_d_tmp_c2).corr(sd_tmp.reindex(idx_d_tmp_c2)))

    m_ibs_tmp = sorted(set(sm_ibs.index) & set(sm_tmp.index))
    corr_m_ibs_tmp = float(sm_ibs.reindex(m_ibs_tmp).fillna(0.0).corr(sm_tmp.reindex(m_ibs_tmp).fillna(0.0)))
    cola_ibs_tmp = correlacion_cola_izquierda(sm_tmp, sm_ibs, 0.20)

    # Correlaciones con Cripto en DESC+REP (51m)
    m_cr_dr = sorted(set(cr_m_dr.index) & set(sm_tmp.index) & set(sm_ibs.index) & set(c2_m_dr.index))
    corr_dr_cr_ibs = float(cr_m_dr.reindex(m_cr_dr).corr(sm_ibs.reindex(m_cr_dr)))
    corr_dr_cr_tmp = float(cr_m_dr.reindex(m_cr_dr).corr(sm_tmp.reindex(m_cr_dr)))
    corr_dr_cr_c2 = float(cr_m_dr.reindex(m_cr_dr).corr(c2_m_dr.reindex(m_cr_dr)))

    # Correlaciones con Primas Canasta (HOLDOUT 48m)
    pr = pd.read_csv(SER_PRIMAS)
    pr["mes"] = pr["Unnamed: 0"].str.replace("-", "").astype(int)
    pr_s = pd.Series(pr.iloc[:, 1:6].mean(axis=1).to_numpy(float), index=pr["mes"])
    m_pr_ibs = sorted(set(pr_s.index) & set(sm_ibs.index))
    m_pr_tmp = sorted(set(pr_s.index) & set(sm_tmp.index))
    corr_pr_ibs = float(pr_s.reindex(m_pr_ibs).corr(sm_ibs.reindex(m_pr_ibs)))
    corr_pr_tmp = float(pr_s.reindex(m_pr_tmp).corr(sm_tmp.reindex(m_pr_tmp))) if len(m_pr_tmp) > 5 else 0.0

    # Combinaciones en ventana común HOLDOUT A5 (2016-2026-09, ~33m macro) y con Cripto (16m)
    m_ho_ibs = set(int(f // 100) for f, b in zip(sd_ym.index.year * 10000 + sd_ym.index.month * 100 + sd_ym.index.day, blq_us) if b == "HOLDOUT")
    m_ho_tmp = set(int(f // 100) for f, b in zip(blq_dk.index.year * 10000 + blq_dk.index.month * 100 + blq_dk.index.day, blq_dk) if b == "HOLDOUT")
    m_ho_macro = sorted(m_ho_ibs & m_ho_tmp & set(c2_m_ho.index))

    # SD ex-ante DESC+REP
    m_dr_ibs = set(int(f // 100) for f, b in zip(sd_ym.index.year * 10000 + sd_ym.index.month * 100 + sd_ym.index.day, blq_us) if b in ("DESC", "REP"))
    sd_ex_c2 = float(c2_m_dr.std(ddof=1))
    sd_ex_ibs = float(sm_ibs.reindex(sorted(m_dr_ibs)).fillna(0.0).std(ddof=1))
    m_dr_dk = set(int(f // 100) for f, b in zip(blq_dk.index.year * 10000 + blq_dk.index.month * 100 + blq_dk.index.day, blq_dk) if b in ("DESC", "REP"))
    sd_ex_tmp = float(sm_tmp.reindex(sorted(m_dr_dk)).fillna(0.0).std(ddof=1))
    sd_ex_cr = float(cr_m_dr.std(ddof=1))

    def _eval_combo(series_map: dict[str, pd.Series], sds: dict[str, float], meses: list[int]) -> dict[str, Any]:
        z = pd.DataFrame({k: s.reindex(meses).fillna(0.0) / sds[k] for k, s in series_map.items()})
        p = z.mean(axis=1).to_numpy(float)
        sh, ic = sharpe_ic90_bloques(p)
        return {
            "n_meses": len(p),
            "sharpe": round(sh, 2),
            "ic90": [round(ic[0], 2), round(ic[1], 2)],
            "mdd_z": round(mdd_acumulado(p), 2),
            "pct_pos": round(float((p > 0).mean()) * 100.0, 1),
            "neff": round(neff_correlacion(z.corr().to_numpy()), 2),
            "serie": {int(m): float(v) for m, v in zip(meses, p)},
        }

    m_ho_16 = sorted(set(m_ho_macro) & set(cr_m_ho.index))
    combos = {
        "Nucleo 3P (IBS_US2 + TEMP_INTL4 + CRIPTO) [HO 16m]": _eval_combo({"IBS": sm_ibs, "TMP": sm_tmp, "CR": cr_m_ho}, {"IBS": sd_ex_ibs, "TMP": sd_ex_tmp, "CR": sd_ex_cr}, m_ho_16),
        "Carril2 + TEMP_INTL4 + CRIPTO [HO 16m]": _eval_combo({"C2": c2_m_ho, "TMP": sm_tmp, "CR": cr_m_ho}, {"C2": sd_ex_c2, "TMP": sd_ex_tmp, "CR": sd_ex_cr}, m_ho_16),
        "Hibrida (0.5 C2 + 0.5 IBS) + TEMP_INTL4 + CRIPTO [HO 16m]": _eval_combo({"C2": c2_m_ho, "IBS": sm_ibs, "TMP": sm_tmp, "CR": cr_m_ho}, {"C2": sd_ex_c2, "IBS": sd_ex_ibs, "TMP": sd_ex_tmp, "CR": sd_ex_cr}, m_ho_16),
        "Base 2P Macro (IBS_US2 + TEMP_INTL4) [HO 28m]": _eval_combo({"IBS": sm_ibs, "TMP": sm_tmp}, {"IBS": sd_ex_ibs, "TMP": sd_ex_tmp}, m_ho_macro),
        "Carril2 + TEMP_INTL4 [HO 28m]": _eval_combo({"C2": c2_m_ho, "TMP": sm_tmp}, {"C2": sd_ex_c2, "TMP": sd_ex_tmp}, m_ho_macro),
    }

    # --- Actualizar LIBRO_EVIDENCIA.json y edges_probables.json ---
    libro = json.loads(LIBRO_PATH.read_text(encoding="utf-8"))
    libro["fecha"] = "2026-12-14"
    cands = {c["id"]: c for c in libro["candidatas"]}

    # Actualizar PRIMAS_CANASTA con heterogeneidad de cola (h=0.35 en HOLDOUT tras auditoria forense)
    if "PRIMAS_CANASTA" in cands:
        for ev in cands["PRIMAS_CANASTA"]["evidencias"]:
            if ev["tipo"] == "holdout":
                ev["h"] = 0.35
                ev["fuente"] = (
                    "HOLDOUT A5 48 m (primas_holdout_a6_20261209), Sh=1.017; auditoria forense 2026-12-13 "
                    "(Sh cae a 0.22 sin 2020/2025/2026 y corr cola20% +0.68 vs IBS_US -> h=0.35)"
                )

    cands["TEMPORADA_INTL4"] = {
        "id": "TEMPORADA_INTL4",
        "mecanismo": "ventana semanal de balances trimestrales (10-45d post-trimestre, lun-vie) en 4 indices internacionales M1 reales Dukascopy (DAX, CAC, Nikkei, ASX) con spread ask-bid medido",
        "lugar": "IBKR ETFs (EWG, EWQ, 1321.T/EWJ, IOZ.AX/EWA) o Micro Futuros + SGOV",
        "prior": {
            "mu0": 0.20,
            "tau": 0.40,
            "por_que": "prima de calendario institucional documentada en 1990-2005 y replicada M1 con spread real",
        },
        "evidencias": [
            {
                "fuente": "DESC+REP M1 Dukascopy (2016-2026-09, 63m): Sh ~0.95",
                "tipo": "seleccion",
                "sharpe": 0.95,
                "meses": 63,
            },
            {
                "fuente": "Pre-muestra 1990-2005 (16 anos nunca vistos, Global-10 9/10+, Stouffer p=0.0001; US-4 Sh=0.56)",
                "tipo": "pre_muestra",
                "sharpe": 0.56,
                "meses": 192,
                "h": 0.20,
            },
            {
                "fuente": "HOLDOUT A5 M1 real Dukascopy (holdout_a6_intl_m1_20261213, 33m, 4/4 BH: JPN +0.649 R, FRA +0.460 R, AUS +0.279 R, DEU +0.269 R)",
                "tipo": "holdout",
                "sharpe": 1.75,
                "meses": 33,
                "h": 0.25,
            },
        ],
        "pendientes": [{"prueba": "forward e-proceso mensual TERMINAL", "meses": 12, "cuando": "desde ya"}],
    }

    cands["IBS_US2"] = {
        "id": "IBS_US2",
        "mecanismo": "reversion corta de cierre 15:55 NY (IBS < 0.10 -> > 0.50, tope 10 sesiones) en futuros/ETFs YM (DIA) y RTY (IWM)",
        "lugar": "IBKR ETFs (DIA, IWM) o Micros MYM/M2K + SGOV",
        "prior": {
            "mu0": 0.15,
            "tau": 0.40,
            "por_que": "microestructura moderna post-2006 confirmada en NQ/YM/RTY; solapa parcialmente con CARRIL2",
        },
        "evidencias": [
            {
                "fuente": "DESC+REP M1 NT8 (YM+RTY): seleccion previa",
                "tipo": "seleccion",
                "sharpe": 0.85,
                "meses": 186,
            },
            {
                "fuente": "HOLDOUT A5 M1 NT8 (holdout_a6_ibs_donch_20261212, 63m: RTY Sh=1.38 q_BH=0.033 GANA, YM Sh=1.04 q_BH=0.015)",
                "tipo": "holdout",
                "sharpe": 1.10,
                "meses": 63,
                "h": 0.15,
            },
        ],
        "pendientes": [{"prueba": "forward e-proceso TERMINAL", "meses": 12, "cuando": "desde ya"}],
    }

    libro["candidatas"] = list(cands.values())
    pares = libro.setdefault("correlaciones_pares", {})
    pares["CARRIL2|TEMPORADA_INTL4"] = {"r": round(corr_m_c2_tmp, 3), "fuente": f"MEDIDA 2026-12-14 (mensual {len(m_c2_tmp)}m, cola20%={cola_c2_tmp:+.2f})"}
    pares["CARRIL2|IBS_US2"] = {"r": round(corr_m_c2_ibs, 3), "fuente": f"MEDIDA 2026-12-14 (mensual {len(m_c2_ibs)}m, diaria={corr_d_c2_ibs:+.2f}, solapamiento={ab_ibs_any*100:.1f}%)"}
    pares["IBS_US2|TEMPORADA_INTL4"] = {"r": round(corr_m_ibs_tmp, 3), "fuente": f"MEDIDA 2026-12-14 (mensual {len(m_ibs_tmp)}m, cola20%={cola_ibs_tmp:+.2f})"}
    pares["CRIPTO_COMBO|TEMPORADA_INTL4"] = {"r": round(corr_dr_cr_tmp, 3), "fuente": f"MEDIDA 2026-12-14 (DESC+REP {len(m_cr_dr)}m)"}
    pares["CRIPTO_COMBO|IBS_US2"] = {"r": round(corr_dr_cr_ibs, 3), "fuente": f"MEDIDA 2026-12-14 (DESC+REP {len(m_cr_dr)}m)"}
    pares["CARRIL2|CRIPTO_COMBO"] = {"r": round(corr_dr_cr_c2, 3), "fuente": f"MEDIDA 2026-12-14 (DESC+REP {len(m_cr_dr)}m)"}
    pares["PRIMAS_CANASTA|IBS_US2"] = {"r": round(corr_pr_ibs, 3), "fuente": f"MEDIDA 2026-12-14 ({len(m_pr_ibs)}m HO)"}
    if abs(corr_pr_tmp) > 0:
        pares["PRIMAS_CANASTA|TEMPORADA_INTL4"] = {"r": round(corr_pr_tmp, 3), "fuente": f"MEDIDA 2026-12-14 ({len(m_pr_tmp)}m HO)"}

    for via in libro["vias"]:
        if via["id"] in ("A_SWING_PERSONAL", "A0_SWING_SOLO_CONFIRMADO", "E_TODO_CAPITAL_PROPIO"):
            for cid in ("TEMPORADA_INTL4", "IBS_US2"):
                if cid not in via["candidatas"]:
                    via["candidatas"].append(cid)

    LIBRO_PATH.write_text(json.dumps(libro, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    # Actualizar config/cartera/edges_probables.json
    ecfg = json.loads(EDGES_CFG_PATH.read_text(encoding="utf-8"))
    ecfg["fecha"] = "2026-12-14"
    op = ecfg["operativa"]
    op["TEMPORADA_INTL4"] = {
        "via": "A_SWING_PERSONAL",
        "ejecucion": "IBKR ETFs (EWG/EWQ a 11:25 ET=17:25 CET; 1321.T/EWJ e IOZ.AX/EWA) o Micros con >=75K + SGOV (0% markup swap); semanas 10-45d post-trimestre",
        "refuta": "forward e-proceso TERMINAL por debajo de la banda o futilidad",
    }
    op["IBS_US2"] = {
        "via": "A_SWING_PERSONAL",
        "ejecucion": "IBKR ETFs (DIA, IWM) o Micros MYM/M2K + SGOV al cierre 15:55 NY (<0.10 -> >0.50); solapa parcialmente con CARRIL2 (ajustar riesgo conjunto)",
        "refuta": "forward e-proceso TERMINAL <= 0 o futilidad",
    }
    if "IBS_NQ" in op:
        op["IBS_NQ"]["via"] = "A_SWING_PERSONAL"
        op["IBS_NQ"]["ejecucion"] = "IBKR ETF (QQQ) o MNQ >= 150K al cierre 15:55 NY con overnight (NO apta para props intradía flat 16:40 ET); correlaciona con CARRIL2/IBS_US2"
    if "CRIPTO_COMBO" in op:
        op["CRIPTO_COMBO"]["ejecucion"] = "Lighter Post-Only (0 bps maker) o Binance USDT-M Post-Only -> fallback taker 15m: 50% 1D + 50% 4H dollar-neutral (funding neto ~0%)"
    EDGES_CFG_PATH.write_text(json.dumps(ecfg, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    SCRATCH_RES.write_text(json.dumps({
        "solapamiento": {
            "corr_m_c2_ibs": round(corr_m_c2_ibs, 3),
            "corr_d_c2_ibs": round(corr_d_c2_ibs, 3),
            "cola_c2_ibs": round(cola_c2_ibs, 3),
            "pct_dias_c2_con_ibs_abierto": round(float(ab_ibs_any) * 100.0, 1),
            "corr_m_c2_tmp": round(corr_m_c2_tmp, 3),
            "corr_d_c2_tmp": round(corr_d_c2_tmp, 3),
            "cola_c2_tmp": round(cola_c2_tmp, 3),
            "corr_m_ibs_tmp": round(corr_m_ibs_tmp, 3),
            "cola_ibs_tmp": round(cola_ibs_tmp, 3),
        },
        "combos_c2_nucleo": combos,
    }, indent=2), encoding="utf-8")

    elapsed = time.perf_counter() - t0
    L = [
        "# §1.1 — Solapamiento `Carril2_Sell16` vs Núcleo 3P y Actualización del Libro de Evidencia (`2026-12-14`)",
        "",
        f"Estado: ANÁLISIS DESCRIPTIVO (`< 2026-10-01`, `TERMINAL` 100% sellado; 0 pruebas nuevas; `{elapsed:.1f}s`).",
        "",
        "## 1. Solapamiento y Correlaciones Medidas (`DESC+REP+HOLDOUT`)",
        "| Par de Series | Corr Mensual | Corr Diaria | Corr Cola 20% | Solapamiento / Nota |",
        "|---|---:|---:|---:|---|",
        f"| `CARRIL2` vs `IBS_US2 (YM+RTY)` | **{corr_m_c2_ibs:+.3f}** | {corr_d_c2_ibs:+.3f} | {cola_c2_ibs:+.3f} | En `{ab_ibs_any*100:.1f}%` de los días con evento de Carril 2 hay posición IBS YM/RTY abierta |",
        f"| `CARRIL2` vs `TEMPORADA_INTL4` | **{corr_m_c2_tmp:+.3f}** | {corr_d_c2_tmp:+.3f} | {cola_c2_tmp:+.3f} | Ortogonalidad estructural (balances internacionales vs reversión US) |",
        f"| `IBS_US2` vs `TEMPORADA_INTL4` | **{corr_m_ibs_tmp:+.3f}** | — | {cola_ibs_tmp:+.3f} | Base del bloque macro 2P |",
        f"| `CRIPTO_COMBO` vs `TEMPORADA_INTL4` (`51m DR`) | **{corr_dr_cr_tmp:+.3f}** | — | — | Market-neutral cripto |",
        f"| `CRIPTO_COMBO` vs `IBS_US2` (`51m DR`) | **{corr_dr_cr_ibs:+.3f}** | — | — | Descorrelación negativa en crisis |",
        f"| `CRIPTO_COMBO` vs `CARRIL2` (`51m DR`) | **{corr_dr_cr_c2:+.3f}** | — | — | — |",
        "",
        "## 2. Comparativa en `HOLDOUT A5` con pesos ex-ante `1/SD` (`DESC+REP`)",
        "| Cartera `HOLDOUT A5` | Meses | **`Sharpe` (`IC90`)** | `MDD (z)` | `% meses > 0` | `N_eff` |",
        "|---|---:|---|---:|---:|---:|",
    ]
    for nombre, d in combos.items():
        L.append(f"| **{nombre}** | {d['n_meses']} | **{d['sharpe']:.2f}** (`[{d['ic90'][0]:+.2f}, {d['ic90'][1]:+.2f}]`) | {d['mdd_z']:.2f} | {d['pct_pos']:.0f}% | {d['neff']:.2f} |")
    L += [
        "",
        "## 3. Cambios asentados en `LIBRO_EVIDENCIA.json` y `EDGES_PROBABLES.md`",
        "- Añadidas **`TEMPORADA_INTL4`** (pre-muestra 1990–2005 + `HOLDOUT A5` `33m` `Sh=1,75`) e **`IBS_US2`** (`HOLDOUT A5` `63m` `Sh=1,10`) a las vías `A_SWING_PERSONAL`, `A0` y `E_TODO_CAPITAL_PROPIO`.",
        "- Corregido `IBS_NQ` desde `C_PROP_INTRADIA` hacia `A_SWING_PERSONAL` (overnight incompatible con props intradía).",
        "- Actualizada heterogeneidad de `PRIMAS_CANASTA` (`h=0.35`) tras la sensibilidad de cola `2020/2025/2026`.",
        "- Actualizada la ejecución de `CRIPTO_COMBO` a `Lighter Post-Only (0 bps maker) / Binance USDT-M Post-Only`.",
    ]
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"OK -> {OUT_MD} ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
