"""Segunda ronda: piezas comunes (costo por acción y día, ruptura con atraso o con límite en el retroceso, tabla por liquidez).
Costo por operación completa = medio spread de la apertura + medio spread del resto + comisión + deslizamiento.
Spread de Roll con minutos: autocovarianza mediana de esa acción en su bloque de meses (un solo día es puro ruido), piso de 1 centavo.
Deslizamiento: 0,5 pb si el volumen medio es >= 300 M USD, 1 pb de 100 a 300 M y 2 pb por debajo. Comisión 0,0035 USD por acción y lado."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extraer import U  # noqa: E402
from medir import t  # noqa: E402

TRAMOS = ((30e6, 100e6), (100e6, 300e6), (300e6, 1e9), (1e9, 1e15))
VOLREL = ((2, 4), (4, 8), (8, 1e9))


def costo(d):
    """pb de ida y vuelta por fila, y sus partes."""
    blo = pd.Series(d["dia"] // 100).rank(method="dense").astype(int)
    m = np.unique(d["dia"] // 100); y = (m // 100) * 12 + m % 100; b = np.cumsum(np.r_[0, np.diff(y) > 1])   # bloques de meses contiguos
    g = pd.DataFrame({"k": pd.factorize(pd.Series(d["tk"]) + "_" + pd.Series(b[blo.to_numpy() - 1]).astype(str))[0]})
    par = []
    for c in ("s1", "s2"):
        z = pd.Series(d[c]); q = z.quantile([0.005, 0.995]); g[c] = z.clip(*q)
        par.append(2 * np.sqrt(np.maximum(-g.groupby("k")[c].transform("median").to_numpy(), 0)))
    tick = 0.01 / d["base"]; s1, s2 = np.maximum(par[0], tick), np.maximum(par[1], tick)
    desl = np.where(d["dv14"] >= 300e6, 0.5, np.where(d["dv14"] >= 100e6, 1.0, 2.0))
    return 1e4 * (s1 / 2 + s2 / 2 + 0.007 / d["base"]) + desl, 1e4 * s1, 1e4 * s2


def limite_ssr(d):
    """precio relativo a la apertura bajo el cual no se puede vender en corto contra el bid (Rule 201, hoy o ayer)."""
    return np.where(np.nan_to_num(d["ret_ay"]) <= -0.10, np.inf, 0.9 * d["ay"] / d["base"])


@njit
def con_limite(p, atr, n, f, ssr):
    """Tras romper el rango, orden límite en el borde: se llena sólo si una vela POSTERIOR atraviesa el nivel. Devuelve lado, r si se
    llenó, r que hubiera dado entrar en la ruptura."""
    m = p.shape[0]; out = np.full((m, 3), np.nan)
    for i in range(m):
        o, h, l, c = p[i, 0], p[i, 1], p[i, 2], p[i, 3]
        s = np.sign(c[n - 1] - o[0])
        if s == 0 or not np.isfinite(c[n - 1]): continue
        niv = float(h[:n].max() if s > 0 else l[:n].min()); e = np.nan; st = 0.0; sal = np.nan
        for j in range(n, 385):
            if not ((s > 0 and h[j] >= niv) or (s < 0 and l[j] <= niv)): continue
            if s < 0 and min(float(l[:j].min()), niv) <= ssr[i]: break
            out[i, 0] = s
            for modo in (0, 1):                       # 0: entra en la ruptura; 1: espera el retroceso
                k0 = -1
                if modo == 0: k0 = j; e = max(niv, float(o[j])) if s > 0 else min(niv, float(o[j]))
                else:
                    for k in range(j + 1, 385):
                        if (s > 0 and l[k] < niv - 1e-4) or (s < 0 and h[k] > niv + 1e-4):
                            k0 = k; e = min(niv, float(o[k])) if s > 0 else max(niv, float(o[k])); break
                if k0 < 0: continue
                st = e - s * f * atr[i]; sal = np.nan
                for q in range(k0, 390):
                    if (s > 0 and l[q] <= st) or (s < 0 and h[q] >= st):
                        sal = st if q == k0 else (min(st, float(o[q])) if s > 0 else max(st, float(o[q]))); break
                if not np.isfinite(sal): sal = float(c[389])
                out[i, 2 - modo] = s * (sal / e - 1)
            break
    return out


def resumen(nom, dia, r, ex, cos, extra=None):
    """una fila: por día (promedio de la canasta del día) y por operación. ex = exceso contra el placebo; cos en pb."""
    ok = np.isfinite(r); g = pd.DataFrame({"d": dia[ok], "r": 1e4 * r[ok], "e": 1e4 * ex[ok], "c": cos[ok]})
    if len(g) < 40: return None
    g["n"] = g.r - g.c; D = g.groupby("d")[["r", "e", "c", "n"]].mean(); D["en"] = D.e - D.c
    return {**(extra or {}), "var": nom, "ops": len(g), "dias": len(D), "bruto": D.r.mean(), "t_b": t(D.r), "exceso": D.e.mean(), "t_e": t(D.e),
            "costo": D.c.mean(), "neto": D.n.mean(), "t_n": t(D.n), "por_op": g.r.mean(), "neto_op": g.n.mean()}
