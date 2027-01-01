"""Estudio DESC de horarios locales y presión de divisas."""

from pathlib import Path
import os, sys
import numpy as np
import pandas as pd
import pyarrow.dataset as ds

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "binarias_51"))
from medir51 import dias, fuente, horas50, muestra, intervalo, mascara_a5_desc, primero


def save(x, n):
    x.to_csv(D / (n + "52.csv"), index=False, float_format="%.7f")


def calendario():
    x = pd.read_csv(D.parent / "tokio_cl_47/FX_DIAS47.csv").set_index("sesion").grupo
    if not mascara_a5_desc(x.index).all():
        raise ValueError("Fuera de DESC")
    return x


def horario(ses, lugar):
    dias = pd.to_datetime(ses.astype(str))
    if lugar == "tokio":
        mins = np.where(ses < 20241105, 900, 930)
        tz = "Asia/Tokyo"
    else:
        mins = 971
        tz = "Australia/Sydney"
    return (
        (dias + pd.to_timedelta(mins, unit="m"))
        .tz_localize(tz)
        .tz_convert("UTC")
        .as_unit("ns")
        .asi8
    )


def barras(par, t):
    path = Path(os.environ["AUD51" if par == "AUDJPY" else "M152"]) / (
        par + "_m1_jforex.parquet"
    )
    a = (
        ds.dataset(path, format="parquet")
        .to_table(
            columns=["time_utc_ns", "bid_open", "ask_open"],
            filter=ds.field("time_utc_ns").isin(np.unique(t)),
        )
        .to_pandas()
        .set_index("time_utc_ns")
    )
    if not a.index.is_unique:
        raise ValueError(par)
    a = a.where((a.bid_open > 0) & (a.ask_open >= a.bid_open))
    return np.rint(a.reindex(t.ravel()).to_numpy() * 1e6).reshape((*t.shape, 2))


def registrar(s, g, lugar, h, clase, lado, b, o, bb, oo):
    mid = lado * (bb + oo - b - o) / 20000
    costo = (o - b + oo - bb) / 20000
    return dict(
        sesion=s,
        grupo=g,
        lugar=lugar,
        h=h,
        clase=clase,
        lado=lado,
        faltan=np.isnan(mid).mean(),
        medio=(mid > 0).mean(),
        m05=(mid > 0.5).mean(),
        puntas=(mid > costo).mean(),
        inversa=(mid < -0.5).mean(),
        peor=float((mid > 0.5).all()),
    )


def cierres():
    cal = calendario()
    for lugar, pares in [("tokio", ["EURJPY", "GBPJPY"]), ("sydney", ["AUDUSD"])]:
        base = horario(cal.index, lugar)
        t = (
            base[:, None, None]
            + (np.array([0, -45])[None, :, None] + np.array([-15, -1, 1, 6, 16]))
            * 60
            * 10**9
        )
        aud = barras("AUDJPY", t)
        cambio = lambda a: a[:, :, 1, :].mean(axis=2) - a[:, :, 0, :].mean(axis=2)
        mov = cambio(aud)
        ok = abs(mov) >= 20000
        for p in pares:
            ok &= mov * cambio(barras(p, t[:, :, :2])) > 0
        for i, j in zip(*np.where(ok)):
            for k, h in [(3, 300), (4, 900)]:
                yield registrar(
                    cal.index[i],
                    cal.iloc[i],
                    lugar,
                    h,
                    ["base", "control"][j],
                    -np.sign(mov[i, j]),
                    *aud[i, j, 2],
                    *aud[i, j, k],
                )


def londres():
    cal = dias()
    for mes, g in cal.groupby(cal.index // 100):
        a, b = [fuente(p, mes) for p in ["gbpjpy", "eurgbp"]]
        for s, grupo in g.items():
            for etiqueta, t in zip(["L08", "L09"], horas50(s)[1:]):
                d = t.value - 60 * 10**9
                delta = []
                for par in [a, b]:
                    bid, ask = muestra(*par, d + np.array([0, 30]) * 10**9)
                    delta.append(np.diff(bid + ask)[0])
                if not abs(delta[0]) > 40000 or not np.isfinite(delta[1]):
                    continue
                clase = "base" if delta[0] * delta[1] < 0 else "control"
                ini = d + np.arange(31, 35) * 10**9
                bi, ai = primero(*a, ini)
                for h in [30, 180]:
                    yield registrar(
                        s,
                        grupo,
                        etiqueta,
                        h,
                        clase,
                        np.sign(delta[0]),
                        bi,
                        ai,
                        *muestra(*a, ini + h * 10**9),
                    )


def resumen(x):
    for (lugar, h, clase), z in x.groupby(["lugar", "h", "clase"]):
        fechas = dias() if lugar.startswith("L") else calendario()
        for ep, mask in [
            ("todo", fechas.index > 0),
            ("sin_pago", fechas == "control"),
            ("reciente", fechas.index >= 20250101),
        ]:
            ids = fechas[mask].index
            y = z[z.sesion.isin(ids)].set_index("sesion")
            if not len(y):
                continue
            n = (
                y.groupby(y.index // 100)
                .size()
                .reindex(np.unique(ids // 100), fill_value=0)
            )
            v = 1.9 * y.m05 - 1
            l, u = intervalo(v)
            yield dict(
                lugar=lugar,
                h=h,
                clase=clase,
                epoca=ep,
                n=len(v),
                faltan=y.faltan.sum(),
                mediana=n.median(),
                p10=n.quantile(0.1),
                medio=1.9 * y.medio.mean() - 1,
                acierto=y.m05.mean(),
                ev90=v.mean(),
                p025=l,
                p975=u,
                ev80=1.8 * y.m05.mean() - 1,
                puntas=1.9 * y.puntas.mean() - 1,
                inversa=1.9 * y.inversa.mean() - 1,
            )


def combinar(x):
    previo = (
        pd.read_csv(D.parent / "binarias_51/DIAS51.csv")
        .query("modo=='relativo' and regla=='usdjpy_1pip'")
        .set_index("sesion")
        .m05
    )
    cal = dias()
    for (lugar, h), z in x.query("clase=='base' and grupo=='control'").groupby(
        ["lugar", "h"]
    ):
        v = z[z.sesion.isin(cal.index)].set_index("sesion").m05
        assert not len(previo.index.intersection(v.index))
        y = pd.concat([previo, v]).sort_index()
        for mes, g in y.groupby(y.index // 100):
            a = v[v.index // 100 == mes]
            yield dict(
                lugar=lugar,
                h=h,
                mes=mes,
                n=len(g),
                extras=len(a),
                base=(1.9 * g - 1).sum(),
                incremento=(1.9 * a - 1).sum(),
                pago80=(1.8 * g - 1).sum(),
            )


if __name__ == "__main__":
    x = pd.DataFrame([*cierres(), *londres()])
    save(x, "EVENTOS")
    save(pd.DataFrame(resumen(x)), "RESULTADOS")
    save(pd.DataFrame(combinar(x)), "MESES")
