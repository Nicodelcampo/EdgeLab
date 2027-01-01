"""Diagnósticos DESC. K68: CL intrasesión sin empalmes del SDK. Sin órdenes."""

import calendar
import os
import sys
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent
P = D.parent / "petroleo_45"
sys.path.insert(0, str(P))
from binarias import calendario, mascara_a5_desc, Q
from estres import intervalo
from edgelab import costos


def guardar(df, nombre):
    df.to_csv(D / (nombre + ".csv"), index=False, float_format="%.7f")


def muestra(ts, b, a, t):
    i = ts.searchsorted(t, side="right") - 1
    ok = (
        (i >= 0)
        & (t - ts[i] <= 5_000_000_000)
        & (b[i] > 0)
        & (a[i] >= b[i])
        & np.isfinite(a[i])
    )
    return np.where(ok, np.rint(b[i] * 1e6), np.nan), np.where(
        ok, np.rint(a[i] * 1e6), np.nan
    )


def ticks():
    _, pagos = calendario()
    for p in sorted(Path(os.environ["TICKS45"]).glob("USDJPY_ticks*.parquet")):
        marca = pd.read_parquet(p, columns=["time_utc_ns"]).time_utc_ns
        fechas = pd.to_datetime(marca, utc=True).dt.normalize()
        if not mascara_a5_desc(
            pd.DatetimeIndex(fechas.unique()).strftime("%Y%m%d")
        ).all():
            raise ValueError("Fuera de DESC")
        x = pd.read_parquet(p, columns=["time_utc_ns", "bid", "ask"])
        for d, g in x.groupby(fechas.to_numpy()):
            s = int(d.strftime("%Y%m%d"))
            ts, b, a = (g[k].to_numpy() for k in ["time_utc_ns", "bid", "ask"])
            if (np.diff(ts) < 0).any():
                raise ValueError("Desorden")
            nominal = d.day in (
                5,
                10,
                15,
                20,
                25,
                calendar.monthrange(d.year, d.month)[1],
            )
            tipo = ("nominal" if nominal else "adelantado") if s in pagos else "control"
            for m in (50, 55, 60):
                t = d.value + (60 * m + np.array([1, 2, 3, 6])) * 10**9
                bi, ai = muestra(ts, b, a, t)
                bf, af = muestra(ts, b, a, t + 300 * 10**9)
                medio = bi + ai - bf - af
                for escenario, r in [
                    ("medio", medio),
                    ("medio_05", medio - 10000),
                    ("puntas", 2 * (bi - af)),
                ]:
                    yield dict(
                        sesion=s,
                        tipo=tipo,
                        minuto=m,
                        escenario=escenario,
                        ausentes=np.isnan(r).sum(),
                        acierto=(r > 0).mean(),
                        un_segundo=float(r[0] > 0),
                        peor=float((r > 0).all()),
                    )


def tokio(x):
    for (m, e), g in x.groupby(["minuto", "escenario"]):
        for k, y in [("pago", g[g.tipo != "control"]), *g.groupby("tipo")]:
            y = y.set_index("sesion").sort_index()
            for a, z in [("total", y), *y.groupby(y.index // 10000)]:
                v = 1.9 * z.acierto - 1
                l, h = intervalo(v)
                yield dict(
                    minuto=m,
                    escenario=e,
                    grupo=k,
                    anio=a,
                    n=len(v),
                    faltan=z.ausentes.sum(),
                    acierto=z.acierto.mean(),
                    ev90=v.mean(),
                    p025=l,
                    p975=h,
                    ev90_1s=1.9 * z.un_segundo.mean() - 1,
                    ev90_peor=1.9 * z.peor.mean() - 1,
                )


def cl():
    m = Q.cargar("CL", ("DESC",))
    if not mascara_a5_desc(m.ses).all():
        raise ValueError("Fuera de DESC")
    i, j, k = np.array([210, 570, 960]) - Q.M0
    ok = (
        ~m.empalme
        & np.isfinite(m.O[:, i])
        & np.isfinite(m.O[:, j])
        & np.isfinite(m.C[:, k - 1])
    )
    u = m.C[ok, k - 1] - m.O[ok, j]
    r = np.nanmax(m.H[ok, j:k], axis=1) - np.nanmin(m.L[ok, j:k], axis=1)
    lado = np.sign(m.C[ok, j - 1] - m.O[ok, i])
    b = u * lado * costos.tick_value_usd("MCL") / costos.tick_size("MCL")
    x = pd.DataFrame(
        dict(
            sesion=m.ses[ok],
            rango=r,
            eficiencia=abs(u) / np.where(r > 0, r, np.nan),
            continua=(b > 0).astype(float),
            bruto=b,
            neto=b - costos.friccion_rt_usd("MCL", "adverso"),
        )
    )
    x = x[np.isfinite(b) & (lado != 0) & (r > 0)].set_index("sesion")
    ops = pd.read_csv(P / "CL_OPS45.csv.gz").query("reloj==0")
    for c in ["bruto", "adverso"]:
        a = ops.pivot(index="sesion", columns="fila", values=c)
        assert a.shape[1] == 16 and mascara_a5_desc(a.index).all()
        x["conjunto_" + c] = a.fillna(0).mean(axis=1)
    x = x.dropna()
    dia = pd.to_datetime(x.index.astype(str)).dayofweek
    centro = (x.index % 100 >= 5) & (x.index % 100 <= 25)
    c = x[centro].groupby([x.index[centro] // 100, dia[centro]]).mean()
    y = x[x.index % 100 <= 4].copy()
    ctrl = c.reindex(
        pd.MultiIndex.from_arrays([y.index // 100, dia[x.index % 100 <= 4]])
    )
    ctrl.index = y.index
    guardar(y.join(ctrl.add_suffix("_control")).reset_index(), "CL_DIAS46")
    for epoca, mask in [
        ("previo", y.index < 20230101),
        ("reciente", y.index >= 20230101),
    ]:
        for col in x:
            f = y.loc[mask, col]
            v = (f - ctrl[col]).dropna()
            l, h = intervalo(v)
            yield dict(
                epoca=epoca,
                variable=col,
                n=len(v),
                sin_par=len(f) - len(v),
                inicio=f.loc[v.index].mean(),
                control=ctrl.loc[v.index, col].mean(),
                delta=v.mean(),
                p025=l,
                p975=h,
                inicio_sin5=f.loc[v.index].sort_values().iloc[:-5].mean(),
            )


if __name__ == "__main__":
    x = pd.DataFrame(ticks())
    assert not x.duplicated(["sesion", "minuto", "escenario"]).any()
    guardar(x, "TOKIO_DIAS46")
    guardar(pd.DataFrame(tokio(x)), "TOKIO46")
    guardar(pd.DataFrame(cl()), "CL46")
