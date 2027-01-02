"""Familia 2: precio x open interest a 1 y 4 h (60 más negociadas). El OI se usa con 15 min de atraso. Uso: familia_oi.py ELEGIR"""
import pickle
import sys

from base import *  # noqa: F401,F403
from medir_familias import quintiles


def carga_oi(b, col="oi"):
    M = np.full_like(b.C, np.nan)
    for mes in np.unique(b.mes):
        p = TMP / f"oi_{mes}.parquet"
        if not p.exists():
            continue
        q = pd.read_parquet(p)
        q = q[(q.t >= b.t[0]) & (q.t <= b.t[-1]) & q.s.isin(b.sim)]
        M[(q.t.values - b.t[0]) // 900, np.searchsorted(b.sim, q.s.astype(str).values)] = q[col].values
    M[M <= 0] = np.nan
    r = np.full_like(M, np.nan)
    r[1:] = M[:-1]                                       # atraso de 15 min
    return pd.DataFrame(r).ffill(limit=4).values


def f2(b, L):
    oi = carga_oi(b)
    if np.isfinite(oi).mean() < 0.01:
        return
    top = carga_oi(b, "top_v")
    ls = carga_oi(b, "ls_n")
    for k in (4, 16):
        doi = np.full_like(oi, np.nan)
        doi[k:] = oi[k:] / oi[:-k] - 1
        r = atras(b, k)
        with np.errstate(all="ignore"):
            z = r / (b.sb * np.sqrt(k / 96))
        paso = (b.hora % (k // 4) == 0)[:, None]
        uni = (b.rk <= 60) & np.isfinite(doi) & np.isfinite(z)
        for np_, sp in (("sube", 1), ("cae", -1)):
            for no, so in (("OI sube", 1), ("OI baja", -1)):
                for uz, uo in ((2, 0.03), (3, 0.06)):
                    s = (paso & uni & (z * sp >= uz) & (doi * so >= uo)).astype(float) * sp
                    for h in (16, 48, 95):
                        L.agrega(b, f"F2 seguir {np_}>={uz}d {no}>={uo:.0%} {k // 4}h {(h + 1) // 4}h", s, h, tope=60)
        # corte transversal: cambio de OI puro, y OI por signo del precio
        for nom, v in (("dOI", doi), ("dOI x signo precio", doi * np.sign(r)), ("dOI sin precio", np.where(np.abs(z) < 0.5, doi, np.nan))):
            s = np.zeros_like(oi)
            p = paso[:, 0]
            s[p] = quintiles(v[p], uni[p])
            for h in (16, 32, 95):
                L.agrega(b, f"F2 quintil {nom} {k // 4}h {(h + 1) // 4}h", s, h, tope=60)
    # gente contra grandes: cambio de 4 h de la proporción de cuentas largas y de las posiciones de los grandes
    p = b.hora % 4 == 0
    for nom, m in (("cuentas largas", ls), ("grandes largos", top)):
        d = np.full_like(m, np.nan)
        d[16:] = np.log(m[16:] / m[:-16])
        s = np.zeros_like(oi)
        s[p] = quintiles(d[p], (b.rk[p] <= 60) & np.isfinite(d[p]))
        for h in (16, 32, 95):
            L.agrega(b, f"F2 quintil cambio {nom} 4h {(h + 1) // 4}h", s, h, tope=60)


if __name__ == "__main__":
    solo = sys.argv[1:] or ["ELEGIR"]
    L = Libro(solo)
    for b in bloques(set(solo)):
        if b.mes[0] >= "202112" or b.mes[-1] >= "202201":
            f2(b, L)
    pickle.dump({k: pd.concat(v, ignore_index=True) for k, v in L.d.items() if "quintil" not in k}, open(TMP / f"ops_oi_{'_'.join(solo)}.pkl", "wb"))
    R = L.resumen()
    R.to_csv(AQUI / f"VARIANTES_OI_{'_'.join(solo)}.csv", index=False, float_format="%.3f")
    print(len(R), "variantes")
