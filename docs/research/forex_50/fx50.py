"""Tick a tick, fechas de 49. Ninguna vela futura en señal ni en entrada."""

from recortar50 import D, dias, horas50, pd, Path
import os
import numpy as np
from medir49 import muestra, intervalo, mascara_a5_desc


def save(x, n):
    x.to_csv(D / (n + "50.csv"), index=False, float_format="%.8f")


from functools import lru_cache


@lru_cache(maxsize=1)
def usd():
    path = Path(os.environ["TICKS45"]) / "USDJPY_ticks.parquet"
    t = pd.read_parquet(path, columns=["time_utc_ns"]).time_utc_ns
    assert mascara_a5_desc(
        pd.DatetimeIndex(pd.to_datetime(t, utc=True).dt.normalize().unique()).strftime(
            "%Y%m%d"
        )
    ).all()
    a = pd.read_parquet(path, columns=["time_utc_ns", "bid", "ask"])
    fechas = pd.to_datetime(a.time_utc_ns, utc=True)
    return dict(tuple(a.groupby(fechas.dt.year * 100 + fechas.dt.month)))


def fuente(par, mes):
    if par == "usdjpy":
        a = usd()[mes]
    else:
        path = Path(os.environ["CLIP50"]) / par / f"ticks_{mes}.parquet"
        t = pd.read_parquet(path, columns=["time_utc_ns"]).time_utc_ns
        assert mascara_a5_desc(
            pd.DatetimeIndex(
                pd.to_datetime(t, utc=True).dt.normalize().unique()
            ).strftime("%Y%m%d")
        ).all()
        a = pd.read_parquet(path)
    ts, b, o = (a[k].to_numpy() for k in ["time_utc_ns", "bid", "ask"])
    assert len(ts) and np.all(np.diff(ts) >= 0) and (b > 0).all() and (o > 0).all()
    # muestra invalida las puntas cruzadas sin sustituirlas por un precio previo.
    if par != "usdjpy":
        assert (o >= b).all()
    return ts, b, o


def evaluar(par):
    calendario = dias()
    pip = 1e4 if par.endswith("jpy") else 100.0
    for mes, g in calendario.groupby(calendario.index // 100):
        ts, b, o = fuente(par, mes)
        for s, grupo in g.items():
            for reloj, d in zip(["fix", "apertura", "control"], horas50(s)):
                if reloj != "fix" and par in ["eurjpy", "usdjpy"]:
                    continue
                pb, pa = muestra(ts, b, o, d.value + np.array([-60, -1]) * 10**9)
                spread = (pa[1] - pb[1]) / pip
                mov = np.diff(pb + pa)[0] / (2 * pip)
                if reloj != "fix" and not abs(mov) > max(2 * spread, 2):
                    continue
                lado = -1 if reloj == "fix" else -np.sign(mov)
                dem = np.arange(1, 31) if reloj == "fix" else np.array([1, 2, 3, 6])
                t = d.value + dem * 10**9
                bi, ai = muestra(ts, b, o, t)
                for h in [5, 30, 300]:
                    bf, af = muestra(ts, b, o, t + h * 10**9)
                    mid = lado * (bf + af - bi - ai) / (2 * pip)
                    cost = (af - bf + ai - bi) / (2 * pip)
                    for i, j in enumerate(dem):
                        if h == 5 and j not in (1, 2, 3, 6):
                            continue
                        yield (
                            par,
                            s,
                            grupo,
                            reloj,
                            h,
                            j,
                            lado,
                            spread,
                            mov,
                            mid[i],
                            round(mid[i] - cost[i], 6),
                            round(-mid[i] - cost[i], 6),
                        )


def resumen(x):
    for (par, reloj, h), a in x.groupby(["par", "reloj", "h"]):
        for sub, g in a.groupby("grupo") if reloj == "fix" else [("todos", a)]:
            grupos = [("base", g)]
            if reloj == "fix" and sub == "pago" and h == 300:
                grupos.extend(
                    [("estrecho", g[g.spread <= 1]), ("ancho", g[g.spread > 1])]
                )
            for filtro, z in grupos:
                if not len(z):
                    continue
                p = z.assign(win=z.neto > 0).groupby("sesion").win
                v = 1.9 * p.mean() - 1
                l, u = intervalo(v)
                yield dict(
                    par=par,
                    reloj=reloj,
                    h=h,
                    grupo=sub,
                    filtro=filtro,
                    n=len(v),
                    faltan=z.neto.isna().sum(),
                    medio01=1.9 * (z.medio > 0.1).mean() - 1,
                    medio05=1.9 * (z.medio > 0.5).mean() - 1,
                    medio_inversa=1.9 * (z.medio < 0).mean() - 1,
                    wr=(z.neto > 0).mean(),
                    medio=1.9 * (z.medio > 0).mean() - 1,
                    ev90=v.mean(),
                    p025=l,
                    p975=u,
                    ev80=1.8 * p.mean().mean() - 1,
                    estres=1.9 * (z.neto > 0.5).mean() - 1,
                    peor=1.9 * p.min().mean() - 1,
                    inversa=1.9 * (z.inversa > 0).mean() - 1,
                )


if __name__ == "__main__":
    x = pd.concat(
        [
            pd.DataFrame(
                evaluar(p),
                columns="par sesion grupo reloj h demora lado spread previo medio neto inversa".split(),
            )
            for p in ["gbpjpy", "eurgbp", "eurjpy", "usdjpy"]
        ]
    )
    assert not x.duplicated(["par", "sesion", "reloj", "h", "demora"]).any()
    x.to_csv(
        D / "EVENTOS50.csv.gz",
        compression=dict(method="gzip", mtime=0),
        index=False,
        float_format="%.6f",
    )
    z = x[x.demora.isin([1, 2, 3, 6])]
    save(pd.DataFrame(resumen(z)), "FX")
    sec = x.query("grupo=='pago' and reloj=='fix' and h==300")
    save(
        sec.assign(ev90=1.9 * (sec.neto > 0) - 1, ausente=sec.neto.isna())
        .groupby(["par", "demora"])
        .agg(ev90=("ev90", "mean"), n=("sesion", "size"), faltan=("ausente", "sum"))
        .reset_index(),
        "SEGUNDOS",
    )
    save(
        z.assign(ev90=1.9 * (z.neto > 0) - 1, anio=z.sesion // 10000)
        .groupby(["par", "grupo", "reloj", "h", "anio"])
        .agg(ev90=("ev90", "mean"), n=("sesion", "nunique"))
        .reset_index(),
        "ANUAL",
    )
