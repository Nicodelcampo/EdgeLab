"""Indaga lo que asomó: (a) sobrante con los otros índices de control, (b) volumen de acciones + seguir al índice, (c) corto con amplitud bajo su medio, (d) RTY-NQ."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from comun_amp import SYMS, Fut, k5, t_dia  # noqa: E402

AQUI = Path(__file__).parent; SAL = 385
z = np.load(sys.argv[1]); o = np.argsort(z["fe"]); fe, M, FI = z["fe"][o], z["M"][o].astype(float), z["F"][o].astype(float); C = {k: i for i, k in enumerate(z["cols"])}; K = {k: i for i, k in enumerate(z["fijas"])}
f = {s: Fut(s, fe) for s in SYMS}; an = fe // 10000; hh = lambda m: f"{(570 + m) // 60:02d}:{(570 + m) % 60:02d}"; filas = []


def junta(lados, ini, fin=SAL, atraso=0):
    """lados: {índice: vector}. Devuelve bruto, neto, día e índice de todas las operaciones, en ATR."""
    b, n, d, i = [], [], [], []
    for s, l in lados.items():
        F = f[s]; y = (F.px(fin) - F.px(ini + 1 + atraso)) / F.atr; q = F.ok & np.isfinite(y) & np.isfinite(l) & (l != 0); g = l[q] * y[q]; b += list(g); n += list(g - F.costo / F.atr[q]); d += list(fe[q]); i += [s] * q.sum()
    return map(np.array, (b, n, d, i))


def muestra(fam, nom, lados, ini, fin=SAL, atraso=0, imprime=True):
    b, n, d, i = junta(lados, ini, fin, atraso); r = d >= 20180000
    x = dict(fam=fam, regla=nom, hora=hh(ini), n=len(b), dias=len(np.unique(d)), bruto=b.mean(), neto=n.mean(), t_b=t_dia(b, d), t_n=t_dia(n, d), b_10_17=b[~r].mean(), b_18=b[r].mean(), n_18=n[r].mean(), t_n18=t_dia(n[r], d[r]), par=n[(d // 10000) % 2 == 0].mean(), impar=n[(d // 10000) % 2 == 1].mean(), mediana=np.median(b), **{s: b[i == s].mean() if (i == s).any() else np.nan for s in SYMS})
    filas.append(x); return x


# (a) sobrante de YM, ES y RTY con los demás índices como control
print("(a) t de la amplitud: solo con el propio índice / sumando los otros tres (días con los cuatro o con ES, NQ, YM)")
for s in SYMS:
    for t in ("10:30", "11:30", "13:00"):
        m = 5 * k5(t); y = (f[s].px(SAL) - f[s].px(m + 1)) / f[s].atr; sal = []
        for otros in (False, True):
            X = [f[s].ap(m), f[s].ayer(m)] + ([f[w].ap(m) for w in ("ES", "NQ", "YM") if w != s] if otros else [])
            for a in ("tw_dv", "ap_dv", "ap_ig", "med_ig"):
                x = M[:, C[a], k5(t)]; A = np.column_stack([np.ones(len(fe)), x / x.std(), *X]); q = f[s].ok & np.isfinite(y) & np.isfinite(A).all(1); XX = A[q]; XI = np.linalg.inv(XX.T @ XX); b = XI @ XX.T @ y[q]; e = y[q] - XX @ b; V = XI @ ((XX * e[:, None] ** 2).T @ XX) @ XI; sal.append(round(b[1] / V[1, 1] ** .5, 2))
        print(s, t, sal[:4], sal[4:])
# (b) volumen de las acciones en la primera hora y seguir al índice
rv = FI[:, K["rv60"]]
for m in (61, 75, 90, 105, 120, 150, 180, 210):
    for u in (0, .15, .3, .5):
        for v in (0, .8, .9, 1.0, 1.1, 1.25):
            muestra("b volumen", f"seguir |indice|>{u} rv60>{v}", {s: np.where((np.abs(f[s].ap(m)) > u) & (rv > v), np.sign(f[s].ap(m)), 0) for s in SYMS}, m)
# (c) corto
for t in ("10:00", "10:15", "10:30", "10:45", "11:00", "11:30", "12:00"):
    m, k = 5 * k5(t), k5(t)
    for a in ("tw_ig", "tw_dv", "ap_ig", "ap_dv"):
        for u in (.15, .2, .25, .3, .4):
            for nom, w in (("sola", True), ("concentrado", M[:, C["conc10"], k] > np.nanquantile(M[:, C["conc10"], k], 2 / 3)), ("rv60>1", rv > 1 if k >= 12 else True)): muestra("c corto", f"{a}<{u} {nom}", {s: np.where((M[:, C[a], k] < u) & w, -1, 0) for s in SYMS}, m)
D = pd.DataFrame(filas).round(4); D.to_csv(AQUI / "T5_INDAGAR_ELECCION.csv", index=False); pd.set_option("display.width", 240); pd.set_option("display.max_columns", 30)
x = D[D.fam == "b volumen"]
for u in (.15, .3): y = x[x.regla.str.contains(f">{u} ")].copy(); y["v"] = y.regla.str.split("rv60>").str[1]; print(f"(b) |indice|>{u}: neto / t neto / neto 2018+"); [print(y.pivot(index="hora", columns="v", values=c).round(3).to_string()) for c in ("neto", "t_n", "n_18")]
print("(c)"); print(D[(D.fam == "c corto") & (D.n >= 60)].sort_values("t_n", ascending=False).head(14).drop(columns="fam").to_string(index=False))
