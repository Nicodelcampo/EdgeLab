#!/usr/bin/env python3
"""Banco de pruebas de GENERADORES: mide un generador como proceso, no regla por regla (2026-12-05, pedido de Nico: «lo que más
importa es el generador de estrategias, no cada estrategia en sí»).

Puente entre el generador viable (`edgelab/research/generador_viable.py`: plantillas → reglas → eventos) y el validador de procesos
(`edgelab/metasimu/validador_proceso.py`: máquina del tiempo causal por orígenes anuales contra placebos). Reutiliza los dos y el motor
único (`ejecucion.desenlaces`); lo único nuevo es pasar las operaciones al formato `OPS` del validador y el placebo de dirección.

- Real: cada regla (no control) en cada instrumento, sólo sesiones de los bloques pedidos (por defecto DESC de A5), ejecución
  ("PRECIOS", "obj", "stop", "fin_t") del generador. R bruto del motor; neto = bruto − fricción canónica / riesgo inicial.
- Placebo de dirección: la MISMA operación con el lado invertido (stop y objetivo espejados en el cierre de la señal), ejecutada con el
  mismo motor. En la semilla s cada operación toma su lado real o el opuesto al azar (50 %): misma hora, misma tenencia, mismo costo,
  sin información de dirección.

  python tools/proceso_generador.py ops <plantillas.json> <INST,...> <salida.csv.gz> [--semillas 20] [--bloques DESC] [--pre PRE.md]
  python tools/proceso_generador.py validar <ops.csv.gz> [--k 10] [--corr 0.5] [--edge 0.07]   → JSON del validador
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

DESDE, HASTA = 20080102, 20250731
SPEC = ("PRECIOS", "obj", "stop", "fin_t")
ORIGENES = tuple(range(2010, 2026))


def _es_control(r: dict) -> bool:
    return bool(r.get("control") or str(r.get("mecanismo", "")).startswith("control"))


def ops_de_plantillas(plantillas: list, insts: list[str], semillas: int = 20, bloques=("DESC",), pre: str | None = None,
                      carpeta: Path = ROOT / "data/m1nt8") -> pd.DataFrame:
    from contextlib import nullcontext
    from edgelab import costos
    from edgelab.research import ejecucion as EJ
    from edgelab.research import generador_viable as G
    from externas_estructurales_a5 import cargar_ctx_m1nt8_rapido
    reglas = [r for r in G.expandir(plantillas, insts) if not _es_control(r)]
    col = EJ.nombre(SPEC)
    rng = np.random.default_rng(20261205)
    partes = []
    for inst in insts:
        rs = [r for r in reglas if r["inst"] == inst]
        if not rs:
            continue
        ctx = cargar_ctx_m1nt8_rapido(inst, DESDE, HASTA, carpeta)
        E = G.eventos_de(rs, ctx, solo_bloques=tuple(bloques))
        if not len(E):
            continue
        ids = [r["id"] for r in rs]
        regla = E[ids].idxmax(axis=1).to_numpy()
        ck = np.asarray(ctx["c"], float)[E.k.to_numpy()]
        Eo = E.copy()
        Eo["lado"] = -E["lado"]
        for c in ("obj", "stop", "ref", "ext"):
            Eo[c] = 2 * ck - E[c].to_numpy(float)
        D, Do = EJ.desenlaces(E, ctx, [SPEC]), EJ.desenlaces(Eo, ctx, [SPEC])
        with (costos.estimados_permitidos(pre) if pre else nullcontext()):
            fric = float(costos.friccion_rt_puntos(inst, "base"))
        rb, kk = D[f"r_{col}"].to_numpy(float), D[f"k_{col}"].to_numpy(float)
        rbo, kko = Do[f"r_{col}"].to_numpy(float), Do[f"k_{col}"].to_numpy(float)
        ok = np.isfinite(rb) & np.isfinite(rbo) & (kk > 0) & (kko > 0)
        neto, neto_o = rb - fric / np.where(kk > 0, kk, np.nan), rbo - fric / np.where(kko > 0, kko, np.nan)
        ses = np.asarray(ctx["ses"], np.int64)[E.k.to_numpy()]
        dia = pd.to_datetime(ses.astype(str), format="%Y%m%d")
        por_id = {r["id"]: r for r in rs}
        base = pd.DataFrame(dict(dia=dia, salida=dia, estrategia=regla, instrumento=inst,
                                 arquetipo=[por_id[x]["mecanismo"] for x in regla],
                                 familia=[x.replace(f"_{inst}", "", 1) for x in regla],
                                 bruto=rb, neto=neto, nulo=False, semilla=0, bloque="DESC"))[ok]
        partes.append(base)
        for s in range(1, semillas + 1):
            usa_opuesto = rng.random(len(E)) < 0.5
            p = base.copy()
            p["bruto"] = np.where(usa_opuesto, rbo, rb)[ok]
            p["neto"] = np.where(usa_opuesto, neto_o, neto)[ok]
            p["nulo"], p["semilla"] = True, s
            partes.append(p)
        print(inst, len(rs), "reglas;", int(ok.sum()), "operaciones reales", flush=True)
    return pd.concat(partes, ignore_index=True)


def ops_de_mini_builder_stop(
    datos_por_inst: dict,
    candidatas_stop: list[dict],
    friccion_por_inst: dict[str, float],
    semillas: int = 20,
    sin_overnight: bool = False,
    hora_cierre_eod: str = "16:00",
    bloque: str = "DESC",
) -> pd.DataFrame:
    """Convierte candidatas STOP del Mini-Builder en tabla OPS (`real` + `semillas` placebos de dirección) para `validador_proceso`."""
    from tools.kaggle_mini_builder.bloques_stop import (
        REGISTRO_NIVELES_STOP,
        cortar_huecos_stop,
        mascara_cierre_sesion,
        simular_detalle_stop_secuencial,
    )
    from tools.kaggle_mini_builder.bloques_base import REGISTRO_CONTEXTOS
    from tools.kaggle_mini_builder.run_kaggle_mini_builder import _reconstruir_senal_desde_firma  # noqa: F401

    rng = np.random.default_rng(20261205)
    partes: list[pd.DataFrame] = []

    def _parse_tag(tag: str) -> tuple[str, dict]:
        if "(" not in tag:
            return tag.strip(), {}
        bid, resto = tag.split("(", 1)
        params = {}
        for item in resto.rstrip(")").split(","):
            if "=" not in item:
                continue
            k, v = item.split("=", 1)
            try:
                val = int(v)
            except ValueError:
                try:
                    val = float(v)
                except ValueError:
                    val = v
            params[k.strip()] = val
        return bid.strip(), params

    for inst, datos in datos_por_inst.items():
        fric = float(friccion_por_inst.get(inst, 0.0))
        atr = datos.atr(20)
        eod_mask = mascara_cierre_sesion(datos.timestamps, hora_cierre_eod) if (sin_overnight) else None
        for cand in candidatas_stop:
            firma = str(cand["firma"])
            sal_p = cand.get("salida_params", {})
            sl_atr = float(sal_p.get("sl_atr", 2.0))
            tp_atr = float(sal_p.get("tp_atr", 4.0))
            trail_atr = float(sal_p.get("trail_atr", 0.0))
            max_barras = int(sal_p.get("max_barras", 24))
            expir = int(cand.get("expiracion_barras", 1))
            use_eod = bool(cand.get("sin_overnight", sin_overnight))
            eod_c = mascara_cierre_sesion(datos.timestamps, hora_cierre_eod) if (use_eod and eod_mask is None) else (eod_mask if use_eod else None)

            if "sig_col" in cand and "niv_arr" in cand:
                sig_col = np.asarray(cand["sig_col"], dtype=np.int8)
                niv_arr = np.asarray(cand["niv_arr"], dtype=np.float64)
            else:
                cid, c_params = _parse_tag(cand["contexto_tag"])
                nid, n_params = _parse_tag(cand["nivel_tag"])
                cmask = np.asarray(REGISTRO_CONTEXTOS[cid](datos, c_params), dtype=bool)
                cmask = cmask & (~cortar_huecos_stop(datos.timestamps, max_barras))
                up, lo = REGISTRO_NIVELES_STOP[nid](datos, n_params)
                lado = int(cand.get("lado", 1))
                sig_col = np.where(cmask, lado, 0).astype(np.int8)
                niv_arr = np.asarray(up if lado > 0 else lo, dtype=np.float64)

            trades = simular_detalle_stop_secuencial(
                datos.open, datos.high, datos.low, datos.close, atr, sig_col, niv_arr,
                sl_atr=sl_atr, tp_atr=tp_atr, max_barras=max_barras,
                friccion=fric, trail_atr=trail_atr, expiracion_barras=expir, cierre_eod_mask=eod_c,
            )
            if not trades:
                continue

            dias_ent = pd.DatetimeIndex(datos.timestamps[[int(t["bar_ent"]) for t in trades]] + pd.Timedelta(hours=6)).normalize()
            dias_sal = pd.DatetimeIndex(datos.timestamps[[int(t["bar_sal"]) for t in trades]] + pd.Timedelta(hours=6)).normalize()
            rb = np.array([t["r_bruto"] for t in trades], dtype=np.float64)
            rn = np.array([t["r_neto"] for t in trades], dtype=np.float64)
            rbo = np.array([t["r_bruto_opuesto"] for t in trades], dtype=np.float64)
            rno = np.array([t["r_neto_opuesto"] for t in trades], dtype=np.float64)

            estrat_id = f"{firma}__{inst}"
            arq = str(cand.get("nivel_tag", firma)).split("(", 1)[0]
            base = pd.DataFrame({
                "dia": dias_ent,
                "salida": dias_sal,
                "estrategia": estrat_id,
                "instrumento": inst,
                "arquetipo": arq,
                "familia": firma,
                "bruto": rb,
                "neto": rn,
                "nulo": False,
                "semilla": 0,
                "bloque": bloque,
            })
            partes.append(base)

            for s in range(1, int(semillas) + 1):
                usa_op = rng.random(len(trades)) < 0.5
                p = base.copy()
                p["bruto"] = np.where(usa_op, rbo, rb)
                p["neto"] = np.where(usa_op, rno, rn)
                p["nulo"] = True
                p["semilla"] = s
                partes.append(p)

    if not partes:
        return pd.DataFrame(columns=["dia", "salida", "estrategia", "instrumento", "arquetipo", "familia", "bruto", "neto", "nulo", "semilla", "bloque"])
    return pd.concat(partes, ignore_index=True)


def validar(ops_csv: Path, k: int = 10, corr: float = 0.5, edge: float | None = 0.07, origenes=ORIGENES) -> dict:
    from edgelab.metasimu.validador_proceso import cargar_matriz_desde_ops, simular_proceso_pasado
    ret, meta, ex = cargar_matriz_desde_ops(ops_csv, ("DESC",), excluir_nulos=False, corregir_6j=False)
    res = simular_proceso_pasado(ret, meta, origenes, k=k, tope_activo=2, tope_arq=4, corr_max=corr, edge_req_max=edge,
                                 min_dias_is=160, placebos_diarios=ex["placebos_diarios"])
    meses = max(ret.index.to_period("M").nunique(), 1)
    res["universo"] = dict(estrategias=int(ret.shape[1]), ops_reales=int(meta["ops_desc"].sum()),
                           ops_mes_universo=round(float(meta["ops_desc"].sum()) / meses, 1),
                           ops_mes_seleccion_ultima=round(float(meta.loc[res["seleccion_ultima"], "ops_desc"].sum()) / meses, 1)
                           if res["seleccion_ultima"] else 0.0,
                           pasan_edge_req=int((meta["edge_requerido"] <= edge).sum()) if edge is not None else None)
    return res


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["ops", "validar"])
    ap.add_argument("args", nargs="+")
    ap.add_argument("--semillas", type=int, default=20)
    ap.add_argument("--bloques", default="DESC")
    ap.add_argument("--pre")
    ap.add_argument("--k", type=int, default=10)
    ap.add_argument("--corr", type=float, default=0.5)
    ap.add_argument("--edge", type=float, default=0.07)
    a = ap.parse_args(argv)
    if a.accion == "ops":
        P = json.loads(Path(a.args[0]).read_text(encoding="utf-8"))
        O = ops_de_plantillas(P, a.args[1].split(","), a.semillas, tuple(a.bloques.split(",")), a.pre)
        O.to_csv(a.args[2], index=False)
        print("escrito", a.args[2], len(O))
    else:
        print(json.dumps(validar(Path(a.args[0]), a.k, a.corr, a.edge), indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
