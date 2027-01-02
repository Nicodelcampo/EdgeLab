"""Reglas congeladas (CONGELADAS.md) sobre un panel. Uso: python probar_amplitud.py <eleccion.npz> <panel a leer> <nombre>"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from comun_amp import SYMS, Fut, k5, t_dia  # noqa: E402

warnings.simplefilter("ignore"); AQUI = Path(__file__).parent; SAL = 385; MED = ("ap_ig", "ap_dv", "tw_ig", "tw_dv", "med_ig"); CONC = 0.2059


def abre(ruta):
    z = np.load(ruta); o = np.argsort(z["fe"]); fe = z["fe"][o]
    return dict(fe=fe, M=z["M"][o].astype(float), F=z["F"][o].astype(float), C={k: i for i, k in enumerate(z["cols"])}, K={k: i for i, k in enumerate(z["fijas"])}, f={s: Fut(s, fe) for s in SYMS})


def base(P, s, m):
    F = P["f"][s]; a, b = F.ap(m), F.ayer(m); y = (F.px(SAL) - F.px(m + 1)) / F.atr; q = F.ok & np.isfinite(a) & np.isfinite(b) & np.isfinite(y)
    return np.column_stack([np.ones(len(a)), a, b, np.tanh(2 * a), np.tanh(2 * b)]), q


def ajusta(E, k):
    """Coeficientes y desvíos de A, sólo con elección."""
    out = {}
    for s in SYMS:
        X, q = base(E, s, 5 * k); L, r = [], []
        for m in MED: x = E["M"][:, E["C"][m], k]; b = np.linalg.lstsq(X[q], x[q], rcond=None)[0]; e = x[q] - X[q] @ b; L.append((b, e.std())); r.append(e / e.std())
        out[s] = (L, np.mean(r, 0).std())
    return out


def lados(P, aj, k=24, u=.5, vol=.9, ind=.15, piso=.3, conc=CONC, kb=12):
    A, B, D, cA, cB, cD = ({} for _ in range(6)); g = lambda m, q: P["M"][:, P["C"][m], q]; rv = P["F"][:, P["K"]["rv60"]]
    for s in SYMS:
        X, q = base(P, s, 5 * k); L, de = aj[s]; e = np.mean([(g(m, k) - X @ b) / sd for m, (b, sd) in zip(MED, L)], 0) / de; e = np.where(q, e, 0.0); A[s] = np.where(e > u, 1, np.where(e < -u, -1, 0))
        a = np.nan_to_num(P["f"][s].ap(5 * k)); n = int((A[s] != 0).sum()); w = np.zeros(len(a), bool); w[np.argsort(-np.abs(np.where(q, a, 0)))[:n]] = True; cA[s] = np.where(w, -np.sign(a), 0)
        b = np.nan_to_num(P["f"][s].ap(5 * kb)); fu = np.abs(b) > ind; B[s] = np.where(fu & (rv > vol), np.sign(b), 0); cB[s] = np.where(fu & (rv <= vol), np.sign(b), 0)
        D[s] = np.where((g("tw_dv", k) < piso) & (g("conc10", k) > conc), -1, 0); cD[s] = np.where((a < -.3) & (g("conc10", k) > conc), -1, 0)
    return dict(A=(A, cA, 5 * k), B=(B, cB, 5 * kb), C=(D, cD, 5 * k))


def opera(P, L, m, atraso=0, mult=1.0):
    o = []
    for s, l in L.items():
        F = P["f"][s]; ini, y1 = F.px(m + 1 + atraso), F.px(SAL); y = (y1 - ini) / F.atr; q = F.ok & np.isfinite(y) & (l != 0)
        o.append(pd.DataFrame(dict(d=P["fe"][q], ind=s, lado=l[q], b=l[q] * y[q], n=l[q] * y[q] - mult * F.costo / F.atr[q], pb=(l[q] * (y1 - ini)[q] - mult * F.costo) / ini[q] * 1e4)))
    return pd.concat(o, ignore_index=True)


def fila(P, o):
    g = o.groupby("d").n.mean(); s = g.sort_values(); r = o.d >= 20180000; dm = len(P["fe"]) / 21
    return dict(n=len(o), dias=len(g), dias_mes=len(g) / dm, bruto=o.b.mean(), neto=o.n.mean(), pb=o.pb.mean(), t_bruto=t_dia(o.b, o.d), t_neto=t_dia(o.n, o.d), sin10=s.iloc[:-10].mean() if len(s) > 20 else np.nan, mediana=o.n.median(), neto_10_17=o.n[~r].mean(), neto_18=o.n[r].mean(), sharpe=g.sum() / (len(P["fe"]) * ((g ** 2).sum() / len(P["fe"]) - (g.sum() / len(P["fe"])) ** 2) ** .5) * 252 ** .5, **{s_: o.n[o.ind == s_].mean() for s_ in SYMS})


if __name__ == "__main__":
    E, P = abre(sys.argv[1]), abre(sys.argv[2]); nom = sys.argv[3]; aj = ajusta(E, 24); R = []; ser = {}
    for k, (L, c, m) in lados(P, aj).items():
        o = opera(P, L, m); w = opera(P, c, m); R += [dict(regla=k, que="regla", **fila(P, o)), dict(regla=k, que="control", **fila(P, w)), dict(regla=k, que="minuto de atraso", **fila(P, opera(P, L, m, 1))), dict(regla=k, que="costo doble", **fila(P, opera(P, L, m, 0, 2.0))), dict(regla=k, que="sólo largos", **fila(P, o[o.lado > 0])) if (o.lado > 0).any() else dict(regla=k, que="sin largos"), dict(regla=k, que="sólo cortos", **fila(P, o[o.lado < 0]))]
        ser[k] = o.groupby("d")[["b", "n"]].mean()
        # azar: mismos días y cantidad de lados, lado barajado entre días
        rng = np.random.default_rng(1); dd = o.d.unique(); y = o.b * o.lado; Z = []
        if k != "C":
            for _ in range(500): j = pd.Series(rng.permutation(len(dd)), index=dd); g = pd.Series(np.sign(o.groupby("d").lado.sum()).to_numpy(), index=np.sort(dd)); lz = pd.Series(g.to_numpy()[j.to_numpy()], index=dd); Z.append((o.d.map(lz) * y).mean())
        else:
            dias = P["fe"]; Q = {s: (P["f"][s].px(SAL) - P["f"][s].px(m + 1)) / P["f"][s].atr for s in SYMS}
            for _ in range(500): el = rng.choice(len(dias), len(dd), replace=False); Z.append(-np.nanmean([Q[s][el] for s in SYMS]))
        print(k, "azar: media", np.mean(Z).round(4), "p", (np.array(Z) >= o.b.mean()).mean())
    R = pd.DataFrame(R).round(4); R.to_csv(AQUI / f"T6_CONGELADAS_{nom}.csv", index=False); pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40); print(R.to_string(index=False))
    for k, g in ser.items(): print(k, g.groupby(g.index // 10000).n.agg(["size", "mean"]).round(3).T.to_string())
    pd.DataFrame(dict(fecha=ser["A"].index, bruto=ser["A"].b.round(5), neto=ser["A"].n.round(5))).to_csv(AQUI / f"SERIE_DIARIA_A_{nom}.csv", index=False)
