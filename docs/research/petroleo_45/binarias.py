"""DESC. K68: señales de futuros sólo intrasesión, sin empalme. Resultado en ticks spot."""

from preparar import D, Path, os, pd, np, Q, mascara_a5_desc
from edgelab.sdk import calendario_japon as jp
import calendar
from datetime import date, timedelta


def calendario():
    simple = set()
    real = set()
    for dia in [5, 10, 15, 20, 25]:
        real.update(jp.dias_de_pago(2016, 2026, dia))
    for y in range(2016, 2027):
        for m in range(1, 13):
            for d in (5, 10, 15, 20, 25, 30):
                f = date(y, m, min(d, calendar.monthrange(y, m)[1]))
                while f.weekday() >= 5:
                    f -= timedelta(days=1)
                simple.add(int(f.strftime("%Y%m%d")))
    return simple, real


def prefijo(m):
    # Inicio de la barra a las 15:58 y cierre a las 15:59, siempre previo a la orden.
    t = pd.to_datetime(m.ses.astype(str)).tz_localize("Europe/London") + pd.Timedelta(
        hours=15, minutes=45
    )
    t = t.tz_convert("America/New_York")
    j = t.hour * 60 + t.minute - Q.M0
    i = np.arange(len(t))
    r = (
        pd.Series(m.C[i, j + 13] / m.O[i, j] - 1, index=m.ses)
        .where(~m.empalme)
        .dropna()
    )
    umbral = r.abs().shift(1).rolling(60, min_periods=20).quantile(0.75)
    return {
        k: (-int(np.sign(v)), "fuerte" if abs(v) > umbral[k] else "debil")
        for k, v in r.items()
        if v != 0 and np.isfinite(umbral[k])
    }


def cotizar(ts, b, a, t, tope):
    j = np.searchsorted(ts, t, side="right") - 1
    if j < 0 or t - ts[j] > tope * 10**9 or not 0 < b[j] <= a[j]:
        return np.nan
    return int(round(a[j] * 1e6)) + int(round(b[j] * 1e6))


def medir(par):
    tok = par == "USDJPY"
    simple, real = calendario()
    fx = (
        {}
        if tok
        else prefijo(Q.cargar({"EURUSD": "6E", "GBPUSD": "6B"}[par], ("DESC",)))
    )
    for p in sorted(Path(os.environ["TICKS45"]).glob(par + "_ticks*.parquet")):
        # Recortes previos de 41. Comprobar partición antes de pedir las cotizaciones.
        marca = pd.read_parquet(p, columns=["time_utc_ns"]).time_utc_ns
        fechas = pd.to_datetime(marca, utc=True).dt.normalize()
        if not mascara_a5_desc(
            pd.DatetimeIndex(fechas.unique()).strftime("%Y%m%d")
        ).all():
            raise ValueError("Fuera de DESC")
        x = pd.read_parquet(p, columns=["time_utc_ns", "bid", "ask"]).reset_index(
            drop=True
        )
        for d, g in x.groupby(fechas.to_numpy()):
            ses = int(d.strftime("%Y%m%d"))
            if tok:
                reloj = d + pd.Timedelta(minutes=55, seconds=1)
                opciones = [
                    ("nominal", "pago" if ses in simple else "control", -1),
                    ("sdk", "pago" if ses in real else "control", -1),
                ]
            else:
                if ses not in fx:
                    continue
                lado, grupo = fx[ses]
                opciones = [("futuro", grupo, lado)]
                reloj = pd.Timestamp(str(ses), tz="Europe/London") + pd.Timedelta(
                    hours=16, minutes=1
                )
                if g.time_utc_ns.max() < reloj.value - 300 * 10**9:
                    continue
            ts, b, a = (g[k].to_numpy() for k in ["time_utc_ns", "bid", "ask"])
            if np.any(ts[1:] < ts[:-1]):
                raise ValueError("Desorden")
            for modo, ajuste, edad in [
                ("fin_segundo", 999999999, 120),
                ("instante", 0, 120),
                ("estricto", 0, 5),
                ("mas1", 10**9, 5),
                ("mas2", 2 * 10**9, 5),
                ("mas5", 5 * 10**9, 5),
            ]:
                ini = reloj.value + ajuste
                u = cotizar(ts, b, a, ini, edad)
                v = cotizar(ts, b, a, ini + 300 * 10**9, edad)
                for cal, gr, lado in opciones:
                    yield dict(
                        par=par,
                        sesion=ses,
                        cal=cal,
                        grupo=gr,
                        modo=modo,
                        lado=lado,
                        cambio=lado * (v - u) / 2e6,
                    )


def resumen(a):
    claves = ["par", "cal", "grupo", "modo"]
    if a.duplicated(claves + ["sesion"]).any():
        raise ValueError("Duplicados")
    for k, g in a.groupby(claves):
        x = g.cambio.dropna()
        w = (x > 0).sum()
        yield dict(
            zip(claves, k),
            n=len(x),
            faltan=len(g) - len(x),
            ganan=w,
            empatan=(x == 0).sum(),
            acierto=w / len(x),
            equilibrio=(len(x) - w) / w if w else np.nan,
            ev70=1.7 * w / len(x) - 1,
            ev80=1.8 * w / len(x) - 1,
            ev90=1.9 * w / len(x) - 1,
            ev80_faltan=1.8 * w / len(g) - 1,
        )


if __name__ == "__main__":
    a = pd.DataFrame(v for par in ("USDJPY", "EURUSD", "GBPUSD") for v in medir(par))
    a.to_csv(
        D / "FX_OPS45.csv.gz",
        index=False,
        float_format="%.7f",
        compression=dict(method="gzip", mtime=0),
    )
    pd.DataFrame(resumen(a)).to_csv(D / "FX45.csv", index=False, float_format="%.7f")
