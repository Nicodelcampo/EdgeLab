#!/usr/bin/env python3
"""GEX_MUROS_NQ_20261219: los muros de gamma de las opciones de QQQ (foto de cierre de D−1) como freno intradía en NQ el día D.

Muro de calls = strike con mayor GEX de calls por encima del cierre; muro de puts = strike con mayor GEX de puts por debajo
(GEX = gamma × OI × 100 × S² × 1 %, vencimientos de 1 a 45 días). Se llevan a NQ con NQ/QQQ del cierre de D−1. Primer toque del día
(09:35–14:55 NY): en el muro de puts se compra, en el de calls se vende, al precio del muro; salida a la apertura 60 min después.
Placebo (`NADA`): la misma regla en muros movidos +100 y −100 puntos de NQ (control del documento de Alvaroo).

  python tools/gex_muros_nq_20261219.py --contar   # sólo frecuencia en DESC, no mira ganancias
  python tools/gex_muros_nq_20261219.py            # edgelab.sdk.regla_fija (DESC; REP sólo con la potencia del pre-registro)

Datos de opciones: espejo MIT de philippdubach/options-dataset-hist (E:/QQQ_espejo_publico/qqq, validado 2026-12-19), fuera del repo.
K61: muros con la foto de D−1. K68: sesiones de NQ con empalme afuera. Regla y decisión: PREREGISTRO.md de la campaña."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk.datos import sesiones_y_velas_nt8  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402

DIR = ROOT / "docs/research/gex_muros_nq_20261219"
OPC = Path("E:/QQQ_espejo_publico/qqq")
DTE_MAX, DESDE_M, HASTA_M, SALIDA_MIN, CORRIMIENTO = 45, 9 * 60 + 35, 14 * 60 + 55, 60, 100.0


def muros() -> pd.DataFrame:
    """Por fecha de foto (cierre): spot QQQ, muro de calls y muro de puts (en precio de QQQ)."""
    out = []
    for f in sorted(OPC.glob("options_*.parquet")):
        pf = pq.ParquetFile(f)
        for i in range(pf.num_row_groups):
            t = pf.read_row_group(i, columns=["date", "expiration", "strike", "type", "open_interest", "gamma"]).to_pandas()
            out.append(t)
    x = pd.concat(out, ignore_index=True)
    x["date"] = pd.to_datetime(x.date); x["expiration"] = pd.to_datetime(x.expiration)
    dte = (x.expiration - x.date).dt.days; x = x[(dte >= 1) & (dte <= DTE_MAX) & (x.open_interest > 0)]
    u = pq.read_table(OPC / "underlying_prices.parquet", columns=["date", "close"]).to_pandas(); u["date"] = pd.to_datetime(u.date)
    x = x.merge(u.rename(columns={"close": "spot"}), on="date")
    x["gex"] = x.gamma * x.open_interest * 100 * x.spot ** 2 * 0.01
    g = x.groupby(["date", "type", "strike"]).gex.sum().reset_index().merge(u.rename(columns={"close": "spot"}), on="date")
    def lado(tipo, arriba):
        s = g[(g.type.str.lower().str.startswith(tipo)) & ((g.strike > g.spot) if arriba else (g.strike < g.spot))]
        return s.loc[s.groupby("date").gex.idxmax(), ["date", "strike"]].set_index("date").strike
    return pd.DataFrame(dict(spot=u.set_index("date").close, muro_call=lado("c", True), muro_put=lado("p", False))).dropna()


def toques(bloques: tuple[str, ...]) -> pd.DataFrame:
    """Primer toque de cada muro (real y corrido ±100) por sesión de NQ; precio de entrada = muro, salida = apertura 60 min después."""
    S, D = sesiones_y_velas_nt8("NQ", bloques)
    M = muros(); fechas = M.index
    c16 = S.c16 if "c16" in S else S.c
    filas = []
    for f, d in D[(D.m >= DESDE_M) & (D.m <= HASTA_M + SALIDA_MIN)].groupby("f"):
        if bool(S.empalme.get(f, True)): continue
        dia = pd.Timestamp(str(f)); prev = fechas[fechas < dia]
        if len(prev) == 0 or (dia - prev[-1]).days > 4: continue
        p = prev[-1]; S_prev = S.index[S.index < f]
        if len(S_prev) == 0: continue
        ratio = float(c16.loc[S_prev[-1]]) / float(M.spot.loc[p])          # NQ/QQQ al cierre de D−1
        o, h, l, m = d.o.to_numpy(), d.h.to_numpy(), d.l.to_numpy(), d.m.to_numpy()
        entra = m <= HASTA_M
        for nombre, nivel0, lado in (("put", M.muro_put.loc[p] * ratio, 1.0), ("call", M.muro_call.loc[p] * ratio, -1.0)):
            for clase, nivel in (("EVENTO", nivel0), ("NADA", nivel0 + CORRIMIENTO), ("NADA", nivel0 - CORRIMIENTO)):
                apertura = o[0]
                if (lado > 0 and apertura <= nivel) or (lado < 0 and apertura >= nivel): continue   # el día abre del otro lado: no hay toque desde afuera
                toca = np.flatnonzero(entra & ((l <= nivel) if lado > 0 else (h >= nivel)))
                if toca.size == 0: continue
                i = int(toca[0]); j = np.flatnonzero(m >= m[i] + SALIDA_MIN)
                if j.size == 0: continue
                filas.append(dict(fecha=int(f), muro=nombre, clase=clase, lado=lado, nivel=nivel, p_ent=float(min(nivel, o[i]) if lado > 0 else max(nivel, o[i])),
                                  p_sal=float(o[j[0]]), dist_pb=abs(np.log(nivel / apertura)) * 1e4))
    return pd.DataFrame(filas)


def reglas(bloques: tuple[str, ...] = ("DESC", "REP")) -> dict[str, pd.DataFrame]:
    x = toques(bloques)
    S, _ = sesiones_y_velas_nt8("NQ", bloques)
    u = (np.log(S.c / S.o) * 1e4).rolling(120, min_periods=60).std().shift(1) / np.sqrt(6.5)   # 1 R ≈ desvío de 1 hora de la sesión, en pb
    x["U"] = x.fecha.map(u); x = x.dropna(subset=["U"])
    bruto_pb = x.lado * np.log(x.p_sal / x.p_ent) * 1e4
    c, ca = (costos.friccion_rt_puntos("NQ", e) / x.p_ent * 1e4 for e in ("base", "adverso"))
    return {"GEX_MUROS_NQ": pd.DataFrame(dict(fecha=x.fecha, bloque=[a5_bloque(int(v)) for v in x.fecha], clase=x.clase, muro=x.muro, lado=x.lado,
                                              unidad_pb=x.U, bruto=bruto_pb / x.U, costo=c / x.U, R=(bruto_pb - c) / x.U, R_adv=(bruto_pb - ca) / x.U,
                                              stop=False)).sort_values("fecha", ignore_index=True)}


def contar() -> dict:
    x = toques(("DESC",)); meses = (x.fecha // 100).nunique()
    ev = x[x.clase == "EVENTO"]
    return dict(meses=int(meses), eventos=len(ev), eventos_mes=round(len(ev) / meses, 2), por_muro=ev.groupby("muro").size().to_dict(),
                nada=int((x.clase == "NADA").sum()), dist_mediana_pb=round(float(ev.dist_pb.median()), 1) if len(ev) else None)


def main():
    a = argparse.ArgumentParser(); a.add_argument("--contar", action="store_true"); a.add_argument("--solo-desc", action="store_true"); k = a.parse_args()
    if k.contar: r = contar()
    else: r = RF.correr(DIR, (lambda: reglas(("DESC",))) if k.solo_desc else reglas)
    print(json.dumps(r, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
