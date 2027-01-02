"""Rehace vela por vela, sin el motor, la ruptura de 15 minutos y el seguimiento de las 11:30. Uso: verificar.py <carpeta>. K68: no aplica — acciones al contado."""
import sys
from pathlib import Path

import numpy as np

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR))
import gigantes as Q  # noqa: E402

G = Q.M.cargar(sys.argv[1], None, sorted(f.stem[2:] for f in Path(sys.argv[1]).glob("p_*.npz"))); x = G["x"]; x["bal"], _, _ = Q.K.W.fundamentales(sys.argv[1], x); q = ((x.bal == 1) & (Q.puesto(x) <= 60)).to_numpy(); G["x"] = x = x[q].reset_index(drop=True)
for k in ("p", "v", "pic"): G[k] = G[k][q]
x["salto"] = (x.base / x.ay - 1) / x.atr; G["vw"] = G["p"][:, 3]; P = G["p"]; A = {"ruptura R15": Q.M.simular(G, "R15")[0], "sigue lo hecho 11:30": Q.M.simular(G, ent=Q.Z.entrada(G, *Q.Z.reglas(G)["sigue lo hecho 11:30"]))[0]}
for n, T in A.items():
    mal = tot = 0
    for i in range(len(x)):
        o, h, l, c = (P[i, z].astype(float) for z in range(4)); at = x["at"][i]; lado = 0; j0 = 0
        if n == "ruptura R15":
            a, b = h[:15].max(), l[:15].min()
            for j in range(15, 383):
                if h[j] >= a and l[j] <= b: break
                if h[j] >= a or l[j] <= b: lado = 1 if h[j] >= a else -1; j0 = j; e = max(a, o[j]) if lado > 0 else min(b, o[j]); break
            if lado < 0 and min(l[:j0].min(), e) <= x.ssr[i]: lado = 0
        else:
            lado = int(np.nan_to_num(np.sign(c[119] - o[0]))); j0 = 120; e = o[120]
            if lado < 0 and l[:120].min() <= x.ssr[i]: lado = 0
        r = np.nan
        if lado:
            st = e - lado * at; r = lado * (c[389] / e - 1)
            for j in range(j0, 390):
                if (l[j] <= st) if lado > 0 else (h[j] >= st): z = (min if lado > 0 else max)(st, o[j]) if j > j0 else st; r = lado * (z / e - 1); break
        t = T.r[i] / 1e4; tot += np.isfinite(r) or np.isfinite(t); mal += (np.isfinite(r) != np.isfinite(t)) or (np.isfinite(r) and abs(r - t) > 1e-4)
    print(n, "operaciones", tot, "distintas (más de 1 pb)", mal)
