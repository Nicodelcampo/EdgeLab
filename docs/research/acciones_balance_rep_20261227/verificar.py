"""Rehace vela por vela las operaciones de REP con balance, sin `entrar` ni `salir`, y las compara por día. No cambia la lectura. Uso: verificar.py <desc> <rep>."""
# K68: no aplica — acciones al contado.
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import leer as Y
M, K = Y.M, Y.K


def una(p, at, ssr):
    s = np.sign(p[3, 4] - p[0, 0])
    if not np.isfinite(s) or s == 0: return np.nan, 0
    nv = p[1, :5].max() if s > 0 else p[2, :5].min()
    for i in range(5, 385):
        o, h, l = p[:3, i]
        if not np.isfinite(o) or not (h >= nv if s > 0 else l <= nv): continue
        e = max(o, nv) if s > 0 else min(o, nv)
        if s < 0 and min(np.nanmin(p[2, :i]), e) <= ssr: return np.nan, 0
        st = e - s * at
        for j in range(i, 390):
            if j > i and s * (p[0, j] - st) <= 0: return s * (p[0, j] / e - 1), s
            if (p[2, j] <= st if s > 0 else p[1, j] >= st): return s * (st / e - 1), s
        return s * (p[3, 389] / e - 1), s
    return np.nan, 0


if __name__ == "__main__":
    d, r = map(Path, sys.argv[1:3]); G = M.cargar(r, None, [f"{a}{m:02d}" for a, m in Y.MESES_REP]); x = G["x"]; bal, _, _ = K.W.fundamentales(d, x); i = np.flatnonzero((bal == 1) & (x.pos <= 20).to_numpy()); z = np.array([una(G["p"][k].astype(float), x["at"].iat[k], x.ssr.iat[k]) for k in i]); T = pd.DataFrame(dict(fecha=x.dia.to_numpy()[i], R=100 * z[:, 0] - x.costo.to_numpy()[i] / 100)).dropna(); T = T[T.fecha >= Y.DESDE]; a = T.groupby("fecha").R.mean(); o = pd.read_csv(Y.DIR / "OPS.csv.gz"); print(o.columns.tolist()); o = o[(o.bloque == "REP") & (o.clase == "EVENTO")]; b = o.groupby("fecha").R.mean(); j = pd.concat([a, b], axis=1, keys=["mano", "motor"]); J = dict(operaciones_mano=len(T), dias_mano=len(a), dias_motor=len(b), dias_comunes=int(j.notna().all(axis=1).sum()), mayor_diferencia=round(float((j.mano - j.motor).abs().max()), 4), neto_mano=round(float(a.mean()), 4), neto_motor=round(float(b.mean()), 4)); (Y.DIR / "VERIFICACION.json").write_text(json.dumps(J, indent=1) + "\n"); print(J)
