"""Series DESC diarias (resultado y peor mínimo del día con lo abierto) de las estrategias swing, por vía. Sólo DESC.
Uso: INTA=<carpeta temporal> python series.py  -> <INTA>/series.pkl
IBS y PÁNICO salen de velas de 1 minuto; el swap de FTMO es el de hoy, en fracción del precio (no en puntos), aplicado a toda la historia.
Todo queda en ATR salvo cripto (fracción del capital); el tamaño se fija después por volatilidad."""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]; R = ROOT / "docs/research"
sys.path[:0] = [str(ROOT), str(ROOT / "viz"), str(R / "devuelve_vs_panico_20261224"), str(R / "intradia_nuevas_indices_20261224")]
import base as B  # noqa: E402
import medir as M  # noqa: E402
from curvas_top15 import ibs_diaria  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

# swap largo de hoy en puntos; spread ida y vuelta en pb (medido por el repo). PÁNICO entra 18:05 y sale 15:55: no cruza el cambio de día del servidor (17:00 NY), no paga swap
SW_PTS = {"NQ": 7.0271, "ES": 1.52, "YM": 6.4429, "RTY": 0.5871}      # YM: el 16-dic; hoy marca 12,68 y se mide aparte
SPREAD_PB = {"NQ": 1.75, "ES": 1.32, "YM": 1.10, "RTY": 2.01}


def desc(ix): return np.array([a5_bloque(int(k)) == "DESC" for k in ix])


def eeuu(sw_ym=None):
    sw = dict(SW_PTS); sw["YM"] = sw_ym or sw["YM"]; o = {}
    for s in ("NQ", "ES", "YM", "RTY"):
        p = B.P(s); q = pd.DatetimeIndex(p.dt); a, c18 = p.atr, p.px("18:05"); k0, k1 = B.col("18:05"), B.col("15:55")
        lo = np.nanmin(p.L[:, k0:k1], 1).astype(float); ult = c18[np.isfinite(c18)][-1]; swap = sw[s] / ult * c18 / a; spr = SPREAD_PB[s] / 1e4 * c18 / a; fut = p.cost / a
        ca, _, _ = M.caida(p); pan = (p.prev(ca) >= 3) & (p.prev(M.miedo(q)) >= 2); d = B.ops(p, pan * 1.0, "18:05", "15:55").set_index("f")
        z = pd.DataFrame(0.0, p.fe, ["pf", "pfm", "pc", "pcm"]); i = np.isin(p.fe, d.index); br = d.bruto.to_numpy(); m0 = np.minimum((lo - c18)[i] / a[i], 0)
        z.loc[i, "pf"] = br - fut[i]; z.loc[i, "pfm"] = m0 - fut[i]; z.loc[i, "pc"] = br - spr[i]; z.loc[i, "pcm"] = m0 - spr[i]; o[s, "PAN"] = z; o[s, "PAN_ops"] = int(i.sum())
        if s in ("YM", "RTY"):
            k = ibs_diaria(s, ("DESC",)).reindex(p.fe).fillna({"r": 0.0, "abierta": False}); ab = k.abierta.to_numpy(bool); r = k.r.to_numpy(float); c = p.sig("15:55")
            ent = np.r_[ab[1:] & ~ab[:-1], False]; ini = ab & ~np.r_[False, ab[:-1]]; ref = np.r_[np.nan, c[:-1]]
            mm = np.where(ab, np.minimum((np.nanmin(p.L[:, :k1], 1) - ref) / np.r_[np.nan, a[:-1]], 0), 0.0); mm = np.where(np.isfinite(mm), mm, 0.0)
            # noches de swap por sesión abierta: 1, y 3 los viernes (sesión del lunes)
            noc = np.where(ab, np.where(p.dow == 0, 3, 1), 0); fx = np.nan_to_num(swap) * noc; dif = np.nan_to_num(fut - spr); fin = ab & ~np.r_[ab[1:], False]
            z = pd.DataFrame(dict(f=r, fm=np.minimum(mm, r), c=r - fx + np.where(fin, dif, 0)), index=p.fe); z["cm"] = np.minimum(mm - fx, z.c); o[s, "IBS"] = z; o[s, "IBS_ops"] = int(ini.sum())
    ix = np.unique(np.concatenate([o[s, "PAN"].index for s in SPREAD_PB])); ix = ix[desc(ix)]
    m = lambda t, k, ss: sum(o[s, t][k].reindex(ix).fillna(0.0) for s in ss) / len(ss)
    D = pd.DataFrame({"IBS_FUT": m("IBS", "f", ("YM", "RTY")), "IBS_FUT_min": m("IBS", "fm", ("YM", "RTY")), "IBS_CFD": m("IBS", "c", ("YM", "RTY")), "IBS_CFD_min": m("IBS", "cm", ("YM", "RTY")),
                      "PAN_FUT": m("PAN", "pf", SPREAD_PB), "PAN_FUT_min": m("PAN", "pfm", SPREAD_PB), "PAN_CFD": m("PAN", "pc", SPREAD_PB), "PAN_CFD_min": m("PAN", "pcm", SPREAD_PB)})
    return D, {f"{a}_{b}": v for (a, b), v in o.items() if b.endswith("ops")}


def cripto():
    S = pd.read_csv(R / "cripto_tope_moneda_20261224/SERIES_DESC.csv.gz", index_col=0); N = pd.read_csv(R / "cripto_tope_moneda_20261224/MINIMOS_1M.csv.gz", index_col=0).reindex(S.index)
    r = pd.read_csv(R / "opus_nuevo_cripto_20261222/SERIE_RUPTURA_NY_DESC.csv", index_col=0).reindex(S.index).fillna(0.0)
    assert all(a5_bloque(int(k.replace("-", ""))) == "DESC" for k in S.index)
    D = pd.DataFrame({"COMBO": S.sin_tope, "COMBO_min": N.sin_tope_min1m, "COMBO_T5": S["tope_0.05"], "COMBO_T5_min": N["tope_0.05_min1m"], "RUP": r.neto, "RUP_min": r.minimo}).fillna(0.0)
    a, b = 2 / 3 / S.sin_tope.std(), 1 / 3 / r.neto.std(); D["C2R1"] = (a * D.COMBO + b * D.RUP); D["C2R1_min"] = a * D.COMBO_min + b * D.RUP_min; return D


sh = lambda x, n=252: round(float(x.mean() / x.std() * n ** .5), 2)
if __name__ == "__main__":
    e, n = eeuu(); print(n, len(e), e.index[[0, -1]].tolist()); print({k: (sh(e[k]), round(e[k].mean() * 252, 2)) for k in e if not k.endswith("min")}); e2, _ = eeuu(12.6811); print("IBS_CFD con swap de hoy", sh(e2.IBS_CFD))
    c = cripto(); print(len(c), c.index[[0, -1]].tolist(), {k: sh(c[k], 365) for k in c if not k.endswith("min")}); pd.to_pickle(dict(e=e, e2=e2, c=c), Path(os.environ["INTA"]) / "series.pkl")
