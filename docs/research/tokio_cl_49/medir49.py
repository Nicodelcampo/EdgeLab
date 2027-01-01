"""K68. CL toma sólo operaciones DESC sin empalme del SDK, sin unir contratos."""

from recortar49 import D, dias, horas, mascara_a5_desc
import sys, os
from pathlib import Path
import pandas as pd
import numpy as np

P = D.parent / "tokio_cl_48"
sys.path.insert(0, str(D.parent / "tokio_cl_46"))
from medir import muestra, intervalo, Q, costos


def guardar(x, n):
    x.to_csv(D / (n + "49.csv"), index=False, float_format="%.8f")


def fx():
    y = dias()
    for mes, g in y.groupby(y.index // 100):
        p = Path(os.environ["EUR49"]) / f"ticks_{mes}.parquet"
        a = pd.read_parquet(p)
        ts, b, o = (a[k].to_numpy() for k in ["time_utc_ns", "bid", "ask"])
        assert (np.diff(ts) >= 0).all() and (b > 0).all() and (o >= b).all()
        assert mascara_a5_desc(
            pd.to_datetime(ts, utc=True).normalize().unique().strftime("%Y%m%d")
        ).all()
        for s, grupo in g.items():
            for reloj, d in zip(["pre", "fix", "pausa", "londres"], horas(s)):
                t = d.value + np.array([1, 2, 3, 6]) * 10**9
                bi, ai = muestra(ts, b, o, t)
                bf, af = muestra(ts, b, o, t + 300 * 10**9)
                lado = 1 if reloj == "pre" else -1
                medio = lado * (bf + af - bi - ai) / 20000
                neto = ((bf - ai) if lado > 0 else (bi - af)) / 10000
                for j, k in enumerate([1, 2, 3, 6]):
                    yield dict(
                        sesion=s,
                        grupo=grupo,
                        reloj=reloj,
                        demora=k,
                        medio=medio[j],
                        neto=neto[j],
                        spread=(ai[j] - bi[j]) / 10000,
                    )


def tabla(x):
    for (reloj, grupo), g in x.groupby(["reloj", "grupo"]):
        for etiqueta, z in [
            ("todo", g),
            *g.groupby("demora"),
            *g.groupby(g.sesion // 10000),
        ]:
            a = z.assign(w=z.neto > 0).groupby("sesion").w
            v = 1.9 * a.mean() - 1
            l, h = intervalo(v)
            yield dict(
                reloj=reloj,
                grupo=grupo,
                corte=etiqueta,
                n=len(v),
                faltan=z.neto.isna().sum(),
                spread=z.spread.median(),
                medio=1.9 * (z.medio > 0).mean() - 1,
                wr=(z.neto > 0).mean(),
                ev90=v.mean(),
                p025=l,
                p975=h,
                ev80=1.8 * (z.neto > 0).mean() - 1,
                estres=1.9 * (z.neto > 0.5).mean() - 1,
                peor=1.9 * a.min().mean() - 1,
            )


def cl():
    x = (
        pd.read_csv(P / "CL_DIAS48.csv")
        .query("estado=='ok' and sesion%100<=25")
        .set_index("sesion")
    )
    m = Q.cargar("CL", ("DESC",))
    ids = pd.Index(m.ses).get_indexer(x.index)
    assert (
        mascara_a5_desc(m.ses).all() and (ids >= 0).all() and not m.empalme[ids].any()
    )
    t = x.minuto.to_numpy(int) - Q.M0
    i = 570 - Q.M0
    x["rango"] = m.H[ids, i : i + 30].max(axis=1) - m.L[ids, i : i + 30].min(axis=1)
    j = t[:, None] + np.arange(120)
    amp = np.nanmax(m.H[ids[:, None], j], axis=1) - np.nanmin(
        m.L[ids[:, None], j], axis=1
    )
    x["posterior"] = amp
    x["eficiencia"] = x.bruto.abs() / (
        (amp / costos.tick_size("MCL")) * costos.tick_value_usd("MCL")
    )
    x["neto"] = x.bruto - costos.friccion_rt_usd("MCL", "adverso")
    x["acierto"] = (x.neto > 0).astype(float)
    x["rechazo"] = (x.grupo == "rechazo").astype(float)
    x["dia"] = pd.to_datetime(x.index.astype(str)).dayofweek
    x["mes"] = x.index // 100
    return x


def analizar(x):
    for periodo, y in [
        ("previo", x[x.index < 20230101]),
        ("reciente", x[x.index >= 20230101]),
    ]:
        ini = y[y.index % 100 <= 4]
        centro = y[y.index % 100 > 4]
        for col in ["neto", "rango", "posterior", "eficiencia", "acierto", "rechazo"]:
            ref = centro.groupby(["mes", "dia"])[col].mean().rename("ref")
            a = ini.join(ref, on=["mes", "dia"]).dropna(subset=["ref", col])
            v = a[col] - a.ref
            l, h = intervalo(v)
            yield dict(
                periodo=periodo,
                variable=col,
                n=len(a),
                inicio=a[col].mean(),
                centro=a.ref.mean(),
                delta=v.mean(),
                p025=l,
                p975=h,
            )


def mezcla(x):
    a = x[x.index % 100 <= 4]
    pesos = a[a.index < 20230101].grupo.value_counts(normalize=True)
    for ep, y in [
        ("previo", a[a.index < 20230101]),
        ("reciente", a[a.index >= 20230101]),
    ]:
        for k, g in [("todo", y), *y.groupby("grupo")]:
            v = g.neto
            yield dict(
                periodo=ep,
                grupo=k,
                n=len(g),
                bruto=g.bruto.mean(),
                neto=v.mean(),
                mediana=v.median(),
                acierto=(v > 0).mean(),
                gana=v[v > 0].mean(),
                pierde=v[v <= 0].mean(),
                mismos_pesos=(y.groupby("grupo").neto.mean() * pesos).sum(),
            )


if __name__ == "__main__":
    a = cl()
    guardar(a.reset_index(), "CL_DIAS")
    guardar(pd.DataFrame(analizar(a)), "PARES")
    guardar(pd.DataFrame(mezcla(a)), "MEZCLA")
    x = pd.DataFrame(fx())
    guardar(x, "FX_DIAS")
    guardar(pd.DataFrame(tabla(x)), "FX")
    m = (
        pd.read_csv(P / "YEN_DIAS48.csv")
        .query("minuto==55 and grupo=='pago'")
        .set_index("sesion")
        .EURJPY_puntas
    )
    w = (
        x.query("grupo=='pago' and reloj=='fix'")
        .set_index("sesion")
        .neto.gt(0)
        .groupby(level=0)
        .mean()
    )
    guardar(pd.concat([w, m.reindex(w.index)], axis=1).reset_index(), "M1")
