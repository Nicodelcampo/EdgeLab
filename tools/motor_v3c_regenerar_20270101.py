#!/usr/bin/env python3
"""MOTOR V3-C, regeneración anual del 1 de enero de 2027 (item 6 del handoff, docs/research/HANDOFF_PLAN_NICO_20261211.md).

Decidido por Nico (decisiones del 2026-12-11): el 1 de enero se regenera la cartera del motor con V3-C y datos hasta 2026-09-30. Es el paso
«regenera cada año» del selector ya pre-registrado y registrado (docs/research/motor_v3c_20261208/PREREGISTRO.md); no es una prueba nueva y
no cuenta en el registro global. Mismo código que la cartera 2026 (`motor_v3c_20261208.main`): pozo sin CME sin ajuste de roll ni H1, t del
retorno total sobre DESC+REP anteriores al origen, K = 10, ≤ 2 por activo, ≤ 4 por arquetipo, reglas publicadas antes de 2027.

Datos: el caché sellado de V2 (`data/metasimu_cache`), que termina antes de 2026-10-01 por construcción (TERMINAL nunca entra en caché) y
cuyas filas DESC+REP llegan hasta 2026-08 (septiembre de 2026 es mes HOLDOUT de A5 y la máscara lo deja afuera). La herramienta verifica
las dos cosas antes de elegir.

Escribe `docs/research/motor_v3c_20261208/CARTERA_2027.json` (no se reescribe) con la cartera, los sha256 del caché y el commit.
Después: `python tools/forward_mensual.py foto --mes 202701` (la foto de enero ya toma esta cartera) y commit de las dos salidas.

Uso (PC de Nico, el 1 de enero de 2027 o después):  python tools/motor_v3c_regenerar_20270101.py
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Callable

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

OUT = ROOT / "docs/research/motor_v3c_20261208"
SALIDA = OUT / "CARTERA_2027.json"
PRE = "docs/research/motor_v3c_20261208/PREREGISTRO.md"
ORIGEN = 20270101
NO_ANTES = dt.date(2027, 1, 1)
CORTE_DATOS = 20261001          # HOLDOUT-A4: nada del caché puede ser de esta fecha o posterior


def hoy_ba() -> dt.date:
    return (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=3)).date()


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception:
        return ""


# K68/K70: XASSET_EQ_GOLD_ROT_63d tiene asset_key MULTI_ASSET pero opera ES y GC con el cierre del M1 de NT8 SIN ajustar el roll
# (generador_v2._weights_cross_asset_v2): es una serie CME sin ajuste, que la regla V3-C declara fuera del pozo, y excluidas_v3c no la ve
# porque filtra por asset_key. Encontrado el 2026-12-11 al reconstruir el pozo en Kaggle. No cambia la cartera 2026 (no estaba elegida:
# sacar una candidata no elegida no altera la selección voraz con topes); en 2027 evita que entre una pieza con saltos de roll.
REGLAS_CME_SIN_AJUSTE = ("XASSET_EQ_GOLD_ROT_63d",)


def excluidas_2027(cat, M) -> np.ndarray:
    return M.excluidas_v3c(cat) | cat["rule_name"].isin(REGLAS_CME_SIN_AJUSTE).to_numpy()


def regenerar(hoy: dt.date | None = None, cache: Callable[[], tuple] | None = None, escribir: bool = True, exigir: bool = True) -> dict:
    hoy = hoy or hoy_ba()
    if hoy < NO_ANTES:
        raise SystemExit(f"la regeneración es el {NO_ANTES} o después (hoy {hoy}); decisión de Nico del 2026-12-11: no se adelanta")
    if escribir and SALIDA.exists():
        raise SystemExit(f"{SALIDA.relative_to(ROOT)} ya existe: la cartera del año no se reescribe")
    if exigir:
        from registro_global import exigir_contada
        exigir_contada(PRE)
    import metasimu_v2_holdout as H
    import motor_v3c_20261208 as M
    cat, z, f, dr, _ = (cache or H._cache)()
    if int(f.max()) >= CORTE_DATOS:
        raise SystemExit(f"el caché tiene fechas ≥ {CORTE_DATOS}: no es el caché sellado de desarrollo")
    R1, TR = z["r1"].astype(np.float64), z["tr"].astype(np.float64)
    excl = excluidas_2027(cat, M)
    sel = M.con_topes(cat, M.pozo(cat, R1, TR, f, dr, ORIGEN, excl))
    if len(sel) == 0:
        raise SystemExit("el pozo quedó vacío: revisar el caché")
    cartera = cat.iloc[sel][["strat_id", "rule_name", "asset_key", "archetype"]].astype(str).to_dict("records")
    previa = json.loads((OUT / "RESULTADO.json").read_text(encoding="utf-8"))["cartera_vigente_V3C_2026"]
    ids_prev = {p["strat_id"] for p in previa}
    from edgelab.metasimu import CACHE_DIR
    shas = {n: _sha(CACHE_DIR / n) for n in ("catalogo_v2.parquet", "universo_v2.npz") if (CACHE_DIR / n).exists()}
    res = dict(origen=ORIGEN, creada=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), commit=_commit(),
               regla="V3-C (motor_v3c_20261208.pozo + con_topes): K 10, ≤ 2 por activo, ≤ 4 por arquetipo, sin CME sin ajuste ni H1 (también XASSET_EQ_GOLD_ROT_63d, que opera ES y GC sin ajuste)",
               datos_hasta_desc_rep=int(f[dr].max()), datos_hasta_cache=int(f.max()), sha256_cache=shas,
               cartera_vigente_V3C_2027=cartera,
               cambio_contra_2026=dict(se_mantienen=sorted(ids_prev & {p["strat_id"] for p in cartera}),
                                       salen=sorted(ids_prev - {p["strat_id"] for p in cartera}),
                                       entran=sorted({p["strat_id"] for p in cartera} - ids_prev)),
               activos_distintos=len({p["asset_key"] for p in cartera}))
    if escribir:
        SALIDA.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"cartera 2027: {len(cartera)} piezas en {res['activos_distintos']} activos → {SALIDA.relative_to(ROOT)}")
        print("siguiente: python tools/forward_mensual.py foto --mes 202701 y commit de CARTERA_2027.json y FOTO_202701.json")
    return res


if __name__ == "__main__":
    regenerar()
