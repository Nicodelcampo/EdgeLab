"""Contrastes de reloj sólo en días completos. No son filtros operables."""

from medir import D, guardar, intervalo, pd


def comparar(x):
    for e, g in x.groupby("escenario"):
        z = (
            g[g.ausentes == 0]
            .pivot(index=["sesion", "tipo"], columns="minuto", values="acierto")
            .dropna()
            .reset_index("tipo")
        )
        t = 1.9 * z[[50, 55, 60]] - 1
        t["diferencia"] = t[55] - (t[50] + t[60]) / 2
        d = pd.to_datetime(t.index.astype(str))
        k = [d.year, d.quarter, d.dayofweek]
        control = t[z.tipo == "control"]
        grupos = [v[z.tipo == "control"] for v in k]
        ref = control.groupby(grupos).mean()
        pago = t[z.tipo != "control"]
        ref = ref.reindex(
            pd.MultiIndex.from_arrays([v[z.tipo != "control"] for v in k])
        )
        ref.index = pago.index
        for nombre, w in [
            ("pago_completo", pago),
            ("control_completo", control),
            ("pago_pareado", pago[ref[55].notna()]),
            ("control_pareado", ref.dropna()),
            ("delta", (pago - ref).dropna()),
        ]:
            for col, v in w.items():
                l, h = intervalo(v)
                yield dict(
                    escenario=e,
                    grupo=nombre,
                    ventana=col,
                    n=len(v),
                    media=v.mean(),
                    p025=l,
                    p975=h,
                )


if __name__ == "__main__":
    guardar(pd.DataFrame(comparar(pd.read_csv(D / "TOKIO_DIAS46.csv"))), "PARES46")
