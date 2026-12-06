#!/usr/bin/env python3
"""MINI_BUILDER_STOP_V4: fábrica de órdenes STOP intrabarra SQX/AlgoCloud bajo el validador de procesos (sólo DESC A5).

Falla en cerrado (`exigir_contada`) si el pre-registro no está contado en `TRIAL_REGISTRY_GLOBAL.jsonl`.
No lee REP, HOLDOUT A5 ni TERMINAL.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from edgelab import costos  # noqa: E402
from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque  # noqa: E402
from edgelab.metasimu.roll_nt8 import ajustar, detectar_rolls  # noqa: E402
from edgelab.research import m1_intradia, sqx_catalogo  # noqa: E402
from tools import proceso_generador  # noqa: E402
from tools.kaggle_mini_builder import bloques_stop  # noqa: E402
from tools.kaggle_mini_builder.bloques_base import REGISTRO_CONTEXTOS, DatosMercado  # noqa: E402
from tools.kaggle_mini_builder.compositor import _tag_params  # noqa: E402

INSTS = ("ES", "NQ", "YM", "RTY", "GC", "6E")
DESDE_FECHA, HASTA_FECHA = 20080102, 20250731
SEMILLAS = 20


def _cargar_h1_desc(inst: str, ajustar_roll: bool) -> DatosMercado:
    D = m1_intradia.leer_m1nt8(ROOT / "data/m1nt8" / f"{inst}_M1_nonadj_utc.parquet")
    D = D[D.index < pd.Timestamp("2026-09-30 17:00:00")]
    A = ajustar(D, detectar_rolls(D, inst), modo="razon") if ajustar_roll else D
    B = sqx_catalogo.barras_desde_m1(A, "H1")
    fechas = B["fecha"].to_numpy(np.int64)
    assert int(fechas.max()) < HOLDOUT_PRIMERA_SESION_INT
    en_ventana = (fechas >= DESDE_FECHA) & (fechas <= HASTA_FECHA)
    bloques = np.array([a5_bloque(int(f)) for f in fechas], dtype=object)
    B_desc = B[en_ventana & (bloques == "DESC")].copy()
    assert len(B_desc) > 0, f"Sin barras DESC para {inst}"
    return DatosMercado(
        timestamps=pd.DatetimeIndex(B_desc.index),
        open=B_desc["o"].to_numpy(np.float64),
        high=B_desc["h"].to_numpy(np.float64),
        low=B_desc["l"].to_numpy(np.float64),
        close=B_desc["c"].to_numpy(np.float64),
        volume=B_desc["v"].to_numpy(np.float64),
    )


def _generar_candidatas_variante(
    datos: DatosMercado,
    friccion: float,
    sin_overnight: bool,
    sl_atr: float,
    tp_atr: float,
    max_barras: int,
    ctx_specs: list[tuple[str, dict[str, Any], tuple[int, ...]]],
) -> list[dict[str, Any]]:
    niveles = [
        ("STOP_BREAKOUT_HL", {"lookback": 12}),
        ("STOP_HIGH_LOW_ATR", {"atr_w": 14, "k_atr": 0.25}),
        ("STOP_BB_BAND", {"ventana": 20, "k_std": 2.0}),
        ("STOP_KC_CHANNEL", {"ventana": 20, "k_atr": 1.5}),
    ]
    sal_params = {"sl_atr": sl_atr, "tp_atr": tp_atr, "trail_atr": 0.0, "max_barras": max_barras}
    sal_tag = f"SAL_SL_TP_ATR_DIR{_tag_params(sal_params)}"
    hueco_mask = bloques_stop.cortar_huecos_stop(datos.timestamps, max_barras)
    atr = datos.atr(20)

    cands: list[dict[str, Any]] = []
    for cid, cparams, lados in ctx_specs:
        ctag = f"{cid}{_tag_params(cparams)}"
        cmask = np.asarray(REGISTRO_CONTEXTOS[cid](datos, cparams), dtype=bool) & (~hueco_mask)
        for nid, nparams in niveles:
            ntag = f"{nid}{_tag_params(nparams)}"
            up, lo = bloques_stop.REGISTRO_NIVELES_STOP[nid](datos, nparams)
            for lado in lados:
                lado_str = "LONG" if lado > 0 else "SHORT"
                sig_col = np.where(cmask, lado, 0).astype(np.int8)
                niv_arr = np.asarray(up if lado > 0 else lo, dtype=np.float64)
                # Pre-filtro K34/F-STOP-GRANDE por fricción mediana en barras activas
                act_atr = atr[cmask & np.isfinite(atr) & (atr > 0.0)]
                if len(act_atr) == 0:
                    continue
                fric_r_med = float(np.median(friccion / np.maximum(sl_atr * act_atr, 1e-9)))
                if fric_r_med > 0.08:
                    continue
                cands.append({
                    "firma": f"{ctag}|{ntag}_{lado_str}|{sal_tag}",
                    "contexto_tag": ctag,
                    "nivel_tag": ntag,
                    "nivel_params": nparams,
                    "salida_tag": sal_tag,
                    "salida_params": sal_params,
                    "lado": lado,
                    "friccion_r_mediana": fric_r_med,
                    "sin_overnight": sin_overnight,
                    "expiracion_barras": 1,
                    "sig_col": sig_col,
                    "niv_arr": niv_arr,
                })
    return cands


def _bh_q(pvals: list[float]) -> list[float]:
    m = len(pvals)
    orden = sorted(range(m), key=lambda i: pvals[i])
    qs = [1.0] * m
    acum = 1.0
    for r in range(m - 1, -1, -1):
        idx = orden[r]
        acum = min(acum, (m * pvals[idx]) / float(r + 1))
        qs[idx] = acum
    return qs


def correr(pre_path: str, out_dir: Path) -> dict[str, Any]:
    from registro_global import exigir_contada
    exigir_contada(ROOT / pre_path)
    out_dir.mkdir(parents=True, exist_ok=True)

    fric_inst = {s: float(costos.friccion_rt_puntos(s, "base")) for s in INSTS}
    datos_prop = {s: _cargar_h1_desc(s, ajustar_roll=False) for s in INSTS}
    datos_swing = {s: _cargar_h1_desc(s, ajustar_roll=True) for s in INSTS}

    variantes = {
        "P1_V4_PROP": dict(
            datos=datos_prop,
            sin_overnight=True,
            sl_atr=2.0,
            tp_atr=4.0,
            max_barras=16,
            ctx_specs=[
                ("CTX_SIN_FILTRO_BASE", {}, (1, -1)),
                ("CTX_ATR_EXPANDING", {"atr_corto": 5, "atr_largo": 20, "umbral": 1.05}, (1, -1)),
                ("CTX_VENTANA_SESION_INST", {"ventana": "ny_open"}, (1, -1)),
                ("CTX_MACD_DIR_LONG", {"fast": 12, "slow": 26, "signal": 9}, (1,)),
                ("CTX_MACD_DIR_SHORT", {"fast": 12, "slow": 26, "signal": 9}, (-1,)),
            ],
        ),
        "P2_V4_SWING": dict(
            datos=datos_swing,
            sin_overnight=False,
            sl_atr=2.0,
            tp_atr=4.0,
            max_barras=24,
            ctx_specs=[
                ("CTX_SIN_FILTRO_BASE", {}, (1, -1)),
                ("CTX_ATR_EXPANDING", {"atr_corto": 5, "atr_largo": 20, "umbral": 1.05}, (1, -1)),
                ("CTX_COMP_ATR_BAJA", {"atr_corto": 5, "atr_largo": 50, "umbral": 0.85}, (1, -1)),
                ("CTX_MACD_DIR_LONG", {"fast": 12, "slow": 26, "signal": 9}, (1,)),
                ("CTX_MACD_DIR_SHORT", {"fast": 12, "slow": 26, "signal": 9}, (-1,)),
            ],
        ),
    }

    res_vars: dict[str, Any] = {}
    pvals: list[float] = []
    nombres = list(variantes.keys())

    for nom in nombres:
        cfg = variantes[nom]
        tmp_csv = out_dir / f"_tmp_ops_{nom}.csv.gz"
        if tmp_csv.exists():
            n_cands = -1
        else:
            ops_partes = []
            n_cands = 0
            for s in INSTS:
                d_s = cfg["datos"][s]
                cands = _generar_candidatas_variante(
                    d_s, fric_inst[s], cfg["sin_overnight"], cfg["sl_atr"], cfg["tp_atr"], cfg["max_barras"], cfg["ctx_specs"],
                )
                n_cands += len(cands)
                df_ops = proceso_generador.ops_de_mini_builder_stop(
                    {s: d_s}, cands, {s: fric_inst[s]}, semillas=SEMILLAS, sin_overnight=cfg["sin_overnight"], bloque="DESC",
                )
                if not df_ops.empty:
                    ops_partes.append(df_ops)
            ops_all = pd.concat(ops_partes, ignore_index=True)
            ops_all.to_csv(tmp_csv, index=False)
        val = proceso_generador.validar(tmp_csv, k=10, corr=0.5, edge=0.07)
        tmp_csv.unlink(missing_ok=True)
        if n_cands < 0:
            n_cands = int(val.get("universo", {}).get("estrategias", 0))

        sh_real = float(val["exceso"]["sh"])
        pl_dict = (val.get("placebo") or {}).get("sh_por_semilla") or {}
        pl_shs = [float(x) for x in pl_dict.values()]
        p_val = (1.0 + sum(1 for x in pl_shs if x >= sh_real)) / float(1 + len(pl_shs)) if pl_shs else 1.0
        pvals.append(p_val)
        res_vars[nom] = {"n_candidatas_inst": n_cands, "p_valor": round(p_val, 4), "validador": val}
        print(
            nom,
            "Sharpe:", sh_real,
            "t:", val["exceso"]["t"],
            "compuerta:", val["compuerta_lanzamiento"],
            "ops/mes sel:", val["universo"]["ops_mes_seleccion_ultima"],
            "p:", round(p_val, 4),
            flush=True,
        )

    qs = _bh_q(pvals)
    for nom, q in zip(nombres, qs):
        res_vars[nom]["q_bh"] = round(float(q), 4)
        res_vars[nom]["pasa_bh"] = bool(q <= 0.10)

    out = {"variantes": res_vars}
    (out_dir / "RESULTADO.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return out


if __name__ == "__main__":
    correr(sys.argv[1], Path(sys.argv[2]))
