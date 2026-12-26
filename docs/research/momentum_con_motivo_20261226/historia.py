"""Lectura congelada de la noche atrapada en datos que nunca vio, y las reglas de la tercera vuelta que pasaron a la prueba afuera.

Uso: historia.py MATRICES NUEVAS HISTDATA"""
# K68: no aplica — contado y CFD, sin cambio de contrato; EMD usa las matrices ajustadas de base.py.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
FA, FB, HD = (Path(x).resolve() for x in sys.argv[1:4]); sys.argv = [sys.argv[0], str(FA), str(FB)]; sys.path.insert(0, str(Path(__file__).parent))
import base as B, reglas as R, noche as N, no_vistos as V, tercera as T3
h = lambda *p: f"{HD}/" + "+".join(p)
VIEJOS = dict(STOXX=(h("etxeur:2010-01-01:2019-01-01", "grxeur:2020-06-16:2023-12-01"), "Europe/Berlin", 540), HANGSENG=(h("hkxhkd:2010-01-01:2026-01-01"), "Asia/Hong_Kong", 570), CAC_V=(h("frxeur:2010-01-01:2016-01-01"), "Europe/Paris", 540),
              FTSE_V=(h("ukxgbp:2010-01-01:2016-01-01"), "Europe/London", 480), NIKKEI_V=(h("jpxjpy:2010-01-01:2016-01-01"), "Asia/Tokyo", 540), ASX_V=(h("auxaud:2010-01-01:2016-01-01"), "Australia/Sydney", 600), DAX_V=(h("grxeur:2010-01-01:2013-10-01"), "Europe/Berlin", 540))
COSTO = dict(STOXX=.0119, HANGSENG=.0211, CAC_V=.0119, FTSE_V=.0122, NIKKEI_V=.0157, ASX_V=.0211, DAX_V=.012)      # el medido en el mismo índice desde 2016; Euro Stoxx como CAC y Hong Kong como Australia: estimados
PASAN = dict(CIERRE_ATRAPADO=(*V.IDX, *VIEJOS, "EMD"), DESAPALANCAMIENTO=(*V.IDX, *VIEJOS, "EMD"), DATO_ATRAPADO=(*V.FX, "EMD"), ASIA_ATRAPADA=tuple(V.FX))


def noches(s):
    B.costo = lambda sym, a, b: (np.zeros(np.shape(a)), True); M = R.Mkt(s, FB); g = np.random.default_rng(5); q = [N.regla(M, fechas=g).query("clase==1").bruto.agg(["sum", "size"]).tolist() for _ in range(60)]
    return s, N.regla(M).assign(costo=COSTO[s]), N.regla(M, noche=0.4).assign(costo=COSTO[s]), q


def otras(x): n, s = x; B.costo = lambda sym, a, b: (np.zeros(np.shape(a)), True); return T3.V3[n][0](R.Mkt(s, FA if s == "EMD" else FB)).assign(regla=n)


def f(t): return pd.Series(dict(n=len(t), dias=t.fecha.nunique(), bruto=t.bruto.mean(), t=B.t_dia(t.bruto, t.fecha), neto=(t.bruto - t.costo).mean(), t_n=B.t_dia(t.bruto - t.costo, t.fecha), gana=(t.bruto > t.costo).mean()))


if __name__ == "__main__":
    with Pool(3) as p:
        for r in p.imap_unordered(V.armar, [(s, v, FB) for s, v in {**V.IDX, **V.FX, **VIEJOS}.items() if not (FB / f"{s}_s.npz").exists()]): print(*r, flush=True)
        Z = p.map(noches, list(VIEJOS), chunksize=1); W = pd.concat(p.map(otras, [(n, s) for n, L in PASAN.items() for s in L], chunksize=1))
    pd.set_option("display.width", 220); K = dict(float_format="%.3f"); X = pd.concat([z[1] for z in Z], ignore_index=True); Y = pd.concat([z[2] for z in Z], ignore_index=True); E = X[X.clase == 1]; F = Y[Y.clase == 1]; tarde = E.ent > 585
    print("\nNoche atrapada, datos nunca vistos"); print(pd.DataFrame({"base 0,3": f(E), "control: ayer ya fue": f(X[X.clase == 0]), "noche 0,4": f(F), "cruce hasta 15 min": f(E[~tarde]), "cruce después": f(E[tarde]), "0,4 y 15 min": f(F[F.ent <= 585]), "antes de 2016": f(E[E.fecha < 20160000]), "desde 2016": f(E[E.fecha >= 20160000]), "desde 2020": f(E[E.fecha >= 20200000])}).T.to_string(**K))
    q = np.array([z[3] for z in Z]).sum(0); q = q[:, 0] / q[:, 1]; print("placebo de fechas: media", round(q.mean(), 4), "máximo", round(q.max(), 4), "veces que supera a la regla", (q >= E.bruto.mean()).mean()); print(E.groupby("sym").apply(f).to_string(**K)); print(E.groupby(E.fecha // 10000).apply(f)[["n", "bruto", "neto"]].T.to_string(**K))
    d = (E.bruto - E.costo).groupby(E.fecha).sum().sort_values(); print("neto sin los 10 mejores días", round(d.iloc[:-10].sum() / len(E), 4)); E.to_pickle(str(FB) + "_historia.pkl")
    print("\nTercera vuelta afuera (sólo bruto)"); print(W.groupby(["regla", "clase"]).apply(f)[["n", "dias", "bruto", "t"]].to_string(**K)); W[W.clase == 1].to_pickle(str(FB) + "_otras.pkl")
