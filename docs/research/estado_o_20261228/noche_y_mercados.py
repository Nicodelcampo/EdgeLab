"""K68: excluye — ver `estado.py`. Partes A, B y D de IDEAS.md: a qué hora paga el estado O, qué pasa si se decide durante la noche y si vale en otros mercados; sólo DESC. Uso: noche_y_mercados.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI)]
from estado import media_t, mercado, tabla  # noqa: E402

INDICES = ("ES", "NQ", "YM", "RTY"); HORAS = (-355, -240, -120, 0, 120, 180, 300, 505, 570, 600, 720, 840, 955); DECIDE = (-240, 0, 180, 300, 510); RIESGO = dict(NKD=1, HG=1, CL=1, **{"6E": 1, "6B": 1, "6J": -1}, ZN=-1, ZB=-1, GC=-1); OTROS = ("GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B", "6J", "NKD")
hora = lambda m: f"{m // 60 % 24}:{m % 60:02d}"


def main():
    I = {s: mercado(s) for s in INDICES}; M, v, ok, _, _ = I["NQ"]; dia = M.ses[ok]; w = (v[ok] == 1).astype(float); print("días", len(dia), "con estado desde 2018", int(w[dia >= 20180101].sum()), "antes", int(w[dia < 20180101].sum()))
    def serie(s, X): m, _, k, _, _ = I[s]; return pd.Series(X[k], index=m.ses[k]).reindex(dia).to_numpy()
    P = {s: np.stack([m.primera(m.O, h, 10) if h != 955 else m.primera(m.O, 955, 5) for h in HORAS], 1) for s, (m, *_) in I.items()}
    A = pd.DataFrame({f"{hora(HORAS[j])} a {hora(HORAS[j + 1])}": np.nanmean([serie(s, (P[s][:, j + 1] - P[s][:, j]) / I[s][3]) for s in INDICES], 0) for j in range(len(HORAS) - 1)}); T = tabla(A, w, dia); T.round(4).to_csv(AQUI / "A_HORAS.csv", index=False); print("A. bruto por tramo, cuatro índices"); print(T.round(3).to_string())
    F = []; Y = {}
    for h in DECIDE:
        for sale in (570, 955):
            for et, g in (("bajó", -1), ("subió", 1)):
                D, G = [], []; col = []
                for s, (m, _, k, a, c) in I.items(): e = m.primera(m.O, h, 10); x = (e - m.previo(m.ultimo(960))) / a; d = np.where(g * x > .1, (m.primera(m.O, sale, 5) - e) / a - c, np.nan); z = serie(s, d); col.append(z); D.append(z[w == 1]); G.append(dia[w == 1])
                n = f"{hora(h)} si {et}, hasta {hora(sale)}"; Y[n] = np.nanmean(col, 0); F.append(dict(que=n, **media_t(np.concatenate(D), np.concatenate(G))))
    T = tabla(pd.DataFrame(Y), w, dia, lados=1); F = pd.DataFrame(F).merge(T[["que", "sin", "t", "p_max", "t_antes"]].rename(columns=dict(sin="sin_estado", t="t_dif", t_antes="t_dif_antes")), on="que"); F.round(4).to_csv(AQUI / "B_DECIDIR.csv", index=False); print("B. comprar, neto"); print(F.round(3).to_string())
    R = {}; F = []; Z = []
    for s in (*INDICES, *OTROS):
        m, u, k, a, c = I.get(s) or mercado(s); b = (m.primera(m.O, 570, 5) - m.primera(m.O, -355, 10)) / a; f = m.ses[k]; q = u[k]
        for et, l in (("suba calma, compra", 1), ("baja calma, venta", -1)): d = (l * b - c)[k & (u == l)]; F.append(dict(mercado=s, que=et, **media_t(d, m.ses[k & (u == l)]), bruto_2018=np.nanmean((l * b)[k & (u == l) & (m.ses >= 20180101)]))); Z.append(pd.DataFrame(dict(g="índices" if s in INDICES else "otros", que=et, d=d, bruto=(l * b)[k & (u == l)], f=m.ses[k & (u == l)])))
        if s in RIESGO: R[f"{'compra' if RIESGO[s] > 0 else 'venta'} {s}"] = pd.Series((RIESGO[s] * b - c)[k], index=f).reindex(dia).to_numpy()
    Z = pd.concat(Z); F += [dict(mercado=f"los {len(OTROS)} otros" if g == "otros" else "los 4 índices", que=e, **media_t(y.d.to_numpy(), y.f.to_numpy()), bruto_2018=y.bruto[y.f >= 20180101].mean()) for (g, e), y in Z.groupby(["g", "que"])]; F.append(dict(mercado="los 11 otros", que="las dos juntas", **media_t(Z[Z.g == "otros"].d.to_numpy(), Z[Z.g == "otros"].f.to_numpy()), bruto_2018=Z[(Z.g == "otros") & (Z.f >= 20180101)].bruto.mean())); F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "D_PROPIO.csv", index=False); print("D1. estado propio, neto"); print(F.round(3).to_string())
    R = pd.DataFrame(R); R["los nueve"] = R.mean(axis=1); T = tabla(R, w, dia, lados=1); T.round(4).to_csv(AQUI / "D_RIESGO.csv", index=False); print("D2. estado de NQ en otros mercados, neto"); print(T.round(3).to_string())


if __name__ == "__main__": main()
