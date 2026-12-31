"""Diagnóstico posterior a K68. DESC del crudo, sin buscar la mejor fecha."""

from minuto44 import D, Path, pd, np, base, os, barras, replay, indice
from empalmes44 import ventana
from riesgo44 import dias


def main():
    k68 = pd.read_csv(D / "MATRIZ_K68.csv")
    x = pd.read_csv(D / "MATRIZ44.csv")
    filas = x[x.fila.isin(k68.query("doble>0").fila)]
    assert set(filas.mercado) == {"CL"}
    s, a, u = barras(Path(os.environ["M1_DIR"]) / "CL_M1_nonadj_utc.parquet", True)
    canasta = dias()["con_orb", "historico"].neto
    atr = (
        pd.Series(np.nanmax(a[:, :, 1], axis=1) - np.nanmin(a[:, :, 2], axis=1))
        .shift(1)
        .rolling(20)
        .mean()
        .to_numpy()
    )
    tick = base.costos.tick_size("MCL")
    valor = base.costos.tick_value_usd("MCL")
    k = base.costos.friccion_rt_usd("MCL", "base")
    adv = base.costos.friccion_rt_usd("MCL", "adverso")
    out = []
    ops = []
    for r in filas.itertuples():
        _, e, f, sm = r.contexto.split("/")
        t = indice(e)
        L = int(r.mecanismo[-2]) * 4
        if r.mecanismo.startswith("RUPT"):
            pnl = replay(a, u, t, L, indice(f), float(sm), tick)
        else:
            assert r.mecanismo == "SIGUE3h"
            pnl = np.sign(base.ff(a)[:, t] - a[:, t - L, 0]) * (
                base.ff(a)[:, indice(f)] - a[:, t, 0]
            )
        op = (s >= 20080101) & np.isfinite(pnl) & (atr > 0)
        v = ~ventana("CL", s)
        usd = pnl * valor / tick
        z = pd.DataFrame(
            dict(
                sesion=s[op],
                fila=r.fila,
                bruto=usd[op],
                base=usd[op] - k,
                adverso=usd[op] - adv,
                fuera=v[op],
            )
        )
        ops.append(z)
        valido = z[z.fuera].set_index("sesion")
        net = valido.base
        y = net.reindex(canasta.index.intersection(s), fill_value=0)
        # Rotaciones de la máscara de fechas dentro de cada mes observado. Cada giro mantiene n por mes.
        fechas = pd.DataFrame(dict(v=v[op], net=usd[op] - k), index=s[op])
        cambios = (
            np.array(
                [
                    np.roll(g.v.to_numpy(), j) @ g.net.to_numpy()
                    for _, g in fechas.groupby(fechas.index // 100)
                    for j in range(1, 21)
                ]
            )
            .reshape(-1, 20)
            .sum(axis=0)
        )
        out.append(
            dict(
                fila=r.fila,
                mecanismo=r.mecanismo,
                contexto=r.contexto,
                n=len(net),
                base=net.mean(),
                hasta22=net.loc[:20221231].mean(),
                desde23=net.loc[20230101:].mean(),
                adverso=valido.adverso.mean(),
                n_reciente=len(valido.loc[20230101:]),
                adv_reciente=valido.adverso.loc[20230101:].mean(),
                adv_reciente_sin5=valido.adverso.loc[20230101:].sum()
                - valido.adverso.loc[20230101:].nlargest(5).sum(),
                doble=net.mean() - k,
                control=cambios.mean() / len(net),
                giros_mejores=(cambios >= net.sum()).sum(),
                sin5=net.sum() - net.nlargest(5).sum(),
                corr=y.corr(canasta.loc[y.index]),
                aporte=y.sum(),
                rojos=y[canasta.loc[y.index] < 0].sum(),
            )
        )
    pd.DataFrame(out).to_csv(D / "CL44.csv", index=False, float_format="%.6f")
    pd.concat(ops).to_csv(
        D / "CL_OPS44.csv.gz",
        index=False,
        float_format="%.6f",
        compression=dict(method="gzip", mtime=0),
    )


if __name__ == "__main__":
    main()
