# K68: excluye — usa operaciones ya guardadas que dejan afuera los empalmes.
"""¿Pagan más en clima bueno las mejores estrategias de índices, en NETO, y cambia eso una cuenta Lucid Flex 50K? Sólo DESC.
Escrito antes de medir. Clima de cada día: aprendido en los años de la otra paridad y sólo de estrategias que no ganan los mismos días que la medida (correlación < 0,3).
Tres tercios cortados con los años que enseñan. Versiones fijas: todos los días; sin el tercio malo; doble tamaño en el bueno y nada en el malo. Control: el clima corrido en el calendario.
Uso: medir.py <props.npz de canon_props_intradia_20261225/series.py>"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]; AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(RAIZ), str(AQ.parent / "canon_props_intradia_20261225")]
from edgelab import costos  # noqa: E402
from edgelab.sinapsis import memoria as ME, neuronas as NE, red as RE  # noqa: E402

PROPIAS = "C2VZ DEVUELVE DEVUELVE_CON_MIEDO IBS_SESION ORB_NQ PANICO PCR30 PRE_FOMC PRIMA_QQQ REVERSION_DE_DIA RUPTURA_PREVIA SKEW25 TESTIMONIO TERCER_VIERNES".split()
REF = dict(NQ=28470.75, ES=7000., YM=48000., RTY=2500.); MIC = dict(NQ="MNQ", ES="MES", YM="MYM", RTY="M2K"); GEM = 40


def series(npz):
    """USD netos por sesión de un micro de NQ a precio de hoy; varias patas el mismo día se promedian. Fricción fija de hoy, en puntos."""
    S = {}
    for n in PROPIAS:
        d = pd.read_csv(RAIZ / f"docs/estrategias/{n}.csv.gz"); d = d[d.mercado.isin(REF)]; r = d.mercado.map(REF); c = d.mercado.map(lambda m: costos.friccion_rt_puntos(MIC[m]))
        d["b"] = d.lado.map(dict(COMPRA=1, VENTA=-1)) * (d.precio_salida - d.precio_entrada) / d.precio_entrada * REF["NQ"] * 2; d["n"] = d.b - c / r * REF["NQ"] * 2; g = d.groupby(["sesion", "mercado"])[["b", "n"]].sum().groupby("sesion").mean(); S[n] = g[[ME._desc(int(i)) for i in g.index]]
    z = np.load(npz)
    for k in "TRZ": p = pd.Series(z[k + "_p"], z["cal"]); p = p[p != 0]; S[k] = pd.DataFrame(dict(b=p, n=p))
    return S


def tercios(S, M, Z, corrido=0):
    """Tercio de clima (0 malo, 1, 2 bueno) de cada sesión para cada estrategia."""
    Z = np.roll(Z, corrido, axis=0); par = M.ses // 10000 % 2 == 0; V = np.nan_to_num(M.Y); q = np.sqrt((V ** 2).sum(1)) + 1e-9; med = [RE.medir(M.Y[:, m], Z[m]) for m in (par, ~par)]; T = {}
    for n, s in S.items():
        y = s.b.reindex(M.ses); y = np.nan_to_num(((y - y.mean()) / y.std()).to_numpy()); f = np.abs(V @ y / q / np.sqrt((y ** 2).sum())) < .3; t = np.zeros(len(M.ses), int)
        for m, z in zip((par, ~par), med): a = RE.clima(z[f], M.campana[f], Z, m); t[~m] = np.digitize(a[~m], np.quantile(a[m], [1 / 3, 2 / 3]))
        T[n] = pd.Series(t, M.ses)
    return T


def resumen(S, T):
    L = []
    for n, s in S.items():
        t = T[n].reindex(s.index); ok = t.notna(); x, t = s.n[ok], t[ok].astype(int); g = [x[t == j] for j in range(3)]; a, b = g[2], g[0]
        L.append(dict(estrategia=n, dias=len(x), **{f"d_{k}": len(v) for k, v in zip(("malo", "medio", "bueno"), g)}, todos=x.mean(), **{k: v.mean() for k, v in zip(("malo", "medio", "bueno"), g)}, t_dif=(a.mean() - b.mean()) / np.sqrt(a.var() / max(len(a), 2) + b.var() / max(len(b), 2)) if min(len(a), len(b)) > 5 else np.nan, sd=x.std()))
    return pd.DataFrame(L)


def cuenta(p, micros=1, caminos=1200):
    from rotacion import indices, lflex, rotar
    p = p * micros; lo = np.minimum(p, 0); J = indices(caminos, 504, len(p), 11); pl = lflex(3000, 2000, 1200, 150, 2000, 97.6, cons_e=.5, dmin=2)
    x = rotar(J, np.stack([p, p]), np.stack([lo, lo]), pl[None].copy(), np.zeros(1, np.int64), np.ones(1), np.ones(1), 500., 1., 1, 1, 10, 0, 1e18, 0, 0., 0., 0., -1, 10, 0); return dict(neto12=x[:, 0].mean(), pierde=(x[:, 0] < 0).mean(), cobra=(x[:, 7] >= 0).mean(), compradas=x[:, 3].mean())


def canasta(S, T, nombres, cal, pesos, junta):
    P = pd.DataFrame({n: S[n].n.reindex(cal) for n in nombres}); W = pd.DataFrame({n: T[n].reindex(cal).fillna(1).astype(int).map(dict(enumerate(pesos))) for n in nombres}).where(P.notna(), 0.)
    x = (P.fillna(0) * W).sum(axis=1); return (x if junta == "suma" else x / (W > 0).sum(axis=1).clip(lower=1)).to_numpy()


VER = {"todos los días": (1, 1, 1), "sin los malos": (0, 1, 1), "malo 0, medio 1, bueno 2": (0, 1, 2)}


def uno(x):
    S, M, Z, g = x; T = tercios(S, M, Z, g); r = resumen(S, T); L = []
    for nom, ns, desde, j in (("propias, 1 micro repartido", PROPIAS, 20120101, "media"), ("propias desde 2020", PROPIAS, 20200101, "media"), ("T+R+Z, 1 micro cada una", list("TRZ"), 20190101, "suma")):
        cal = M.ses[(M.ses >= desde) & (M.ses <= 20260930)]
        for v, w in VER.items():
            p = canasta(S, T, ns, cal, w, j); c = cuenta(p); L.append(dict(g=g, canasta=nom, version=v, dias_mes=(p != 0).mean() * 21, usd_dia=p[p != 0].mean(), sharpe=p.mean() / p.std() * 252 ** .5, peor=p.min(), **c))
    z = (r.bueno - r.malo) / r.sd; ok = r[["d_malo", "d_bueno"]].min(axis=1) >= 15; return dict(g=g, brecha=z[ok].mean(), a_favor=(z[ok] > 0).mean()), r, pd.DataFrame(L)


if __name__ == "__main__":
    S = series(sys.argv[1]); M, _, _ = ME.cargar(RAIZ); Z, _ = NE.cargar(RAIZ); f = M.clase == "INDICES"; i = np.isin(M.ses, Z.index); M = ME.Memoria(M.Y[f][:, i], M.ses[i], M.campana[f], M.regla[f], M.mercado[f], M.clase[f]); Z = Z.loc[M.ses].to_numpy(float)
    G = np.random.default_rng(21).choice(np.arange(60, len(Z) - 60), GEM, replace=False)
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(uno, [(S, M, Z, int(g)) for g in (0, *G)]))
    pd.set_option("display.width", 220); r = R[0][1].round(2); r.to_csv(AQ / "POR_ESTRATEGIA.csv", index=False, lineterminator="\n"); print(r.to_string(index=False))
    b = pd.DataFrame([x[0] for x in R]); print("\nbrecha media bueno-malo en desvíos", b.brecha[0].round(4), "gemelos 95 %", b.brecha[1:].quantile(.95).round(4), "le gana a", (b.brecha[1:] < b.brecha[0]).mean(), "| a favor", b.a_favor[0].round(2))
    c = pd.concat([x[2] for x in R]); a = c[c.g == 0].set_index(["canasta", "version"]).drop(columns="g"); q = c[c.g > 0].groupby(["canasta", "version"], sort=False)
    for k in ("usd_dia", "sharpe", "neto12", "pierde"): a[k + "_gem"] = q[k].mean()
    a["sharpe_gana"] = [(c[(c.g > 0) & (c.canasta == i) & (c.version == v)].sharpe < x).mean() for (i, v), x in a.sharpe.items()]; a["neto_gana"] = [(c[(c.g > 0) & (c.canasta == i) & (c.version == v)].neto12 < x).mean() for (i, v), x in a.neto12.items()]
    a.round(3).to_csv(AQ / "CUENTA.csv", lineterminator="\n"); print(a.round(2).to_string())
