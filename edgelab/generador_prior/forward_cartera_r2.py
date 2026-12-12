"""Lectores del forward para la cartera débil v2 (PR 221, `docs/research/cartera_debil_20261212/RESULTADO_CARTERA_PROVISIONAL_R2.md`).

Qué agrega sobre `forward_ideas_baratas` (copia sin cambios del PR 211, donde vive su test contra el texto del lote):

1. `m1_de_ticks`: velas M1 de un futuro desde el dataset de ticks del registrador de NT8 (`tools/nt8_sellado_diario.py`, archivos
   `<INST>_<yyyymmdd>_ticks.parquet`, una sesión CME completa por archivo y un contrato por sesión, el de más volumen). Marca de cierre
   en hora de NY sin zona, columnas o, h, l, c y `contrato`: lo que pide `forward_ideas_baratas` como `F.m1_futuro(simbolo)`. Sólo
   sesiones >= 2026-10-01 y nunca las declaradas incompletas (`holdout.sesion_excluida`). Lo llama el runner del forward en Kaggle;
   ningún agente lo corre sobre el dataset sellado.
2. `ibs_indices`: la familia IBS de índices (ES, YM, RTY, EMD) como una sola celda, igual que la midió la cartera v2 (una creencia
   para los cuatro contratos, mismo peso por contrato). La regla de cada contrato es `forward_ideas_baratas.ops_ibs` sin cambios; las
   operaciones se juntan por día de entrada y, en el mismo día, en el orden ES, YM, RTY, EMD.
3. `ibs_u20_ym`: línea de papel sin peso (`docs/research/cartera_debil_20261212/PAPEL_PROXIMA_CONGELACION.json`), la IBS de YM con
   umbral de entrada 0,20 (lote 9). Está en `PAPEL`, no en `CELDAS`: no cambia la cartera congelada.

Decisiones declaradas (cartera v2, 2026-12-12):
- Un contrato sin ticks en el dataset no entra todavía (el registrador de NT8 hoy guarda NQ, ES, YM, GC y RTY; EMD no). Entra solo
  cuando aparecen sus sesiones; la regla y las cotas no cambian (`piso` y `techo` son por operación). Si no hay ninguno, la celda
  sale como ERROR_DATOS. Si las `Fuentes` no traen `m1_futuro`, también (FALTA_FUENTE_FUTUROS), como en `forward_ideas_baratas`.
- Una fila publicada no cambia cuando llegan más días: si un contrato tiene una IBS abierta sin salida, la lista de la familia se
  corta en el día de esa entrada para todos los contratos (si no, una operación cerrada después quedaría intercalada antes de otras
  ya publicadas). Excepción declarada: un contrato que se suma tarde (EMD si se agrega al registrador) intercala sus operaciones por
  fecha; el freno se recalcula entero en cada corrida.
- ROLO_INDICES en HG y CL quedan fuera de la cartera congelada: el registrador no los guarda, juntos pesaban 0,021 por contrato con
  P(real) 0,43 y 0,28, y agregarlos pedía otra fuente para el 2 % del riesgo.
"""
from __future__ import annotations

import glob
import os
import re
from functools import lru_cache

import numpy as np
import pandas as pd

from edgelab.generador_prior import forward_ideas_baratas as FW

PREREGISTRO = FW.PREREGISTRO
FAMILIA_IBS = ("ES", "YM", "RTY", "EMD")
TICK = {"ES": 0.25, "YM": 1.0, "RTY": 0.1, "EMD": 0.1, "NQ": 0.25, "GC": 0.1}   # = fuentes_ticks.TICK_FUTURO (+ EMD, tick de CME)
FORWARD_DESDE = 20261001
SIMBOLOS_FORWARD = ("ES", "YM", "RTY", "EMD")          # contratos que baja el runner del forward (TEMPORADA usa RTY)
ESCALA_TOPE = 8.0 / 10.83870743175413     # RESULTADO_CARTERA_PROVISIONAL_R2: caída p95 742 común 10,84 R → tope 8 R (× 0,738)


