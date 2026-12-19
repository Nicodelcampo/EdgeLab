#!/usr/bin/env python3
"""REZAGO_NOCTURNO_CHICOS_20261219: en la sesión nocturna de CME, cuando ES da un impulso de 5 minutos y el índice chico (RTY o EMD) no
lo acompaña, comprar o vender el chico en la dirección de ES y salir 15 minutos después.

  python tools/rezago_nocturno_chicos_20261219.py --contar   # sólo frecuencia por mes, no mira ganancias
  python tools/rezago_nocturno_chicos_20261219.py            # corre la campaña con edgelab.sdk.regla_fija (DESC, y REP de las nominadas)

K68: excluye sesiones con empalme en cualquiera de los dos mercados. Regla y decisión: docs/research/rezago_nocturno_chicos_20261219/PREREGISTRO.md."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

from edgelab import costos  # noqa: E402
from edgelab.sdk.datos import sesiones_y_velas_nt8  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402

DIR = ROOT / "docs/research/rezago_nocturno_chicos_20261219"
CHICOS = ("RTY", "EMD")
DESDE_M, HASTA_M = 18 * 60 + 30, 8 * 60 + 30          # ventana nocturna NY: 18:30 → 08:30
H_IMP, H_SAL, ESPERA, TOL = 5, 15, 30, 3              # impulso de 5 min, salida a 15 min, 30 min sin nuevo evento, tolerancia de velas
K_SIGMA, FRAC_ACOMP = 3.0, 0.5                        # impulso >= 3 desvíos de ES; el chico acompaña menos de la mitad de beta·r_ES
VENT_SIGMA, VENT_BETA = 20, 60                        # sesiones previas para el desvío de ES y para beta (causales)


def _nocturna(m: np.ndarray) -> np.ndarray: return (m >= DESDE_M) | (m <= HASTA_M)


def _grilla(sym: str, bloques: tuple[str, ...]) -> tuple[pd.DataFrame, pd.DataFrame]:
    S, D = sesiones_y_velas_nt8(sym, bloques)
    D = D[_nocturna(D.m.to_numpy())]
    return S, D.set_index("t")


def eventos(chico: str, bloques: tuple[str, ...] = ("DESC", "REP")) -> pd.DataFrame:
    """Una fila por impulso de ES en la noche, con la respuesta del chico, su clase y la operación (entrada y salida por apertura)."""
    SE, E = _grilla("ES", bloques); SC, C = _grilla(chico, bloques)
    malas = set(SE.index[SE.empalme.astype(bool)]) | set(SC.index[SC.empalme.astype(bool)])
    out = []
    for f, e in E.groupby("f"):
        if f in malas or f not in SC.index: continue
        c = C[C.f == f]
        if len(e) < 60 or len(c) < 10: continue
        idx = pd.date_range(e.index.min(), e.index.max(), freq="1min")
        ce = e.c.reindex(idx).ffill(); cc = c.c.reindex(idx).ffill()       # precio vigente: el chico puede no operar en ese minuto
        oc = c.o.reindex(idx)                                              # apertura real del chico, NaN si no operó
        re_ = np.log(ce / ce.shift(H_IMP)) * 1e4; rc = np.log(cc / cc.shift(H_IMP)) * 1e4
        out.append(pd.DataFrame(dict(f=f, re=re_, rc=rc, pc=cc, oc=oc), index=idx))
    X = pd.concat(out)
    # desvío de ES y beta del chico, de sesiones previas (causal): estadísticos por sesión y luego ventana móvil corrida una sesión
    g = X.dropna(subset=["re", "rc"]).groupby("f")
    por = pd.DataFrame(dict(v=g.re.apply(lambda s: float((s.iloc[::H_IMP] ** 2).mean())),
                            cov=g.apply(lambda d: float((d.re.iloc[::H_IMP] * d.rc.iloc[::H_IMP]).mean())), n=g.re.apply(lambda s: len(s.iloc[::H_IMP]))))
    por["sigma"] = np.sqrt(por.v.rolling(VENT_SIGMA, min_periods=10).mean().shift(1))
    por["beta"] = (por["cov"].rolling(VENT_BETA, min_periods=30).mean() / por.v.rolling(VENT_BETA, min_periods=30).mean()).shift(1)
    X = X.join(por[["sigma", "beta"]], on="f")
    filas, ult = [], pd.Timestamp.min
    imp = X[(X.re.abs() >= K_SIGMA * X.sigma) & X.beta.notna() & X.rc.notna()]
    for t, r in imp.iterrows():
        if t < ult + pd.Timedelta(minutes=ESPERA): continue
        ult = t; lado = float(np.sign(r.re)); esperado = r.beta * r.re
        acompana = lado * r.rc >= FRAC_ACOMP * lado * esperado
        dia = X[X.f == r.f]
        ent = dia.oc.loc[t + pd.Timedelta(minutes=1): t + pd.Timedelta(minutes=TOL)].dropna()
        if ent.empty: continue
        te = ent.index[0]; sal = dia.oc.loc[te + pd.Timedelta(minutes=H_SAL): te + pd.Timedelta(minutes=H_SAL + TOL)].dropna()
        if sal.empty: continue
        filas.append(dict(t=t, f=int(r.f), lado=lado, z=r.re / r.sigma, beta=r.beta, re=r.re, rc=r.rc, clase="NADA" if acompana else "EVENTO",
                          p_ent=float(ent.iloc[0]), p_sal=float(sal.iloc[0])))
    return pd.DataFrame(filas)


def reglas() -> dict[str, pd.DataFrame]:
    from edgelab.holdout import a5_bloque
    out = {}
    for ch in CHICOS:
        x = eventos(ch)
        if x.empty: continue
        bruto_pb = x.lado * np.log(x.p_sal / x.p_ent) * 1e4
        unidad = (x.re / x.z).abs() * np.sqrt(H_SAL / H_IMP)   # 1 R = desvío previo de 5 min de ES llevado a 15 min, en pb
        c, ca = (costos.friccion_rt_puntos(ch, e) / x.p_ent * 1e4 for e in ("base", "adverso"))
        out[f"{ch}_REZAGO"] = pd.DataFrame(dict(fecha=x.f, bloque=[a5_bloque(int(v)) for v in x.f], clase=x.clase, lado=x.lado, z=x.z, beta=x.beta,
                                                unidad_pb=unidad, bruto=bruto_pb / unidad, costo=c / unidad, R=(bruto_pb - c) / unidad,
                                                R_adv=(bruto_pb - ca) / unidad, stop=False)).reset_index(drop=True)
    return out


def contar() -> dict:
    """Sólo frecuencia en DESC: eventos y no-eventos por mes. No calcula precios de salida contra entrada."""
    res = {}
    for ch in CHICOS:
        x = eventos(ch, ("DESC",))
        if x.empty: res[ch] = "sin eventos"; continue
        meses = pd.Series(x.f // 100).nunique()
        res[ch] = dict(desde=int(x.f.min()), hasta=int(x.f.max()), meses=int(meses), impulsos=len(x), eventos=int((x.clase == "EVENTO").sum()),
                       eventos_mes=round(float((x.clase == "EVENTO").sum()) / meses, 2), nada_mes=round(float((x.clase == "NADA").sum()) / meses, 2))
    return res


def main():
    a = argparse.ArgumentParser(); a.add_argument("--contar", action="store_true"); k = a.parse_args()
    print(json.dumps(contar() if k.contar else RF.correr(DIR, reglas), indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
