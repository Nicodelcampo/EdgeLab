"""DESC. K68: sólo marcas de la misma sesión sin empalme. Estudio posterior."""

from medir47 import (
    D,
    guardar,
    pd,
    np,
    os,
    Path,
    mascara_a5_desc,
    muestra,
    Q,
    costos,
    intervalo,
)


def llamadas():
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
            reloj = d.value + (3300 + np.array([1, 2, 3, 6])) * 10**9
            bi, ai = muestra(ts, b, a, reloj)
            bf, af = muestra(ts, b, a, reloj + 300 * 10**9)
            yield dict(
                sesion=int(d.strftime("%Y%m%d")),
                call=(bf > ai).mean(),
                call_medio=((bf + af) > (bi + ai)).mean(),
                call_peor=float((bf > ai).all()),
            )


def pasado(x):
    assert x.sesion.is_monotonic_increasing and x.sesion.is_unique
    c = x.grupo.eq("control")
    return (
        (1.9 * x.medio[c].rolling(60, min_periods=60).mean() - 1)
        .reindex(x.index)
        .ffill()
        .shift(1)
    )


def regimen(x):
    x = x.dropna(subset=["anterior"])
    for gr, a in x.groupby("grupo"):
        call = gr == "control"
        for ep, b in [
            ("todo", a),
            ("antes", a[a.sesion < 20200101]),
            ("2020_22", a[a.sesion.between(20200101, 20221231)]),
            ("reciente", a[a.sesion >= 20230101]),
        ]:
            for regla, y in [
                ("todos", b),
                ("negativo", b[b.anterior < 0]),
                ("no_negativo", b[b.anterior >= 0]),
            ]:
                if y.empty:
                    continue
                z = y.set_index("sesion")
                v = 1.9 * z["call" if call else "acierto"] - 1
                lo, hi = intervalo(v)
                yield dict(
                    grupo=gr,
                    lado="CALL" if call else "PUT",
                    periodo=ep,
                    regla=regla,
                    n=len(v),
                    medio=1.9 * z["call_medio" if call else "medio"].mean() - 1,
                    puntas=v.mean(),
                    peor=1.9 * z["call_peor" if call else "peor"].mean() - 1,
                    p025=lo,
                    p975=hi,
                )


def curva():
    m = Q.cargar("CL", ("DESC",))
    assert mascara_a5_desc(m.ses).all()
    x = pd.read_csv(D / "CL_DIAS47.csv").dropna(subset=["previa"]).set_index("sesion")
    ids = pd.Index(m.ses).get_indexer(x.index)
    assert (ids >= 0).all() and not m.empalme[ids].any()
    t = x.minuto_ny.to_numpy(int) - Q.M0
    for h in [30, 60, 120, 240]:
        x[str(h)] = (
            (m.C[ids, t + h - 1] - m.O[ids, t])
            * x.lado
            * costos.tick_value_usd("MCL")
            / costos.tick_size("MCL")
        )
    assert np.allclose(x["120"], x.ruptura)
    guardar(x.reset_index(), "CURVA_DIAS")
    for tramo, g in x.dropna().groupby("tramo"):
        for ep, y in [
            ("hasta22", g[g.index < 20230101]),
            ("reciente", g[g.index >= 20230101]),
        ]:
            for h in ["30", "60", "120", "240"]:
                v = y[h] - costos.friccion_rt_usd("MCL", "adverso")
                l, u = intervalo(v)
                yield dict(
                    tramo=tramo,
                    periodo=ep,
                    minutos=h,
                    n=len(y),
                    bruto=y[h].mean(),
                    neto=v.mean(),
                    p025=l,
                    p975=u,
                    sin5=v.sort_values().iloc[:-5].mean(),
                )


if __name__ == "__main__":
    x = (
        pd.read_csv(D / "FX_DIAS47.csv")
        .merge(pd.DataFrame(llamadas()), on="sesion", validate="1:1")
        .sort_values("sesion")
    )
    assert len(x) == 1480
    x["anterior"] = pasado(x)
    guardar(x, "REGIMEN_DIAS")
    guardar(pd.DataFrame(regimen(x)), "REGIMEN")
    guardar(pd.DataFrame(curva()), "CURVA")
