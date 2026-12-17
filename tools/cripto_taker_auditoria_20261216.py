#!/usr/bin/env python3
"""CRIPTO_TAKER_AUDITORIA (2026-12-16): XS_TAKER_FLOW_7D_DB congelada, con universo limpio, funding real, deriva y monedas de Bybit.

  python tools/cripto_taker_auditoria_20261216.py     # -> docs/research/cripto_taker_auditoria_20261216/RESULTADO.json
  python tools/cripto_taker_auditoria_20261216.py --mezcla     # posterior, no estaba en el pre-registro -> MEZCLA.json

Sólo DESC+REP: los días HOLDOUT no se usan en ninguna cifra y >= 2026-10-01 no se carga. No usa datos de CME (K68 no aplica)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT), str(ROOT / "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

PRE = "docs/research/cripto_taker_auditoria_20261216/PREREGISTRO.md"
DIR = ROOT / "docs/research/cripto_taker_auditoria_20261216"
F = "XS_TAKER_FLOW_7D_DB"; TOKENIZADAS = {"SNDKUSDT", "SKHYNIXUSDT"}


def funding(idx, cols):
    """Funding sumado por día UTC (fracción); positivo = paga el largo."""
    out = {}
    for s in cols:
        x = pd.read_parquet(ROOT / f"data/crypto_binance_pit_1d/{s}_1d_funding.parquet", columns=["funding"]).funding
        x.index = pd.to_datetime(x.index).tz_localize(None) if x.index.tz is None else x.index.tz_convert("UTC").tz_localize(None)
        out[s] = x[x.index < pd.Timestamp("2026-10-01")].reindex(idx)
    return pd.DataFrame(out, index=idx)


def correr(datos, ret, ok, b_plac=1, atraso=0, desde=None):
    """Corre el motor congelado con DESC y REP juntos; devuelve su resumen y la serie diaria con deriva."""
    from tools.evaluar_cripto_mn_baja_rotacion_20261214 import evaluar_bloque_factor
    blq = np.where(np.isin(datos["bloques"], ["DESC", "REP"]), "DESC", "NO").astype(object)
    if desde: blq[datos["fechas"] < pd.Timestamp(desde)] = "NO"
    d = dict(datos, bloques=blq, ret_fwd=ret, open_valido=datos["open_valido"] & ok, senales={F: datos["senales"][F].shift(atraso)})
    r = evaluar_bloque_factor(d, F, "DESC", b_plac=b_plac, retornar_pesos=True, retornar_diario=True)
    dias = pd.DatetimeIndex(r["dias"]); W = r["pesos"]; R = ret.reindex(dias).fillna(0.0).to_numpy()
    # al otro día los pesos derivaron a w(1+r)/(1+p); volver a w cuesta esa diferencia. Donde la moneda sale, ya la cobra la rotación.
    P = (W * R).sum(1, keepdims=True); sigue = np.vstack([(W[1:] != 0) & (np.sign(W[1:]) == np.sign(W[:-1])), np.zeros((1, W.shape[1]), bool)])
    deriva = (np.abs(W * (1 + R) / (1 + P) - W) * sigue).sum(1)
    s = pd.DataFrame({"bruto": r["df_diario"].R_0bps.to_numpy(), "neto10": r["df_diario"].R.to_numpy(), "deriva": deriva}, index=dias)
    s["rot"] = (s.bruto - s.neto10) / 0.0010
    s["neto"] = s.neto10 - 0.0010 * s.deriva
    s["bloque"] = [datos["bloques"][datos["fechas"].get_loc(x)] for x in dias]
    return r, s, W, R


def medidas(x):
    from edgelab.sdk.stats import bootstrap_p_mensual, mdd_acumulado, sharpe_ic90_bloques
    m = x.groupby(x.index.strftime("%Y-%m")).sum(); v = m.to_numpy(); sh, ic = sharpe_ic90_bloques(v, seed=20261216)
    o = np.sort(v)[::-1]; g = np.random.default_rng(7).normal(v.mean(), v.std(ddof=1), (20000, len(v))); g.sort(axis=1); az = g[:, :-3].mean(1)
    return dict(meses=len(v), pct_anual=round(float(v.mean() * 1200), 1), sharpe=round(float(sh), 2), ic90=[round(float(i), 2) for i in ic],
                p=round(float(bootstrap_p_mensual(v, seed=20261216)), 4), meses_pos=round(float((v > 0).mean()), 2), caida_max_pct=round(float(mdd_acumulado(v) * 100), 1),
                sin3_pct_anual=round(float(o[3:].mean() * 1200), 1), sin3_al_azar_pct_anual=[round(float(q) * 1200, 1) for q in np.quantile(az, [0.05, 0.5, 0.95])])


def combo():
    """CRIPTO_COMBO (taker Bybit, DESC+REP desde 2022) con y sin las dos acciones tokenizadas en el universo."""
    import cripto_pit_v2
    from cripto_prop_hyro_20261215 import series
    from edgelab.holdout import a5_bloque
    def usa(S):
        S = S[S.index >= pd.Timestamp("2022-01-01", tz=S.index.tz)]
        return S.taker[[a5_bloque(int(d.strftime("%Y%m%d"))) in ("DESC", "REP") for d in S.index]]
    estaban = TOKENIZADAS & cripto_pit_v2.TRADFI_EXCLUDE
    cripto_pit_v2.TRADFI_EXCLUDE.difference_update(TOKENIZADAS); a = usa(series(False))
    cripto_pit_v2.TRADFI_EXCLUDE.update(TOKENIZADAS); b = usa(series(False))
    cripto_pit_v2.TRADFI_EXCLUDE.difference_update(TOKENIZADAS - estaban)
    d = b - a
    return dict(con=medidas(a), sin=medidas(b), dias_distintos=int((d.abs() > 1e-9).sum()), meses_distintos=sorted({x.strftime("%Y-%m") for x in d.index[d.abs() > 1e-9]}),
                diferencia_total_pct=round(float(d.sum() * 100), 2))


def mezcla():
    """Diagnóstico posterior: ¿suma algo al lado de CRIPTO_COMBO (sin tokenizadas)? DESC+REP desde 2022."""
    import cripto_pit_v2
    from cripto_prop_hyro_20261215 import elegibles, series
    from tools.evaluar_cripto_mn_4h1d_20261214 import cargar_paneles_diarios
    from tools.evaluar_cripto_mn_baja_rotacion_20261214 import construir_senales_y_universo
    cripto_pit_v2.TRADFI_EXCLUDE.update(TOKENIZADAS); C = series(False).taker; C.index = C.index.tz_localize(None)
    pan = cargar_paneles_diarios(); D = construir_senales_y_universo(pan); ret = D["ret_fwd"]; L = pd.DataFrame(True, ret.index, ret.columns)
    L[sorted(cripto_pit_v2.TRADFI_EXCLUDE & set(ret.columns))] = False; neto = ret - funding(ret.index, ret.columns).fillna(0.0); R = {}
    for nom, ok in (("TAKER_LIMPIO", L), ("TAKER_LIMPIO_BYBIT", elegibles(L, pan["qvol"].shift(1), 1))):
        _, s, _, _ = correr(D, neto, ok, desde="2022-01-01"); x = pd.concat([s.neto.rename("t"), C.rename("c")], axis=1, sort=True).dropna()
        m = x.groupby(x.index.strftime("%Y-%m")).sum(); y = x[x.index.year < 2026]
        R[nom] = dict(corr_dia=round(float(x.corr().iloc[0, 1]), 2), corr_mes=round(float(m.corr().iloc[0, 1]), 2),
                      peso={f"{int(f * 100)}": medidas((1 - f) * x.c + f * x.t) for f in (0, .1, .2, .25, .5)},
                      sin_2026=dict(taker=medidas(y.t), combo=medidas(y.c), mezcla25=medidas(.75 * y.c + .25 * y.t)))
    (DIR / "MEZCLA.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n")


def main():
    from cripto_pit_v2 import TRADFI_EXCLUDE
    from cripto_prop_hyro_20261215 import elegibles
    from edgelab.sdk.stats import bh_fdr
    from registro_global import exigir_contada
    from tools.evaluar_cripto_mn_4h1d_20261214 import cargar_paneles_diarios
    from tools.evaluar_cripto_mn_baja_rotacion_20261214 import construir_senales_y_universo
    exigir_contada(PRE); R = {}
    pan = cargar_paneles_diarios(); D = construir_senales_y_universo(pan); ret = D["ret_fwd"]; cols = ret.columns; idx = ret.index
    todo = pd.DataFrame(True, idx, cols); limpio = todo.copy(); fuera = sorted((set(TRADFI_EXCLUDE) | TOKENIZADAS) & set(cols)); limpio[fuera] = False
    fu = funding(idx, cols); ok = D["open_valido"]; usado = np.isin(D["bloques"], ["DESC", "REP"])
    R["excluidas"] = fuera; R["funding_faltante"] = round(float((fu.isna() & ok)[usado].to_numpy().sum() / ok[usado].to_numpy().sum()), 4)
    neto = ret - fu.fillna(0.0); byb = elegibles(limpio, pan["qvol"].shift(1), 1)
    _, o, _, _ = correr(D, ret, todo); _, u, _, _ = correr(D, ret, limpio); _, fn, _, _ = correr(D, neto, limpio)
    R["escalera"] = {"1_original_10pb": medidas(o.neto10), "2_sin_tokenizadas": medidas(u.neto10), "3_mas_funding": medidas(fn.neto10), "4_mas_deriva": medidas(fn.neto)}
    R["pruebas"] = {}
    for nom, ok_, desde in (("TAKER_LIMPIO", limpio, None), ("TAKER_LIMPIO_BYBIT", byb, "2022-01-01")):
        r, s, W, Rm = correr(D, neto, ok_, b_plac=400, desde=desde); q = medidas(s.neto); q["p_placebo"] = r["p_plac_10bps"]
        q["por_bloque"] = {b: medidas(s.neto[s.bloque == b]) for b in ("DESC", "REP")}
        q["por_anio_pct"] = {int(y): round(float(x.sum() * 100), 1) for y, x in s.neto.groupby(s.index.year)}
        q["rotacion_dia"] = round(float(s.rot.mean()), 3); q["deriva_dia"] = round(float(s.deriva.mean()), 3)
        q["a_0pb"] = medidas(s.bruto); q["a_40pb"] = medidas(s.bruto - 0.0040 * (s.rot + s.deriva))
        fd = fu.reindex(s.index).fillna(0.0).to_numpy(); m12 = s.index.strftime("%Y-%m").nunique() / 12
        q["funding_pct_anual"] = dict(total=round(float(-(W * fd).sum() / m12 * 100), 1), larga=round(float(-(np.maximum(W, 0) * fd).sum() / m12 * 100), 1),
                                      corta=round(float(-(np.minimum(W, 0) * fd).sum() / m12 * 100), 1))
        q["patas_pct_anual"] = dict(larga=round(float((np.maximum(W, 0) * Rm).sum() / m12 * 100), 1), corta=round(float((np.minimum(W, 0) * Rm).sum() / m12 * 100), 1))
        q["recorte20"] = medidas(s.neto + pd.Series((W * (np.clip(Rm, -0.2, 0.2) - Rm)).sum(1), s.index))
        ap = pd.Series((W * Rm).sum(0), cols).sort_values(ascending=False); q["monedas_top"] = {k: round(float(v * 100), 1) for k, v in ap.head(5).items()}
        q["sin_moneda_top"] = medidas(s.neto - pd.Series(W[:, cols.get_loc(ap.index[0])] * Rm[:, cols.get_loc(ap.index[0])], s.index))
        _, at, _, _ = correr(D, neto, ok_, atraso=1, desde=desde); q["atraso_1_dia"] = medidas(at.neto); q["dias"] = len(s)
        R["pruebas"][nom] = q
    ps = R["pruebas"]; pasa, qs = bh_fdr([ps[k]["p"] for k in ps], q=0.10)
    for k, a, b in zip(ps, pasa, qs):
        x = ps[k]; x["q_bh"] = round(float(b), 4)
        x["pasa"] = bool(a and x["p"] <= 0.05 and x["p_placebo"] <= 0.05 and min(v["pct_anual"] for v in x["por_bloque"].values()) > 0 and x["recorte20"]["pct_anual"] > 0)
    R["veredicto"] = "SATELITE_POSIBLE" if all(x["pasa"] for x in ps.values()) else "PESO_0"
    R["combo"] = combo()
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(R, indent=1, ensure_ascii=False, default=float))


if __name__ == "__main__":
    mezcla() if "--mezcla" in sys.argv else main()
