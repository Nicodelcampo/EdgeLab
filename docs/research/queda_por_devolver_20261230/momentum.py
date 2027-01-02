"""K68: ajusta — matrices de base.py; entra y sale en la misma sesión. Avance parejo y contexto sobre las seis reglas de momentum con motivo. Uso: momentum.py MATRICES (con COT_LEGADO en el entorno). Sólo DESC."""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; RA = AQ.parent; sys.path = [x for x in sys.path if Path(x or ".").resolve() != AQ]; sys.path.insert(0, str(RA / "momentum_con_motivo_20261226"))
import segunda as G, base as B, reglas as R  # noqa: E402
from edgelab.sdk import senales as Q  # noqa: E402
SEIS = ("STOPS_FRESCOS", "ACUERDO_FRESCO", "NOCHE_ATRAPADA_FRESCA", "CIERRE_CONFIRMADO", "SQUEEZE_FRESCO", "IMAN_DE_STOPS"); PCT = (.5, .6, .7)


def abre(s): return 500 if s in (*B.BONOS, *B.METALES) else 540 if s in B.ENERGIA else 180 if s in B.DIVISAS else 570


def corte(M, x, q): return pd.Series(np.where(M.ok | np.isfinite(x), x, np.nan)).rolling(250, min_periods=120).quantile(q).shift().to_numpy()


def llegada(M, i, ent, lado):
    """Desde la apertura hasta el múltiplo de 5 anterior a la entrada: a favor, y percentiles de tamaño y de avance sobre recorrido."""
    a, m5 = abre(M.sym), np.asarray(ent, int) // 5 * 5; S = {f"parejo{int(100 * q)}": np.zeros(len(i), bool) for q in PCT}; S["grande"] = np.zeros(len(i), bool)
    for b in np.unique(m5[m5 >= a + 15]):
        c = np.arange(b, a - 1, -5)[::-1] - B.M0 - 1; F = np.asarray(M.F[:, c], float); x = F[:, -1] - F[:, 0]
        with np.errstate(all="ignore"): er = np.abs(x) / np.abs(np.diff(F, axis=1)).sum(1); t = np.abs(x) / M.u
        q = m5 == b; k = i[q]; fav = np.sign(x[k]) == lado[q]; S["grande"][q] = fav & (t > corte(M, t, .6))[k]
        for p in PCT: S[f"parejo{int(100 * p)}"][q] = fav & (t > corte(M, t, p))[k] & (er > corte(M, er, p))[k]
    return S


def una(x):
    s, reglas = x; M = R.mk(s); L = []; Z = Q.SENALES["CONTEXTO_RUPTURA"].funcion(Q.cargar_con_pasado(s)) if s in B.INDICES else None
    for n in reglas:
        T = G.V2[n][0](M).reset_index(drop=True); i = np.searchsorted(M.ses, T.fecha.to_numpy()); g = T.lado.to_numpy(); T = T.assign(regla=n, **llegada(M, i, T.ent, g))
        T["contexto"] = np.nan if Z is None else np.where(Z["valida"][i], Z["lados"][i, (g < 0).astype(int)], np.nan); L.append(T)
    return pd.concat(L)


def principal(d):
    por = {s: [n for n in SEIS if s in G.V2[n][1]] for s in B.TODOS}
    with Pool(3) as p: T = pd.concat(p.map(una, [(s, r) for s, r in por.items() if r], chunksize=1), ignore_index=True)
    T["neto"] = T.bruto - T.costo; T.to_pickle(Path(d) / "momentum6.pkl"); E, C, F, az = T[T.clase == 1], T[T.clase == 0], [], np.random.default_rng(30)
    def fila(que, x, col, sorteos=0):
        x = x.dropna(subset=[col]); w = x[col].to_numpy(bool); g = (x.regla + x.sym).to_numpy(); r = dict(que=que, palanca=col, con=int(w.sum()), sin=int((~w).sum()), bruto_con=x.bruto[w].mean(), neto_con=x.neto[w].mean(), t_con=B.t_dia(x.neto[w], x.fecha[w]), neto_sin=x.neto[~w].mean())
        for e, q in (("", x.fecha > 0), ("_antes18", x.fecha < 20180101), ("_desde18", x.fecha >= 20180101)): r["dif" + e], r["t" + e] = diferencia(x.neto[q], x[col][q].astype(bool), x.fecha[q], g[q.to_numpy()])
        if sorteos:
            k = (x.regla + (x.fecha // 10000).astype(str)).astype("category").cat.codes.to_numpy(); o = np.argsort(k, kind="stable"); y, v, gg, kk = x.neto.to_numpy()[o], w[o], g[o], k[o]; y = y - pd.Series(y).groupby(gg).transform("mean").to_numpy()
            def b(z): z = z - pd.Series(z.astype(float)).groupby(gg).transform("mean").to_numpy(); return (y * z).sum() / (z ** 2).sum()
            obs = b(v); r["p"] = (1 + sum(b(v[np.lexsort((az.random(len(v)), kk))]) >= obs for _ in range(sorteos))) / (1 + sorteos)
        F.append(r)
    for c in ("parejo60", "contexto"):
        fila("LAS SEIS", E, c, 1000); fila("control, sin motivo", C, c); fila("sólo índices", E[E.sym.isin(B.INDICES)], c)
        for n in SEIS: fila(n, E[E.regla == n], c)
    for c in ("parejo50", "parejo70", "grande"): fila("LAS SEIS", E, c)
    F = pd.DataFrame(F).round(4); F.to_csv(AQ / "TABLA_MOMENTUM.csv", index=False); pd.set_option("display.width", 260); print(F.round(3).to_string())


def diferencia(d, w, f, g):
    z = pd.DataFrame(dict(d=np.asarray(d), w=np.asarray(w, float), f=np.asarray(f), g=g)); z[["d", "w"]] -= z.groupby("g")[["d", "w"]].transform("mean"); q = (z.w ** 2).sum()
    if q < 5: return np.nan, np.nan
    b = (z.d * z.w).sum() / q; e = ((z.d - b * z.w) * z.w).groupby(z.f).sum(); return b, b / ((e ** 2).sum() ** .5 / q)


if __name__ == "__main__": principal(sys.argv[1])
