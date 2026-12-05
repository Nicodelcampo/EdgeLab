#!/usr/bin/env python3
"""CLI del Validador Histórico de Procesos (`edgelab/metasimu/validador_proceso.py`).

Uso:
  python tools/validar_proceso_pasado.py metasimu
  python tools/validar_proceso_pasado.py sqx [--bloques DESC] [--edge-max 0.07]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.metasimu.fechas_publicacion import habilitada  # noqa: E402
from edgelab.metasimu.validador_proceso import (  # noqa: E402
    cargar_matriz_desde_ops,
    cargar_universo_metasimu_corregido,
    simular_proceso_pasado,
)


def correr_metasimu() -> dict:
    u = cargar_universo_metasimu_corregido(corregir_6j=True)
    cat, meta = u["cat"], u["meta"]
    origenes = tuple(range(2010, 2026))
    sym = cat["is_prior_sym"].to_numpy(dtype=bool)
    only_d1 = (cat["timeframe"].to_numpy() == "D1")
    elig_sym = {y: sym & np.asarray([habilitada(rn, y * 10000 + 101) for rn in cat["rule_name"]], dtype=bool) for y in origenes}
    elig_d1 = {y: elig_sym[y] & only_d1 for y in origenes}

    v2_ref = simular_proceso_pasado(
        u["rx_df"], meta, origenes,
        k=10, tope_activo=99, tope_arq=99, corr_max=1.0, edge_req_max=None, min_dias_is=160,
        ret_timing_neto=u["rtn_df"], ret_seleccion=u["r1_df"], col_activo="asset_key", col_arq="archetype",
        elegibles_por_origen=elig_sym, equal_weight=True,
    )
    v3t_d1_h1 = simular_proceso_pasado(
        u["rx_df"], meta, origenes,
        k=10, tope_activo=2, tope_arq=4, corr_max=1.0, edge_req_max=None, min_dias_is=160,
        ret_timing_neto=u["rtn_df"], ret_seleccion=u["r1_df"], col_activo="asset_key", col_arq="archetype",
        elegibles_por_origen=elig_sym, equal_weight=True,
    )
    v3t_d1_only = simular_proceso_pasado(
        u["rx_df"], meta, origenes,
        k=10, tope_activo=2, tope_arq=4, corr_max=1.0, edge_req_max=None, min_dias_is=160,
        ret_timing_neto=u["rtn_df"], ret_seleccion=u["r1_df"], col_activo="asset_key", col_arq="archetype",
        elegibles_por_origen=elig_d1, equal_weight=True,
    )
    v3x_d1_h1 = simular_proceso_pasado(
        u["rx_df"], meta, origenes,
        k=10, tope_activo=2, tope_arq=4, corr_max=1.0, edge_req_max=None, min_dias_is=160,
        ret_timing_neto=u["rtn_df"], ret_seleccion=u["rx_df"], col_activo="asset_key", col_arq="archetype",
        elegibles_por_origen=elig_sym, equal_weight=True,
    )
    v3m_rtn = simular_proceso_pasado(
        u["rx_df"], meta, origenes,
        k=10, tope_activo=2, tope_arq=4, corr_max=1.0, edge_req_max=None, min_dias_is=160,
        ret_timing_neto=u["rtn_df"], ret_seleccion=u["rtn_df"], col_activo="asset_key", col_arq="archetype",
        elegibles_por_origen=elig_sym, equal_weight=True,
    )
    res = {
        "V2_ref_6J_fix": v2_ref,
        "V3_T_topes_6J_fix_D1_H1": v3t_d1_h1,
        "V3_T_topes_6J_fix_SOLO_D1": v3t_d1_only,
        "V3_X_sel_RX_6J_fix": v3x_d1_h1,
        "V3_M_sel_RT_NET_6J_fix": v3m_rtn,
    }
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def correr_sqx(bloques: tuple[str, ...] = ("DESC",), edge_max: float = 0.07) -> dict:
    ops_path = ROOT / "docs/research/fabrica_sqx_20261130/OPS.csv.gz"
    ret_real, meta, ext = cargar_matriz_desde_ops(ops_path, solo_bloques=bloques, excluir_nulos=False, corregir_6j=True)
    origenes = tuple(range(2015, 2026))
    # Subconjunto emparejado exacto: sólo estrategias con >= 10 semillas placebo completas (sin sesgo T4 pendiente)
    mask_p10 = (meta["placebo_semillas"] >= 10).to_numpy(dtype=bool)
    cols_p10 = meta.index[mask_p10].tolist()
    plac_p10 = {s: df[cols_p10] for s, df in ext["placebos_diarios"].items()} if cols_p10 else {}

    res_p10_honesto = simular_proceso_pasado(
        ret_real[cols_p10], meta.loc[cols_p10], origenes,
        k=12, tope_activo=2, tope_arq=4, corr_max=0.50, edge_req_max=edge_max, min_dias_is=160,
        placebos_diarios=plac_p10, col_activo="instrumento", col_arq="arquetipo",
    ) if cols_p10 else None
    res_honesta = simular_proceso_pasado(
        ret_real, meta, origenes,
        k=12, tope_activo=2, tope_arq=4, corr_max=0.50, edge_req_max=edge_max, min_dias_is=160,
        placebos_diarios=None, col_activo="instrumento", col_arq="arquetipo",
    )
    res_todas = simular_proceso_pasado(
        ret_real, meta, origenes,
        k=12, tope_activo=2, tope_arq=4, corr_max=0.50, edge_req_max=None, min_dias_is=160,
        placebos_diarios=None, col_activo="instrumento", col_arq="arquetipo",
    )
    out = {
        "bloques_leidos": list(bloques),
        "requiere_reingesta_6j": ext["requiere_reingesta_6j"],
        "estrategias_totales_desc": int(len(meta)),
        "estrategias_con_10_placebos": int(len(cols_p10)),
        "estrategias_edge_req_honesto": int((meta["edge_requerido"] <= edge_max).sum()),
        "tandas_1_3_placebo_emparejado_edge_honesto": res_p10_honesto,
        "todas_t1_t4_edge_honesto_sin_placebo_completo": res_honesta,
        "todas_t1_t4_sin_filtro_edge": res_todas,
    }
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("metasimu")
    s2 = sub.add_parser("sqx")
    s2.add_argument("--bloques", default="DESC")
    s2.add_argument("--edge-max", type=float, default=0.07)
    args = ap.parse_args()
    if args.cmd == "metasimu":
        correr_metasimu()
    else:
        bloques = tuple(b.strip() for b in args.bloques.split(",") if b.strip())
        correr_sqx(bloques=bloques, edge_max=args.edge_max)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
