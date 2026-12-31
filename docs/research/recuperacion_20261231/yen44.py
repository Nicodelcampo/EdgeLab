"""Seguimiento descriptivo de las dos rupturas M1 positivas en ambos cortes DESC. K68."""

from minuto44 import D, Path, pd, np, base, os, barras, replay, indice
from riesgo44 import dias


def main():
    x = pd.read_csv(D / "MINUTO44.csv").query("hasta22>0 and desde23>0")
    assert set(x.mercado) == {"6J"}
    s, a, u = barras(Path(os.environ["M1_DIR"]) / "6J_M1_nonadj_utc.parquet", True)
    canasta = dias()["con_orb", "historico"].neto
    tick = base.costos.tick_size("6J")
    valor = base.costos.tick_value_usd("6J")
    datos = []
    resumen = []
    for r in x.itertuples():
        _, e, f, sm = r.contexto.split("/")
        bruto = (
            replay(
                a, u, indice(e), int(r.mecanismo[4:-1]) * 4, indice(f), float(sm), tick
            )
            / tick
            * valor
        )
        z = (
            pd.DataFrame({"fila": r.fila, "sesion": s, "bruto": bruto})
            .query("sesion>=20080101")
            .dropna()
            .set_index("sesion")
        )
        assert len(z) == r.n1
        for caso in ("base", "adverso"):
            z[caso] = z.bruto - base.costos.friccion_rt_usd("6J", caso)
            v = z[caso]
            y = v.reindex(canasta.index.intersection(s), fill_value=0)
            rest = canasta.loc[y.index]
            g = y.groupby(y.index // 100)
            control = ((g.transform("sum") - y) / (g.transform("size") - 1)).fillna(y)
            roja = rest < 0
            resumen.append(
                dict(
                    fila=r.fila,
                    caso=caso,
                    n=len(v),
                    media=v.mean(),
                    hasta22=v.loc[:20221231].mean(),
                    desde23=v.loc[20230101:].mean(),
                    comunes=len(y),
                    activas=y.index.isin(v.index).sum(),
                    corr=y.corr(rest),
                    aporte=y.sum(),
                    sin5=y.sum() - y.nlargest(5).sum(),
                    rojos=y[roja].sum(),
                    control=control[roja].sum(),
                )
            )
        datos.append(z)
    pd.concat(datos).to_csv(
        D / "YEN_OPS44.csv.gz",
        float_format="%.6f",
        compression=dict(method="gzip", mtime=0),
    )
    pd.DataFrame(resumen).to_csv(D / "YEN44.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    main()
