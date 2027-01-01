"""DESC. K68: sólo CL intrasesión y sin empalmes del SDK."""

import sys
import os
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent
P = D.parent / "tokio_cl_47"
sys.path.insert(0, str(P))
from medir47 import Q, costos, mascara_a5_desc, intervalo, muestra


def save(x, n):
    x.to_csv(D / (n + "48.csv"), index=False, float_format="%.8f")


def cruces():
    x = pd.read_csv(P / "FX_DIAS47.csv").set_index("sesion")[["grupo"]]
    assert mascara_a5_desc(x.index).all()
    yen = ["EURJPY", "GBPJPY", "AUDJPY"]
    usd = ["AUDUSD", "NZDUSD", "USDCAD", "USDCHF"]
    for par in yen + usd:
        path = Path(os.environ["CRUCES48"]) / (par + "_m1_jforex.parquet")
        t = pd.to_datetime(
            pd.read_parquet(path, columns=["time_utc_ns"]).time_utc_ns, utc=True
        )
        ses = t.dt.strftime("%Y%m%d").astype(int)
        assert mascara_a5_desc(ses).all()
        a = pd.read_parquet(path, columns=["bid_open", "ask_open"])
        mid = ((a.bid_open + a.ask_open) / 2).where(
            (a.bid_open > 0) & (a.ask_open >= a.bid_open)
        )
        w = mid.groupby([ses, t.dt.hour * 60 + t.dt.minute]).agg("first").unstack()
        assert not pd.DataFrame(dict(s=ses, t=t)).duplicated().any()
        for h in [1, 5]:
            x[par + str(h)] = (
                1e4 * np.log(w[55 + h] / w[55]) * (1 if par.endswith("USD") else -1)
            )
    for h in ["1", "5"]:
        for grupo, pares in [("yen", yen), ("usd", usd)]:
            z = x[[p + h for p in pares]]
            x[grupo + h] = z.mean(axis=1, skipna=False)
            if h == "1":
                x[grupo] = (z > 0).sum(axis=1) > len(pares) / 2
        x["sintetico" + h] = x["AUDJPY" + h] + x["AUDUSD" + h]
    return x


def ticks():
    for p in sorted(Path(os.environ["TICKS45"]).glob("USDJPY_ticks*.parquet")):
        t = pd.read_parquet(p, columns=["time_utc_ns"]).time_utc_ns
        dia = pd.to_datetime(t, utc=True).dt.normalize()
        if not mascara_a5_desc(pd.DatetimeIndex(dia.unique()).strftime("%Y%m%d")).all():
            raise ValueError("Fuera DESC")
        a = pd.read_parquet(p, columns=["time_utc_ns", "bid", "ask"])
        for d, g in a.groupby(dia.to_numpy()):
            ts, b, o = (g[k].to_numpy() for k in ["time_utc_ns", "bid", "ask"])
            assert (np.diff(ts) >= 0).all()
            reloj = d.value + (3360 + np.array([2, 3, 6, 11])) * 10**9
            bi, ai = muestra(ts, b, o, reloj)
            bf, af = muestra(ts, b, o, reloj + 300 * 10**9)
            ok = bi > af
            yield dict(
                sesion=int(d.strftime("%Y%m%d")),
                medio=((bi + ai) > (bf + af)).mean(),
                puntas=ok.mean(),
                peor=ok.all(),
                faltan=np.isnan(bi + af).sum(),
            )


