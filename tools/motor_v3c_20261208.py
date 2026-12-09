"""MOTOR_V3C (EF2, sólo DESC+REP): el motor V3-T con los errores ya reconocidos corregidos y leído en dos preguntas (LECTURA-A1).

Pre-registro: docs/research/motor_v3c_20261208/PREREGISTRO.md. Reutiliza el caché sellado de V2 y el selector de motor_v3_20261130.
Correcciones (decididas por integridad, no por resultado):
- K68: las series CME D1 del caché salen de M1 NT8 SIN ajustar el roll (datos_v2.load_or_build_bars_v2) → fuera ES, NQ, YM, RTY, EMD, GC.
- H1: las series H1 (CME H1 sin ajustar, Dukascopy H1 incluido DAX sin costo canónico) → fuera (en futuros ajustados, METASIMU_FUTUROS,
  quitar H1 subió el motor de 0,15 a 0,39).
Pregunta 2: placebos hermanos del generador (NULO_SIM = dirección al azar en las mismas ventanas; NULO_DIR = mismo lado, momento al azar)
de las mismas piezas elegidas, y selección al azar del mismo pozo con los mismos topes (¿el selector agrega?).

Uso: python tools/motor_v3c_20261208.py            (DESC+REP)
     python tools/motor_v3c_20261208.py holdout    (relectura del HOLDOUT A5 por HOLDOUT-A6, ADENDA_HOLDOUT_A6.md; registra antes de leer)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    sys.path.insert(0, str(p))

import metasimu_v2_holdout as H  # noqa: E402
import motor_v3_20261130 as M3  # noqa: E402
from edgelab.metasimu.fechas_publicacion import habilitada  # noqa: E402
from edgelab.metasimu.maquina_tiempo import compute_col_stats  # noqa: E402
from edgelab.research import lectura_dos_preguntas as L2  # noqa: E402

OUT = ROOT / "docs/research/motor_v3c_20261208"
CME_SIN_AJUSTE = ("ES", "NQ", "YM", "RTY", "EMD", "GC")
N_AZAR = 200
SEMILLA = 20261208


def excluidas_v3c(cat: pd.DataFrame) -> np.ndarray:
    """Columnas que la corrección saca del pozo: H1 y CME D1 sin ajuste de roll (K68)."""
    return (cat["timeframe"].to_numpy() == "H1") | cat["asset_key"].isin(CME_SIN_AJUSTE).to_numpy()


def pozo(cat, M, TR, f, dr, org, excluir):
    gm = ((cat["null_kind"].to_numpy() == "REAL") & cat["is_prior_sym"].to_numpy() & ~excluir
          & np.asarray([habilitada(rn, org) for rn in cat["rule_name"]], dtype=bool))
    st = compute_col_stats(M, TR, (f < org) & dr, f, min_days=160)
    c = np.flatnonzero(gm & st["ok"].to_numpy())
    return c[np.argsort(-st["t"].to_numpy()[c])]


def con_topes(cat, orden):
    sel, pa, pr = [], {}, {}
    act, arq = cat["asset_key"].to_numpy(), cat["archetype"].to_numpy()
    for j in orden:
        if pa.get(act[j], 0) >= M3.TOPE_ACTIVO or pr.get(arq[j], 0) >= M3.TOPE_ARQ:
            continue
        sel.append(j); pa[act[j]] = pa.get(act[j], 0) + 1; pr[arq[j]] = pr.get(arq[j], 0) + 1
        if len(sel) == M3.K:
            break
    return np.asarray(sel, dtype=np.int64)


def hermanos(cat, sel, kind):
    idx = {(p, k): i for i, (p, k) in enumerate(zip(cat["parent_id"], cat["null_kind"])) if k != "REAL"}
    return np.asarray([idx.get((cat["strat_id"].iat[j], kind), -1) for j in sel], dtype=np.int64)


def p_pareado(a: pd.Series, b: pd.Series) -> float:
    d = (a - b).dropna()
    t = d.mean() / (d.std(ddof=1) / math.sqrt(len(d)))
    return round(1 - 0.5 * (1 + math.erf(t / math.sqrt(2))), 4)


def main():
    from registro_global import exigir_contada
    exigir_contada(OUT / "PREREGISTRO.md")
    cat, z, f, dr, cal = H._cache()
    R1, RT, TR, P = (z[k].astype(np.float64) for k in ("r1", "r_timing", "tr", "p_daily"))
    rf = H.rf_diaria(f)[:, None] * H.cobra_rf(cat)[None, :]
    RX = np.where(dr[:, None], R1 - np.nan_to_num(P) * rf, np.nan)
    rng = np.random.default_rng(SEMILLA)
    excl = {"V3-T": np.zeros(len(cat), bool), "V3-C": excluidas_v3c(cat)}
    series = {k: [] for k in ("V3-T", "V3-C", "V3-C_timing", "NULO_SIM", "NULO_DIR")}
    azar = [[] for _ in range(N_AZAR)]
    carteras, n_act = {}, []
    for y in M3.ORIGENES:
        org = y * 10000 + 101
        filas = (f // 10000 == y) & dr
        for nom, ex in excl.items():
            orden = pozo(cat, R1, TR, f, dr, org, ex)
            sel = con_topes(cat, orden)
            series[nom].append(H.serie(RX, f, cal, filas, sel))
            if nom == "V3-C":
                series["V3-C_timing"].append(H.serie(RT, f, cal, filas, sel))
                for kind in ("NULO_SIM", "NULO_DIR"):
                    hs = hermanos(cat, sel, kind)
                    series[kind].append(H.serie(RX, f, cal, filas, hs[hs >= 0]))
                n_act.append(len(set(cat["asset_key"].to_numpy()[sel])))
                for i in range(N_AZAR):
                    azar[i].append(H.serie(RX, f, cal, filas, con_topes(cat, rng.permutation(orden))))
                carteras[y] = cat.iloc[sel][["rule_name", "asset_key"]].astype(str).agg("@".join, axis=1).tolist()
    S = {k: pd.concat(v) for k, v in series.items()}
    sh_azar = np.asarray([L2.sharpe_anual(pd.concat(a)) for a in azar])
    res = {k: H.stats(v) for k, v in S.items()}
    sh_c = L2.sharpe_anual(S["V3-C"])
    gana = L2.leer_familia({"V3-C": S["V3-C"]}, no_usados_para_elegir=False)["V3-C"]
    p_dir, p_mom = p_pareado(S["V3-C"], S["NULO_SIM"]), p_pareado(S["V3-C"], S["NULO_DIR"])
    fuente = "ACIERTO" if p_mom <= L2.Q_FUENTE else ("LADO" if p_dir <= L2.Q_FUENTE else "EXPOSICION")
    q2 = dict(p_direccion_pareado=p_dir, p_momento_pareado=p_mom, fuente=fuente,
              seleccion_al_azar=dict(media=round(float(sh_azar.mean()), 3), p95=round(float(np.percentile(sh_azar, 95)), 3),
                                     p=round((1 + int((sh_azar >= sh_c).sum())) / (N_AZAR + 1), 4)))
    res.update(pregunta_1=gana, pregunta_2=q2,
               decision=L2.decidir(gana, dict(fuente=fuente), prior_economico=True),
               regla_operativa=dict(adopta="V3-C", motivo="corrección de integridad (K68 y H1 sin costo/ajuste): se adopta sea cual sea el "
                                    "resultado; el número decide sólo si el forward la sigue con o sin cambio de tamaño"),
               activos_distintos_medio=round(float(np.mean(n_act)), 1), cartera_V3C_2025=carteras[2025],
               excluidas=int(excl["V3-C"][cat["null_kind"].to_numpy() == "REAL"].sum()))
    sel26 = con_topes(cat, pozo(cat, R1, TR, f, dr, 20260101, excl["V3-C"]))
    res["cartera_vigente_V3C_2026"] = cat.iloc[sel26][["strat_id", "rule_name", "asset_key", "archetype"]].to_dict("records")
    meses = pd.DataFrame({k: v for k, v in S.items()})
    meses.index = meses.index.astype(str)
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    meses.to_csv(OUT / "SERIES_MENSUALES.csv")
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))


CID_HO = "motor_v3c_holdout_a6_20261209"


def holdout() -> dict:
    """Relectura informativa (A6-1 por K70 + A6-2) del HOLDOUT A5 con la regla congelada de V3-C."""
    from edgelab.research import holdout_ventanas as HV
    from edgelab.metasimu.datos_v2 import load_or_build_bars_v2
    from edgelab.metasimu.generador_v2 import generate_universe_v2
    cat, z, f, dr, cal = H._cache()
    R1s, TR, P = (z[k].astype(np.float64) for k in ("r1", "tr", "p_daily"))
    m = pd.read_csv(OUT / "SERIES_MENSUALES.csv", index_col=0)["V3-C"]
    n = len(H.meses_holdout())
    plan = HV.plan_potencia("fijo", float(m.mean()), float(m.std(ddof=1)), n=n, alfa=HV.alfa_a6(2),
                            fuente_efecto="V3-C DESC+REP, efecto completo (ADENDA_HOLDOUT_A6.md)")
    HV.registrar_apertura_a6("MOTOR_V3C", CID_HO, 20100101, n, plan=plan, ancestros=("MOTOR_V3", "META_SIMULADOR_EDGELAB_V2"),
                             motivo_k="K70", informativa=True)                                   # ANTES de calcular
    uni = generate_universe_v2(load_or_build_bars_v2(use_cache=True), cal, include_nulls=False, save_h1_pos_dir="NONE",
                               compute_timing_100=True)
    idx = {s: i for i, s in enumerate(uni["cat"]["strat_id"])}
    reales = np.flatnonzero(cat["null_kind"].to_numpy() == "REAL")
    R1, RT = np.full_like(R1s, np.nan), np.full_like(R1s, np.nan)
    for j in reales:
        if cat["strat_id"].iloc[j] in idx:
            i = idx[cat["strat_id"].iloc[j]]
            R1[:, j], RT[:, j] = uni["r1"][:, i], uni["r_timing"][:, i]
    ok = ~excluidas_v3c(cat)[reales]
    dif = float(np.nanmax(np.abs(np.nan_to_num(R1[dr][:, reales[ok]]) - np.nan_to_num(R1s[dr][:, reales[ok]]))))
    if dif > 1e-5:
        raise SystemExit(f"paridad DESC+REP del universo regenerado contra el caché: {dif:.2e} > 1e-5; no se interpreta")
    rf = H.rf_diaria(f)[:, None] * H.cobra_rf(cat)[None, :]
    RXh = R1 - np.nan_to_num(P) * rf
    from edgelab.holdout import a5_bloque
    blq = np.asarray([a5_bloque(int(x)) for x in f])
    excl = excluidas_v3c(cat)
    rng = np.random.default_rng(SEMILLA)
    tot, tim, azar = [], [], [[] for _ in range(N_AZAR)]
    for y in range(2010, 2027):
        org = y * 10000 + 101
        filas = (f // 10000 == y) & (f < 20261001) & (blq == "HOLDOUT")
        if not filas.any():
            continue
        orden = pozo(cat, R1s, TR, f, dr, org, excl)
        sel = con_topes(cat, orden)
        tot.append(H.serie(RXh, f, cal, filas, sel)); tim.append(H.serie(RT, f, cal, filas, sel))
        for i in range(N_AZAR):
            azar[i].append(H.serie(RXh, f, cal, filas, con_topes(cat, rng.permutation(orden))))
    S, T = pd.concat(tot), pd.concat(tim)
    sh_az = np.asarray([L2.sharpe_anual(pd.concat(a)) for a in azar])
    gana = L2.leer_familia({"V3-C_HOLDOUT": S}, no_usados_para_elegir=True, q=HV.alfa_a6(2))["V3-C_HOLDOUT"]
    sh = L2.sharpe_anual(S)
    res = dict(cid=CID_HO, paridad_dr=dif, plan=plan, holdout=H.stats(S), timing=H.stats(T), pregunta_1=gana,
               pregunta_2=dict(azar_media=round(float(sh_az.mean()), 3), p_azar=round((1 + int((sh_az >= sh).sum())) / (N_AZAR + 1), 4)),
               meses=[str(p) for p in S.index], serie=[round(float(x), 6) for x in S.to_numpy()],
               uso="sólo posterior del libro (A6-2), relectura 2 (h + 0,15)")
    (OUT / "RESULTADO_HOLDOUT_A6.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k not in ("serie", "meses")}, indent=1, ensure_ascii=False, default=str))
    return res


if __name__ == "__main__":
    holdout() if sys.argv[1:] == ["holdout"] else main()
# K68: excluye — el motor V3-C saca las series CME sin ajuste del pozo (K70)
