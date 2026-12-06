#!/usr/bin/env python3
"""METASIMU_FUTUROS_D1_CONECTADO: universo D1 puro (roll ajustado K68, 0 reglas H1) + SQX STOP D1 + AlgoCloud SCORES.

Falla en cerrado (`exigir_contada`) si el pre-registro aún no está contado en `TRIAL_REGISTRY_GLOBAL.jsonl`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import metasimu_v2_holdout as H  # noqa: E402
import motor_v3_20261130 as M3  # noqa: E402
from edgelab.metasimu import CACHE_DIR  # noqa: E402
from edgelab.metasimu.bloques_transferidos import construir_universo_futuros_d1_conectado  # noqa: E402
from edgelab.metasimu.datos_fut import CLASE, calendario, load_bars_fut  # noqa: E402
from edgelab.metasimu.datos_v2 import mascara_dr_fechas_v2, verificar_sin_holdout_v2  # noqa: E402

CAMPOS = ("r1", "r_timing", "r_expo", "p_daily", "tr")
ORIGENES = tuple(range(2010, 2026))


def construir(pre_path: str, ajuste: str = "razon", include_nulls: bool = False) -> Path:
    from registro_global import exigir_contada
    exigir_contada(ROOT / pre_path)
    bars = load_bars_fut(pre_path, ajuste=ajuste, h1=False)
    f = calendario(bars)
    dr = mascara_dr_fechas_v2(f)
    verificar_sin_holdout_v2(f, dr)
    cal = pd.to_datetime(f.astype(str), format="%Y%m%d")
    u = construir_universo_futuros_d1_conectado(bars, cal, include_nulls=include_nulls, solo_habilitados=True)
    d = CACHE_DIR / f"fut_d1_conectado_{ajuste}"
    d.mkdir(parents=True, exist_ok=True)
    u["cat"].to_parquet(d / "catalogo.parquet", index=False)
    sellado = {}
    for k in CAMPOS:
        a = np.asarray(u[k], dtype=np.float32).copy()
        a[~dr, :] = np.nan
        sellado[k] = a
    np.savez_compressed(d / "universo.npz", fechas_int=f, mask_dr=dr, **sellado)
    print("construido", d, u["cat"].shape)
    return d


def correr(pre_path: str, out_dir: Path, ajuste: str = "razon") -> dict:
    from registro_global import exigir_contada
    exigir_contada(ROOT / pre_path)
    d = CACHE_DIR / f"fut_d1_conectado_{ajuste}"
    cat = pd.read_parquet(d / "catalogo.parquet")
    z = np.load(d / "universo.npz")
    f = z["fechas_int"].astype(np.int64)
    dr = z["mask_dr"].astype(bool)
    cal = pd.to_datetime(f.astype(str), format="%Y%m%d")
    R1, RT, TR = (z[k].astype(np.float64) for k in ("r1", "r_timing", "tr"))
    clase = cat["asset_key"].map(lambda x: CLASE.get(x, "MultiAsset")).to_numpy()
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
        res[nom] = dict(
            exceso=H.stats(pd.concat(tot)),
            timing=H.stats(pd.concat(tim)),
            activos_distintos_medio=round(float(np.mean(n_act)), 1),
            clases_distintas_medio=round(float(np.mean(n_cls)), 1),
            retorno_por_origen=anual,
        )

    # Diagnóstico descriptivo por familia de regla en DESC+REP (dr)
    def _grupo_familia(rname: str) -> str:
        if rname.startswith("SQX_STOP_"):
            return "SQX_STOP_D1"
        if rname.startswith("MB_TOM_VENTANA"):
            return "MB_TOM_VENTANA"
        if rname.startswith("XSEC_AC_"):
            return "XSEC_ALGOCLOUD"
        return "D1_BASE"

    por_fam: dict[str, list[float]] = {}
    meses_dr = cal[dr].to_period("M")
    for j, rname in enumerate(cat["rule_name"].astype(str)):
        fam = _grupo_familia(rname)
        s_m = pd.Series(R1[dr, j], index=cal[dr]).groupby(meses_dr).sum().dropna()
        if len(s_m) >= 6:
            sd = float(s_m.std(ddof=1))
            sh = float(np.sqrt(12.0) * s_m.mean() / sd) if sd > 1e-12 else 0.0
            por_fam.setdefault(fam, []).append(sh)

    res["diagnostico_por_familia"] = {
        fam: {"n_reglas": len(vals), "sharpe_mediano": round(float(np.median(vals)), 3), "max_sharpe": round(float(np.max(vals)), 3)}
        for fam, vals in sorted(por_fam.items())
    }
    sel26 = M3.seleccionar_con_topes(cat, R1, TR, f, dr, 20260101, True)
    res["cartera_V3T_2026"] = cat.iloc[sel26][["strat_id", "asset_key", "archetype"]].to_dict("records")
    p = res["V3-T"]["exceso"]
    res["veredicto"] = (
        "MOTOR_D1_CONECTADO_FUNCIONA" if p["t"] >= 1.645
        else ("NO_CONCLUYENTE" if p["sh"] > 0 else "NO_FUNCIONA")
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps({
        "veredicto": res["veredicto"],
        "V3-T": res["V3-T"]["exceso"] | {"timing_sh": res["V3-T"]["timing"]["sh"], "timing_t": res["V3-T"]["timing"]["t"], "clases": res["V3-T"]["clases_distintas_medio"]},
        "V2_ref": res["V2_ref"]["exceso"] | {"timing_sh": res["V2_ref"]["timing"]["sh"], "timing_t": res["V2_ref"]["timing"]["t"], "clases": res["V2_ref"]["clases_distintas_medio"]},
        "diagnostico_por_familia": res["diagnostico_por_familia"],
    }, indent=1, ensure_ascii=False))
    return res


if __name__ == "__main__":
    accion = sys.argv[1]
    pre = sys.argv[2]
    if accion == "construir":
        construir(pre)
    elif accion == "correr":
        correr(pre, Path(sys.argv[3]))
    else:
        raise SystemExit(f"Acción desconocida: {accion}")
