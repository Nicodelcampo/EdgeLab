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
  exceso      adenda ADENDA_K66_FINANCIACION.md: lo mismo con retorno en exceso de caja (r1 − p_daily × rf) → RESULTADO_EXCESO.json
  diseno_pasado  adenda ADENDA_DISENO_EN_EL_PASADO.md: diseñar en cada origen con lo que se sabía y medir congelado hasta hoy
              (exige la apertura registrada y el universo abierto que guarda `leer`) → RESULTADO_DISENO_PASADO.json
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
FRACCION_EFECTO = 0.5
ABIERTO = CACHE_DIR / "universo_v2_holdout_abierto.npz"   # r1/r_timing reales sin máscara, escrito por `leer` después de registrar
ADENDA = OUT / "ADENDA_DISENO_EN_EL_PASADO.md"
VOL_OBJ, DIAS_VOL = 0.10, 756                        # protocolo K27: configuración elegida entre varias → mitad del efecto de desarrollo

# Autorización escrita de Nico que levanta K27 para ESTA apertura (cita textual, fecha y medio). Vacío = bloqueado.
AUTORIZACION_K27 = ("Nico, 2026-11-29, chat de la sesión de Claude Code: «autorizo levantar K27 para la apertura del motor. la idea es "
                    "obtener carteras para aplicar ya»")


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

    np.savez_compressed(ABIERTO, r1=R1.astype(np.float32), r_timing=RT.astype(np.float32))  # dato local (gitignorado), ya abierto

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


def _apertura_registrada() -> bool:
    from edgelab.research.holdout_ventanas import aperturas_vigentes
    return any(r["cid"] == CID for r in aperturas_vigentes(FAMILIA))


def _stats_diarios(d: pd.Series) -> dict:
    """Estadísticas de una serie diaria de retornos (ya escalada): mensual para Sharpe y t, compuesta para acumulado y caída."""
    m = d.groupby(d.index.to_period("M")).sum()
    eq = (1 + d).cumprod()
    anios = d.groupby(d.index.year).sum()
    return dict(stats(m), ret_anual=round(float(m.mean() * 12), 4), acumulado=round(float(eq.iloc[-1] - 1), 4),
                caida_max=round(float((eq / eq.cummax() - 1).min()), 4), pct_anios_pos=round(float((anios > 0).mean()), 3),
                desde=str(d.index.min().date()), hasta=str(d.index.max().date()))


