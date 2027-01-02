"""Usa rotacion.py tal cual. Forma de los días: ORB propia en DESC; se corre la media para que cada día operado rinda la ventaja pedida.
Uso: encaje.py <series.npz de canon_props_intradia_20261225/series.py>"""
import sys, pathlib, numpy as np, pandas as pd
AQ = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "canon_props_intradia_20261225")]
from rotacion import *
Z = np.load(sys.argv[1]); p0, l0 = Z["O_p"], Z["O_lo"]; act = p0 != 0
ATR = .015 * 28470.75 * 2                       # USD por micro de MNQ: ATR de sesión típico 1,5 % del precio (medianas anuales DESC 1,2 a 3,3 %)
def serie(v, densa):
    m = p0[act].mean() - v * ATR; p = np.where(act, p0 - m, 0); lo = np.minimum(np.minimum(np.where(act, l0 - m, 0), p), 0)
    return (p[act], lo[act]) if densa else (p, lo)
SIG = dict(cons_e=1, dmin=1, cap1=1e9, cap2=1e9, reparto=.8, maxpag=5, maxfon=1, maxeva=1, firma=1)
sig = lambda s, pr, rmin, **k: plan(obj=2 * s, mll=s, traba=-s, rmin=rmin, precio=pr, **{**SIG, **k})
PL = {"Lucid Flex 50K, cons. 50 %": lflex(3000, 2000, 1200, 150, 2000, 97.6, cons_e=.5, dmin=2), "Lucid Flex 50K, cons. 50 %, precio de lista (139)": lflex(3000, 2000, 1200, 150, 2000, 139.43, cons_e=.5, dmin=2), "Lucid Flex 25K": PLANES["Lucid Flex 25K"],
 "Lucid Daily 50K (170)": PLANES["Lucid Daily 50K"].copy(), "Lucid Pro 50K (127)": PLANES["Lucid Pro 50K"].copy(), "MFFU Rapid EOD 50K": PLANES["MFFU Rapid EOD 50K"], "MFFU Builder 50K (92)": PLANES["MFFU Builder 50K"].copy(),
 "Tradeify Select Flex 50K (107)": PLANES["Tradeify Select Flex 50K"].copy(), "Topstep Combine 50K": PLANES["Topstep Combine 50K"],
 "MFFU Signature 10K, retira desde 250": sig(500, 116.5, 250), "MFFU Signature 20K, retira desde 250": sig(1000, 233.5, 250), "MFFU Signature 20K, retira desde 1.000": sig(1000, 233.5, 1000),
 "MFFU Signature 20K, retira desde 1.000 (lista 467)": sig(1000, 467, 1000)}
PL["Lucid Pro 50K (127)"][C["precio"]] = 127; PL["Lucid Daily 50K (170)"][C["precio"]] = 170.2; PL["MFFU Builder 50K (92)"][C["precio"]] = 92; PL["Tradeify Select Flex 50K (107)"][C["precio"]] = 107.25
F = []
for densa in (False, True):
    for v in (.045, .0225, 0.):
        p, lo = serie(v, densa); J = indices(1200, 504, len(p), 11); P = np.stack([p, p]); LO = np.stack([lo, lo])
        if v == .045: print("operaciones por mes", round((p != 0).mean() * 21, 1), "USD por día operado", round(p[p != 0].mean(), 1), "desvío", round(p[p != 0].std()), "días", len(p), "t", round(p.mean() / p.std() * len(p) ** .5, 2))
        for n, q in PL.items():
            for u in ((1, 2) if "50K" in n else (1,)):
                R = rotar(J, P, LO, q[None].copy(), np.zeros(1, np.int64), np.ones(1) * u, np.ones(1) * u, 500., 1., 1, 1, 10, 0, 1e18, 0, 0., 0., 0., -1, 10, 0); x = R[:, 0]
                F.append(dict(ops_mes=round((p != 0).mean() * 21, 1), ventaja=v, plan=n, micros=u, neto12=x.mean(), error=x.std() / 1200 ** .5, med12=np.median(x), P_perder=(x < 0).mean(), compradas=R[:, 3].mean(), retiros=R[:, 6].mean(), P_cobrar=(R[:, 7] >= 0).mean()))
d = pd.DataFrame(F).round(2); d.to_csv(AQ / "ENCAJE.csv", index=False)
print(d.pivot_table(index=["plan", "micros"], columns=["ops_mes", "ventaja"], values=["neto12", "P_perder"], sort=False).to_string())
