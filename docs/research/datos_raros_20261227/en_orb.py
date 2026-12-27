"""¿La reversión entre mercados sirve sin pagar costo extra, como filtro de las rupturas de NQ que ya operan? Uso: en_orb.py → EN_ORB.csv

K68: excluye — operaciones de orb_ejecucion_cuenta_20261227 y puntaje de la sesión contigua anterior."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path[:0] = [str(DIR), str(DIR.parent / "orb_ejecucion_cuenta_20261227")]; import formulas as Fo  # noqa: E402
import ticks_orb as TO  # noqa: E402
from edgelab.sdk import senales as S  # noqa: E402

if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: L = list(ex.map(Fo._mercado, S.FUTUROS_16))
    P = pd.DataFrame({s: pd.Series(x[1][:, 4], index=x[0]) for s, x in zip(S.FUTUROS_16, L)}).sort_index(); q = P.rank(axis=1, pct=True)["NQ"].shift(1); solo = P["NQ"].shift(1)
    o = TO.operaciones(); print(o.columns.tolist()); o = o.drop_duplicates(["fecha", "m_ent"]).copy(); lado = o["lado"].astype(float); F = []
    for n, z in (("entre_mercados", (.5 - o.fecha.map(q)) * 2), ("solo_NQ", -o.fecha.map(solo) * 2)):
        a = (z * lado).to_numpy(); ok = np.isfinite(a); y = o.fecha.to_numpy() // 10000
        for c, m in (("a favor de la reversión", ok & (a > 0)), ("en contra", ok & (a <= 0)), ("muy a favor", ok & (a > .5)), ("muy en contra", ok & (a < -.5))): r = o.R[m]; F.append(dict(puntaje=n, corte=c, ops=len(r), R=r.mean(), t=r.mean() / r.std() * len(r) ** .5, par=o.R[m & (y % 2 == 0)].mean(), impar=o.R[m & (y % 2 == 1)].mean(), desde_2020=o.R[m & (y >= 2020)].mean()))
    T = pd.DataFrame(F); T.round(3).to_csv(DIR / "EN_ORB.csv", index=False, lineterminator="\n"); print(len(o), round(o.R.mean(), 3)); print(T.round(3).to_string())
