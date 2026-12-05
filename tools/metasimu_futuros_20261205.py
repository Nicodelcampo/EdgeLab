#!/usr/bin/env python3
"""METASIMU_FUTUROS: el motor del MetaSimu (V2_ref y V3-T) sobre 14 futuros CME ajustados por roll, sin ETF (pre-registro
docs/research/metasimu_futuros_20261205/PREREGISTRO.md).

Reutiliza el generador fechado (`generador_v2.generate_universe_v2`, sin pesos cruzados de ETF), el selector con topes
(`motor_v3_20261130.seleccionar_con_topes`) y las estadísticas mensuales (`metasimu_v2_holdout.serie/stats`). El lector nuevo es
`edgelab/metasimu/datos_fut.py` (M1 de NT8 → D1 de sesión y H1, ajuste de roll K68, costo canónico sobre el precio real).

  python tools/metasimu_futuros_20261205.py construir razon     # universo ajustado → data/metasimu_cache/fut_razon/
  python tools/metasimu_futuros_20261205.py construir ninguno   # sensibilidad K68: mismo universo sin ajustar el roll
  python tools/metasimu_futuros_20261205.py correr              # V2_ref y V3-T por origen 2010–2025 en DESC+REP → RESULTADO.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    sys.path.insert(0, str(p))

import metasimu_v2_holdout as H  # noqa: E402
import motor_v3_20261130 as M3  # noqa: E402
from edgelab.metasimu import CACHE_DIR  # noqa: E402
from edgelab.metasimu.datos_fut import CLASE, calendario, load_bars_fut  # noqa: E402
from edgelab.metasimu.datos_v2 import mascara_dr_fechas_v2, verificar_sin_holdout_v2  # noqa: E402

OUT = ROOT / "docs/research/metasimu_futuros_20261205"
PRE = "docs/research/metasimu_futuros_20261205/PREREGISTRO.md"
ORIGENES = tuple(range(2010, 2026))
CAMPOS = ("r1", "r_timing", "r_expo", "p_daily", "tr")


def _dir(ajuste: str) -> Path:
    return CACHE_DIR / f"fut_{ajuste}"


def construir(ajuste: str) -> None:
    from registro_global import exigir_contada
    from edgelab.metasimu.generador_v2 import generate_universe_v2
    exigir_contada(ROOT / PRE)
    bars = load_bars_fut(PRE, ajuste=ajuste)
    f = calendario(bars)
    dr = mascara_dr_fechas_v2(f)
    verificar_sin_holdout_v2(f, dr)
    cal = pd.to_datetime(f.astype(str), format="%Y%m%d")
    u = generate_universe_v2(bars, cal, include_nulls=False, save_h1_pos_dir="NONE", compute_timing_100=True, cross_asset=False)
    d = _dir(ajuste)
    d.mkdir(parents=True, exist_ok=True)
    u["cat"].to_parquet(d / "catalogo.parquet", index=False)
    sellado = {}
    for k in CAMPOS:
        a = np.asarray(u[k], dtype=np.float32).copy()
        a[~dr, :] = np.nan
        sellado[k] = a
    np.savez_compressed(d / "universo.npz", fechas_int=f, mask_dr=dr, **sellado)
    print(ajuste, u["cat"].shape, "estrategias; días DR", int(dr.sum()), "de", len(f))


def _cargar(ajuste: str):
    d = _dir(ajuste)
    cat = pd.read_parquet(d / "catalogo.parquet")
    z = np.load(d / "universo.npz")
    f = z["fechas_int"].astype(np.int64)
    return cat, z, f, z["mask_dr"].astype(bool), pd.to_datetime(f.astype(str), format="%Y%m%d")


def evaluar(ajuste: str) -> dict:
    cat, z, f, dr, cal = _cargar(ajuste)
    R1, RT, TR = (z[k].astype(np.float64) for k in ("r1", "r_timing", "tr"))
    clase = cat["asset_key"].str.replace("_H1", "", regex=False).map(CLASE).to_numpy()
    res = {}
    for nom, topes in (("V2_ref", False), ("V3-T", True)):
        tot, tim, n_act, n_cls, anual = [], [], [], [], {}
        for y in ORIGENES:
            sel = M3.seleccionar_con_topes(cat, R1, TR, f, dr, y * 10000 + 101, topes)
            filas = (f // 10000 == y) & dr
            if not filas.any() or not len(sel):
                continue
            s = H.serie(R1, f, cal, filas, sel)
            tot.append(s)
            tim.append(H.serie(RT, f, cal, filas, sel))
            anual[y] = round(float(s.sum()), 4)
            n_act.append(len(set(cat["asset_key"].to_numpy()[sel])))
            n_cls.append(len(set(clase[sel])))
        res[nom] = dict(exceso=H.stats(pd.concat(tot)), timing=H.stats(pd.concat(tim)),
                        activos_distintos_medio=round(float(np.mean(n_act)), 1),
                        clases_distintas_medio=round(float(np.mean(n_cls)), 1), retorno_por_origen=anual)
    sel26 = M3.seleccionar_con_topes(cat, R1, TR, f, dr, 20260101, True)
    res["cartera_V3T_2026"] = cat.iloc[sel26][["strat_id", "asset_key", "archetype"]].to_dict("records")
    return res


def correr() -> None:
    from registro_global import exigir_contada
    exigir_contada(ROOT / PRE)
    res = {"primario": evaluar("razon"), "sensibilidad_K68_sin_ajustar": evaluar("ninguno")}
    p = res["primario"]["V3-T"]["exceso"]
    res["veredicto"] = ("MOTOR_FUNCIONA_EN_FUTUROS" if p["t"] >= 1.645 else
                        "NO_CONCLUYENTE" if p["sh"] > 0 else "NO_FUNCIONA_EN_FUTUROS")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps({k: (v if k == "veredicto" else {n: v[n]["exceso"] | {"timing_t": v[n]["timing"]["t"],
                      "clases": v[n]["clases_distintas_medio"]} for n in ("V2_ref", "V3-T")}) for k, v in res.items()},
                     indent=1, ensure_ascii=False))


if __name__ == "__main__":
    accion = sys.argv[1]
    construir(sys.argv[2]) if accion == "construir" else correr()
