#!/usr/bin/env python3
"""PRIMAS_HOLDOUT_A6: apertura combinada (HOLDOUT-A6-3) del HOLDOUT A5 de las 5 familias de primas que pasaron el tamiz de la fábrica.

Pre-registro: docs/research/primas_holdout_a6_20261209/PREREGISTRO.md. Familias (reglas congeladas con sus parámetros por defecto,
`tools/forward_mensual.FABRICA_PRIMAS`): FAM_CALENDARIO_FLUJOS, FAM_ESTAC_METALES_ENERGIA, FAM_CREDITO_FTQ_ROTACION, FAM_GLOBAL_DUAL_MOM,
FAM_BONOS_METALES_MOM_ACTIVO. Datos: primas diarias de desarrollo (artifacts/datos/primas_diarias_dev_20261208, procedencia) y CME D1
ajustado por roll (K68/K71).

    python tools/primas_holdout_a6.py premuestra     # 2006-07..2010-12 DESC+REP, nunca medido por las fábricas (pre-registro propio)
    python tools/primas_holdout_a6.py correlaciones  # descriptivo DESC+REP contra las patas del libro (no suma pruebas)
    python tools/primas_holdout_a6.py potencia     # sólo DESC+REP: Sharpe por familia y de la canasta, sensibilidad al roll, potencia
    python tools/primas_holdout_a6.py leer         # registra la apertura combinada ANTES de calcular y lee los meses HOLDOUT A5
    python tools/primas_holdout_a6.py corregir     # K77: la misma lectura con DBC en bonos y metales; antes repite la publicada
"""
from __future__ import annotations

import json
import math
import sys
from contextlib import nullcontext
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

OUT = ROOT / "docs/research/primas_holdout_a6_20261209"
PRE = OUT / "PREREGISTRO.md"
CID = "primas_holdout_a6_20261209"
FAMILIAS = ("FAM_CALENDARIO_FLUJOS", "FAM_ESTAC_METALES_ENERGIA", "FAM_CREDITO_FTQ_ROTACION", "FAM_GLOBAL_DUAL_MOM",
            "FAM_BONOS_METALES_MOM_ACTIVO")
FRACCION_EFECTO = 0.5          # elegidas en un tamiz entre varias familias: mitad del efecto de desarrollo (K27)


def series_diarias(ajuste: str | None = None, desde: str = "2011-01-01") -> pd.DataFrame:
    """net_1x diario de las 5 familias, `desde` → 2026-09-30, SIN máscara (quien llama decide qué bloques mira)."""
    from edgelab import fabrica_primas_prop as F1
    from edgelab import fabrica_primas_prop_v2 as F2
    from edgelab import fabrica_frecuente_prop_v4 as F4
    cboe_p = ROOT / "data/m1nt8/cboe_volatility_daily.parquet"
    cboe = pd.read_parquet(cboe_p) if cboe_p.exists() else None
    cme1 = F1.cargar_cme_d1_limpio((*F1.CME_NO_EQ, *F1.CME_EQ), ajuste=ajuste)
    y1 = F1.cargar_primas_yahoo_limpio()
    y2 = F2._cargar_yahoo_v2()
    y4 = F4._cargar_yahoo_v4(fecha_fin=20260930)
    cme2 = {k: cme1[k] for k in ("GC", "SI", "CL")}
    fam = {
        "FAM_CALENDARIO_FLUJOS": F1.generar_familia_calendario(cme1, y1, cboe),
        "FAM_ESTAC_METALES_ENERGIA": F2.generar_estacionalidad_commodities(cme2, y2, cboe),
        "FAM_CREDITO_FTQ_ROTACION": F2.generar_credito_ftq(y2, cboe),
        "FAM_GLOBAL_DUAL_MOM": F2.generar_global_dual_mom(y2, cboe),
        "FAM_BONOS_METALES_MOM_ACTIVO": F4.generar_bonos_metales_mom_activo(y4, cboe),
    }
    df = pd.DataFrame({k: v["net_1x"] for k, v in fam.items()}).sort_index()
    df = df[(df.index >= desde) & (df.index <= "2026-09-30")]
    return df


