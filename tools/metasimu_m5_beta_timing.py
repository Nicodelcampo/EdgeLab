#!/usr/bin/env python3
"""METASIMU_BETA_TIMING (M5, auditoría Claude 2026-11-28): ¿lo que elige el meta-simulador acierta el momento o sólo está expuesto?

Pre-registro: docs/research/metasimu_beta_timing_20261128/PREREGISTRO.md (3 pruebas).

Reutiliza sin cambios el catálogo (`edgelab.metasimu.generador`), el motor (`edgelab.metasimu.motor.backtest_single_series`), los
orígenes (`maquina_tiempo.ORIGENES_INT`) y la máscara A5 (`datos.mascara_dr_fechas`). Lo único nuevo es el nulo: cada posición se
desplaza circularmente 20 veces (desfase ≥ 60 barras), lo que conserva dirección, exposición, duración y rotación y destruye el momento.
  timing     = retorno real − media de los 20 desplazados
  exposición = media de los 20 desplazados

    python tools/metasimu_m5_beta_timing.py              # CME D1 + H1 (lo que hay en este entorno)
    python tools/metasimu_m5_beta_timing.py --completo   # + FX H1, 16 ETFs y las 12 multi-activo (máquina de Antigravity)

Universo de este entorno: CME D1 (ES, NQ, YM, RTY, GC) y CME H1 (ES, NQ, YM, GC). ETFs y FX H1 no están acá.
"""
from __future__ import annotations

import json, sys, time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT  # noqa: E402
from edgelab.metasimu import BARRAS_DIR, datos as DT, generador as G  # noqa: E402
from edgelab.metasimu.fechas_publicacion import habilitada  # noqa: E402
from edgelab.metasimu.maquina_tiempo import ORIGENES_INT, _add_months_int  # noqa: E402
from edgelab.metasimu import nulo_timing as NT  # noqa: E402
from edgelab.metasimu.motor import backtest_single_series, backtest_weights_matrix  # noqa: E402
from edgelab.research import m1_intradia, sqx_catalogo  # noqa: E402

PRE = "docs/research/metasimu_beta_timing_20261128/PREREGISTRO.md"
OUT = ROOT / "docs/research/metasimu_beta_timing_20261128" / ("completo" if "--completo" in sys.argv else "")
N_DESPL = NT.N_DESPL
KS = (1, 5, 10, 25)


def _barras() -> dict[str, DT.SerieActiva]:
    if "--completo" in sys.argv:
        # Universo completo de Antigravity (CME D1/H1 + FX H1 + 16 ETFs D1); requiere data/m1dk y data/macro_risk_premia.
        return DT.load_or_build_bars(use_cache=True, include_fx_h1=True)
    BARRAS_DIR.mkdir(parents=True, exist_ok=True)
    out = {}
    for sym in ("ES", "NQ", "YM", "RTY", "GC"):
        claves = [(sym, "D1")] + ([(f"{sym}_H1", "H1")] if sym in DT.CME_H1 else [])
        D = None
        for key, tf in claves:
            pq = BARRAS_DIR / f"{key}.parquet"
            if pq.exists():
                B = pd.read_parquet(pq)
            else:
                if D is None:
                    D = m1_intradia.leer_m1nt8(ROOT / f"data/m1nt8/{sym}_M1_nonadj_utc.parquet")
                    D = D[D.index < pd.Timestamp("2026-09-30 17:00:00")]
                B = sqx_catalogo.barras_desde_m1(D, tf)
                B = B[(B["fecha"] < HOLDOUT_PRIMERA_SESION_INT) & (B["fecha"] >= 20051201)].copy()
                B.to_parquet(pq)
            assert int(B["fecha"].max()) < HOLDOUT_PRIMERA_SESION_INT
            B = B.copy(); B["fric_rt_pct"] = DT._friccion_cme_pct(sym, B["c"])
            out[key] = DT.SerieActiva(key=key, symbol=sym, timeframe=tf, asset_class=DT.ASSET_CLASS[key], has_ohlc=True, df=B)
    return out


def _universo(bars, cal):
    """Estrategias de una serie (D1/H1) y, con --completo, las 12 multi-activo; cada una con su descomposición timing/exposición."""
    metas, R, TIM = [], [], []
    for key, sa in bars.items():
        df = sa.df
        specs = G._rules_h1(df) if sa.timeframe == "H1" else (G._rules_cme_d1(df) if sa.has_ohlc else G._rules_etf_d1(df))
        h1 = sa.timeframe == "H1"
        for rname, arch, dtype, hold_b, is_prior, pos in specs:
            p = pd.Series(pos, index=df.index).fillna(0.0).to_numpy(np.float64)
            tot, tim, _ = NT.descomponer(lambda q: backtest_single_series(df, pd.Series(q, index=df.index), cal, is_h1=h1)[0], p)
            metas.append(dict(strat_id=f"{rname}__{key}", rule_name=rname, archetype=arch, timeframe=sa.timeframe, asset=key,
                              direction=dtype, prior=bool(is_prior), exposicion_media=float(np.mean(np.abs(p))),
                              sesgo_largo=float(np.mean(p))))
            R.append(tot); TIM.append(tim)
    if "--completo" in sys.argv:
        for meta, C_sub, W_sub, F_sub in G._weights_cross_asset(bars, cal):
            tot, tim, _ = NT.descomponer_pesos(lambda W: backtest_weights_matrix(C_sub, W, F_sub, cal)[0], W_sub.fillna(0.0))
            metas.append(dict(strat_id=meta.strat_id, rule_name=meta.rule_name, archetype=meta.archetype, timeframe="D1",
                              asset="MULTI_ASSET", direction=meta.direction_type, prior=bool(meta.is_edgelab_prior),
                              exposicion_media=float(W_sub.abs().sum(axis=1).mean()), sesgo_largo=float(W_sub.sum(axis=1).mean())))
            R.append(tot); TIM.append(tim)
    return pd.DataFrame(metas), np.column_stack(R).astype(np.float64), np.column_stack(TIM).astype(np.float64)


