"""Lectura única HOLDOUT A5 (A6-2) de `PRE_FOMC_NO_EQUITY_6` (`DEFENSIVO_NO_EQUITY_20261214`).

Regla congelada de `docs/research/ejecucion_y_tasas_20261214/RESULTADO.md`:
  - Futuros CME `6E, 6B, GC, SI, HG, CL` (`cargar_sesiones_nt8`, bloques=('HOLDOUT',)).
  - Compra a apertura `18:00 NY` (`o`) y cierre `13:55 NY` (`c1355` roll-ajustado K68) en `is_fomc_statement_day`.
  - Excluye sesiones con empalme `emp[d]` (K68); fricción canónica K33 dentro de `estimados_permitidos`.
  - Registra apertura A6-2 en `HOLDOUT_VENTANAS.jsonl` ANTES de leer `HOLDOUT`.
  - `TERMINAL >= 2026-10-01` permanece 100% sellado.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import registro_global as RG  # noqa: E402
from edgelab import costos, holdout  # noqa: E402
from edgelab.research import diagnostico_grilla as DG  # noqa: E402
from edgelab.sdk.cartera import correlacion_cola_izquierda  # noqa: E402
from edgelab.sdk.datos import cargar_calendario_eventos, cargar_sesiones_nt8  # noqa: E402
from edgelab.sdk.gobernanza import registrar_apertura_segura  # noqa: E402
from edgelab.sdk.stats import bootstrap_p_mensual, neff_correlacion, sharpe_ic90_bloques  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "holdout_a6_prefomc_no_equity_20261214"
PREREG = OUT_DIR / "PREREGISTRO.md"
OPS_IBS_HO = ROOT / "docs" / "research" / "holdout_a6_ibs_donch_20261212" / "OPS_HOLDOUT_A5_IBS_YM_RTY_EMD.csv.gz"
OPS_INTL_HO = ROOT / "docs" / "research" / "holdout_a6_intl_m1_20261213" / "OPS_HOLDOUT_A5_INTL_M1.csv.gz"
SER_CRIPTO = ROOT / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"


def _cargar_nucleo_3p_ho(meses_ref: list[int]) -> tuple[pd.DataFrame, pd.Series]:
    ibs = pd.read_csv(OPS_IBS_HO)
    ibs = ibs[ibs["mercado"].isin(["YM", "RTY"])].copy()
    ibs["mes"] = ibs["mes"].astype(int)
    s_ibs = ibs.groupby("mes")["R"].sum().reindex(meses_ref).fillna(0.0)

    intl = pd.read_csv(OPS_INTL_HO)
    intl = intl[intl["regla"].astype(str).str.startswith("TEMPORADA")].copy()
    intl["mes"] = intl["mes"].astype(int)
    s_tmp = intl.groupby("mes")["R"].sum().reindex(meses_ref).fillna(0.0)

    cr = pd.read_csv(SER_CRIPTO)
    cr = cr[cr["bloque"] == "HOLDOUT"].copy()
    cr["mes"] = pd.to_datetime(cr["dt"]).dt.strftime("%Y%m").astype(int)
    s_cr = cr.groupby("mes")["combo_50_50_lighter_postonly"].sum()
    mes_cr = sorted(set(s_cr.index).intersection(meses_ref))
    s_ibs_c = s_ibs.reindex(mes_cr).fillna(0.0)
    s_tmp_c = s_tmp.reindex(mes_cr).fillna(0.0)
    s_cr_c = s_cr.reindex(mes_cr).fillna(0.0)

    z = pd.DataFrame({
        "IBS_US2": s_ibs_c / max(float(s_ibs_c.std(ddof=1)), 1e-6),
        "TEMPORADA_INTL4": s_tmp_c / max(float(s_tmp_c.std(ddof=1)), 1e-6),
        "CRIPTO_COMBO": s_cr_c / max(float(s_cr_c.std(ddof=1)), 1e-6),
    }, index=mes_cr)
    return z, s_ibs_c


def main() -> int:
    from edgelab.research import holdout_ventanas as HV  # noqa: E402
    RG.exigir_contada(PREREG)
    cid = "DEFENSIVO_NO_EQUITY_20261214::holdout_A5_20261214"
    vig = HV.aperturas_vigentes("DEFENSIVO_NO_EQUITY_20261214")
    if not vig:
        registrar_apertura_segura(
            "DEFENSIVO_NO_EQUITY_20261214",
            cid,
            20080101,
            200,
            efecto_desc=0.64,
            fuente_efecto="DESC+REP Sharpe 0.64 (docs/research/ejecucion_y_tasas_20261214/RESULTADO.md)",
            sd_op=1.0,
            informativa=True,
        )
    elif vig[0].get("cid") != cid:
        raise RuntimeError(f"Apertura ajena existente: {vig}")

    cal_fomc = cargar_calendario_eventos()
    fomc_set = set(int(f) for f, flag in zip(cal_fomc["fecha"], cal_fomc["is_fomc_statement_day"]) if bool(flag))
    syms = ("6E", "6B", "GC", "SI", "HG", "CL")
    with costos.estimados_permitidos(PREREG):
        frics = {s: (costos.friccion_rt_puntos(s, "base"), costos.friccion_rt_puntos(s, "adverso")) for s in syms}

    all_ops: list[dict[str, Any]] = []
    pool_ho: list[float] = []
    series_por_act: dict[str, pd.Series] = {}
    meses_all: set[int] = set()

    for sym in syms:
        s = cargar_sesiones_nt8(sym, bloques=("HOLDOUT",))
        s = s[s["blq"] == "HOLDOUT"].copy().reset_index(drop=True)
        fe = s["fecha"].to_numpy(np.int64)
        assert all(holdout.a5_bloque(int(f)) == "HOLDOUT" for f in fe)
        emp = s["empalme"].to_numpy(bool)
        o, c1355, atr = s["o"].to_numpy(float), s["c1355"].to_numpy(float), s["atr"].to_numpy(float)
        fb, fa = frics[sym]
        ops_a = []
        ms_a = sorted({int(f // 100) for i, f in enumerate(fe) if np.isfinite(atr[i])})
        meses_all.update(ms_a)
        for d in range(len(fe)):
            f = int(fe[d])
            px = c1355[d]
            if emp[d] or not (np.isfinite(atr[d]) and atr[d] > 0.0 and np.isfinite(o[d]) and np.isfinite(px)):
                continue
            rn = (px - o[d] - fb) / atr[d]
            if f in fomc_set:
                rb = (px - o[d]) / atr[d]
                ops_a.append({"act": sym, "entrada": f, "mes": f // 100, "r_bruto": rb, "r_neto": rn, "r_adv": rb - fa / atr[d]})
            else:
                pool_ho.append(rn)
        all_ops.extend(ops_a)
        dfa = pd.DataFrame(ops_a)
        series_por_act[sym] = dfa.groupby("mes")["r_neto"].sum().reindex(ms_a).fillna(0.0) if not dfa.empty else pd.Series(0.0, index=ms_a)

    meses_sorted = sorted(meses_all)
    s_can = pd.concat([series_por_act[a].reindex(meses_sorted).fillna(0.0) for a in syms], axis=1).mean(axis=1).sort_index()
    arr = s_can.to_numpy(float)
    sh, ic90 = sharpe_ic90_bloques(arr, reps=2000, bloque=3, seed=20261214)
    p_b = bootstrap_p_mensual(arr, reps=5000, seed=20261214)
    df_ops = pd.DataFrame(all_ops)
    ep = DG.episodios(df_ops[["r_neto", "mes"]].assign(mes=df_ops["mes"].astype(str)), valor="r_neto", mes="mes")

    rng = np.random.default_rng(20261214)
    n_ops = len(df_ops)
    obs = float(df_ops["r_neto"].mean())
    pool_arr = np.asarray(pool_ho, dtype=float)
    sims = np.array([rng.choice(pool_arr, size=n_ops, replace=False).mean() for _ in range(400)])
    pm = float(sims.mean())
    p_plac = float((sims >= obs).mean())

    por_act = {}
    for a, grp in df_ops.groupby("act"):
        sa = series_por_act[a].to_numpy(float)
        sha, _ = sharpe_ic90_bloques(sa, reps=1000, bloque=3, seed=20261214)
        por_act[a] = {"n": int(len(grp)), "r_neto": round(float(grp["r_neto"].mean()), 4), "r_adv": round(float(grp["r_adv"].mean()), 4), "sh": round(float(sha), 3)}

    # Marginal sobre Núcleo 3P en los meses comunes HOLDOUT A5
    z3, s_ibs = _cargar_nucleo_3p_ho(meses_sorted)
    m_comun = z3.dropna().index.tolist()
    z3_c = z3.loc[m_comun]
    sh_3p, _ = sharpe_ic90_bloques(z3_c.mean(axis=1).to_numpy(float), reps=2000, bloque=3, seed=20261214)
    neff_3p = neff_correlacion(z3_c.corr().to_numpy())
    s_fomc_c = s_can.reindex(m_comun).fillna(0.0)
    z4 = z3_c.copy()
    z4["PRE_FOMC_NO_EQUITY_6"] = s_fomc_c / max(float(s_fomc_c.std(ddof=1)), 1e-6)
    sh_4p, _ = sharpe_ic90_bloques(z4.mean(axis=1).to_numpy(float), reps=2000, bloque=3, seed=20261214)
    neff_4p = neff_correlacion(z4.corr().to_numpy())
    corr_cola = correlacion_cola_izquierda(s_fomc_c, s_ibs.reindex(m_comun).fillna(0.0), 0.20)

    n_pos = sum(1 for v in por_act.values() if v["r_neto"] > 0)
    veredicto = "CONFIRMADO_HOLDOUT_A5" if (obs > 0 and float(df_ops["r_adv"].mean()) > 0 and p_b < 0.10 and p_plac < 0.05 and n_pos >= 4) else ("POSITIVO_INFORMATIVO" if (obs > 0 and float(df_ops["r_adv"].mean()) > 0 and p_plac < 0.10) else "REFUTADO_HOLDOUT_A5")

    res = {
        "n_ops": n_ops,
        "meses": len(arr),
        "ops_mes": round(n_ops / max(len(arr), 1), 2),
        "r_bruto": round(float(df_ops["r_bruto"].mean()), 4),
        "r_neto": round(obs, 4),
        "r_adv": round(float(df_ops["r_adv"].mean()), 4),
        "r_mes": round(float(arr.mean()), 4),
        "sharpe": round(float(sh), 3),
        "ic90": [round(float(ic90[0]), 3), round(float(ic90[1]), 3)],
        "p_boot": round(float(p_b), 4),
        "placebo_pm": round(pm, 4),
        "p_placebo": round(p_plac, 4),
        "n_activos_pos": f"{n_pos}/{len(syms)}",
        "por_activo": por_act,
        "marginal_3p": {
            "meses_comunes": len(m_comun),
            "sh_3p": round(float(sh_3p), 3),
            "sh_4p": round(float(sh_4p), 3),
            "delta_sh": round(float(sh_4p - sh_3p), 3),
            "neff_3p": round(float(neff_3p), 2),
            "neff_4p": round(float(neff_4p), 2),
            "delta_neff": round(float(neff_4p - neff_3p), 2),
            "corr_cola_ibs": round(float(corr_cola), 2),
        },
        "episodios": ep["linea"],
        "veredicto": veredicto,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df_ops.to_csv(OUT_DIR / "OPS_HOLDOUT_PREFOMC_NO_EQUITY.csv.gz", index=False, compression="gzip")
    (OUT_DIR / "RESUMEN.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [
        "# Lectura Única `HOLDOUT A5` (`A6-2`): `PRE_FOMC_NO_EQUITY_6`",
        "",
        "Estado: MEDIDO EN `HOLDOUT A5` (apertura única A6-2; `TERMINAL >= 2026-10-01` intacto sin abrir).",
        "Pre-registro: `docs/research/holdout_a6_prefomc_no_equity_20261214/PREREGISTRO.md`.",
        "",
        f"Frecuencia: {n_ops} operaciones en {len(arr)} meses `HOLDOUT A5` ({res['ops_mes']} ops/mes, {res['r_mes']:+.4f} R/mes).",
        "",
        "## Lectura en dos preguntas",
        "",
        "Lectura en dos preguntas:",
        f"- **Pregunta 1 (neto y adverso contra cero):** bruto `{res['r_bruto']:+.4f} R`, neto `{res['r_neto']:+.4f} R`, adverso `{res['r_adv']:+.4f} R`, `Sharpe = {res['sharpe']}` (`IC90 {res['ic90']}`), `p_boot = {res['p_boot']}`, positivos **`{res['n_activos_pos']}`** -> **{veredicto}**.",
        f"- **Pregunta 2 (placebo de momento B=400 y contribución marginal):** placebo `pm = {res['placebo_pm']:+.4f} R` (`p_plac = {res['p_placebo']}`). Agregado al **Núcleo 3P** en `{len(m_comun)}m`: `Sh {res['marginal_3p']['sh_3p']} -> {res['marginal_3p']['sh_4p']}` (`ΔSh = {res['marginal_3p']['delta_sh']:+.3f}`), `N_eff {res['marginal_3p']['neff_3p']} -> {res['marginal_3p']['neff_4p']}` (`ΔN_eff = {res['marginal_3p']['delta_neff']:+.2f}`), `corr_cola20% IBS = {res['marginal_3p']['corr_cola_ibs']}`.",
        "",
        "## Desglose por instrumento",
        "",
        "```json",
        json.dumps(por_act, indent=2, ensure_ascii=False),
        "```",
        "",
        "## Episodios",
        "",
        ep["linea"],
        "",
    ]
    (OUT_DIR / "RESULTADO.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
