"""NQ: a las 10:00 seguir lo que hizo desde las 18:00 y salir 15:55. Meseta, miedo, otros índices, control sin dirección y solape con ORB y ruptura. Sólo DESC. Uso: nq_impulso.py
K68: excluye — no usa la sesión con empalme, la siguiente ni la que sigue a un hueco."""
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.costos import friccion_rt_puntos
from edgelab.sdk import senales as Q
from edgelab.sinapsis import memoria as ME, neuronas as NE

RAIZ = Path(__file__).resolve().parents[3]; NOM = lambda m: f"{m % 1440 // 60:02d}:{m % 60:02d}"


def t(x): x = pd.Series(x).dropna(); return f"{x.mean():+.3f} (t {x.mean() / x.std() * len(x) ** .5:+.1f}, n {len(x)})" if len(x) > 5 else f"n {len(x)}"


def regla(M, costo, h=600, a=-360, u=.7, z=955, lado=0, signo=True):
    """R en ATR del día, neto. `signo` falso: compra siempre los mismos días (control de tendencia)."""
    A = M.S.atr.to_numpy(float); ok = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]; x = np.where(ok, (M.ultimo(h, a) - M.primera(M.O, a, 5)) / A, np.nan); s = x / pd.Series(x).shift(1).rolling(250, min_periods=60).std().to_numpy()
    r = np.where(ok & (M.bloque == "DESC") & (np.abs(s) > u) & ((lado == 0) | (np.sign(s) == lado)), (np.sign(s) if signo else 1) * (M.primera(M.O, z, 5) - M.primera(M.O, h, 5)) / A - costo / A, np.nan); return pd.Series(r, M.ses)


if __name__ == "__main__":
    MS = {s: Q.cargar_con_pasado(s, ("DESC",)) for s in ("NQ", "ES", "YM", "RTY")}; c = {s: friccion_rt_puntos(k, "base") for s, k in dict(NQ="MNQ", ES="MES", YM="MYM", RTY="M2K").items()}; M = MS["NQ"]; x = regla(M, c["NQ"]); y = x.index // 10000; Z, _ = NE.cargar(RAIZ); v = Z["vix+"].reindex(x.index) > 0
    f = lambda q: f"{t(q)} | 2020+ {t(q[y >= 2020])} | miedo {t(q[v])}"
    print("base", f(x)); print("sin 10 mejores 2020+", t(x[y >= 2020].dropna().sort_values()[:-10]))
    for nom, A in {"hora": [dict(h=h) for h in (570, 585, 595, 600, 605, 615, 630, 660, 690, 720)], "desde": [dict(a=a) for a in (-360, -240, -60, 60, 180, 300, 420, 510, 570)], "umbral": [dict(u=u) for u in (0, .3, .5, .7, 1, 1.5, 2)], "salida": [dict(z=z) for z in (660, 720, 780, 840, 900, 930, 955)], "lado": [dict(lado=1), dict(lado=-1)], "comprar siempre": [dict(signo=False)]}.items():
        for k in A: print(f"  {nom} {({p: NOM(w) if p in 'haz' else w for p, w in k.items()})}", f(regla(M, c["NQ"], **k)))
    for s in ("ES", "YM", "RTY"): w = regla(MS[s], c[s]); print("  mercado", s, t(w), "| 2020+", t(w[w.index >= 20200000]), "| miedo", t(w[Z["vix+"].reindex(w.index) > 0]))
    print(x.groupby(y).agg(["count", "mean", "sum"]).round(3).T.to_string())
    Y, _, _ = ME.cargar(RAIZ)
    D = {}
    for n, g, m in (("ORB_NQ", "orb_contexto", "ORB_CTX"), ("RUPTURA_PREVIA", "ruptura_previa", "CONTEXTO_RUPTURA")):
        k = [i for i, (a, r, q) in enumerate(zip(Y.campana, Y.regla, Y.mercado)) if q == "NQ" and str(a).startswith(g) and str(r).startswith(m)][0]; o = pd.Series(Y.Y[k], Y.ses).reindex(x.index); D[n] = o; print(n, "| días", int(o.notna().sum()), "| comunes", int((o.notna() & x.notna()).sum()), "| corr", round(pd.concat([x, o], axis=1).dropna().corr().iloc[0, 1], 2), "| los días que esa no opera:", t(x[o.isna()]), "2020+", t(x[o.isna() & (y >= 2020)]))
    n = D["ORB_NQ"].isna() & D["RUPTURA_PREVIA"].isna(); print("días sin ninguna de las dos:", t(x[n]), "| 2020+", t(x[n & (y >= 2020)]))
