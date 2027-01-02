"""D. Futuros en juego: elegir por volumen relativo a media mañana y seguir hasta 15:55. Uso: R2_d.py (años impares)."""
import warnings; warnings.filterwarnings("ignore")
from R2_base import *


@functools.lru_cache(None)
def tabla_d(T, atraso=0, sal=955):
    """Una fila por mercado y sesión: rv, movimiento por cada base (última apertura anterior a T), ganancia de comprar T -> sal."""
    F = []
    for s in F14:
        p = panel(s); rv = volcum(s)[1][T].to_numpy(); q = p.px(T - 1); prev = np.r_[np.nan, p.px(1000, 10)[:-1]]; prev[p.mala] = np.nan
        W = p.P[:, 480 - M0:T - 30 - M0]; hi, lo = np.nanmax(W, 1), np.nanmin(W, 1)
        F.append(pd.DataFrame(dict(sym=s, ses=p.ses, rv=rv, ayer=(q - prev) / p.u, dia=(q - p.px(480)) / p.u, rompe=np.where(q > hi, (q - lo) / p.u, np.where(q < lo, (q - hi) / p.u, 0)),
                                   g1=(p.px(sal) - p.px(T + atraso)) / p.u, c=p.c, u=p.u))[~p.mala])
    d = pd.concat(F); d = d[np.isfinite(d.g1) & np.isfinite(d.rv) & np.isfinite(d.u)]; d["orden"] = d.groupby("ses").rv.rank(ascending=False); return d


FILTRO = {"1 más": lambda d, m: d.orden == 1, "2 más": lambda d, m: d.orden <= 2, "rv>1.5": lambda d, m: d.rv > 1.5, "rv>1.5 y mov>.5": lambda d, m: (d.rv > 1.5) & (m.abs() > .5)}


def regla(T, base, filtro, atraso=0, sal=955):
    d = tabla_d(T, atraso, sal); m = d[base]; k = FILTRO[filtro](d, m) & (m.fillna(0) != 0); x = d[k].assign(g=np.sign(m[k]) * d.g1[k], mov=m[k].abs())
    # placebo: mercados con volumen normal (0,7 a 1,1), mismo día si hay, con el mismo tramo de movimiento
    z = d[(d.rv.between(.7, 1.1)) & (m.fillna(0) != 0)]; z = z.assign(g=np.sign(z[base]) * z.g1, mov=z[base].abs())
    if "mov" in filtro: z = z[z.mov > .5]
    return x, z


if __name__ == "__main__":
    T_ = []
    for T in (600, 660, 720, 780):
        for b in ("ayer", "dia", "rompe"):
            for f in FILTRO:
                x, z = regla(T, b, f); x, z = x[IMPAR(x.ses)], z[IMPAR(z.ses)]; r = med(x, f"{T // 60}h {b} {f}"); r["mes"] = round(len(x) / x.ses.floordiv(100).nunique(), 1); r["placebo"] = med(z)["bruto"]; T_.append(r)
    ver(T_); pd.DataFrame(T_).to_csv("R2_D_impares.csv", index=False)
