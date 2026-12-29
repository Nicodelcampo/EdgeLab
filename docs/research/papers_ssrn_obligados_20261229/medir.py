"""K68: ajusta — matrices de base.py; entra y sale en la misma rueda. Seis ideas de papers de SSRN con alguien obligado. Uso: medir.py MATRICES [ORB_NQ.pkl] [--cuenta] -> TABLA.csv y REPLICAS.csv. Sólo DESC.

RECORRIDO: las rupturas entran en la apertura del minuto siguiente al que sale del rango, nunca en el extremo."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import causa as K, fed
AQ = Path(__file__).resolve().parent; _s = spec_from_file_location("base_mom", AQ.parent / "momentum_con_motivo_20261226/base.py"); B = module_from_spec(_s); sys.modules["base_mom"] = B; _s.loader.exec_module(B)
M0 = B.M0; SALIDA = 955
IDEAS = {"1 FED Russell": ("RTY", "fed"), "2 FED caida Russell": ("RTY", "fed_caida"), "4 NOTICIA 0830 Russell": ("RTY", "n0830"), "5 NOTICIA 1000 Russell": ("RTY", "n1000"), "6 RETROCESO oro": ("GC", "oro")}
REPLICAS = {**{f"1 en {s}": (s, "fed") for s in ("ES", "NQ", "YM", "EMD")}, **{f"{n} en {s}": (s, q) for n, q in ((4, "n0830"), (5, "n1000")) for s in ("NQ", "YM")}, "6 en SI": ("SI", "oro")}
VENTANA = {"fed": "10:36-15:55", "fed_caida": "10:36-15:55", "n0830": "08:36-15:50", "n1000": "10:06-15:50", "oro": "09:45-15:55"}
NOTICIAS = {"n0830": ("NFP_EMPLOYMENT_SITUATION", "CPI", "PPI", "RETAIL_SALES", "GDP_RELEASE", "PCE_PERSONAL_INCOME_OUTLAYS", "INITIAL_JOBLESS_CLAIMS"), "n1000": ("ISM_MANUFACTURING_PMI", "ISM_SERVICES_PMI", "JOLTS")}


def ops_fed(M, caida):
    """Compra tras el cierre de la primera operación; control, días sin compra de los meses de programa a la hora habitual de ese mes."""
    G = fed.por_dia(); G = G[G.programa]; mes = pd.Series(M.ses // 100); hora = G.desde.groupby(G.index // 100).median()
    d = pd.Series(M.ses).map(G.desde); h = d.fillna(mes.map(hora)).to_numpy(float); c = d.notna().astype(int).to_numpy(); i = np.flatnonzero(np.isfinite(h)); h = h[i].astype(int)
    x = (np.array([M.F[k, m - M0 - 1] for k, m in zip(i, h)], float) - M.ayer(M.p(960))[i]) / M.u[i]; q = x < -.2 if caida else np.isfinite(x)
    return i[q], h[q], np.full(q.sum(), SALIDA), np.ones(q.sum()), c[i][q], np.abs(x[q])


def ops_noticia(M, que):
    """Primera salida del rango de 30 minutos que incluye el dato; con las dos puntas en el mismo minuto no se opera."""
    a, b, fin = (485, 515, 720) if que == "n0830" else (575, 605, 780); N = pd.read_csv(Path("config/noticias/calendario_usd_tier1.csv")); t = pd.to_datetime(N.ts_utc, utc=True).dt.tz_convert("America/New_York"); q = N.evento.isin(NOTICIAS[que]) & (t.dt.hour * 60 + t.dt.minute == b - 5)
    dias = set(t[q].dt.strftime("%Y%m%d").astype(int)); hi, lo = M.rango(a, b); w = slice(b - M0, fin - M0)
    with np.errstate(invalid="ignore"): up, dn = np.asarray(M.H[:, w]) > hi[:, None], np.asarray(M.L[:, w]) < lo[:, None]
    n = up.shape[1]; ju, jd = (np.where(z.any(1), z.argmax(1), n) for z in (up, dn)); i = np.flatnonzero((np.minimum(ju, jd) < n) & (ju != jd)); j = np.minimum(ju, jd)[i]
    return i, b + j + 1, np.full(len(i), 950), np.where(ju < jd, 1., -1.)[i], np.isin(M.ses[i], list(dias)).astype(int), ((hi - lo) / M.u)[i]


def ops_oro(M):
    """Velas de 15 minutos de toda la sesión; medias sobre la serie continua ajustada. Se decide al cierre de la vela y se entra en el minuto siguiente."""
    n = (M.F.shape[1] // 15) * 15; f = lambda X, g: getattr(np, g).reduce(np.asarray(X[:, :n], float).reshape(len(X), -1, 15), 2)
    with np.errstate(all="ignore"): h, l = f(M.H, "fmax"), f(M.L, "fmin")
    c = np.asarray(M.F[:, 14:n:15], float); o = np.asarray(M.F[:, :n], float)[:, np.maximum(np.arange(0, n, 15) - 1, 0)]; vive = np.isfinite(h); s = pd.Series(np.where(vive, c, np.nan).ravel()); e50, e200 = (s.ewm(span=k, min_periods=k * 2, ignore_na=True).mean().to_numpy().reshape(c.shape) for k in (50, 200))
    k0 = 570 - M0; z = np.asarray(M.F[:, k0:n], float); prom = np.full(c.shape, np.nan); r = np.cumsum(z, 1) / np.arange(1, z.shape[1] + 1); prom[:, k0 // 15:] = r[:, 14::15]
    fin = np.arange(c.shape[1]) * 15 + 15 + M0; L = []
    for k in range(len(c)):
        listo = {1: False, 0: False}
        for j in np.flatnonzero((fin >= 585) & (fin <= 900)):
            if not (vive[k, j] and np.isfinite(e200[k, j])): continue
            g = 1. if c[k, j] > e200[k, j] and c[k, j] > prom[k, j] else -1. if c[k, j] < e200[k, j] and c[k, j] < prom[k, j] else 0.
            if not g or g * (c[k, j] - e50[k, j]) <= 0: continue
            toca = (l[k, j] <= e50[k, j]) if g > 0 else (h[k, j] >= e50[k, j]); q = 1 if toca and g * (c[k, j] - o[k, j]) > 0 else 0 if not toca else None
            if q is None or listo[q]: continue
            listo[q] = True; v = np.flatnonzero((g * (c[k] - e50[k]) < 0) & (fin > fin[j]) & (fin < SALIDA)); L.append((k, fin[j], fin[v[0]] if len(v) else SALIDA, g, q, abs(c[k, j] - e50[k, j]) / M.u[k]))
    return tuple(np.array(x) for x in zip(*L))


def correr(M, que):
    i, ent, sal, lado, c, tam = ops_oro(M) if que == "oro" else ops_noticia(M, que) if que in NOTICIAS else ops_fed(M, que == "fed_caida")
    x = B.operar(M, i, ent, sal, lado, .5, c); return x.merge(pd.DataFrame(dict(fecha=M.ses[i], clase=c, tam=tam)), on=['fecha', 'clase'], validate='one_to_one').assign(y=lambda z: z.fecha // 10000)


def orb(ruta):
    """Compras de ORB_NQ de los meses de programa: clase 1 si la Fed compra ese día."""
    x = pd.read_pickle(ruta)["ORB_NQ"]; G = fed.por_dia(); G = G[G.programa]; x = x[(x.lado > 0) & (x.fecha // 100).isin(set(G.index // 100))]
    return pd.DataFrame(dict(fecha=x.fecha, clase=x.fecha.isin(G.index).astype(int), bruto=x.b, costo=x.costo, u=x.a, tam=1.)).reset_index(drop=True)


def futuro(dir_):
    """Nada de futuro: alterar todo precio posterior a la entrada no puede cambiar qué días se entra, a qué hora ni de qué lado."""
    d = 0
    for s, que in IDEAS.values():
        M = B.Mkt(s, dir_); f = lambda m: (ops_oro(m) if que == "oro" else ops_noticia(m, que) if que in NOTICIAS else ops_fed(m, que == "fed_caida")); a = f(M); az = np.random.default_rng(1)
        for i in az.choice(len(a[0]), 12, replace=False):
            m = B.Mkt(s, dir_)
            for n in "OHLCF": X = np.array(getattr(m, n)); X[int(a[0][i]), int(a[1][i]) - M0:] *= 1.3; setattr(m, n, X)
            b = f(m); q = (b[0] == a[0][i]) & (b[4] == a[4][i]); d += int(not (q.sum() == 1 and b[1][q][0] == a[1][i] and b[3][q][0] == a[3][i]))
    return d


def main():
    dir_ = Path(sys.argv[1]); az = np.random.default_rng(29); L, S = {}, {}
    if "--futuro" in sys.argv: print("entradas distintas al alterar los precios posteriores (60 pruebas):", futuro(dir_)); return
    for k, (s, que) in IDEAS.items(): M = B.Mkt(s, dir_); L[k] = correr(M, que); S[k] = (s, VENTANA[que], M.ses[M.ok])
    if len(sys.argv) > 2 and sys.argv[2].endswith(".pkl"): L["3 FED ORB_NQ"] = orb(sys.argv[2]); S["3 FED ORB_NQ"] = ("NQ", "10:00-15:55", (M := B.Mkt("NQ", dir_)).ses[M.ok])
    print(pd.DataFrame([dict(idea=k, n=(x.clase == 1).sum(), control=(x.clase == 0).sum(), **K.alcanza(x.fecha[x.clase == 1], S[k][2], *S[k][:2])) for k, x in L.items()]).to_string())
    if "--cuenta" in sys.argv: return
    T = pd.DataFrame([dict(idea=k, **K.resumen(x, *S[k][:2], S[k][2], az)) for k, x in L.items()]); T["tope_azar_t"] = K.tope_azar([x.bruto[x.clase == 1] for x in L.values()], az)
    R = []
    for k, (s, que) in REPLICAS.items(): M = B.Mkt(s, dir_); R.append(dict(idea=k, **K.resumen(correr(M, que), s, VENTANA[que], M.ses[M.ok], az)))
    R = pd.DataFrame(R); T.round(4).to_csv(AQ / "TABLA.csv", index=False); R.round(4).to_csv(AQ / "REPLICAS.csv", index=False); print(T.round(3).T.to_string()); print(R.round(3).T.to_string()); pd.to_pickle(L, dir_ / "papers_ssrn.pkl")


if __name__ == "__main__": main()
