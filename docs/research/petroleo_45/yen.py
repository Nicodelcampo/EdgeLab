"""Control de la fila 697 tras coser y excluir empalmes del SDK (K68), sólo DESC."""

from crudo import Q, pd, np, velas, replay, base, D, ANT, mascara_a5_desc


def main():
    m = Q.cargar("6J", ("DESC",))
    assert mascara_a5_desc(m.ses).all()
    a, u = velas(m, 0)
    tick = base.costos.tick_size("6J")
    p = replay(a, u, 24, 24, 88, 1.0, tick)
    op = (
        np.isfinite(p)
        & (m.ses >= 20080101)
        & (np.isfinite(a[:, :, 3]).sum(axis=1) >= 40)
    )
    x = pd.DataFrame(
        dict(
            sesion=m.ses[op],
            empalme=m.empalme[op],
            bruto=p[op] * base.costos.tick_value_usd("6J") / tick,
        )
    )
    for c in ["base", "adverso"]:
        x[c] = x.bruto - base.costos.friccion_rt_usd("6J", c)
    dias = pd.read_csv(
        ANT.parent / "patas_y_binarias_20261231/DIAS42.csv.gz", usecols=["praga"]
    ).praga.unique()
    x["comun"] = x.sesion.isin(dias)
    x.to_csv(D / "YEN45.csv", index=False, float_format="%.5f")
    print(x[x.sesion.isin([20231207, 20230309])])
    print(
        x.query("not empalme and comun")[["base", "adverso"]].agg(
            ["size", "sum", "mean"]
        )
    )


if __name__ == "__main__":
    main()
