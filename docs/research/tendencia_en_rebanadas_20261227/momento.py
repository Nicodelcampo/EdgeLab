"""La canasta de seis reglas de momentum con motivo, sumada a la cuenta de ORB_NQ. Uso: momento.py → MOMENTO.csv. Es optimista: reparte el riesgo entre mercados con contratos fraccionados.

K68: excluye — hereda la serie publicada."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path[:0] = [str(DIR.parents[2]), str(DIR.parent / "segunda_pata_orb_20261227")]
import importlib.util as iu  # noqa: E402

sp = iu.spec_from_file_location("cuenta_dos", DIR.parent / "segunda_pata_orb_20261227/medir.py"); Q = iu.module_from_spec(sp); sp.loader.exec_module(Q)

if __name__ == "__main__":
    s = pd.read_csv(DIR.parent / "momentum_con_motivo_20261226/SERIE_CANASTA.csv", index_col=0).neto_atr; d, _u = Q.CU.dias(); d = d[d.index >= Q.DESDE]; dias = d.index.to_numpy(); op = d.R.notna().to_numpy(); media = d.R.mean(); d = d.fillna(0.0); base = (d.R * d.usd).to_numpy(); w = s.reindex(dias); on = w.notna().to_numpy(); h = []
    g = np.random.default_rng(5); n = len(dias); J = ((g.integers(0, n, (Q.N, Q.H // Q.BL + 1))[:, :, None] + np.arange(Q.BL)) % n).reshape(Q.N, -1)[:, :Q.H]; print("días", on.sum(), "por mes", on.mean() * 21, "correlación", np.corrcoef(w.fillna(0), base)[0, 1], "desvío por día", w.std(), "media 2020+", w.mean(), "toda", s.mean(), "sin 2025", w[(dias // 10000) != 2025].mean())
    for niv in (.092, .021):
        c0 = np.where(op, base[op].mean() * (1 - niv / media) + 2.0 * d.ops, 0.0); p0, l0 = base - c0, np.minimum((d.lo * d.usd).to_numpy() - c0, 0); x = Q.correr(p0, l0, J)[:, 1]; h.append(dict(orb=niv, usd_atr=0, nivel="ORB sola", usd_mes=0, neto12=x.mean(), pierde=(x < 0).mean()))
        for u in (240, 370):
            for nom, fr in (("DESC", 1.0), ("mitad", .5), ("cuarto", .25), ("cero", 0.0)):
                v = np.where(on, w.fillna(0) - w.mean() + s.mean() * fr, 0.0) * u; x = Q.correr(p0 + v, l0 + np.where(on, np.minimum(v, -.25 * u), 0), J)[:, 1]; h.append(dict(orb=niv, usd_atr=u, nivel=nom, usd_mes=s.mean() * fr * u * on.mean() * 21, neto12=x.mean(), pierde=(x < 0).mean()))
    B = pd.DataFrame(h).round(3); B.to_csv(DIR / "MOMENTO.csv", index=False, lineterminator="\n"); print(B.to_string())