def contrastes(x):
    z = x.dropna(subset=["yen5", "usd5"])
    p = z[z.grupo == "pago"]
    c = z[z.grupo == "control"]
    for col in [k for k in x if k.endswith("5")]:
        w = p.join(
            c.groupby(c.index // 100)[col].mean().rename("ref"), on=p.index // 100
        ).dropna(subset=["ref"])
        v = w[col] - w.ref
        l, h = intervalo(v)
        yield dict(
            serie=col,
            n=len(v),
            pago=w[col].mean(),
            control=w.ref.mean(),
            delta=v.mean(),
            p025=l,
            p975=h,
        )


def grupos(x, a, b):
    yield "todos", x
    yield "A", x[x[a]]
    yield "B", x[x[b]]
    yield "AB", x[x[a] & x[b]]
    yield "solo_A", x[x[a] & ~x[b]]
    yield "solo_B", x[~x[a] & x[b]]
    yield "ninguno", x[~x[a] & ~x[b]]


def resumen(x, fx):
    for gr, g in x.groupby("grupo"):
        for periodo, z in [
            ("todo", g),
            ("hasta22", g[g.index < 20230101]),
            ("reciente", g[g.index >= 20230101]),
        ]:
            for tramo, w in (
                [("todo", z)]
                if fx
                else [
                    ("todo", z),
                    ("inicio", z[z.index % 100 <= 4]),
                    ("resto", z[z.index % 100 > 4]),
                ]
            ):
                for caso, y in grupos(
                    w, *(["yen", "usd"] if fx else ["absorcion", "vacio"])
                ):
                    r = dict(
                        grupo=gr, periodo=periodo, tramo=tramo, caso=caso, n=len(y)
                    )
                    if len(y) == 0:
                        yield r
                        continue
                    if fx:
                        v = 1.9 * y.puntas - 1
                        r.update(
                            medio=1.9 * y.medio.mean() - 1,
                            acierto=y.puntas.mean(),
                            peor=1.9 * y.peor.mean() - 1,
                            faltan=y.faltan.sum(),
                        )
                    else:
                        c = costos.friccion_rt_usd("MCL", "adverso")
                        v = y.bruto - c
                        r.update(
                            bruto=y.bruto.mean(),
                            inversa=-y.bruto.mean() - c,
                            azar=-c,
                            sin5=v.sort_values().iloc[:-5].mean(),
                        )
                    l, h = intervalo(v)
                    yield dict(**r, neto=v.mean(), p025=l, p975=h)


def perfil(lo, hi, v, nivel):
    low = lo.min()
    p = np.zeros(int(hi.max() - low) + 2)
    a, b = lo - low, hi - low + 1
    peso = v / (b - a)
    np.add.at(p, a, peso)
    np.add.at(p, b, -peso)
    q = p.cumsum()[:-1]
    return q[nivel - low] <= np.quantile(q, 0.25)


def crudo():
    m = Q.cargar("CL", ("DESC",))
    assert mascara_a5_desc(m.ses).all()
    tick = costos.tick_size("MCL")
    i, j, k, l = np.array([210, 570, 600, 720]) - Q.M0
    for r, s in enumerate(m.ses):
        if m.empalme[r]:
            continue
        o, h, lo, c, v = [a[r] for a in [m.O, m.H, m.L, m.C, m.V]]

        def fila(estado):
            return dict(sesion=s, estado=estado)

        valido = np.isfinite(o + h + lo + c + v) & (v >= 0) & (h >= lo)
        if not valido[j:k].all() or valido[i:k].mean() < 0.9:
            yield fila("incompleto")
            continue
        top, bot = h[j:k].max(), lo[j:k].min()
        t = next(
            (t for t in range(k, l) if not valido[t] or h[t] > top or lo[t] < bot), None
        )
        if t is None:
            yield fila("sin_perforacion")
            continue
        if (
            not valido[t]
            or (h[t] > top and lo[t] < bot)
            or not np.isfinite(o[t + 1] + c[t + 120])
        ):
            yield fila("ambiguo_o_falta")
            continue
        lado = 1 if h[t] > top else -1
        nivel = top if lado == 1 else bot
        rechazo = lado * (c[t] - nivel) <= 0
        absorcion = (
            v[t] > np.median(v[t - 30 : t]) and 2 * abs(o[t] - c[t]) <= h[t] - lo[t]
        )
        idx = np.arange(i, k)[valido[i:k]]
        vacio = perfil(
            np.rint(lo[idx] / tick).astype(int),
            np.rint(h[idx] / tick).astype(int),
            v[idx],
            round(nivel / tick),
        )
        bruto = (
            lado
            * (-1 if rechazo else 1)
            * (c[t + 120] - o[t + 1])
            * costos.tick_value_usd("MCL")
            / tick
        )
        yield dict(
            **fila("ok"),
            minuto=t + 1 + Q.M0,
            grupo="rechazo" if rechazo else "expansion",
            absorcion=absorcion,
            vacio=vacio,
            bruto=bruto,
        )


if __name__ == "__main__":
    x = cruces().join(pd.DataFrame(ticks()).set_index("sesion"), validate="1:1")
    assert len(x) == 1480 and x.puntas.notna().all()
    save(x.reset_index(), "FX_DIAS")
    save(pd.DataFrame(contrastes(x)), "CRUCES")
    save(pd.DataFrame(resumen(x.dropna(subset=["yen1", "usd1"]), True)), "FX")
    y = pd.DataFrame(crudo())
    save(y, "CL_DIAS")
    a = y[y.estado == "ok"].set_index("sesion").copy()
    for col in ["absorcion", "vacio"]:
        a[col] = a[col].astype(bool)
    save(pd.DataFrame(resumen(a, False)), "CL")
