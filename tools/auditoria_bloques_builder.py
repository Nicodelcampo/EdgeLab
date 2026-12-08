"""Auditoría de bloques del Mini-Builder contra la regla fuente (2026-12-08): paridad de DISPAROS, sin retornos (target-free).

Para cada par (bloque del catálogo, regla fuente de Carril 2) cuenta, en las sesiones DESC de A5, cuántas sesiones disparan en uno, en otro y
en ambos (fecha de sesión CME). Sólo señales de entrada: no lee precios futuros ni P&L.
Uso: python tools/auditoria_bloques_builder.py [ES NQ YM]"""
from __future__ import annotations

import json, sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
OUT = ROOT / "docs/research/auditoria_bloques_builder_20261208/PARIDAD.json"
PARES = [("GAT_IBS_EXTREMO_LONG", "C2_IBS"), ("GAT_IBS_DIARIO_LONG", "C2_IBS"), ("GAT_REBALANCEO_TOM_LONG", "C2_TOM"),
         ("GAT_TOM_DIARIO_LONG", "C2_TOM"), ("GAT_TOM_VENTANA_LONG", "C2_TOM"), ("GAT_REV_DIA_DIARIO_LONG", "C2_TT"),
         ("GAT_REV_DIA_DIARIO_LONG", "C2_D7")]


def _fuente(inst: str) -> tuple[dict, np.ndarray]:
    import carril2
    from datos import ruta
    from m1_largo import cargar
    from edgelab.research import sqx_catalogo as Q
    from edgelab.holdout import a5_bloque
    V = pd.read_parquet(Path(ruta("M1NT8")) / "cboe_volatility_daily.parquet"); vc = V.vix_close.copy(); vc.index = pd.to_datetime(vc.index).normalize()
    vix_reg = (vc > vc.rolling(100).mean()).shift(1)
    B = Q.barras_desde_m1(cargar(inst, ruta("M1NT8")), "D1")
    vix_ok = vix_reg.reindex(pd.to_datetime(B.fecha.astype(str))).fillna(False).to_numpy(bool)
    S = carril2._senales(B, vix_ok)
    desc = np.array([a5_bloque(pd.Timestamp(str(f))) == "DESC" for f in B.fecha])
    return {k: set(B.fecha.to_numpy()[(v["lado"] == 1) & desc]) for k, v in S.items()}, B.fecha.to_numpy()[desc]


def _builder(inst: str, gats: set) -> dict:
    from datos import ruta
    from kaggle_mini_builder import bloques_gatillo  # noqa: F401  (registra)
    from kaggle_mini_builder.bloques_base import REGISTRO_GATILLOS
    from kaggle_mini_builder.loader_datos import cargar_desde_m1nt8
    from edgelab.holdout import a5_bloque
    d, _ = cargar_desde_m1nt8(inst, entrada=ruta("M1NT8"), freq="1h", bloque_a5="DESC", cargar_cross=False)
    ses = (pd.DatetimeIndex(d.timestamps) + pd.Timedelta(hours=6)).normalize()
    fecha = np.asarray(ses.strftime("%Y%m%d"), dtype=np.int64)
    out = {}
    for g in gats:
        s = REGISTRO_GATILLOS[g](d, {})
        out[g] = {f for f in set(fecha[s != 0]) if a5_bloque(pd.Timestamp(str(f))) == "DESC"}
    return out


def main(argv=None) -> int:
    insts = (argv or sys.argv[1:]) or ["ES", "NQ", "YM"]
    res = {}
    for inst in insts:
        F, ses_desc = _fuente(inst)
        G = _builder(inst, {g for g, _ in PARES})
        n = len(ses_desc)
        for g, r in PARES:
            a, b = G[g], F[r]; ab = len(a & b)
            res[f"{inst}|{g}|{r}"] = dict(sesiones_desc=n, bloque=len(a), fuente=len(b), ambos=ab,
                                         recall_fuente=round(ab / max(len(b), 1), 3), precision_bloque=round(ab / max(len(a), 1), 3))
            print(inst, g, r, res[f"{inst}|{g}|{r}"])
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    return 0



def tasas(inst: str = "ES") -> dict:
    """Fracción de barras H1 (DESC) en que cada contexto está activo y cada gatillo dispara, con los parámetros por defecto de cada
    función (y con los del catálogo v1, primer valor de cada lista). Detecta bloques muertos (0) o triviales (≈ 1)."""
    from datos import ruta
    from kaggle_mini_builder import bloques_gatillo, bloques_contexto  # noqa: F401
    from kaggle_mini_builder.bloques_base import REGISTRO_GATILLOS, REGISTRO_CONTEXTOS
    from kaggle_mini_builder.loader_datos import cargar_desde_m1nt8
    d, _ = cargar_desde_m1nt8(inst, entrada=ruta("M1NT8"), freq="1h", bloque_a5="DESC", cargar_cross=True)
    cat = json.loads((ROOT / "config/mini_builder/catalogo_bloques.json").read_text(encoding="utf-8"))
    p1 = {b["id"]: {k: (v[0] if isinstance(v, list) else v) for k, v in b.get("parametros", {}).items()} for s in ("contextos", "gatillos") for b in cat[s]}
    out = {}
    for nombre, reg in (("ctx", REGISTRO_CONTEXTOS), ("gat", REGISTRO_GATILLOS)):
        for k, fn in reg.items():
            try: x = np.asarray(fn(d, p1.get(k, {})))
            except Exception as e: out[f"{nombre}|{k}"] = f"ERROR {type(e).__name__}: {e}"; continue
            out[f"{nombre}|{k}"] = round(float((x != 0).mean()), 4)
    return out



if __name__ == "__main__":
    raise SystemExit(main())
