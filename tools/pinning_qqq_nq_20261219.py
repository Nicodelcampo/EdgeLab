#!/usr/bin/env python3
"""PINNING_QQQ_NQ_20261219: en días de vencimiento de opciones de QQQ, NQ se acerca por la tarde al strike de mayor interés abierto
del vencimiento del día (cobertura de dealers con gamma alta al vencer; Ni, Pearson y Poteshman 2005; Golez y Jackwerth 2012).

  python tools/pinning_qqq_nq_20261219.py --contar      # sólo frecuencia en DESC, no mira ganancias
  python tools/pinning_qqq_nq_20261219.py --solo-desc   # regla_fija sólo con DESC (REP después, con la potencia del pre-registro)
  python tools/pinning_qqq_nq_20261219.py               # regla_fija con DESC y REP

Datos de opciones: espejo MIT de philippdubach/options-dataset-hist (E:/QQQ_espejo_publico/qqq), fuera del repo; se excluyen las series
ajustadas por la OCC (strikes que no son múltiplo de 0,5). K61: interés abierto de la foto del día hábil anterior; precio de NQ a las
14:00 para elegir y entrar. K68: sesiones de NQ con empalme afuera. Regla y decisión: PREREGISTRO.md de la campaña."""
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

DIR = ROOT / "docs/research/pinning_qqq_nq_20261219"
OPC = Path("E:/QQQ_espejo_publico/qqq")
ENTRADA, SALIDA, VENTANA_PCT, MIN_PB, MAX_PB, PLAC_DTE = 14 * 60, 15 * 60 + 55, 0.01, 10.0, 100.0, (5, 30)


def interes_por_strike() -> pd.DataFrame:
    """OI (calls + puts) por foto, vencimiento y strike estándar; spot de QQQ al cierre de la foto."""
    out = []
    for f in sorted(OPC.glob("options_*.parquet")):
        pf = pq.ParquetFile(f)
        for i in range(pf.num_row_groups):
            t = pf.read_row_group(i, columns=["date", "expiration", "strike", "open_interest"]).to_pandas()
            t = t[(np.abs(t.strike * 2 - np.round(t.strike * 2)) < 1e-6) & (t.open_interest > 0)]
            out.append(t)
    x = pd.concat(out, ignore_index=True); x["date"] = pd.to_datetime(x.date); x["expiration"] = pd.to_datetime(x.expiration)
    x = x.groupby(["date", "expiration", "strike"], as_index=False).open_interest.sum()
    u = pq.read_table(OPC / "underlying_prices.parquet", columns=["date", "close"]).to_pandas(); u["date"] = pd.to_datetime(u.date)
    return x.merge(u.rename(columns={"close": "spot"}), on="date")


def candidatos(bloques: tuple[str, ...]) -> pd.DataFrame:
    """Por día de vencimiento E: precio de NQ a las 14:00 y 15:55, strike de pin (vence E) y strike placebo (vence a 5–30 días), en NQ."""
    X = interes_por_strike()
    S, D = sesiones_y_velas_nt8("NQ", bloques)
    o = D[D.m.isin([ENTRADA, SALIDA])].pivot_table(index="f", columns="m", values="o", aggfunc="first").dropna()
    fotos = np.sort(X.date.unique()); filas = []
    for f, row in o.iterrows():
        if bool(S.empalme.get(f, True)): continue
        dia = pd.Timestamp(str(f)); prev = fotos[fotos < np.datetime64(dia)]
        if len(prev) == 0: continue
        p = pd.Timestamp(prev[-1])
        if (dia - p).days > 4: continue
        prevS = S.index[S.index < f]
        if len(prevS) == 0: continue
        foto = X[X.date == p]
        if foto.empty: continue
        ratio = float(S.c16.loc[prevS[-1]]) / float(foto.spot.iloc[0]); p14 = float(row[ENTRADA])
        cerca = foto[np.abs(foto.strike * ratio / p14 - 1) <= VENTANA_PCT]
        for clase, sel in (("EVENTO", cerca[cerca.expiration == dia]),
                           ("NADA", cerca[((cerca.expiration - dia).dt.days >= PLAC_DTE[0]) & ((cerca.expiration - dia).dt.days <= PLAC_DTE[1])])):
            if sel.empty: continue
            g = sel.groupby("strike").open_interest.sum(); k = float(g.idxmax()) * ratio
            d = np.log(k / p14) * 1e4
            if not (MIN_PB <= abs(d) <= MAX_PB): continue
            filas.append(dict(fecha=int(f), clase=clase, lado=float(np.sign(d)), dist_pb=d, p_ent=p14, p_sal=float(row[SALIDA])))
    return pd.DataFrame(filas)


def reglas(bloques: tuple[str, ...] = ("DESC", "REP")) -> dict[str, pd.DataFrame]:
    x = candidatos(bloques)
    S, D = sesiones_y_velas_nt8("NQ", bloques)
    o = D[D.m.isin([ENTRADA, SALIDA])].pivot_table(index="f", columns="m", values="o", aggfunc="first")
    r = (np.log(o[SALIDA] / o[ENTRADA]) * 1e4).rolling(120, min_periods=60).std().shift(1)   # 1 R = desvío previo de 14:00→15:55, en pb
    x["U"] = x.fecha.map(r); x = x.dropna(subset=["U"])
    bruto_pb = x.lado * np.log(x.p_sal / x.p_ent) * 1e4
    c, ca = (costos.friccion_rt_puntos("NQ", e) / x.p_ent * 1e4 for e in ("base", "adverso"))
    return {"PINNING_NQ": pd.DataFrame(dict(fecha=x.fecha, bloque=[a5_bloque(int(v)) for v in x.fecha], clase=x.clase, lado=x.lado,
                                            dist_pb=x.dist_pb, unidad_pb=x.U, bruto=bruto_pb / x.U, costo=c / x.U, R=(bruto_pb - c) / x.U,
                                            R_adv=(bruto_pb - ca) / x.U, stop=False)).sort_values("fecha", ignore_index=True)}


def contar() -> dict:
    x = candidatos(("DESC",)); S, _ = sesiones_y_velas_nt8("NQ", ("DESC",)); meses = len(set(S.index // 100))
    ev = x[x.clase == "EVENTO"]; m22 = len({v // 100 for v in S.index if v >= 20220101})
    return dict(meses_desc=meses, eventos=len(ev), eventos_mes=round(len(ev) / meses, 2), eventos_2022=int((ev.fecha >= 20220101).sum()),
                eventos_mes_2022=round(float((ev.fecha >= 20220101).sum()) / max(m22, 1), 2), nada=int((x.clase == "NADA").sum()),
                dist_mediana_pb=round(float(ev.dist_pb.abs().median()), 1) if len(ev) else None)


def main():
    a = argparse.ArgumentParser(); a.add_argument("--contar", action="store_true"); a.add_argument("--solo-desc", action="store_true"); k = a.parse_args()
    r = contar() if k.contar else RF.correr(DIR, (lambda: reglas(("DESC",))) if k.solo_desc else reglas)
    print(json.dumps(r, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
