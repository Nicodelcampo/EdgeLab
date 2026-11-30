"""C2VZ_GLOBEX (EF3, sólo meses REP de A5): la señal C2_VZ llevada dentro de la sesión CME, de la apertura de Globex a la apertura regular.

Pre-registro: docs/research/c2vz_intradia_20261130/PREREGISTRO_GLOBEX.md (1 prueba). Señal de C2_VZ al cierre CBOE del día d (sin cambios,
`c2vz_intradia_20261130.senal`). Compra al cierre de la primera vela de la sesión CME que abre después (18:00 ET; el domingo si d es viernes),
stop 0,5 × ATR20 de rangos regulares, salida al cierre de la vela 09:30 ET siguiente. R neto con costos canónicos. Sólo operaciones cuya
salida cae en un mes REP; M1 cortado antes de 2026-10-01.

Uso: python tools/c2vz_globex_20261130.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import c2vz_intradia_20261130 as C  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

OUT = C.OUT


def operaciones(raiz: str, col: str, cb: pd.DataFrame, solo_senal: bool) -> pd.DataFrame:
    m = pd.read_parquet(ROOT / f"data/m1nt8/{raiz}_M1_nonadj_utc.parquet")
    m = m[m.index < "2026-09-30 21:00"]
    m.index = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    s = C.sesiones(raiz)
    c = cb[[col, "vix9d_close"]].dropna()
    sig = C.senal(c[col], c["vix9d_close"])
    fr = costos.friccion_rt_puntos(raiz)
    hm = m.index.hour * 60 + m.index.minute
    ent = m[hm == 1080]                                  # vela 18:00 (apertura de la sesión CME)
    sal = m[hm == 570]                                   # vela 09:30
    ts = m.index.values
    lows = m.low.values
    filas = []
    for d, on in sig.items():
        if solo_senal and not on:
            continue
        i = ent.index.searchsorted(d + pd.Timedelta(hours=18))
        if i >= len(ent):
            break
        te = ent.index[i]
        if (te - d) > pd.Timedelta(days=4):
            continue
        j = sal.index.searchsorted(te)
        if j >= len(sal):
            break
        tx = sal.index[j]
        if (tx - te) > pd.Timedelta(hours=20):
            continue
        dia_x = tx.normalize()
        atr = s.atr.asof(dia_x) if len(s) else np.nan
        if not (atr > 0):
            continue
        e = ent.close.iloc[i]
        stop = C.K_STOP * atr
        a, b = np.searchsorted(ts, te.to_datetime64(), side="right"), np.searchsorted(ts, tx.to_datetime64(), side="right")
        tocado = lows[a:b].min() <= e - stop if b > a else False
        x = e - stop if tocado else sal.close.iloc[j]
        filas.append(dict(raiz=raiz, dia=dia_x, R=(x - e - fr) / stop, R_bruto=(x - e) / stop, bloque=a5_bloque(int(dia_x.strftime("%Y%m%d")))))
    return pd.DataFrame(filas)


def main():
    from registro_global import exigir_contada
    exigir_contada(OUT / "PREREGISTRO_GLOBEX.md")
    cb = pd.read_parquet(ROOT / "data/m1nt8/cboe_volatility_daily.parquet")
    cb = cb[cb.index < "2026-10-01"]
    O = pd.concat([operaciones(r, col, cb, True) for r, col in C.IV.items()])
    O = O[O.bloque == "REP"]
    res = dict(neto=C.stats(O.R.values, O.dia.values), bruto=C.stats(O.R_bruto.values, O.dia.values),
               por_indice={k: C.stats(g.R.values) for k, g in O.groupby("raiz")})
    res["veredicto"] = ("A_FAVOR" if res["neto"].get("p_1c", 1) <= 0.05 else
                        "EN_CONTRA" if res["neto"].get("media", 0) <= 0 else "NO_CONCLUYENTE")
    m = O.assign(mes=pd.to_datetime(O.dia).dt.to_period("M")).groupby("mes").R.sum()
    res["episodios"] = dict(meses=len(m), meses_pos=round(float((m > 0).mean()), 3), peor_mes=round(float(m.min()), 2),
                            por_anio={str(k): round(float(v), 2) for k, v in O.groupby(pd.to_datetime(O.dia).dt.year).R.sum().items()})
    (OUT / "RESULTADO_GLOBEX.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
