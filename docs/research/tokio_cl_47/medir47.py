"""DESC. K68 CL intrasesión con exclusión de empalmes del SDK."""

import os
import sys
from pathlib import Path
import pandas as pd
import numpy as np

D = Path(__file__).resolve().parent
P = D.parent / "tokio_cl_46"
sys.path.insert(0, str(P))
from medir import muestra, mascara_a5_desc, Q, costos, intervalo


def guardar(x, n):
    x.to_csv(D / (n + "47.csv"), index=False, float_format="%.7f")


def previos():
    for p in sorted(Path(os.environ["TICKS45"]).glob("USDJPY_ticks*.parquet")):
        t = pd.read_parquet(p, columns=["time_utc_ns"]).time_utc_ns
        dia = pd.to_datetime(t, utc=True).dt.normalize()
        if not mascara_a5_desc(pd.DatetimeIndex(dia.unique()).strftime("%Y%m%d")).all():
            raise ValueError("Fuera de DESC")
        x = pd.read_parquet(p, columns=["time_utc_ns", "bid", "ask"])
        for d, g in x.groupby(dia.to_numpy()):
            ts, b, a = (g[k].to_numpy() for k in ["time_utc_ns", "bid", "ask"])
            if (np.diff(ts) < 0).any():
                raise ValueError("Desorden")
            bi, ai = muestra(ts, b, a, d.value + np.array([3000, 3299]) * 10**9)
            yield dict(
                sesion=int(d.strftime("%Y%m%d")),
                previo=np.diff(bi + ai)[0] / 20000,
                spread=(ai[1] - bi[1]) / 10000,
            )


def fx():
    a = pd.read_csv(P / "TOKIO_DIAS46.csv").query("minuto==55")
    b = a.query("escenario=='puntas'")[
        ["sesion", "tipo", "peor", "ausentes", "acierto"]
    ]
    x = b.merge(
        a.query("escenario=='medio'")[["sesion", "acierto"]].rename(
            columns={"acierto": "medio"}
        ),
        validate="1:1",
        on="sesion",
    )
    x = x.merge(pd.DataFrame(previos()), on="sesion", how="left", validate="1:1")
    assert len(x) == 1480 and mascara_a5_desc(x.sesion).all()
    x["grupo"] = np.where(x.tipo == "control", "control", "pago")
    return x.sort_values("sesion")


def cortes(x):
    yield "todo", x
    yield "antes", x[x.sesion < 20200101]
    yield "2020_22", x[x.sesion.between(20200101, 20221231)]
    yield "reciente", x[x.sesion >= 20230101]


def resumen_fx(x):
    for gr, g in x.groupby("grupo"):
        for ep, y in cortes(g):
            sub = y.previo > 0
            bajo = y.spread <= 0.5
            for caso, mask in [
                ("todos", y.sesion > 0),
                ("sube", sub),
                ("no_sube", y.previo <= 0),
                ("estrecho", bajo),
                ("ancho", y.spread > 0.5),
                ("ambos", sub & bajo),
            ]:
                z = y[mask].set_index("sesion")
                if z.empty:
                    continue
                v = 1.9 * z.acierto - 1
                l, h = intervalo(v)
                yield dict(
                    grupo=gr,
                    periodo=ep,
                    caso=caso,
                    n=len(z),
                    sin_previo=z.previo.isna().sum(),
                    sin_spread=z.spread.isna().sum(),
                    faltantes=z.ausentes.sum(),
                    spread=z.spread.median(),
                    previo=z.previo.median(),
                    acierto=z.acierto.mean(),
                    medio=1.9 * z.medio.mean() - 1,
                    puntas=v.mean(),
                    penalizacion=1.9 * (z.medio - z.acierto).mean(),
                    p025=l,
                    p975=h,
                    peor=1.9 * z.peor.mean() - 1,
                )


def ruptura(h, l, c):
    if not (np.isfinite(h).all() and np.isfinite(l).all()):
        return None
    for i, v in enumerate(c):
        if not np.isfinite(v):
            return None
        if v > h.max() or v < l.min():
            return i + 1, 1 if v > h.max() else -1
    return None


def cl():
    m = Q.cargar("CL", ("DESC",))
    if not mascara_a5_desc(m.ses).all():
        raise ValueError("Fuera de DESC")
    i, j, k, l = np.array([210, 570, 600, 720]) - Q.M0
    for r, s in enumerate(m.ses):
        if m.empalme[r] or s % 100 > 25:
            continue
        fila = dict(sesion=s, tramo="inicio" if s % 100 <= 4 else "centro")
        sig = ruptura(m.H[r, j:k], m.L[r, j:k], m.C[r, k:l])
        if not sig:
            yield dict(**fila, estado="sin_trigger_o_datos")
            continue
        u, lado = sig
        t = k + u
        previo = np.sign(m.C[r, j - 1] - m.O[r, i])
        mov = (
            (m.C[r, t + 119] - m.O[r, t])
            * costos.tick_value_usd("MCL")
            / costos.tick_size("MCL")
        )
        if not np.isfinite(mov):
            yield dict(**fila, estado="falta_precio")
            continue
        yield dict(
            **fila,
            estado="ok",
            minuto_ny=t + Q.M0,
            lado=lado,
            ruptura=mov * lado,
            previa=mov * previo if previo else np.nan,
            inversa=-mov * lado,
            azar=0.0,
        )


def resumen_cl(x):
    c = costos.friccion_rt_usd("MCL", "adverso")
    for tramo, g in x.groupby("tramo"):
        for ep, y in [
            ("todo", g),
            ("hasta22", g[g.sesion < 20230101]),
            ("reciente", g[g.sesion >= 20230101]),
        ]:
            z = y.dropna(subset=["previa", "ruptura"]).set_index("sesion")
            for caso in ["ruptura", "previa", "inversa", "azar"]:
                v = z[caso] - c
                lo, hi = intervalo(v)
                yield dict(
                    tramo=tramo,
                    periodo=ep,
                    caso=caso,
                    sesiones=len(y),
                    sin_trigger_o_datos=(y.estado == "sin_trigger_o_datos").sum(),
                    falta_precio=(y.estado == "falta_precio").sum(),
                    n_total=y.ruptura.count(),
                    n_par=len(z),
                    bruto=z[caso].mean(),
                    neto=v.mean(),
                    p025=lo,
                    p975=hi,
                    sin5=v.sort_values().iloc[:-5].mean(),
                    neto_todas_rupturas=y.ruptura.mean() - c,
                )


if __name__ == "__main__":
    x = fx()
    guardar(x, "FX_DIAS")
    guardar(pd.DataFrame(resumen_fx(x)), "FX")
    y = pd.DataFrame(cl())
    guardar(y, "CL_DIAS")
    guardar(pd.DataFrame(resumen_cl(y)), "CL")
