"""Réplica en REP (una lectura) de la combinación de filtros en RQ5, ZB-NQ y TT-NQ (PREREGISTRO_COMBINADOS_REP.md).

  python tools/filtros_combinados_rep.py preparar   # target-free: condiciones con historia DESC + REP (nunca HOLDOUT), cache aparte
  python tools/filtros_combinados_rep.py contar     # operaciones REP por serie, sin leer R
  python tools/filtros_combinados_rep.py correr     # pesos aprendidos en todo DESC, congelados, aplicados a REP

Los pesos se aprenden con las condiciones DESC de siempre (cache de los lotes). En REP las condiciones se calculan con historia DESC + REP
(los percentiles y medias de una sesión REP necesitan las sesiones previas, que en A5 alternan DESC y REP). Nulo: las condiciones REP de
cada mercado se permutan en bloques de 3 meses REP con los pesos fijos.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
import filtros_combinados as FC  # noqa: E402
import filtros_masivos_correr as FMC  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.research import filtros_masivos as FM  # noqa: E402

SERIES = ("RQ5", "ZB-NQ", "TT-NQ")
CACHE_REP = FMC.CACHE / "rep_desc_y_rep"
N_NULO, SEMILLA = 2000, 20261214


def _sesiones(bloques, desde=20050101, hasta=20260930):
    import datetime as dt
    d, fin, out = dt.date(desde // 10000, desde // 100 % 100, desde % 100), dt.date(hasta // 10000, hasta // 100 % 100, hasta % 100), []
    while d <= fin:
        i = d.year * 10000 + d.month * 100 + d.day
        if d.weekday() < 5 and a5_bloque(i) in bloques: out.append(i)
        d += dt.timedelta(days=1)
    return np.asarray(out, np.int64)


def preparar():
    import amplitud_es_emd as AMP
    FMC.sesiones_desc = lambda desde=20050101, hasta=20260930: _sesiones(("DESC", "REP"), desde, hasta)
    FMC.CACHE = CACHE_REP
    for L in (1, 2):
        FMC.LOTE = L; FMC.ATH = {k: v for k, v in FMC.ATH.items() if v[1] == "NQ"} if L == 1 else FMC.ATH; FMC.preparar()
    AMP.condiciones(); FMC.LOTE = 3; FMC.preparar_l3()


def ops_rep(nombre: str) -> pd.DataFrame:
    if nombre in FMC.LOTE2: return FMC.serie_l2(nombre, bloque="REP")
    arch, mk, hora, _ = FMC.ATH[nombre]
    assert hora is None
    d = pd.read_csv(FMC.OPS_DIR / f"{arch}_REP.csv.gz")
    ts = pd.to_datetime(d["entrada"]); ses = FMC.CC.fecha_operativa(ts)
    o = pd.DataFrame(dict(mercado=mk, sesion=ses, ts_entrada=ts, r_neto=d["R"].astype(float)))
    rep = np.array([a5_bloque(int(x)) == "REP" for x in o["sesion"]])
    return FM.validar_operaciones(o[rep], bloque="REP")


_CR = {}


def cond_rep(L: int) -> pd.DataFrame:
    if L not in _CR:
        C = pd.read_parquet(CACHE_REP / f"condiciones_lote{L}.parquet")
        _CR[L] = C[np.array([a5_bloque(int(f)) == "REP" for f in C["fecha"]])].reset_index(drop=True)
    return _CR[L]


def contar():
    for s in SERIES:
        o = ops_rep(s); print(s, len(o), "ops REP,", o["mes"].nunique(), "meses")


def correr():
    celdas = FC.celdas_por_serie(); filas = []
    for nombre in SERIES:
        cel = celdas[nombre]
        od, _, dd, pd_ = FC.armar(nombre, cel)                                   # DESC: aprende los pesos congelados
        Xd = FC.matriz(len(od), len(cel), dd, pd_); rd = od["r_neto"].to_numpy(float)
        w = FC.pesos(rd, (Xd == 1).astype(float), (Xd == 0).astype(float), np.ones(len(rd)))
        orp = ops_rep(nombre)
        o, _, dr, pr = FC.armar(nombre, cel, ops=orp, condf=cond_rep)
        r = o["r_neto"].to_numpy(float); mes = o["mes"].to_numpy(); meses = np.unique(mes)
        tom = FC.votos(FC.matriz(len(r), len(cel), dr, pr)) @ w >= 0
        sh0 = FC.sharpe_mes(r, mes, meses); sh1 = FC.sharpe_mes(np.where(tom, r, 0.0), mes, meses); obs = sh1 - sh0
        rng = np.random.default_rng(SEMILLA + sum(map(ord, nombre))); nulo = np.empty(N_NULO)
        for b in range(N_NULO):
            src = {m: FM.permutacion_indices(d["B"], rng, len(d["fechas"])) for m, d in pr.items()}
            tb = FC.votos(FC.matriz(len(r), len(cel), dr, pr, src)) @ w >= 0
            nulo[b] = FC.sharpe_mes(np.where(tb, r, 0.0), mes, meses) - sh0
        p = float((1 + (nulo >= obs).sum()) / (N_NULO + 1))
        filas.append(dict(serie=nombre, n=len(r), meses=len(meses), filtros_con_voto=int((w != 0).sum()), frac_tomada=float(tom.mean()),
                          media_madre=float(r.mean()), media_filtrada=float(r[tom].mean()) if tom.any() else np.nan,
                          sharpe_madre=sh0, sharpe_filtrado=sh1, dif_sharpe=obs, p=p))
        print(json.dumps(filas[-1]), flush=True)
    R = pd.DataFrame(filas); R["bh"] = FM.bh(R.p.to_numpy(), 0.10)
    R["veredicto"] = np.where(R.dif_sharpe <= 0, "REFUTA",
                              np.where(R.bh & (R.sharpe_filtrado > 0), "CONFIRMA", "SIN_POTENCIA"))
    R.to_csv(FMC.OUT / "RESULTADO_COMBINADOS_REP.csv", index=False); print(R.to_string())


if __name__ == "__main__":
    {"preparar": preparar, "contar": contar, "correr": correr}[sys.argv[1]]()
