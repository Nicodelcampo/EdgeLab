"""K68: excluye — sesiones con empalme afuera. ¿Qué medida de gamma dice si el día sigue o vuelve, y sirve lo que vence hoy? Uso: segunda.py CARPETA (con expo_*, viejo_* y DIX.csv)"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from reglas import AQUI, INDICES, armar, cadenas, costo, flujos, mercados, t_dia
from puntaje import pendiente
from edgelab.sdk import senales as S


def puesto(v, n=250): return pd.Series(v).rolling(n, min_periods=120).apply(lambda x: (x[:-1] < x[-1]).mean(), raw=True).to_numpy()


def medidas(s, M, Z, W, D):
    a, C, u, pc, pos, ok = armar(s, M, Z); r = {t: u(t) / pc - 1 for t in (600, 630, 840, 900, 930)}; f = flujos(Z, pos, r); w = flujos(W, pd.Series(np.arange(len(W["fecha"])), index=W["fecha"]).reindex(M.ses).to_numpy(), r)
    x = pd.read_csv(D / "DIX.csv", parse_dates=["date"], index_col=0).gex; sq = S._de_la_vispera(M, x); b = lambda v: np.where(ok, v, np.nan); m20 = pd.Series(np.where(M.empalme, 0, np.nan_to_num(M.ultimo(960) - M.previo(M.ultimo(960))))).rolling(20).sum().shift(1).to_numpy() / a
    P = dict(nueva=puesto(b(f["gamma", "diez"])), vieja=puesto(b(w["gamma", "diez"])), proveedor=puesto(b(f["otros"][:, 6])), squeeze=puesto(sq), vence_hoy=puesto(b(f["vence", "diez"])), vencio_ayer=puesto(b(f["otros"][:, 2])), tendencia20=puesto(m20)); return P, f["gamma", "diez"] < 0, a, C, u, ok


def main():
    D = Path(sys.argv[1]); MM = mercados(); Z, W = cadenas(D), cadenas(D, "viejo")
    A, B = [], []
    for s, M in MM.items():
        P, neg, a, C, u, ok = medidas(s, M, Z[s], W[s], D); ab = M.primera(M.O, 570, 5); c = costo(s, M, a, u); q = ok & M.pedidas()
        for t in (600, 630, 690, 780, 840, 900): m = (u(t) - ab) / a; A.append(pd.DataFrame(dict(mercado=s, fecha=M.ses, hora=t, mov=np.abs(m), sigue=np.sign(m) * (u(955) - u(t)) / a, costo=c, neg=neg, **P))[q])
        sd = pd.DataFrame(C).diff(10, axis=1).iloc[:, 580 - S.M0:930 - S.M0:10].std(axis=1).rolling(20).mean().shift(1).to_numpy()
        for t in range(600, 901, 30): m = (u(t) - u(t - 10)); B.append(pd.DataFrame(dict(mercado=s, fecha=M.ses, hora=t, z=np.abs(m) / sd, vuelve=-np.sign(m) * (u(t + 30) - u(t)) / a, costo=c, vence_hoy=P["vence_hoy"], nueva=P["nueva"]))[q])
    A, B = pd.concat(A), pd.concat(B); A.to_pickle(D / "SIGUE.pkl"); L = ["nueva", "vieja", "proveedor", "squeeze", "vence_hoy", "vencio_ayer", "tendencia20"]; F = []
    comun = A[L].notna().all(axis=1) & (A.mov > .1)
    for e, q in (("todo", A.fecha > 0), ("2018+", A.fecha >= 20180101)):
        for t in A.hora.unique():
            z = A[q & comun & (A.hora == t)]; f = dict(desde=e, hora=t, ops=len(z), sigue=z.sigue.mean())
            for k in L: b = pendiente(z.sigue, z[k], z.fecha, z.mercado); f |= {k: b[0], "t_" + k: b[1]}
            y = np.c_[z.nueva, z.tendencia20]; y = y - y.mean(0); g = np.linalg.lstsq(y, z.sigue - z.sigue.mean(), rcond=None)[0]; res = z.sigue - z.sigue.mean() - y @ g; V = np.linalg.inv(y.T @ y); G = pd.DataFrame(y * res.to_numpy()[:, None]).groupby(z.fecha.to_numpy()).sum().to_numpy(); se = np.sqrt(np.diag(V @ (G.T @ G) @ V)); f |= dict(t_nueva_con_tend=g[0] / se[0], t_tend_con_nueva=g[1] / se[1]); F.append(f)
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "MEDIDAS_GAMMA.csv", index=False); pd.set_option("display.width", 250, "display.max_columns", 30); print(F.round(3).to_string()); print("parecido entre medidas"); print(A[A.hora == 630][L].corr().round(2).to_string())
    G = []
    for e, q in (("todo", B.fecha > 0), ("2022+", B.fecha >= 20220101)):
        for n, w in (("mucho vence hoy", B.vence_hoy > .67), ("poco vence hoy", B.vence_hoy < .33), ("gamma alta", B.nueva > .67), ("gamma baja", B.nueva < .33)): z = B[q & w & (B.z > 1.5)]; G.append(dict(desde=e, dias=n, ops=len(z), vuelve=z.vuelve.mean(), t=t_dia(z.vuelve, z.fecha), costo=z.costo.mean()))
    G = pd.DataFrame(G); G.round(4).to_csv(AQUI / "VUELTA_30_MINUTOS.csv", index=False); print(G.round(4).to_string())


if __name__ == "__main__": main()
