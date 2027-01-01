"""CL DESC K68: mismas operaciones filtradas de 49. Controles externos históricos, no señales."""

from fx50 import save, pd, Path, os, np, mascara_a5_desc
from recortar50 import P
from medir49 import Q


def externos():
    base = Path(os.environ["EIA50"])

    def eia(id):
        x = (
            pd.read_excel(base / (id + ".xls"), sheet_name=1, skiprows=2, index_col=0)
            .iloc[:, 0]
            .dropna()
        )
        return x.sort_index()

    a = pd.read_csv(os.environ["OVX50"])
    ov = (
        pd.Series(
            a.OVX.to_numpy(float), index=pd.to_datetime(a.DATE, format="%m/%d/%Y")
        )
        .dropna()
        .sort_index()
    )
    x = pd.read_csv(P / "CL_DIAS49.csv").set_index("sesion")
    assert mascara_a5_desc(x.index).all()
    fechas = pd.to_datetime(x.index.astype(str))

    def rezago(y, lag, tol):
        return y.reindex(
            fechas - pd.Timedelta(days=lag),
            method="ffill",
            tolerance=pd.Timedelta(days=tol),
        ).to_numpy()

    x["ovx"] = rezago(ov, 1, 5)
    x["stock"] = rezago(eia("WCESTUS1").diff(4), 10, 7)
    x["curva"] = rezago((eia("RCLC1") - eia("RCLC2")).dropna(), 1, 5)
    m = Q.cargar("CL", ("DESC",))
    assert mascara_a5_desc(m.ses).all()
    gap = (m.S.c - m.S.c_crudo).to_numpy()
    roll = pd.Series(
        np.where(m.empalme, np.sign(np.diff(gap, prepend=np.nan)), np.nan),
        index=pd.to_datetime(m.ses.astype(str)),
    )
    x["roll"] = rezago(roll.replace(0, np.nan).dropna(), 1, 35)
    return x


def tablas(x):
    for ep, y in [
        ("antes", x[x.index < 20230101]),
        ("reciente", x[x.index >= 20230101]),
    ]:
        for k, t in [("ovx", 30), ("stock", 0), ("curva", 0), ("roll", 0)]:
            for signo, z in [("mayor", y[y[k] > t]), ("menor_igual", y[y[k] <= t])]:
                a = z[z.index % 100 <= 4]
                c = z[z.index % 100 > 4]
                yield dict(
                    periodo=ep,
                    factor=k,
                    tramo=signo,
                    n=len(a),
                    bruto=a.bruto.mean(),
                    neto=a.neto.mean(),
                    sin5=a.neto.sort_values().iloc[:-5].mean(),
                    control=c.neto.mean(),
                    n_control=len(c),
                )


if __name__ == "__main__":
    a = externos()
    save(a.reset_index(), "CL_DIAS")
    save(pd.DataFrame(tablas(a)), "CL")
