"""Familia 1: ruptura de los primeros 5/15/30 minutos en las K con más volumen relativo de apertura.
Uso: python -I orb.py <tmp> eleccion [salida.csv]. Orden stop en el extremo del rango, a favor de la vela de apertura; stop de f x ATR;
salida al cierre. `peor`: si la vela de entrada toca el stop, cuenta como stop. `mejor`: esa vela no puede tocar el stop (cota superior)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extraer import U  # noqa: E402
from medir import cargar, spread, t  # noqa: E402

COSTOS = (0, 5, 10, 20, 30)


@njit
def operar(p, atr, n, f, invertir, tarde=0, fin=390, ssr=None):
    """p: m x 4 x 390 relativo a la apertura. Devuelve lado, entrada, salida (peor), salida (mejor), minuto.
    tarde: minutos de atraso en la entrada (a la apertura de esa vela). fin: 390 = último cierre; si no, apertura de ese minuto.
    ssr: precio (relativo) bajo el cual rige la restricción de venta en corto; si ya se tocó antes de entrar, no hay corto."""
    m = p.shape[0]; out = np.full((m, 5), np.nan)
    for i in range(m):
        o, h, l, c = p[i, 0], p[i, 1], p[i, 2], p[i, 3]
        s = np.sign(c[n - 1] - o[0])
        if s == 0 or not np.isfinite(c[n - 1]): continue
        niv = h[:n].max() if s > 0 else l[:n].min()
        for j in range(n, min(385, fin - 5)):
            if (s > 0 and h[j] >= niv) or (s < 0 and l[j] <= niv):
                abre = (s > 0 and o[j] >= niv) or (s < 0 and o[j] <= niv)
                e = float(o[j]) if abre else float(niv)
                if tarde > 0: j += tarde; e = float(o[j]); abre = True
                z = -s if invertir else s
                if ssr is not None and z < 0 and min(float(l[:j].min()), e) <= ssr[i]: break
                st = e - z * f * atr[i]
                toca = (l[j] <= st) if z > 0 else (h[j] >= st)
                sal = np.nan
                for q in range(j + 1, fin):
                    if (z > 0 and l[q] <= st) or (z < 0 and h[q] >= st):
                        sal = min(st, float(o[q])) if z > 0 else max(st, float(o[q])); break
                if not np.isfinite(sal): sal = float(c[389]) if fin >= 390 else float(o[fin])
                out[i, 0], out[i, 1], out[i, 4] = z, e, j
                out[i, 2] = st if toca else sal; out[i, 3] = st if (toca and abre) else sal; break
    return out


def main():
    d = cargar(sys.argv[1], sys.argv[2], minuto=True)
    ip = d["ip"]; q = ~d["_indice"][ip]; ip = ip[q]
    p = 1 + d["p"][q].astype(np.float32) * np.float32(U)
    atr = (d["atr"] * d["ay"] / d["base"])[ip]; dia = d["dia"][ip]; F = []; S = {}
    for n, rv in ((5, "rv5"), (15, "rv15"), (30, "rv30")):
        r = d[rv][ip]; df = pd.DataFrame({"dia": dia, "r": r}); pos = df.groupby("dia").r.rank(ascending=False, method="first").to_numpy()
        for f in (0.1, 0.25, 0.5, 1.0):
            for inv in (False, True):
                z = operar(p, atr, n, f, inv)
                for rmin in (1, 3):
                    s = (pos <= 20) & (r >= rmin) & np.isfinite(z[:, 0])
                    lado, e, sp, sm = z[s, 0], z[s, 1], z[s, 2], z[s, 3]; riesgo = f * atr[s] / e
                    g = pd.DataFrame({"dia": dia[s], "peor": lado * (sp / e - 1), "mejor": lado * (sm / e - 1), "rk": riesgo, "lado": lado})
                    D = g.groupby("dia")[["peor", "mejor"]].mean(); v = D.index < 20170101
                    fil = dict(rango=n, stop=f, rv_min=rmin, invertida=inv, ops=len(g), dias=len(D), riesgo_pb=1e4 * g.rk.median(),
                               peor=1e4 * D.peor.mean(), t_peor=t(D.peor), mejor=1e4 * D.mejor.mean(), t_mejor=t(D.mejor),
                               peor_10_16=1e4 * D.peor[v].mean(), peor_17_25=1e4 * D.peor[~v].mean(), mejor_10_16=1e4 * D.mejor[v].mean(),
                               mejor_17_25=1e4 * D.mejor[~v].mean(), R_mejor=(g.mejor / g.rk).mean(), R_peor=(g.peor / g.rk).mean(),
                               largo=1e4 * g.peor[g.lado > 0].mean(), corto=1e4 * g.peor[g.lado < 0].mean(),
                               ambigua=float(np.mean(sp != sm)), esp=spread(d["s1"][ip][s]))
                    for k in COSTOS: fil[f"Rmej_{k}pb"] = ((g.mejor - k / 1e4) / g.rk).mean()
                    F.append(fil); S[(n, f, rmin, inv)] = D
    T = pd.DataFrame(F).round(3)
    if len(sys.argv) > 3: T.to_csv(sys.argv[3], index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(T[~T.invertida].drop(columns="invertida").round(2).to_string(index=False))
    print(T[T.invertida & (T.rv_min == 1)][["rango", "stop", "peor", "t_peor", "mejor", "t_mejor"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