# ───────────────────────────── ticks de NT8 → M1 ─────────────────────────────

def archivos_ticks(raiz, simbolo: str) -> list[str]:
    """Archivos diarios del registrador (`<SIM>_<yyyymmdd>_ticks.parquet`) en cualquier subcarpeta de `raiz`, por fecha."""
    pat = re.compile(rf"^{re.escape(simbolo)}_(\d{{8}})_ticks\.parquet$")
    fs = [f for f in glob.glob(os.path.join(str(raiz), "**", f"{simbolo}_*_ticks.parquet"), recursive=True) if pat.match(os.path.basename(f))]
    return sorted(fs, key=lambda f: (os.path.basename(f), f))


def m1_de_ticks(raiz, simbolo: str, hasta: int | None = None) -> pd.DataFrame | None:
    """Velas M1 (marca de cierre, hora de NY sin zona) con `contrato`, desde los ticks diarios de NT8. None si no hay archivos."""
    from edgelab.holdout import sesion_excluida
    from edgelab.research.analizador import barras_de_ticks
    from edgelab.research.fuentes_ticks import _leer_sellado_futuro
    fs = archivos_ticks(raiz, simbolo)
    if not fs:
        return None
    t = _leer_sellado_futuro(fs)
    t = t[t.trade_date >= FORWARD_DESDE]
    if hasta is not None:
        t = t[t.trade_date <= int(hasta)]
    t = t[~t.trade_date.map(lambda d: sesion_excluida(simbolo, int(d))).to_numpy(bool)]
    if not len(t):
        return None
    partes = []
    for td, g in t.groupby("trade_date", sort=True):
        vol = g.groupby("contract")["volume"].sum()
        k = str(vol.idxmax())                                   # un contrato por sesión: el de más volumen (= nt8_sellado_diario.armar)
        g = g[g.contract.astype(str) == k].sort_values("ts_utc_ns", kind="stable")
        B = barras_de_ticks(g.ts_utc_ns.to_numpy(np.int64), g.price_ticks.to_numpy(np.int64) * float(TICK[simbolo]),
                            g.volume.to_numpy(float), np.full(len(g), int(td), np.int64))
        B["contrato"] = k
        partes.append(B)
    B = pd.concat(partes, ignore_index=True)
    ny = pd.to_datetime(B["ts"].to_numpy(np.int64), unit="ms", utc=True).tz_convert("America/New_York").tz_localize(None)
    M = pd.DataFrame(dict(o=B.o.to_numpy(float), h=B.h.to_numpy(float), l=B.l.to_numpy(float), c=B.c.to_numpy(float),
                          contrato=B.contrato.to_numpy()), index=pd.DatetimeIndex(ny, name="t"))
    M = M[~M.index.duplicated(keep="last")].sort_index()
    return M


def lector_m1(raiz):
    """`Fuentes.m1_futuro` para el forward: lee cada símbolo una vez por corrida."""
    @lru_cache(maxsize=None)
    def leer(simbolo: str):
        return m1_de_ticks(raiz, simbolo)
    return leer


# ───────────────────────────── familia IBS de índices ─────────────────────────────

def _corte_ibs(S: pd.DataFrame, T: pd.DataFrame) -> int | None:
    """Día de entrada de la IBS abierta al último día (la que corta `ops_ibs(..., forward=True)`), o None. Recorre las señales
    igual que `forward_ideas_baratas.ops_ibs` (el test compara las operaciones cerradas con las de ese módulo)."""
    atr = FW.atr_previo(S); W = FW._Ventana(S, atr)
    p = T["p1555"].to_numpy(float); rg = (T["rh"] - T["rl"]).to_numpy(float)
    v = np.where(rg > 0, (p - T["rl"].to_numpy(float)) / np.where(rg > 0, rg, 1.0), np.nan)
    d, fe = 0, S.index.to_numpy()
    while d < len(S):
        if not (np.isfinite(v[d]) and v[d] < FW.UMBRAL_ENTRA):
            d += 1; continue
        e = next((j for j in range(d + 1, min(d + FW.IBS_TOPE, len(S) - 1) + 1) if np.isfinite(v[j]) and v[j] > FW.UMBRAL_SALE), d + FW.IBS_TOPE)
        if e >= len(S) and W.b[-1] == W.b[d]:
            return int(fe[d])
        d = e + 1 if W.ok(p, p, d, e) else d + 1
    return None


