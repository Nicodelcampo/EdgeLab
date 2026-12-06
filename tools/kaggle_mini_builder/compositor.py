"""Compositor modular del Mini-Builder Kaggle: activa/desactiva bloques estilo SQX y corre Fase 1."""
from __future__ import annotations

import itertools
from pathlib import Path
from typing import Any

import numpy as np

from . import bloques_contexto as _ctx  # noqa: F401
from . import bloques_gatillo as _gat  # noqa: F401
from . import bloques_salida as _sal  # noqa: F401
from .bloques_base import (
    REGISTRO_CONTEXTOS,
    REGISTRO_GATILLOS,
    REGISTRO_SALIDAS,
    DatosMercado,
)
from .contratos import ResultadoMecanismo, cargar_catalogo, firma_mecanismo
from .fase1_gpu_matricial import evaluar_matriz_gpu_o_numpy


def listar_bloques_registrados() -> dict[str, list[str]]:
    """Lista todos los bloques registrados y listos para activar/desactivar."""
    return {
        "contextos": sorted(REGISTRO_CONTEXTOS),
        "gatillos": sorted(REGISTRO_GATILLOS),
        "salidas": sorted(REGISTRO_SALIDAS),
    }


def expandir_celdas(params: dict[str, Any] | None) -> list[dict[str, Any]]:
    """Expande un diccionario de grilla de parámetros a lista de combinaciones."""
    if not params:
        return [{}]
    claves = list(params)
    valores = [v if isinstance(v, list) else [v] for v in params.values()]
    return [dict(zip(claves, prod)) for prod in itertools.product(*valores)]


def _tag_params(params: dict[str, Any]) -> str:
    if not params:
        return ""
    return "(" + ",".join(f"{k}={params[k]}" for k in sorted(params)) + ")"


def construir_matriz_ctx_gat(
    datos: DatosMercado,
    catalogo_path: str | Path,
    activos: set[str] | None = None,
    solo_habilitados: bool = False,
) -> tuple[list[str], np.ndarray]:
    """Precalcula `(tags_ctx_gat, S_TM)` para reutilizar entre múltiples salidas sin recalcular bloques."""
    cat = cargar_catalogo(catalogo_path)
    filtro = activos
    if solo_habilitados:
        from edgelab.bloques_registro import bloques_habilitados
        hab = bloques_habilitados(motor="mini_builder")
        filtro = hab if filtro is None else (filtro & hab)
    ctx_activos = [b for b in cat["contextos"] if filtro is None or b["id"] in filtro]
    gat_activos = [b for b in cat["gatillos"] if filtro is None or b["id"] in filtro]
    if not ctx_activos or not gat_activos:
        return [], np.zeros((datos.n, 0), dtype=np.float32)

    ctx_evaluados: list[tuple[str, np.ndarray]] = []
    for b in ctx_activos:
        bid = b["id"]
        if bid not in REGISTRO_CONTEXTOS:
            raise KeyError(f"Contexto no registrado: {bid!r}")
        fn = REGISTRO_CONTEXTOS[bid]
        for p in expandir_celdas(b.get("parametros")):
            ctx_evaluados.append((f"{bid}{_tag_params(p)}", np.asarray(fn(datos, p), dtype=bool)))

    gat_evaluados: list[tuple[str, np.ndarray]] = []
    for b in gat_activos:
        bid = b["id"]
        if bid not in REGISTRO_GATILLOS:
            raise KeyError(f"Gatillo no registrado: {bid!r}")
        fn = REGISTRO_GATILLOS[bid]
        for p in expandir_celdas(b.get("parametros")):
            gat_evaluados.append((f"{bid}{_tag_params(p)}", np.asarray(fn(datos, p), dtype=np.int8)))

    tags: list[str] = []
    cols: list[np.ndarray] = []
    for cid, c_mask in ctx_evaluados:
        for gid, g_sig in gat_evaluados:
            tags.append(f"{cid}|{gid}")
            cols.append(np.where(c_mask, g_sig, 0).astype(np.float32))
    return tags, np.column_stack(cols)


