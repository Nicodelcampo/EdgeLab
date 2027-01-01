"""DESC. Estimar por fecha, sin sumar escenarios de ejecución como réplicas."""

from pathlib import Path
import sys, os, zipfile, io
import numpy as np
import pandas as pd
import pyarrow.dataset as ds

D = Path(__file__).resolve().parent
P = D.parent / "forex_50"
sys.path.insert(0, str(P))
from fx50 import dias, fuente, horas50, muestra, intervalo, mascara_a5_desc


def save(x, n):
    x.to_csv(D / (n + "51.csv"), index=False, float_format="%.7f")


def evento(s, grupo, regla, modo, lado, bi, ai, bf, af):
    medio = lado * (bf + af - bi - ai) / 20000
    neto = (bi - af if lado == -1 else bf - ai) / 10000
    return dict(
        sesion=s,
        grupo=grupo,
        regla=regla,
        modo=modo,
        ausente=np.isnan(medio).mean(),
        medio=(medio > 0).mean(),
        empate=(medio == 0).mean(),
        m05=(medio > 0.5).mean(),
        puntas=(neto > 0).mean(),
        inversa=(medio < 0).mean(),
        peor05=float((medio > 0.5).all()),
    )


def aud():
    cal = pd.read_csv(P.parent / "tokio_cl_47/FX_DIAS47.csv").set_index("sesion").grupo
    assert mascara_a5_desc(cal.index).all()
    base = ds.dataset(Path(os.environ["AUD51"]) / "AUDJPY_m1_jforex.parquet")
    ts = ds.field("time_utc_ns")
    mins = np.array([0, 1, 6, 50, 55, 60, 70, 210, 211, 216])
    fechas = pd.to_datetime(cal.index.astype(str), utc=True).as_unit("ns").asi8
    marcas = (fechas[:, None] + mins * 60 * 10**9).ravel()
    a = (
        base.to_table(
            columns=["time_utc_ns", "bid_open", "ask_open", "bid_close", "ask_close"],
            filter=ts.isin(marcas),
        )
        .to_pandas()
        .set_index("time_utc_ns")
    )
    assert a.index.is_unique
    a = a.reindex(marcas)
    b, o, c, f = [
        np.rint(a[k].to_numpy().reshape(-1, len(mins)) * 1e6) for k in a.columns
    ]
    for i, (s, grupo) in enumerate(cal.items()):
        for name, j, k in [
            ("apertura", 1, 2),
            ("pre", 3, 4),
            ("fix5", 4, 5),
            ("fix15", 4, 6),
            ("reinicio", 8, 9),
        ]:
            lado = 1 if name == "pre" else -1
            if name in ["apertura", "reinicio"]:
                u = j - 1
                delta = c[i, u] + f[i, u] - b[i, u] - o[i, u]
                if not (
                    f[i, u] >= c[i, u] > 0
                    and o[i, u] >= b[i, u] > 0
                    and abs(delta) > 4 * (f[i, u] - c[i, u])
                ):
                    continue
                lado = -int(np.sign(delta))
            v = np.array([b[i, j], o[i, j], b[i, k], o[i, k]])
            if not (0 < v[0] <= v[1] and 0 < v[2] <= v[3]):
                v[:] = np.nan
            yield evento(s, grupo, "aud_" + name, "M1", lado, *v[:, None])


def primero(ts, b, o, t):
    i = ts.searchsorted(t, side="right")
    j = i.clip(max=len(ts) - 1)
    ok = (i < len(ts)) & (ts[j] - t <= 5 * 10**9) & (b[j] > 0) & (o[j] >= b[j])
    return tuple(np.where(ok, np.rint(a[j] * 1e6), np.nan) for a in (b, o))


