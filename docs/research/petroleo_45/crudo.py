"""DESC. K68: excluir marcas de empalme del SDK, control de calendario en CL."""

from preparar import Q, D, np, pd, sys

ANT = D.parent / "recuperacion_20261231"
sys.path.insert(0, str(ANT))
from minuto44 import replay, indice, base
from edgelab.holdout import mascara_a5_desc


def velas(m, despl):
    # La convención alternativa desplaza cada barra un minuto, sin cruzar sesión.
    u = np.stack([m.O, m.H, m.L, m.C], axis=-1)
    if despl:
        u[:, :-1] = u[:, 1:].copy()
        u[:, -1] = np.nan
    b = u.reshape(len(u), 92, 15, 4)
    a = np.full((len(u), 92, 4), np.nan)
    valid = np.isfinite(b[:, :, :, 3])
    i, j = np.where(valid.any(axis=2))
    a[i, j, 0] = b[i, j, valid.argmax(axis=2)[i, j], 0]
    a[i, j, 3] = b[i, j, 14 - valid[:, :, ::-1].argmax(axis=2)[i, j], 3]
    a[i, j, 1] = np.nanmax(b[i, j, :, 1], axis=1)
    a[i, j, 2] = np.nanmin(b[i, j, :, 2], axis=1)
    return a, u


def calendario(s):
    d = s % 100
    return np.select([d <= 4, d >= 26], ["inicio", "fin"], default="centro")


def operar(m, despl):
    a, u = velas(m, despl)
    s = m.ses
    assert mascara_a5_desc(s).all()
    tick = base.costos.tick_size("MCL")
    for r in pd.read_csv(ANT / "CL44.csv").itertuples():
        _, e, f, sm = r.contexto.split("/")
        t = indice(e)
        L = int(r.mecanismo[-2]) * 4
        if r.mecanismo.startswith("RUPT"):
            pnl = replay(a, u, t, L, indice(f), float(sm), tick)
        else:
            pnl = np.sign(base.ff(a)[:, t] - a[:, t - L, 0]) * (
                base.ff(a)[:, indice(f)] - a[:, t, 0]
            )
        # Cierre de sesión presente y sesión suficientemente completa como en 44.
        ok = np.isfinite(pnl) & (np.isfinite(a[:, :, 3]).sum(axis=1) >= 40) & ~m.empalme
        usd = pnl[ok] * base.costos.tick_value_usd("MCL") / tick
        z = pd.DataFrame(
            dict(
                fila=r.fila,
                reloj=despl,
                sesion=s[ok],
                tramo=calendario(s[ok]),
                bruto=usd,
            )
        )
        for caso in ["base", "adverso"]:
            z[caso] = usd - base.costos.friccion_rt_usd("MCL", caso)
        yield z


def resumir(x):
    for (fila, reloj), g in x.groupby(["fila", "reloj"]):
        for tramo in ["inicio", "fin", "centro", "extremos"]:
            v = g[g.tramo != "centro"] if tramo == "extremos" else g[g.tramo == tramo]
            rec = v[v.sesion >= 20230101]
            yield dict(
                fila=fila,
                reloj=reloj,
                tramo=tramo,
                n=len(v),
                base=v.base.mean(),
                adverso=v.adverso.mean(),
                doble=(2 * v.base - v.bruto).mean(),
                antes=v[v.sesion < 20230101].adverso.mean(),
                n_rec=len(rec),
                reciente=rec.adverso.mean(),
                sin5_rec=rec.adverso.sum() - rec.adverso.nlargest(5).sum(),
            )


def controles(x):
    # Una observación diaria para las 16 variantes, cero si no se activa.
    f = x.pivot(index="sesion", columns="fila", values="adverso").fillna(0).mean(axis=1)
    a = f.rename("usd").reset_index()
    a["mes"] = a.sesion // 100
    a["dia"] = pd.to_datetime(a.sesion.astype(str)).dt.dayofweek
    a["tramo"] = calendario(a.sesion)
    c = a[a.tramo == "centro"].groupby(["mes", "dia"]).usd.mean().rename("control")
    y = a[a.tramo != "centro"].join(c, on=["mes", "dia"])
    y["delta"] = y.usd - y.control
    return y


if __name__ == "__main__":
    m = Q.cargar("CL", ("DESC",))
    z = pd.concat([v for i in (0, 1) for v in operar(m, i)], ignore_index=True)
    z.to_csv(
        D / "CL_OPS45.csv.gz",
        index=False,
        float_format="%.6f",
        compression=dict(method="gzip", mtime=0),
    )
    pd.DataFrame(resumir(z)).to_csv(D / "CL45.csv", index=False, float_format="%.6f")
    pd.concat([controles(g).assign(reloj=i) for i, g in z.groupby("reloj")]).to_csv(
        D / "PARES45.csv", index=False, float_format="%.6f"
    )