def bloques(idx: pd.DatetimeIndex) -> np.ndarray:
    from edgelab.holdout import a5_bloque
    return np.asarray([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx])


def mensual(df: pd.DataFrame, mask: np.ndarray) -> pd.DataFrame:
    d = df[mask]
    return d.groupby(d.index.to_period("M")).sum(min_count=1)


def canasta(m: pd.DataFrame) -> pd.Series:
    return m.mean(axis=1, skipna=True)


def _st(s: pd.Series) -> dict:
    s = s.dropna(); sd = float(s.std(ddof=1)); n = len(s)
    sh = float(s.mean() / sd * math.sqrt(12)) if sd > 0 else 0.0
    return dict(meses=n, sharpe=round(sh, 3), t=round(sh * math.sqrt(n / 12), 2))


def potencia() -> dict:
    from edgelab.research.holdout_ventanas import plan_potencia
    res = {}
    for aj in ("razon", "ninguno"):
        df = series_diarias(aj)
        blq = bloques(df.index)
        m = mensual(df, np.isin(blq, ("DESC", "REP")))
        res[aj] = dict(familias={k: _st(m[k]) for k in FAMILIAS}, canasta=_st(canasta(m)), corr_media=round(float(
            m.corr().where(~np.eye(len(FAMILIAS), dtype=bool)).stack().mean()), 3))
        if aj == "razon":
            c = canasta(m)
            meses_ho = sorted(set(pd.Index(df.index[blq == "HOLDOUT"]).to_period("M")))
            plan = plan_potencia("fijo", float(c.mean()) * FRACCION_EFECTO, float(c.std(ddof=1)), n=len(meses_ho),
                                 fuente_efecto=f"canasta de 5 familias, DESC+REP con roll ajustado × {FRACCION_EFECTO}")
            plan_c = plan_potencia("fijo", float(c.mean()), float(c.std(ddof=1)), n=len(meses_ho), fuente_efecto="efecto completo")
            res["plan"], res["plan_efecto_completo"], res["meses_holdout"] = plan, plan_c, len(meses_ho)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "POTENCIA.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))
    return res


def leer() -> dict:
    from registro_global import exigir_contada
    from edgelab.research import holdout_ventanas as HV
    from edgelab.research import lectura_dos_preguntas as L2
    exigir_contada(PRE)
    pot = json.loads((OUT / "POTENCIA.json").read_text(encoding="utf-8"))
    plan = pot["plan"]
    informativa = bool(plan.get("problemas"))
    HV.registrar_apertura_combinada(list(FAMILIAS), CID, 20110101, pot["meses_holdout"], plan=plan, informativa=informativa)  # ANTES
    df = series_diarias("razon")
    blq = bloques(df.index)
    m = mensual(df, blq == "HOLDOUT")
    c = canasta(m)
    fam = L2.leer_familia({k: m[k].dropna().to_numpy() for k in FAMILIAS}, no_usados_para_elegir=True)
    prim = L2.leer_familia({"CANASTA": c.dropna().to_numpy()}, no_usados_para_elegir=True)["CANASTA"]
    from statistics import NormalDist
    ts = [fam[k]["t"] for k in FAMILIAS]
    stouffer = sum(ts) / math.sqrt(len(ts))
    res = dict(cid=CID, informativa=informativa, plan=plan, canasta=dict(_st(c), **{k: prim[k] for k in ("p", "ic90", "mde", "estado")}),
               familias={k: dict(_st(m[k]), estado=fam[k]["estado"], p=fam[k]["p"], ic90=fam[k]["ic90"]) for k in FAMILIAS},
               stouffer=dict(z=round(stouffer, 2), p=round(1 - NormalDist().cdf(stouffer), 4)),
               corr_media_holdout=round(float(m.corr().where(~np.eye(len(FAMILIAS), dtype=bool)).stack().mean()), 3),
               meses=[str(p) for p in c.index], serie_canasta=[round(float(x), 6) for x in c.to_numpy()])
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    m.to_csv(OUT / "SERIES_HOLDOUT_MENSUALES.csv")
    print(json.dumps({k: v for k, v in res.items() if k not in ("meses", "serie_canasta")}, indent=1, ensure_ascii=False, default=str))
    return res