def _ibs_umbral(S: pd.DataFrame, T: pd.DataFrame, fric: dict, umbral: float) -> tuple[list[dict], int | None]:
    """(operaciones en modo forward, día de corte o None) de la IBS con otro umbral de entrada; la salida, el tope y la ventana no
    cambian. Con `umbral = FW.UMBRAL_ENTRA` da lo mismo que `FW.ops_ibs(..., forward=True)` y `_corte_ibs` (lo prueba el test).
    Es la variante `IBS_U20` del lote 9 (`tools/kaggle_ideas_baratas_variantes_desc_20261212.ibs_var`, umbral 0,20)."""
    atr = FW.atr_previo(S); W = FW._Ventana(S, atr)
    p = T["p1555"].to_numpy(float); rg = (T["rh"] - T["rl"]).to_numpy(float)
    v = np.where(rg > 0, (p - T["rl"].to_numpy(float)) / np.where(rg > 0, rg, 1.0), np.nan)
    out, d, fe = [], 0, S.index.to_numpy()
    while d < len(S):
        if not (np.isfinite(v[d]) and v[d] < umbral):
            d += 1; continue
        e = next((j for j in range(d + 1, min(d + FW.IBS_TOPE, len(S) - 1) + 1) if np.isfinite(v[j]) and v[j] > FW.UMBRAL_SALE), d + FW.IBS_TOPE)
        if e >= len(S) and W.b[-1] == W.b[d]:
            return out, int(fe[d])
        if W.ok(p, p, d, e):
            out.append(FW._oper(fric, fe[d], 1, (p[e] - p[d]) / atr[d], atr[d])); d = e + 1
        else:
            d += 1
    return out, None


def ops_familia(F, desde: int, hasta: int, simbolos=None, fric: dict | None = None,
                umbral: float | None = None) -> tuple[list[dict], list[str]]:
    """(operaciones de la familia en orden, contratos leídos). Cada operación lleva `sim`. `simbolos` por defecto: FAMILIA_IBS.
    `umbral` None es la madre congelada (`FW.ops_ibs` sin cambios); otro valor usa `_ibs_umbral` (líneas de papel,
    `PAPEL_PROXIMA_CONGELACION.json`)."""
    simbolos = FAMILIA_IBS if simbolos is None else simbolos
    if getattr(F, "m1_futuro", None) is None:
        raise LookupError("FALTA_FUENTE_FUTUROS: las Fuentes del forward no traen M1 de futuros (F.m1_futuro)")
    todas, leidos, cortes = [], [], []
    for orden, sym in enumerate(simbolos):
        M = F.m1_futuro(sym)
        if M is None or not len(M):
            continue
        f = FW.CC.fecha_operativa(pd.DatetimeIndex(M.index))
        M = M[f <= int(hasta)]
        if not len(M):
            continue
        S, T = FW.sesiones(M, FW.saltos_por_contrato(M))
        fr = FW.friccion(sym) if fric is None else fric[sym]
        if umbral is None:
            ops = FW.ops_ibs(S, T, fr, forward=True)
            c = _corte_ibs(S, T)
        else:
            ops, c = _ibs_umbral(S, T, fr, float(umbral))
        if c is not None:
            cortes.append(c)
        todas += [dict(o, sim=sym, orden=orden) for o in ops]
        leidos.append(sym)
    if not leidos:
        raise LookupError(f"SIN_DATOS_IBS_INDICES: el dataset de ticks no trae ninguno de {', '.join(simbolos)}")
    corte = min(cortes) if cortes else None
    sel = [o for o in todas if int(desde) <= o["dia"] <= int(hasta) and (corte is None or o["dia"] < corte)]
    sel.sort(key=lambda o: (o["dia"], o["orden"]))
    return sel, leidos