def _t(v: np.ndarray) -> float:
    v = v[np.isfinite(v)]
    return float(v.mean() / v.std(ddof=1) * np.sqrt(len(v))) if len(v) > 30 and v.std(ddof=1) > 0 else np.nan


def _st_mens(s: pd.Series) -> dict:
    m = s.dropna(); n = len(m)
    if n < 6 or m.std(ddof=1) == 0:
        return dict(meses=n)
    t = float(m.mean() / (m.std(ddof=1) / np.sqrt(n)))
    from math import erf, sqrt
    return dict(meses=n, sharpe_anual=round(float(m.mean() / m.std(ddof=1) * np.sqrt(12)), 3), t=round(t, 2),
                p_una_cola=round(0.5 * (1 - erf(t / sqrt(2))), 4), pct_meses_pos=round(float((m > 0).mean()), 3))


def main() -> int:
    from registro_global import exigir_contada
    from edgelab.research.a5 import bh
    exigir_contada(PRE)
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cal = pd.bdate_range("2006-01-03", "2026-09-30")
    fechas = np.asarray(cal.strftime("%Y%m%d"), dtype=np.int64)
    dr = DT.mascara_dr_fechas(fechas)
    bars = _barras()
    cat, R, TIM = _universo(bars, cal)
    print(f"universo: {len(cat)} estrategias, {time.time() - t0:.0f}s", flush=True)

    sel_meses = {f"Top{k}": {"total": [], "timing": [], "exposicion": []} for k in KS}
    sel_meses.update({"NoValidadas_08_20": {"total": [], "timing": [], "exposicion": []},
                      "Top10_fechado": {"total": [], "timing": [], "exposicion": []}})
    por_origen = []
    for T in ORIGENES_INT:
        fin = _add_months_int(T, 24)
        is_m = dr & (fechas < T)
        oos_m = dr & (fechas >= T) & (fechas < fin)
        tis = np.array([_t(R[is_m, j]) for j in range(R.shape[1])])
        ok = np.isfinite(tis) & (np.isfinite(R[is_m]).sum(axis=0) >= 500)
        orden = [j for j in np.argsort(-np.where(ok, tis, -np.inf)) if ok[j]]
        idx_oos = cal[oos_m]
        grupos = {f"Top{k}": orden[:k] for k in KS}
        grupos["NoValidadas_08_20"] = [j for j in range(len(tis)) if ok[j] and 0.8 <= tis[j] < 2.0]
        fech = [j for j in orden if habilitada(cat.rule_name[j], T)]
        grupos["Top10_fechado"] = fech[:10]
        fila = dict(origen=T, candidatas=int(ok.sum()))
        for g, js in grupos.items():
            if not js:
                continue
            tot = pd.Series(np.nanmean(R[oos_m][:, js], axis=1), index=idx_oos)
            tim = pd.Series(np.nanmean(TIM[oos_m][:, js], axis=1), index=idx_oos)
            for nom, s in (("total", tot), ("timing", tim), ("exposicion", tot - tim)):
                sel_meses[g][nom].append(s.groupby(s.index.to_period("M")).sum())
            fila[g] = dict(n=len(js), sesgo_largo_medio=round(float(cat.sesgo_largo.iloc[js].mean()), 3),
                           total_oos=round(float(tot.sum()), 4), timing_oos=round(float(tim.sum()), 4))
        por_origen.append(fila)

    res = {"universo": dict(estrategias=len(cat), series=sorted(bars), desplazamientos=N_DESPL), "por_origen": por_origen, "carteras": {}}
    for g, d in sel_meses.items():
        res["carteras"][g] = {nom: _st_mens(pd.concat(v)) for nom, v in d.items() if v}
    pr = [res["carteras"]["Top10"]["timing"], res["carteras"]["NoValidadas_08_20"]["timing"], res["carteras"]["Top10"]["exposicion"]]
    res["BH_q010"] = dict(zip(["P1_top10_timing", "P2_novalidadas_timing", "P3_top10_exposicion"],
                              map(bool, bh([x.get("p_una_cola", 1.0) for x in pr], q=0.10))))
    res["veredicto"] = {k: ("CONFIRMA" if x.get("t", 0) >= 1.645 else ("NO_CONCLUYENTE" if x.get("t", 0) > 0 else "EN_CONTRA"))
                        for k, x in zip(["P1", "P2", "P3"], pr)}
    # Diagnóstico IS de todo el universo (DESC+REP anterior a 2026-10): ¿cuánto del retorno es exposición?
    tot_all = np.nansum(R[dr], axis=0); tim_all = np.nansum(TIM[dr], axis=0)
    res["universo_DR"] = dict(frac_estrategias_con_timing_pos=round(float((tim_all > 0).mean()), 3),
                              corr_sesgo_largo_vs_total=round(float(np.corrcoef(cat.sesgo_largo, tot_all)[0, 1]), 3),
                              corr_sesgo_largo_vs_timing=round(float(np.corrcoef(cat.sesgo_largo, tim_all)[0, 1]), 3))
    pd.DataFrame({"strat_id": cat.strat_id, "total_DR": tot_all, "timing_DR": tim_all, "sesgo_largo": cat.sesgo_largo,
                  "prior": cat.prior, "archetype": cat.archetype, "timeframe": cat.timeframe}).to_csv(OUT / "UNIVERSO_DR.csv.gz", index=False)
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("carteras", "BH_q010", "veredicto", "universo_DR")}, indent=1, default=str))
    print(f"total {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
