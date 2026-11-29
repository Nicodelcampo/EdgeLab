"""Apertura única del HOLDOUT A5 de `META_SIMULADOR_EDGELAB_V2`: el motor configurado (generador fechado simétrico + P1 Top-10 por t,
pesos iguales, regenerar cada 12 meses, orígenes 2010..2026) en los meses HOLDOUT A5 2010-01 → 2026-09.

Pre-registro: `docs/research/metasimu_v2_holdout_20261129/PREREGISTRO.md`. **BLOQUEADO por K27** (potencia 0,22–0,55 < 0,8): `leer` se
niega a correr sin la autorización escrita de Nico en `AUTORIZACION_K27` (como `tools/canasta_amplia.py holdout_carril2`).

Subcomandos:
  manifiesto  sha256 de los datos que se van a leer (catálogo y barras del caché V2) → MANIFIESTO_DATOS.json
  potencia    plan K27 (holdout_ventanas.plan_potencia) con la serie DESC+REP → PLAN_POTENCIA.json
  ensayo      la misma cadena sobre DESC+REP (caché sellado): reproduce el V2 publicado (16 orígenes: Sharpe 0,853 / timing 0,585)
              y publica la referencia de 17 orígenes y de la variante sin reglas de Carril 2 → ENSAYO_DR.json. No lee holdout.
  leer        apertura: exige autorización, manifiesto intacto y conteo; registra la apertura en HOLDOUT_VENTANAS.jsonl ANTES de
              calcular; verifica paridad del universo regenerado contra el caché en DESC+REP; lee los meses HOLDOUT → RESULTADO.json
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from edgelab.holdout import a5_bloque, a5_meses  # noqa: E402
from edgelab.metasimu import CACHE_DIR  # noqa: E402
from edgelab.metasimu.fechas_publicacion import habilitada  # noqa: E402
from edgelab.metasimu.maquina_tiempo import compute_col_stats  # noqa: E402
from edgelab.research.holdout_ventanas import plan_potencia, registrar_apertura  # noqa: E402

CID = "metasimu_v2_holdout_20261129"
FAMILIA = "META_SIMULADOR_EDGELAB_V2"
OUT = ROOT / "docs/research/metasimu_v2_holdout_20261129"
PRE = OUT / "PREREGISTRO.md"
ORIGENES = tuple(range(2010, 2027))          # regenerar cada 12 meses; 2026 cubre ene–sep
K = 10
EXCLUIR_CARRIL2 = ("D7", "TOM", "TURN_TUE", "IBS")  # familias de reglas de Carril 2 (su HOLDOUT A5 ya se leyó el 2026-11-27)
T_DR_PUBLICADO = 2.96                        # t mensual total, P1 fechado, 16 orígenes, 144 m (V2_RESULTADOS_UNIFICADOS.json)
PUBLICADO_16 = dict(total=0.853, timing=0.585)
FRACCION_EFECTO = 0.5                        # protocolo K27: configuración elegida entre varias → mitad del efecto de desarrollo

# Autorización escrita de Nico que levanta K27 para ESTA apertura (cita textual, fecha y medio). Vacío = bloqueado.
AUTORIZACION_K27 = ""


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def archivos_datos() -> list[Path]:
    return [CACHE_DIR / "catalogo_v2.parquet", *sorted((CACHE_DIR / "barras_v2").glob("*"))]


def manifiesto() -> dict:
    m = {str(p.relative_to(CACHE_DIR)): _sha(p) for p in archivos_datos()}
    (OUT / "MANIFIESTO_DATOS.json").write_text(json.dumps(m, indent=1), encoding="utf-8")
    print(f"{len(m)} archivos congelados")
    return m


def meses_holdout() -> list[tuple[int, int]]:
    return [(y, m) for y in ORIGENES for m, b in sorted(a5_meses(y).items()) if b == "HOLDOUT" and (y, m) < (2026, 10)]


def base(r: str) -> str:
    return r[:-2] if r.endswith(("_L", "_S")) else r


def seleccionar(cat: pd.DataFrame, R1: np.ndarray, TR: np.ndarray, f: np.ndarray, dr: np.ndarray, org: int,
                excluir: tuple[str, ...] = ()) -> np.ndarray:
    """P1 con generador fechado simétrico: Top-K por t sobre los días DESC+REP anteriores al origen (sólo días ya mirados)."""
    gm = ((cat["null_kind"].to_numpy() == "REAL") & cat["is_prior_sym"].to_numpy()
          & np.asarray([habilitada(rn, org) for rn in cat["rule_name"]], dtype=bool))
    if excluir:
        gm &= ~cat["rule_name"].map(base).isin(excluir).to_numpy()
    st = compute_col_stats(R1, TR, (f < org) & dr, f, min_days=160)
    cands = np.flatnonzero(gm & st["ok"].to_numpy())
    return cands[np.argsort(-st["t"].to_numpy()[cands])][:K]


def serie(M: np.ndarray, f: np.ndarray, cal: pd.DatetimeIndex, filas: np.ndarray, sel: np.ndarray) -> pd.Series:
    s = pd.Series(np.nan_to_num(M[np.ix_(filas, sel)], nan=0.0) @ (np.ones(len(sel)) / len(sel)), index=cal[filas])
    return s.groupby(s.index.to_period("M")).sum()


def stats(m: pd.Series) -> dict:
    n = len(m)
    sd = float(m.std(ddof=1))
    t = float(m.mean() / (sd / math.sqrt(n))) if sd > 0 else 0.0
    return dict(meses=n, sh=round(float(math.sqrt(12) * m.mean() / sd), 3) if sd > 0 else 0.0, t=round(t, 2),
                p_1c=round(1 - 0.5 * (1 + math.erf(t / math.sqrt(2))), 4))


def _cache():
    cat = pd.read_parquet(CACHE_DIR / "catalogo_v2.parquet")
    z = np.load(CACHE_DIR / "universo_v2.npz")
    f = z["fechas_int"].astype(np.int64)
    return cat, z, f, z["mask_dr"].astype(bool), pd.to_datetime(f.astype(str), format="%Y%m%d")


def evaluar(cat, R1_sel, TR, f, dr, cal, mats: dict, filas_fn, origenes=ORIGENES, excluir=()) -> dict:
    """Selecciona con R1_sel (sellado, sólo DESC+REP) y evalúa las matrices `mats` en las filas que devuelve `filas_fn(org)`."""
    out = {k: [] for k in mats}
    for org in origenes:
        sel = seleccionar(cat, R1_sel, TR, f, dr, org * 10000 + 101, excluir)
        filas = filas_fn(org)
        if not filas.any():
            continue
        for k, M in mats.items():
            out[k].append(serie(M, f, cal, filas, sel))
    return {k: pd.concat(v) for k, v in out.items()}


def _filas_bloque(f: np.ndarray, bloques: tuple[str, ...]):
    blq = np.asarray([a5_bloque(int(x)) for x in f])
    return lambda org: (f // 10000 == org) & (f < 20261001) & np.isin(blq, bloques)


def potencia() -> dict:
    cat, z, f, dr, cal = _cache()
    R1, TR = z["r1"].astype(np.float64), z["tr"].astype(np.float64)
    m = evaluar(cat, R1, TR, f, dr, cal, {"total": R1}, lambda org: (f // 10000 == org) & dr, ORIGENES[:-1])["total"]
    n = len(meses_holdout())
    planes = {fr: plan_potencia("fijo", float(m.mean()) * fr, float(m.std(ddof=1)), n=n, fuente_efecto=f"DESC+REP 16 orígenes × {fr}")
              for fr in (FRACCION_EFECTO, 1.0)}
    res = dict(meses_holdout=n, media_mensual_dr=float(m.mean()), sd_mensual_dr=float(m.std(ddof=1)),
               planes={str(k): v for k, v in planes.items()},
               nota="La ventana HOLDOUT A5 es historia fija: su N no crece esperando (lo nuevo va al TERMINAL), así que la potencia de "
                    "esta apertura es la misma hoy que en el futuro.")
    (OUT / "PLAN_POTENCIA.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def ensayo() -> dict:
    """Misma cadena sobre DESC+REP (no lee holdout): verifica reproducción del V2 publicado y publica las referencias."""
    cat, z, f, dr, cal = _cache()
    R1, RT, TR = (z[k].astype(np.float64) for k in ("r1", "r_timing", "tr"))
    filas = lambda org: (f // 10000 == org) & dr  # noqa: E731
    r16 = evaluar(cat, R1, TR, f, dr, cal, {"total": R1, "timing": RT}, filas, ORIGENES[:-1])
    for k in ("total", "timing"):
        got = stats(r16[k])["sh"]
        assert abs(got - PUBLICADO_16[k]) < 0.005, f"no reproduce el V2 publicado ({k}: {got} contra {PUBLICADO_16[k]})"
    r17 = evaluar(cat, R1, TR, f, dr, cal, {"total": R1, "timing": RT}, filas)
    rx = evaluar(cat, R1, TR, f, dr, cal, {"total": R1, "timing": RT}, filas, excluir=EXCLUIR_CARRIL2)
    res = {"16_origenes": {k: stats(v) for k, v in r16.items()}, "17_origenes": {k: stats(v) for k, v in r17.items()},
           "17_origenes_sin_reglas_carril2": {k: stats(v) for k, v in rx.items()}}
    (OUT / "ENSAYO_DR.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def veredicto(t: float, media: float) -> str:
    if media <= 0:
        return "EN_CONTRA"
    return "CONFIRMA" if t >= 1.645 else "NO_CONCLUYENTE"


def leer() -> dict:
    if not AUTORIZACION_K27:
        raise SystemExit("BLOQUEADO (K27): potencia 0,22–0,55 < 0,8 con 51 meses HOLDOUT. Hace falta la autorización escrita de Nico en "
                         "AUTORIZACION_K27 (cita, fecha y medio). Ver PREREGISTRO.md §Potencia.")
    from registro_global import exigir_contada
    exigir_contada(PRE)
    congelado = json.loads((OUT / "MANIFIESTO_DATOS.json").read_text(encoding="utf-8"))
    actual = {str(p.relative_to(CACHE_DIR)): _sha(p) for p in archivos_datos()}
    if actual != congelado:
        raise SystemExit("los datos del caché V2 cambiaron desde el pre-registro: no se lee (MANIFIESTO_DATOS.json)")
    plan = json.loads((OUT / "PLAN_POTENCIA.json").read_text(encoding="utf-8"))["planes"][str(FRACCION_EFECTO)]
    plan["problemas_levantados_por_humano"] = plan.pop("problemas")
    plan.update(problemas=[], autorizacion=AUTORIZACION_K27)
    registrar_apertura(FAMILIA, CID, desde=20100101, n_fijo=len(meses_holdout()), plan=plan)  # ANTES de calcular

    from edgelab.metasimu.datos_v2 import load_or_build_bars_v2
    from edgelab.metasimu.generador_v2 import generate_universe_v2
    cat, z, f, dr, cal = _cache()
    R1s, TR = z["r1"].astype(np.float64), z["tr"].astype(np.float64)
    uni = generate_universe_v2(load_or_build_bars_v2(use_cache=True), cal, include_nulls=False, save_h1_pos_dir="NONE",
                               compute_timing_100=True)
    idx = {s: i for i, s in enumerate(uni["cat"]["strat_id"])}
    reales = np.flatnonzero(cat["null_kind"].to_numpy() == "REAL")
    R1 = np.full_like(R1s, np.nan)
    RT = np.full_like(R1s, np.nan)
    for j in reales:
        i = idx[cat["strat_id"].iloc[j]]
        R1[:, j], RT[:, j] = uni["r1"][:, i], uni["r_timing"][:, i]
    dif = float(np.nanmax(np.abs(np.nan_to_num(R1[dr][:, reales]) - np.nan_to_num(R1s[dr][:, reales]))))
    if dif > 1e-5:
        raise SystemExit(f"paridad DESC+REP del universo regenerado contra el caché: {dif:.2e} > 1e-5; no se interpreta")

    filas_ho = _filas_bloque(f, ("HOLDOUT",))
    prin = evaluar(cat, R1s, TR, f, dr, cal, {"total": R1, "timing": RT}, filas_ho)
    sinc2 = evaluar(cat, R1s, TR, f, dr, cal, {"total": R1}, filas_ho, excluir=EXCLUIR_CARRIL2)["total"]
    c2 = pd.read_csv(ROOT / "docs/research/canasta_amplia_20261127/SERIE_CANONICA_CARRIL2.csv.gz")
    c2 = c2[c2["bloque"] == "HOLDOUT"]
    c2m = c2.groupby(pd.to_datetime(c2["fecha"]).dt.to_period("M"))["Carril2_Sell16_Canonica"].sum()
    j = pd.concat([prin["total"], c2m], axis=1, join="outer").fillna(0.0).loc[prin["total"].index]
    X = np.column_stack([np.ones(len(j)), j.iloc[:, 1].to_numpy()])
    b, *_ = np.linalg.lstsq(X, j.iloc[:, 0].to_numpy(), rcond=None)
    resid = pd.Series(j.iloc[:, 0].to_numpy() - b[1] * j.iloc[:, 1].to_numpy(), index=j.index)
    st = stats(prin["total"])
    res = dict(
        familia=FAMILIA, cid=CID, autorizacion=AUTORIZACION_K27, paridad_dr=dif,
        primario=dict(total=st, veredicto=veredicto(st["t"], float(prin["total"].mean()))),
        secundarios=dict(
            timing=stats(prin["timing"]),
            sin_reglas_carril2=stats(sinc2),
            residuo_contra_carril2=dict(stats(resid), beta=round(float(b[1]), 4), corr=round(float(j.corr().iloc[0, 1]), 3)),
            stouffer_dr_holdout=round((T_DR_PUBLICADO + st["t"]) / math.sqrt(2), 2),
        ),
        meses=[str(p) for p in prin["total"].index],
    )
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    fn = dict(manifiesto=manifiesto, potencia=potencia, ensayo=ensayo, leer=leer).get(cmd)
    if fn is None:
        print(__doc__)
        raise SystemExit(2)
    OUT.mkdir(parents=True, exist_ok=True)
    fn()


if __name__ == "__main__":
    main()