def _diseno(cat, Rsel, Rsize, TR, f, dr, cal, Rev, RTev, bloques=("DESC", "REP", "HOLDOUT")) -> dict:
    """Diseñar en cada origen con `Rsel` (sólo filas DESC+REP), tamaño ex ante con `Rsize` (DESC+REP) y medir congelado con `Rev`/`RTev`."""
    blq = np.asarray([a5_bloque(int(x)) for x in f])
    permitido = np.isin(blq, bloques) & (f < 20261001)
    sel_por, lev_por = {}, {}
    for y in ORIGENES:
        org = y * 10000 + 101
        sel = seleccionar(cat, Rsel, TR, f, dr, org)
        is_rows = np.flatnonzero((f < org) & dr)[-DIAS_VOL:]
        p_is = np.nan_to_num(Rsize[np.ix_(is_rows, sel)], nan=0.0).mean(axis=1)
        sel_por[y], lev_por[y] = sel, VOL_OBJ / (float(p_is.std(ddof=1)) * math.sqrt(252))

    def diaria(M, y, filas):
        return pd.Series(np.nan_to_num(M[np.ix_(filas, sel_por[y])], nan=0.0).mean(axis=1) * lev_por[y], index=cal[filas])

    por_origen, congeladas, antig = {}, {}, {}
    for y in ORIGENES:
        filas = permitido & (f >= y * 10000 + 101)
        d = diaria(Rev, y, filas)
        cadena = pd.concat([diaria(Rev, yy, permitido & (f // 10000 == yy)) for yy in ORIGENES if yy >= y])
        dho = d[blq[filas] == "HOLDOUT"]
        por_origen[str(y)] = dict(congelado=_stats_diarios(d), regenerado_cada_12m=_stats_diarios(cadena),
                                  congelado_solo_holdout=stats(dho.groupby(dho.index.to_period("M")).sum()) if len(dho) else None,
                                  timing_congelado=stats(diaria(RTev, y, filas).pipe(lambda s: s.groupby(s.index.to_period("M")).sum())))
        m = d.groupby(d.index.to_period("M")).sum()
        congeladas[y] = m
        for per, v in m.items():
            antig.setdefault((per.year - y), []).append(v)
    # prueba contada: cada mes, promedio de los diseños de al menos 12 meses de antigüedad
    meses = sorted({p for m in congeladas.values() for p in m.index})
    viejos = pd.Series({p: np.mean([congeladas[y][p] for y in ORIGENES if p in congeladas[y].index and (p.year - y) >= 1])
                        for p in meses if any(p in congeladas[y].index and (p.year - y) >= 1 for y in ORIGENES)})
    st = stats(viejos)
    se = math.sqrt(12 / max(st["meses"], 1))
    prueba = dict(st, ic95_sh=[round(st["sh"] - 1.96 * se, 3), round(st["sh"] + 1.96 * se, 3)], mde_sh_p80=round(2.487 * se, 3),
                  veredicto="DECAE" if viejos.mean() <= 0 else ("SIGUE_RINDIENDO" if st["t"] >= 1.645 else "NO_CONCLUYENTE"))
    curva = {str(k): dict(n_meses=len(v), sh=round(float(np.mean(v) / np.std(v, ddof=1) * math.sqrt(12)), 3) if len(v) > 2 else None,
                          ret_anual=round(float(np.mean(v) * 12), 4)) for k, v in sorted(antig.items())}
    regen_total = pd.concat([diaria(Rev, yy, permitido & (f // 10000 == yy)) for yy in ORIGENES])
    return dict(prueba_contada=prueba, curva_por_antiguedad_anios=curva, por_origen=por_origen,
                regenerado_2010_hoy=_stats_diarios(regen_total), _sel=sel_por, _lev=lev_por)


def _cartera(cat, sel, lev, Rsel, TR, f, dr) -> dict:
    hoy = cat.iloc[sel][["strat_id", "rule_name", "asset_key", "timeframe", "direction_type", "archetype"]]
    st_is = compute_col_stats(Rsel, TR, (f < 20260101) & dr, f, min_days=160)
    hoy = hoy.assign(t_desarrollo=[round(float(st_is["t"].iloc[i]), 2) for i in sel],
                     sh_desarrollo=[round(float(st_is["sh"].iloc[i]), 2) for i in sel])
    return dict(apalancamiento_10pct_vol=round(lev, 3), estrategias=hoy.to_dict("records"))


def diseno_pasado() -> dict:
    if not _apertura_registrada():
        raise SystemExit("la apertura de la familia no está registrada: correr `leer` primero (ADENDA_DISENO_EN_EL_PASADO.md)")
    from registro_global import exigir_contada
    exigir_contada(ADENDA)
    if not ABIERTO.exists():
        raise SystemExit(f"falta {ABIERTO}: lo escribe `leer`")
    cat, z, f, dr, cal = _cache()
    R1s, TR = z["r1"].astype(np.float64), z["tr"].astype(np.float64)
    za = np.load(ABIERTO)
    R1, RT = za["r1"].astype(np.float64), za["r_timing"].astype(np.float64)
    d = _diseno(cat, R1s, R1s, TR, f, dr, cal, R1, RT)
    res = {k: v for k, v in d.items() if not k.startswith("_")}
    res["cartera_vigente_origen_2026"] = _cartera(cat, d["_sel"][2026], d["_lev"][2026], R1s, TR, f, dr)
    (OUT / "RESULTADO_DISENO_PASADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(dict(prueba_contada=res["prueba_contada"], curva=res["curva_por_antiguedad_anios"]), indent=1, ensure_ascii=False))
    return res


def rf_diaria(f: np.ndarray) -> np.ndarray:
    """Letra a 13 semanas (IDX_IRX, %) del día anterior, como tasa diaria (/100/252). K66."""
    d = pd.read_parquet(ROOT / "data/macro_risk_premia/IDX_IRX.parquet")
    if d.index.tz is not None:
        d.index = d.index.tz_convert("America/New_York").tz_localize(None)
    s = pd.to_numeric(d["val"], errors="coerce").groupby(d.index.normalize()).last()
    cal = pd.to_datetime(f.astype(str), format="%Y%m%d")
    return (s.reindex(s.index.union(cal)).ffill().reindex(cal).shift(1).fillna(0.0) / 100.0 / 252.0).to_numpy()


def cobra_rf(cat: pd.DataFrame) -> np.ndarray:
    """K66: sólo las posiciones en ETF (y las canastas de ETF) se financian; futuros CME y FX al contado ya son exceso de caja."""
    from edgelab.metasimu.datos_v2 import ETFS_D1_V2
    return (cat["asset_key"].isin(ETFS_D1_V2) | cat["is_multi_asset"]).to_numpy()


def _holdout(cat, Rsel, TR, f, dr, cal, Rtot, Rtim, t_dr) -> dict:
    filas_ho = _filas_bloque(f, ("HOLDOUT",))
    prin = evaluar(cat, Rsel, TR, f, dr, cal, {"total": Rtot, "timing": Rtim}, filas_ho)
    sinc2 = evaluar(cat, Rsel, TR, f, dr, cal, {"total": Rtot}, filas_ho, excluir=EXCLUIR_CARRIL2)["total"]
    c2 = pd.read_csv(ROOT / "docs/research/canasta_amplia_20261127/SERIE_CANONICA_CARRIL2.csv.gz")
    c2 = c2[c2["bloque"] == "HOLDOUT"]
    c2m = c2.groupby(pd.to_datetime(c2["fecha"]).dt.to_period("M"))["Carril2_Sell16_Canonica"].sum()
    j = pd.concat([prin["total"], c2m], axis=1, join="outer").fillna(0.0).loc[prin["total"].index]
    X = np.column_stack([np.ones(len(j)), j.iloc[:, 1].to_numpy()])
    b, *_ = np.linalg.lstsq(X, j.iloc[:, 0].to_numpy(), rcond=None)
    resid = pd.Series(j.iloc[:, 0].to_numpy() - b[1] * j.iloc[:, 1].to_numpy(), index=j.index)
    st = stats(prin["total"])
    se = math.sqrt(12 / st["meses"])
    return dict(primario=dict(total=dict(st, ic95_sh=[round(st["sh"] - 1.96 * se, 3), round(st["sh"] + 1.96 * se, 3)],
                                         mde_sh_p80=round(2.487 * se, 3)),
                              veredicto=veredicto(st["t"], float(prin["total"].mean()))),
                secundarios=dict(timing=stats(prin["timing"]), sin_reglas_carril2=stats(sinc2),
                                 residuo_contra_carril2=dict(stats(resid), beta=round(float(b[1]), 4), corr=round(float(j.corr().iloc[0, 1]), 3)),
                                 stouffer_dr_holdout=round((t_dr + st["t"]) / math.sqrt(2), 2), t_dr=t_dr))


def exceso() -> dict:
    """ADENDA_K66_FINANCIACION.md: la misma regla, con retornos en exceso de caja (r1 − p_daily × rf) en ETF."""
    if not _apertura_registrada():
        raise SystemExit("la apertura de la familia no está registrada")
    import subprocess
    if subprocess.run(["git", "ls-files", "--error-unmatch", str(OUT / "ADENDA_K66_FINANCIACION.md")], cwd=ROOT,
                      capture_output=True).returncode != 0:
        raise SystemExit("la adenda K66 no está committeada")
    from edgelab.metasimu.datos_v2 import load_or_build_bars_v2
    from edgelab.metasimu.generador_v2 import generate_universe_v2
    cat, z, f, dr, cal = _cache()
    R1s, TR = z["r1"].astype(np.float64), z["tr"].astype(np.float64)
    uni = generate_universe_v2(load_or_build_bars_v2(use_cache=True), cal, include_nulls=False, save_h1_pos_dir="NONE",
                               compute_timing_100=True)
    idx = {s_: i for i, s_ in enumerate(uni["cat"]["strat_id"])}
    reales = np.flatnonzero(cat["null_kind"].to_numpy() == "REAL")
    R1, RT, P = (np.full_like(R1s, np.nan) for _ in range(3))
    for j in reales:
        i = idx[cat["strat_id"].iloc[j]]
        R1[:, j], RT[:, j], P[:, j] = uni["r1"][:, i], uni["r_timing"][:, i], uni["p_daily"][:, i]
    dif = float(np.nanmax(np.abs(np.nan_to_num(R1[dr][:, reales]) - np.nan_to_num(R1s[dr][:, reales]))))
    if dif > 1e-5:
        raise SystemExit(f"paridad DESC+REP {dif:.2e} > 1e-5")
    np.savez_compressed(ABIERTO, r1=R1.astype(np.float32), r_timing=RT.astype(np.float32), p_daily=P.astype(np.float32))
    rf = rf_diaria(f)[:, None] * cobra_rf(cat)[None, :]
    Pn = np.nan_to_num(P)
    RX = R1 - Pn * rf
    blq = np.asarray([a5_bloque(int(x)) for x in f])
    perm = np.isin(blq, ("DESC", "REP", "HOLDOUT")) & (f < 20261001)
    Pbar = np.nanmean(np.where(perm[:, None], P, np.nan), axis=0)
    RTX = RT - (Pn - np.nan_to_num(Pbar)[None, :]) * rf
    RXs = np.where(dr[:, None], RX, np.nan)                   # exceso sólo en DESC+REP (para elegir y dimensionar)
    filas_dr = lambda org: (f // 10000 == org) & dr  # noqa: E731
    dr16_total = evaluar(cat, R1s, TR, f, dr, cal, {"total": R1s}, filas_dr, ORIGENES[:-1])["total"]
    dr16_exc = evaluar(cat, R1s, TR, f, dr, cal, {"total": RXs}, filas_dr, ORIGENES[:-1])["total"]
    t_dr = stats(dr16_exc)["t"]
    ho = _holdout(cat, R1s, TR, f, dr, cal, RX, RTX, t_dr)
    dis = _diseno(cat, R1s, RXs, TR, f, dr, cal, RX, RTX)
    # diagnóstico en DESC+REP: la regla elegida por t del exceso (no se mira su HOLDOUT)
    selx16 = evaluar(cat, RXs, TR, f, dr, cal, {"total": RXs}, filas_dr, ORIGENES[:-1])["total"]
    disx = _diseno(cat, RXs, RXs, TR, f, dr, cal, RXs, RXs, bloques=("DESC", "REP"))  # no lee HOLDOUT
    res = dict(
        adenda="ADENDA_K66_FINANCIACION.md", paridad_dr=dif,
        dr_16_origenes=dict(total_sin_corregir=stats(dr16_total), exceso=stats(dr16_exc)),
        holdout_regla_congelada_en_exceso=ho,
        diseno_en_el_pasado_en_exceso={k: v for k, v in dis.items() if not k.startswith("_")},
        cartera_vigente_regla_congelada=_cartera(cat, dis["_sel"][2026], dis["_lev"][2026], R1s, TR, f, dr),
        diagnostico_dr_seleccion_por_exceso=dict(
            walk_forward_16_origenes=stats(selx16),
            regenerado_2010_hoy_solo_dr=disx["regenerado_2010_hoy"],
            cartera_vigente=_cartera(cat, disx["_sel"][2026], disx["_lev"][2026], RXs, TR, f, dr)),
    )
    (OUT / "RESULTADO_EXCESO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("dr_16_origenes", "holdout_regla_congelada_en_exceso")}, indent=1, ensure_ascii=False))
    print(json.dumps(dict(prueba=res["diseno_en_el_pasado_en_exceso"]["prueba_contada"],
                          regen=res["diseno_en_el_pasado_en_exceso"]["regenerado_2010_hoy"],
                          diag=res["diagnostico_dr_seleccion_por_exceso"]["walk_forward_16_origenes"]), indent=1, ensure_ascii=False))
    return res


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    fn = dict(manifiesto=manifiesto, potencia=potencia, ensayo=ensayo, leer=leer, diseno_pasado=diseno_pasado, exceso=exceso).get(cmd)
    if fn is None:
        print(__doc__)
        raise SystemExit(2)
    OUT.mkdir(parents=True, exist_ok=True)
    fn()


if __name__ == "__main__":
    main()