def control_ticks():
    checks = []
    for p in sorted(Path(os.environ["AUD51"]).glob("AUDJPY_*.csv.zg*")):
        s = int(p.name.split("_")[1][:8])
        if not mascara_a5_desc([s]).all():
            raise ValueError(s)
        path = io.BytesIO(zipfile.ZipFile(p).read(p.stem)) if p.suffix == ".zip" else p
        a = pd.read_csv(path, compression="gzip", nrows=70000)
        t = (
            pd.DatetimeIndex(pd.to_datetime(a.timestamp, utc=True, format="mixed"))
            .as_unit("ns")
            .asi8
        )
        d = horas50(s)[0].value
        assert np.all(np.diff(t) >= 0)
        if t[-1] < d + 310 * 10**9:
            continue
        b, o = a.iloc[:, 1].to_numpy(), a.iloc[:, 2].to_numpy()
        reloj = d + np.arange(1, 5) * 10**9
        entrada = primero(t, b, o, reloj)
        salida = muestra(t, b, o, reloj + 300 * 10**9)
        a1, a2 = primero(t, b, o, np.array([d - 1, d + 300 * 10**9 - 1]))
        for j in range(4):
            checks.append(
                dict(
                    sesion=s,
                    lag=j + 1,
                    mid=(entrada[0][j] + entrada[1][j] - salida[0][j] - salida[1][j])
                    / 20000,
                    bidask=(entrada[0][j] - salida[1][j]) / 10000,
                    mid0=(a1[0] + a2[0]) / 20000,
                )
            )
        yield evento(
            s,
            "hist",
            "aud_fix5",
            "publico",
            -1,
            *primero(t, b, o, reloj),
            *muestra(t, b, o, reloj + 300 * 10**9),
        )

    save(pd.DataFrame(checks), "AUDTICK")


def cruces():
    cal = dias()
    for p in ["gbpjpy", "eurjpy", "usdjpy"]:
        for mes, g in cal.groupby(cal.index // 100):
            ts, b, a = fuente(p, mes)
            for s, grupo in g.items():
                d = horas50(s)[0].value
                q, r = muestra(ts, b, a, d - 10**9)
                if grupo == "control":
                    bi, ai = muestra(ts, b, a, d + np.array([0, 30]) * 10**9)
                    delta = np.diff(bi + ai)[0] / 20000
                    if not abs(delta) >= max(2, 2 * (ai[1] - bi[1]) / 10000):
                        continue
                    t = d + np.array([31, 32, 33, 36]) * 10**9
                    yield evento(
                        s,
                        grupo,
                        p + "_fade",
                        "fijo",
                        -np.sign(delta),
                        *muestra(ts, b, a, t),
                        *muestra(ts, b, a, np.full(4, d + 330 * 10**9)),
                    )
                else:
                    h = 30 if p == "gbpjpy" else 300
                    t = d + np.arange(1, 5) * 10**9
                    for modo in ["fijo", "relativo"]:
                        fin = (np.full(4, d) if modo == "fijo" else t) + h * 10**9
                        inicio = primero(ts, b, a, t)
                        final = muestra(ts, b, a, fin)
                        for regla in [p] + (
                            [p + "_1pip"] if r - q <= 10000 and h == 300 else []
                        ):
                            yield evento(s, grupo, regla, modo, -1, *inicio, *final)


def report(x):
    cal = pd.read_csv(P.parent / "tokio_cl_47/FX_DIAS47.csv").sesion
    for (regla, modo), g in x.groupby(["regla", "modo"]):
        meses = (
            np.unique(cal // 100) if modo == "M1" else np.unique(dias().index // 100)
        )
        if modo == "publico":
            meses = np.unique(g.sesion // 100)
        for k, y in [("todos", g), *g.groupby("grupo")]:
            if k != "todos" and g.grupo.nunique() == 1:
                continue
            n = y.groupby(y.sesion // 100).size().reindex(meses, fill_value=0)
            z = y.set_index("sesion").sort_index()
            v = 1.9 * z.m05 - 1
            l, h = intervalo(v)
            yield dict(
                regla=regla,
                modo=modo,
                grupo=k,
                n=len(z),
                meses=len(n),
                media=n.mean(),
                p10=n.quantile(0.1),
                mediana=n.median(),
                sin=(n == 0).sum(),
                medio=1.9 * z.medio.mean() - 1,
                refund=1.9 * z.medio.mean() - 1 + z.empate.mean(),
                wr05=z.m05.mean(),
                pago_min=1 / z.m05.mean() - 1 if z.m05.mean() else np.nan,
                ev80=1.8 * z.m05.mean() - 1,
                ev90=v.mean(),
                p025=l,
                p975=h,
                peor=1.9 * z.peor05.mean() - 1,
                puntas=1.9 * z.puntas.mean() - 1,
                inversa=1.9 * z.inversa.mean() - 1,
                falta=z.ausente.mean(),
            )


if __name__ == "__main__":
    x = pd.DataFrame([*aud(), *cruces(), *control_ticks()])
    assert not x.duplicated(["sesion", "regla", "modo"]).any()
    m = x.query("modo=='M1' and regla=='aud_fix5'").set_index("sesion").grupo
    ix = x.modo == "publico"
    x.loc[ix, "grupo"] = x.loc[ix, "sesion"].map(m)
    save(x, "DIAS")
    save(pd.DataFrame(report(x)), "RESUMEN")