CORREGIDA = ROOT / "docs/research/primas_holdout_corregida_20261230"


def corregir() -> dict:
    """La lectura del 9/12 con la regla completa (K77). Sin prueba ni apertura nueva: corta si no repite primero la publicada."""
    from edgelab import costos
    from edgelab import fabrica_frecuente_prop_v4 as F4
    from edgelab.research import holdout_ventanas as HV
    from edgelab.research import lectura_dos_preguntas as L2
    from edgelab.research import m1_intradia as MI
    from edgelab.sdk.tanda import exigir_subido
    exigir_subido(CORREGIDA, "PLAN.md")
    vieja = json.loads((OUT / "RESULTADO.json").read_text(encoding="utf-8")); mala = FAMILIAS[-1]
    if not any(r.get("tipo") == "correccion" and r.get("cid") == CID for r in HV.leer()):                 # queda registrado ANTES de calcular
      with HV.LIBRO.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(dict(tipo="correccion", familia=mala, cid=CID, motivo="K77: bonos y metales sin DBC; misma regla y mismos meses", plan=str(CORREGIDA.relative_to(ROOT)), autoriza="Nico 2026-12-30"), ensure_ascii=False) + "\n")

    def medir(como_el_9: bool = True) -> pd.DataFrame:
        """`como_el_9`: con los spreads y el reloj de octubre de 2020 de aquel día (después vinieron la corrección de spreads y K76)."""
        reloj = MI.enderezar_reloj
        if como_el_9: MI.enderezar_reloj = lambda t: t
        try:
            with costos.costos_al("2026-12-09") if como_el_9 else nullcontext(): df = series_diarias("razon")
        finally: MI.enderezar_reloj = reloj
        return mensual(df, bloques(df.index) == "HOLDOUT")
    completa = F4.BONOS_METALES_ETFS; F4.BONOS_METALES_ETFS = tuple(k for k in completa if k != "DBC")
    try: cinco = medir()
    finally: F4.BONOS_METALES_ETFS = completa
    lejos = float(np.abs(canasta(cinco).to_numpy() - np.asarray(vieja["serie_canasta"])).max()) if [str(x) for x in cinco.index] == vieja["meses"] else math.inf
    if lejos > 1e-5: raise RuntimeError(f"con cinco fondos no se repite la lectura publicada (diferencia {lejos}): no se informa nada")
    seis = medir(); otras = list(FAMILIAS[:-1])
    if not seis[otras].equals(cinco[otras]): raise RuntimeError("cambió una familia que no tenía el defecto")

    def resumen(m: pd.DataFrame) -> dict:
        c = canasta(m); fam = L2.leer_familia({k: m[k].dropna().to_numpy() for k in FAMILIAS}, no_usados_para_elegir=True); prim = L2.leer_familia({"CANASTA": c.to_numpy()}, no_usados_para_elegir=True)["CANASTA"]
        an = c.groupby(c.index.year).sum()
        return dict(canasta=dict(_st(c), **{k: prim[k] for k in ("p", "ic90", "mde", "estado")}), familias={k: dict(_st(m[k]), **{x: fam[k][x] for x in ("estado", "p", "ic90")}) for k in FAMILIAS},
                    por_mes=round(float(c.mean()), 5), meses_a_favor=round(float((c > 0).mean()), 3), anios_a_favor=f"{int((an > 0).sum())}/{len(an)}", sin_2020_2025_2026=_st(c[~c.index.year.isin((2020, 2025, 2026))]))
    res = dict(cid=CID, control_diferencia_maxima=lejos, cinco_fondos=resumen(cinco), seis_fondos=resumen(seis), seis_fondos_todo_corregido=resumen(medir(como_el_9=False)), parecido_familia=round(float(seis[mala].corr(cinco[mala])), 4), parecido_canasta=round(float(canasta(seis).corr(canasta(cinco))), 4))
    (CORREGIDA / "MEDIDAS.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False)); return res


PRE_DIR = ROOT / "docs/research/primas_premuestra_20261209"
CID_PRE = "primas_premuestra_20261209"


def premuestra() -> dict:
    """Pre-muestra 2006-07 → 2010-12, sólo meses DESC+REP (las fábricas midieron desde 2011; HOLDOUT de esos años sigue sellado).
    Cada familia entra desde su primer mes con retorno distinto de cero (calentamiento); la canasta promedia las activas."""
    from edgelab.research.lectura_dos_preguntas import leer_familia
    from registro_global import exigir_contada
    exigir_contada(PRE_DIR / "PREREGISTRO.md")
    df = series_diarias(desde="2006-07-01")
    df = df[df.index <= "2010-12-31"]
    blq = bloques(df.index)
    m = mensual(df, np.isin(blq, ("DESC", "REP")))
    for k in FAMILIAS:                                  # calentamiento: NaN hasta el primer mes con retorno
        nz = m[k].fillna(0).ne(0)
        if nz.any(): m.loc[m.index < m.index[nz.argmax()], k] = np.nan
        else: m[k] = np.nan
    c = canasta(m).dropna()
    prim = leer_familia({"CANASTA": c.to_numpy()}, no_usados_para_elegir=True, q=0.05)["CANASTA"]
    fam = leer_familia({k: m[k].dropna().to_numpy() for k in FAMILIAS if m[k].notna().sum() >= 12},
                       no_usados_para_elegir=True, q=0.10)
    res = dict(cid=CID_PRE, ventana="2006-07..2010-12 DESC+REP", canasta=dict(_st(c), **{k: prim[k] for k in ("p", "ic90", "mde", "estado")}),
               familias={k: dict(_st(m[k]), inicio=str(m[k].first_valid_index()), **{x: fam[k][x] for x in ("estado", "p", "ic90")})
                         for k in fam},
               meses=[str(p) for p in c.index], serie_canasta=[round(float(x), 6) for x in c.to_numpy()])
    PRE_DIR.mkdir(parents=True, exist_ok=True)
    (PRE_DIR / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k not in ("meses", "serie_canasta")}, indent=1, ensure_ascii=False, default=str))
    return res


def correlaciones() -> dict:
    """Descriptivo, sólo DESC+REP (no suma pruebas): correlación mensual de la canasta con las patas del libro, para las vías."""
    sys.path.insert(0, str(ROOT / "tools"))
    import correlaciones_vias_20261129 as CV
    df = series_diarias()
    c = canasta(mensual(df, np.isin(bloques(df.index), ("DESC", "REP"))))
    patas = {k: v for k, v in CV.series().items() if k != "MOTOR_V2"}
    v3c = pd.read_csv(ROOT / "docs/research/motor_v3c_20261208/SERIES_MENSUALES.csv", index_col=0)["V3-C"]
    v3c.index = pd.PeriodIndex(v3c.index, freq="M")
    patas["MOTOR_V2"] = v3c
    res = {f"PRIMAS_CANASTA|{k}": CV.corr_ic(c, v) for k, v in patas.items()}
    (OUT / "CORRELACIONES.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


if __name__ == "__main__":
    {"potencia": potencia, "leer": leer, "correlaciones": correlaciones, "premuestra": premuestra, "corregir": corregir}[sys.argv[1]]()
