"""Medida común: máscara DESC, t por día, placebo por mercado y año, sin los 10 mejores días, y corrección por selección."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
sys.path[:0] = [str(RAIZ)]
from edgelab.holdout import a5_bloque  # noqa: E402

_b = {}


def desc(f):
    """bool por fecha AAAAMMDD; sólo DESC (cualquier año)."""
    f = np.asarray(f, np.int64)
    for x in np.unique(f):
        if x not in _b: _b[x] = a5_bloque(int(x)) == "DESC"
    return np.array([_b[x] for x in f], bool)


def t_dia(o, c="neto"):
    d = o.groupby("f")[c].sum()
    return float(d.mean() / d.std(ddof=1) * len(d) ** .5) if len(d) > 5 and d.std() > 0 else np.nan


def ee(o, c):
    """Error estándar de la media por operación, agrupado por día."""
    d = (o[c] - o[c].mean()).groupby(o.f).sum()
    return float((d ** 2).sum() ** .5 / len(o))


def placebo(o, u, c="bruto", reps=1000, semilla=20261225):
    """Cada operación se cambia por otra al azar del universo `u` del mismo mercado, año y lado. Si un día tiene varios mercados, se sortea el DÍA para todos juntos."""
    rng = np.random.default_rng(semilla); u = u.assign(a=u.f // 10000); o = o.assign(a=o.f // 10000)
    tabla = {a: g.pivot_table(index="f", columns="sym", values=c) for a, g in u.groupby("a")}
    tot = np.zeros(reps); n = 0
    for (a, f), g in o.groupby(["a", "f"]):
        if a not in tabla: continue
        T = tabla[a].reindex(columns=g.sym.tolist()).to_numpy(); T = T[np.isfinite(T).all(1)]
        if not len(T): continue
        tot += (T[rng.integers(0, len(T), reps)] * g.lado.to_numpy()[None, :]).sum(1); n += len(g)
    m = tot / max(n, 1)
    return float(m.mean()), float((1 + (m >= o[c].mean()).sum()) / (reps + 1))


def fila(nombre, o, u=None, epoca="neto_epoca", hoy="neto", dec=4):
    """o: sym, f, lado, bruto, neto (costo de hoy), neto_epoca. u: universo de todos los días del mismo mercado con bruto en sentido comprador."""
    if len(o) < 10: return dict(dato=nombre, n=len(o))
    y = o.groupby(o.f // 10000)[hoy].sum(); d = o.groupby("f")[hoy].sum().sort_values()
    r = dict(dato=nombre, n=len(o), dias=o.f.nunique(), desde=int(o.f.min() // 10000), hasta=int(o.f.max() // 10000), bruto=round(o.bruto.mean(), dec), t_bruto=round(t_dia(o, "bruto"), 2), neto_hoy=round(o[hoy].mean(), dec), ee=round(ee(o, hoy), dec), t_hoy=round(t_dia(o, hoy), 2),
             neto_epoca=round(o[epoca].mean(), dec), t_epoca=round(t_dia(o, epoca), 2), sin10=round(d.iloc[:-10].sum() / len(o), dec) if len(d) > 20 else np.nan, anios=f"{int((y > 0).sum())}/{len(y)}", merc=" ".join(f"{k}{v:+.{dec - 1 if dec > 2 else 0}f}" for k, v in o.groupby("sym")[hoy].mean().items()))
    if u is not None: r["placebo"], r["p"] = placebo(o, u); r["placebo"] = round(r["placebo"], dec); r["p"] = round(r["p"], 3)
    return r


def contraer(t, c=2.0):
    """µ tal que E[Z | Z > c, Z~N(µ,1)] = t (media condicional a haber sido publicada). 0 como piso."""
    fi = lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi); Q = lambda x: .5 * math.erfc(x / 2 ** .5)
    g = lambda m: m + fi(c - m) / max(Q(c - m), 1e-300)
    if t <= g(0.): return 0.
    a, b = 0., t
    for _ in range(60):
        m = (a + b) / 2; a, b = (m, b) if g(m) < t else (a, m)
    return (a + b) / 2
