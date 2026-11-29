"""Correlaciones mensuales entre las patas de las vías de rentabilidad (sólo días DESC+REP de A5; nada del HOLDOUT, EMBARGO ni TERMINAL).

Mide las correlaciones que `docs/research/vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json` tenía como supuestos (motor V2 contra Carril 2,
Macro RP y MVC1; CM4 contra Carril 2) y repite las ya medidas para verificar. Descriptivo: no suma pruebas.

La serie del motor (generador fechado simétrico + P1 Top-10 por t + regenerar cada 12 meses, 16 orígenes 2010..2025) se reconstruye
con las mismas funciones de `edgelab/metasimu` que usó `tools/auditoria_y_metasimu_v2_unificado_20261128.py::run_v2_unificado`
(cuyo `_select_proto` es una clausura y no se puede importar); antes de usarla se exige reproducir su Sharpe publicado (0,85 total,
0,59 timing, en `V2_RESULTADOS_UNIFICADOS.json`).

Uso: python tools/correlaciones_vias_20261129.py [--write]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.metasimu import CACHE_DIR  # noqa: E402
from edgelab.metasimu.fechas_publicacion import habilitada  # noqa: E402
from edgelab.metasimu.maquina_tiempo import _add_months_int, compute_col_stats  # noqa: E402

OUT = ROOT / "docs/research/vias_rentabilidad_20261129"
R = ROOT / "docs/research"
ORIGENES_V2_16 = tuple(y * 10000 + 101 for y in range(2010, 2026))
V2_PUBLICADO = R / "metasimu_v2_20261128/V2_RESULTADOS_UNIFICADOS.json"


def dia_limpio(d) -> bool:
    """Un día entra sólo si es DESC o REP (ni HOLDOUT, ni EMBARGO, ni TERMINAL)."""
    return a5_bloque(int(pd.Timestamp(d).strftime("%Y%m%d"))) in ("DESC", "REP")


def mensual(s: pd.Series) -> pd.Series:
    """Suma mensual sobre días DESC/REP solamente (la misma agregación que `_stats_4cols` del V2)."""
    s = s.dropna()
    s.index = pd.to_datetime(s.index)
    s = s[[dia_limpio(d) for d in s.index]]
    return s.groupby(s.index.to_period("M")).sum()


def serie_motor() -> dict[str, pd.Series]:
    cat = pd.read_parquet(CACHE_DIR / "catalogo_v2.parquet")
    z = np.load(CACHE_DIR / "universo_v2.npz")
    f = z["fechas_int"].astype(np.int64)
    dr = z["mask_dr"].astype(bool)
    R1, RT, TR = (z[k].astype(np.float64) for k in ("r1", "r_timing", "tr"))
    cal = pd.to_datetime(f.astype(str), format="%Y%m%d")
    nk, sym = cat["null_kind"].to_numpy(), cat["is_prior_sym"].to_numpy()
    tot, tim = [], []
    for org in ORIGENES_V2_16:
        gm = (nk == "REAL") & sym & np.asarray([habilitada(rn, org) for rn in cat["rule_name"]], dtype=bool)
        is_exp = (f < org) & dr
        st = compute_col_stats(R1, TR, is_exp, f, min_days=160)
        cands = np.flatnonzero(gm & st["ok"].to_numpy())
        sel = cands[np.argsort(-st["t"].to_numpy()[cands])][:10]
        w = np.ones(len(sel)) / len(sel)
        oos = (f >= org) & (f < min(_add_months_int(org, 12), 20261001)) & dr
        for M, acc in ((R1, tot), (RT, tim)):
            acc.append(pd.Series(np.nan_to_num(M[np.ix_(oos, sel)], nan=0.0) @ w, index=cal[oos]))
    return {"MOTOR_V2": pd.concat(tot), "MOTOR_V2_TIMING": pd.concat(tim)}


def sharpe_mensual(m: pd.Series) -> float:
    return float(math.sqrt(12) * m.mean() / m.std(ddof=1))


def _csv(ruta: Path, col: str, fecha: str | None = None) -> pd.Series:
    d = pd.read_csv(ruta)
    d = d.set_index(fecha or d.columns[0])
    return d[col].astype(float)


def series() -> dict[str, pd.Series]:
    s = serie_motor()
    s["CARRIL2"] = _csv(R / "supercartera_v3_20261127/SERIES_CLEAN63M_06_26_DR.csv.gz", "Carril2_Sell16")
    s["MACRO_RP"] = _csv(R / "supercartera_v3_20261127/SERIES_CLEAN63M_06_26_DR.csv.gz", "Macro_RP_Canasta")
    s["MVC1"] = _csv(R / "macro_cta_vrp_20261127/SERIES_DESC_REP.csv.gz", "MVC1_CTA_NonEq_MultiHorizon")
    s["CM4"] = _csv(R / "cripto_microestructura_20261128/SERIES_DESC_REP.csv.gz", "CM4_Flow_Efficiency_14d", "dt")
    s["OFI"] = _csv(R / "cripto_ofi_20261127/SERIES_CRIPTO_OFI_DR.csv.gz", "OFI_Canasta_InvVol", "dt")
    s["CRIPTO_V3"] = _csv(R / "supercartera_v3_20261127/SERIES_SUPERCARTERA_V3_DR.csv.gz", "Cripto_v3_Canasta")
    s["NQ_TRZV"] = _csv(R / "supercartera_v3_20261127/SERIES_SUPERCARTERA_V3_DR.csv.gz", "CME_TRZV")
    return {k: mensual(v) for k, v in s.items()}


def corr_ic(a: pd.Series, b: pd.Series) -> dict:
    j = pd.concat([a, b], axis=1, join="inner").dropna()
    j = j[(j.iloc[:, 0] != 0) | (j.iloc[:, 1] != 0)]
    n = len(j)
    if n < 12:
        return dict(n=n, r=None)
    r = float(j.iloc[:, 0].corr(j.iloc[:, 1]))
    zf, se = math.atanh(max(min(r, 0.999), -0.999)), 1 / math.sqrt(n - 3)
    return dict(n=n, r=round(r, 3), ic90=[round(math.tanh(zf - 1.645 * se), 3), round(math.tanh(zf + 1.645 * se), 3)],
                desde=str(j.index.min()), hasta=str(j.index.max()))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    S = series()
    pub = json.loads(V2_PUBLICADO.read_text(encoding="utf-8"))["protocolos_16orig_12m"]["GEN_FECHADO_SIMETRICO"]["P1_Naive_Top10"]
    cal = dict(total=(sharpe_mensual(S["MOTOR_V2"]), pub["total"]["sh"]), timing=(sharpe_mensual(S["MOTOR_V2_TIMING"]), pub["timing"]["sh"]))
    print("Calibración del motor (reconstruido, publicado):", {k: (round(x, 3), y) for k, (x, y) in cal.items()})
    for k, (x, y) in cal.items():
        assert abs(x - y) < 0.02, f"la serie del motor no reproduce el V2 publicado ({k}: {x:.3f} contra {y})"
    ids = list(S)
    pares = {f"{x}|{y}": corr_ic(S[x], S[y]) for i, x in enumerate(ids) for y in ids[i + 1:]}
    for k, v in pares.items():
        print(f"{k:28s} n={v['n']:4d} r={v['r']} IC90={v.get('ic90')}")
    if a.write:
        (OUT / "CORRELACIONES.json").write_text(json.dumps(dict(calibracion_motor={k: dict(reconstruido=round(x, 4), publicado=y)
                                                                                   for k, (x, y) in cal.items()},
                                                                pares=pares, meses={k: len(v) for k, v in S.items()}),
                                                           indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