def ibs_indices(F, desde: int, hasta: int) -> np.ndarray:
    """`funcion(F, desde, hasta)` de la celda IBS__INDICES para `cartera_debil_uso.congelar`."""
    return np.array([o["x"] for o in ops_familia(F, desde, hasta)[0]], float)


UMBRAL_U20 = 0.20     # lote 9, IBS_U20 (RESULTADO_LOTE9_VARIANTES_DESC.md)


def ibs_u20_ym(F, desde: int, hasta: int) -> np.ndarray:
    """Línea de papel IBS_U20__YM (`docs/research/cartera_debil_20261212/PAPEL_PROXIMA_CONGELACION.json`): sin peso en la cartera
    congelada; se registra al lado para la próxima congelación, donde reemplazaría a YM dentro de IBS__INDICES."""
    return np.array([o["x"] for o in ops_familia(F, desde, hasta, simbolos=("YM",), umbral=UMBRAL_U20)[0]], float)


PAPEL = {"IBS_U20__YM": dict(preregistro="docs/research/ideas_baratas_20261212/LOTE9_VARIANTES_DESC.md", modulo=__name__,
                             funcion="ibs_u20_ym", depende_de="IBS__INDICES")}


# ───────────────────────────── congelado ─────────────────────────────

CELDAS = {
    "IBS__INDICES": dict(preregistro=PREREGISTRO, modulo=__name__, funcion="ibs_indices"),
    "TEMPORADA_RESULTADOS__RTY": dict(preregistro=PREREGISTRO, modulo=FW.__name__, funcion="temporada_rty"),
}
FUERA = {"ROLO_INDICES__HG": "sin ticks en el registrador de NT8; peso 0,018 y P(real) 0,43",
         "ROLO_INDICES__CL": "sin ticks en el registrador de NT8; peso 0,003 y P(real) 0,28"}


def filas_congelar(despues: dict, escala: float | None = None) -> list[dict]:
    """Filas para `congelar` desde `cartera_provisional_r2_desc_rep.json["despues"]`: pesos con el tope directo; las de `FUERA`
    quedan con `opera=False`. El peso de IBS__INDICES es por contrato. `escala` por defecto: ESCALA_TOPE, leída en la llamada."""
    escala = ESCALA_TOPE if escala is None else escala
    out = []
    for f in despues["opera"]:
        fila = dict(id=f["id"], peso=round(float(f["peso"]) * escala, 4), piso=float(f["piso"]), techo=float(f["techo"]),
                    p_real=float(f["p_real"]), pi=float(despues["pi"]), regla=despues["regla"], opera=f["id"] not in FUERA)
        out.append(fila)
    faltan = set(CELDAS) - {f["id"] for f in out if f["opera"]}
    if faltan:
        raise ValueError(f"la cartera v2 no trae {sorted(faltan)}")
    return out


def congelar_v2(creada: str, path=None) -> dict:
    """Congela `CARTERA_DEBIL.json` del forward desde la cartera v2 (una sola vez: `congelar` no reescribe)."""
    import json
    from pathlib import Path
    from edgelab.generador_prior.cartera_debil_uso import congelar
    v2 = Path(__file__).resolve().parents[2] / "docs/research/cartera_debil_20261212/cartera_provisional_r2_desc_rep.json"
    out = congelar(filas_congelar(json.loads(v2.read_text(encoding="utf-8"))["despues"]), CELDAS, path, creada=creada)
    return out
