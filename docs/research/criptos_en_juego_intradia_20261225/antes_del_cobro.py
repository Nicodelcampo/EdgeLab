"""Familia 3 con la tasa estimada en vivo (premio medio desde el último cobro): comprar o vender 1, 2 o 4 h antes del cobro. Sólo ELEGIR."""
from base import *  # noqa: F401,F403


def premio(b):
    M = np.full_like(b.C, np.nan)
    for mes in np.unique(b.mes):
        p = TMP / f"premio_{mes}.npz"
        if p.exists():
            z = np.load(p)
            k = np.isin(z["t"], b.t)
            m = np.isin(z["sim"], b.sim)
            M[np.ix_(np.searchsorted(b.t, z["t"][k]), np.searchsorted(b.sim, z["sim"][m]))] = z["x"][k][:, m]
    return M


if __name__ == "__main__":
    L = Libro(["ELEGIR"])
    for b in bloques({"ELEGIR"}):
        P = premio(b)
        if not np.isfinite(P).any():
            continue
        nz = b.F != 0
        c = np.vstack([np.zeros((1, P.shape[1])), np.cumsum(np.nan_to_num(P), 0)])
        idx = np.where(nz, np.arange(b.N)[:, None], np.nan)
        ult = pd.DataFrame(idx).shift(1).ffill().values              # último cobro anterior a i
        for ant in (4, 8, 16):
            i, j = np.nonzero(nz)
            e = i - ant
            u = ult[np.maximum(e, 1), j]
            k = (e > 40) & np.isfinite(u) & (i + 2 < b.N)
            i, j, e, u = i[k], j[k], e[k], u[k].astype(int)
            a = np.where(e - u >= 4, u, e - 4)                       # al menos 1 h de premio
            pm = (c[e, j] - c[a, j]) / (e - a)
            f = pm + np.clip(1e-4 - pm, -5e-4, 5e-4)
            for nom, m in (("<=-10", f <= -10e-4), ("<=-20", f <= -20e-4), ("<=-40", f <= -40e-4), (">=5", f >= 5e-4), (">=15", f >= 15e-4)):
                s = np.zeros_like(b.C)
                s[e[m], j[m]] = 1
                for sal, h in (("15min antes", ant - 1), ("15min despues", ant + 1)):
                    L.agrega(b, f"tasa estimada{nom}pb entra{ant // 4}h antes sale {sal}", s, h)
    R = L.resumen(30)
    R.to_csv(AQUI / "VARIANTES_COBRO_ELEGIR.csv", index=False, float_format="%.3f")
    pd.set_option("display.width", 250, "display.max_colwidth", 70)
    print(R[["v", "n", "dias", "bruto", "fund", "exc", "t_exc", "neto", "t", "neto_dia", "t_dia", "n22", "n23", "mpos"]].round(1).to_string(index=False))