def ejecutar_fase1(
    datos: DatosMercado,
    catalogo_path: str | Path,
    salida_id: str,
    salida_params: dict[str, Any] | None = None,
    friccion: float = 0.0,
    activos: set[str] | None = None,
    canasta_T: np.ndarray | None = None,
    nulos_retornos_NT: np.ndarray | None = None,
    barras_por_mes: float = 440.0,
    usar_gpu: bool = True,
    normalizar_atr: bool = True,
    cache_ctx_gat: tuple[list[str], np.ndarray] | None = None,
    nulos_retornos_corto_NT: np.ndarray | None = None,
) -> list[ResultadoMecanismo]:
    """Combina contextos × gatillos activos con una salida GPU matricial y rankea por Lift vs nulos."""
    if salida_id not in REGISTRO_SALIDAS:
        raise KeyError(f"Salida no registrada: {salida_id!r}")
    sal_info = REGISTRO_SALIDAS[salida_id](datos, salida_params or {}, float(friccion))
    if sal_info["fase"] != "gpu_matricial":
        raise ValueError(f"La salida {salida_id!r} es de fase {sal_info['fase']!r}, no 'gpu_matricial'")

    if cache_ctx_gat is None:
        tags, S_TM = construir_matriz_ctx_gat(datos, catalogo_path, activos=activos)
    else:
        tags, S_TM = cache_ctx_gat
    if not tags:
        return []
    if sal_info.get("direccional"):
        return _fase1_direccional(datos, tags, S_TM, sal_info, salida_id, salida_params, friccion, canasta_T, nulos_retornos_NT,
                                  nulos_retornos_corto_NT, barras_por_mes, usar_gpu, normalizar_atr)
    invalido = ~np.isfinite(np.asarray(sal_info["retornos_brutos"], dtype=np.float64))
    if invalido.any():                                       # CORTAR_HUECOS: esas entradas no se pueden simular, no son operaciones
        S_TM = S_TM * (~invalido)[:, None].astype(np.float32)
        sal_info = {**sal_info, "retornos_brutos": np.where(invalido, 0.0, sal_info["retornos_brutos"]).astype(np.float32)}

    sal_tag = f"{salida_id}{_tag_params(salida_params or {})}"
    firmas = [f"{tag}|{sal_tag}" for tag in tags]
    fechas_T = datos.timestamps.normalize().asi8
    escala_T = datos.atr(20) if normalizar_atr else None
    res = evaluar_matriz_gpu_o_numpy(
        S_TM,
        sal_info["retornos_brutos"],
        canasta_T=canasta_T,
        nulos_retornos_NT=nulos_retornos_NT,
        barras_por_mes=barras_por_mes,
        usar_gpu=usar_gpu,
        friccion=float(friccion),
        fechas_T=fechas_T,
        escala_T=escala_T,
    )

    return _a_resultados(firmas, res)


def _a_resultados(firmas: list[str], res: dict) -> list[ResultadoMecanismo]:
    resultados = [
        ResultadoMecanismo(
            firma=firmas[i],
            t_real=float(res["t_real"][i]),
            ops_mes=float(res["ops_mes"][i]),
            rho_canasta=float(res["rho_canasta"][i]),
            t_max_nulo=float(res["t_max_nulo"][i]),
            lift_vs_max_nulo=float(res["lift_vs_max_nulo"][i]),
            delta_t=float(res["delta_t"][i]),
            pctl_nulo=float(res["pctl_nulo"][i]),
            t_mean_nulo=float(res["t_mean_nulo"][i]),
            p_valor=float(res["p_valor"][i]),
        )
        for i in range(len(firmas))
    ]
    resultados.sort(key=lambda r: (r.pctl_nulo, r.delta_t, r.t_real), reverse=True)
    return resultados


def _fase1_direccional(datos, tags, S_TM, sal_info, salida_id, salida_params, friccion, canasta_T, nulos_L, nulos_S, barras_por_mes,
                       usar_gpu, normalizar_atr) -> list[ResultadoMecanismo]:
    """Salida que depende de la dirección (stop/objetivo/trailing): las columnas largas se evalúan con `retornos_brutos` y sus nulos, las
    cortas con `retornos_corto` (puntos a favor del corto) y los suyos, como señal +1. Exige gatillos de una sola dirección por columna."""
    pos, neg = (S_TM > 0).any(axis=0), (S_TM < 0).any(axis=0)
    if (pos & neg).any():
        raise ValueError("salida direccional con columnas de dos direcciones: separar el gatillo en _LONG y _SHORT")
    if nulos_L is not None and nulos_S is None:
        raise ValueError("salida direccional: pasar también nulos_retornos_corto_NT (nulos del lado corto)")
    sal_tag = f"{salida_id}{_tag_params(salida_params or {})}"
    fechas_T = datos.timestamps.normalize().asi8
    escala_T = datos.atr(20) if normalizar_atr else None
    out: list[ResultadoMecanismo] = []
    for cols, R, nul, signo in ((np.flatnonzero(~neg), sal_info["retornos_brutos"], nulos_L, 1.0),
                                (np.flatnonzero(neg), sal_info["retornos_corto"], nulos_S, -1.0)):
        if not len(cols):
            continue
        R = np.asarray(R, dtype=np.float64)
        invalido = ~np.isfinite(R)
        S = (signo * S_TM[:, cols]) * (~invalido)[:, None].astype(np.float32)
        res = evaluar_matriz_gpu_o_numpy(S, np.where(invalido, 0.0, R).astype(np.float32), canasta_T=canasta_T, nulos_retornos_NT=nul,
                                         barras_por_mes=barras_por_mes, usar_gpu=usar_gpu, friccion=float(friccion),
                                         fechas_T=fechas_T, escala_T=escala_T)
        out.extend(_a_resultados([f"{tags[i]}|{sal_tag}" for i in cols], res))
    out.sort(key=lambda r: (r.pctl_nulo, r.delta_t, r.t_real), reverse=True)
    return out
