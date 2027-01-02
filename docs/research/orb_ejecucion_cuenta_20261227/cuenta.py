"""ORB_NQ con contexto en cuentas prop: un micro o más, con la ejecución medida en ticks y varios niveles de ventaja. Forma de los días: DESC 2018-2026 a precio de hoy; la media en dólares se corre en la proporción del nivel pedido (cero = 0 USD) y la ejecución de más se resta en dólares de hoy (0,50 por tick).
Motor: `canon_props_intradia_20261225/rotacion.py` (auditado contra `tools/lucid_plan._cartera`). Uso: cuenta.py → CUENTAS.csv

K68: excluye — la regla no opera la sesión del cambio de contrato, la siguiente ni las que siguen a un hueco."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path[:0] = [str(DIR), str(DIR.parent / "canon_props_intradia_20261225")]
import rotacion as RT  # noqa: E402
import ticks_orb as TO  # noqa: E402

NIVELES = {"DESC 0,160": .160, "fuera de DESC 0,137": .137, "desde 2025 0,092": .092, "desde 2025 fuera de DESC 0,021": .021, "cero": 0.0}   # neto R por día operado al costo canónico de MNQ
EXTRA = {"costo canónico": 0.0, "medido": 4.0, "medido alto": 8.0}                                                                             # ticks de más por operación contra lo ya cobrado
N, H = 2000, 252


def dias() -> tuple[pd.DataFrame, float]:
    o = TO.operaciones(); o = o[(o.fecha >= 20180101)]; todos = np.unique(o.fecha); e = o[o.clase == "EVENTO"].sort_values(["fecha", "m_ent"]); ref = float(o.p_ent.iloc[-1] if o.fecha.is_monotonic_increasing else o.sort_values("fecha").p_ent.iloc[-1]); f = []
    for d, g in e.groupby("fecha"):
        a = lo = 0.0
        for r in g.itertuples(): lo = min(lo, a - r.mae - r.costo); a += r.R
        f.append((d, a, min(lo, a, 0), len(g), g.riesgo_pts.mean() / g.p_ent.mean() * ref * 2, g.riesgo_pts.mean()))
    return pd.DataFrame(f, columns=["fecha", "R", "lo", "ops", "usd", "pts"]).set_index("fecha").reindex(todos), ref


def main() -> None:
    d, ref = dias(); op = d.R.notna().to_numpy(); print(f"días DESC {len(d)}, operados {op.sum()}, neto {d.R.mean():.4f} R, precio {ref:.0f}, riesgo mediano por micro {d.usd.median():.0f} USD (últimos 60: {d.usd.dropna().tail(60).median():.0f})"); media = d.R.mean(); d = d.fillna(0.0); base = (d.R * d.usd).to_numpy(); J = RT.indices(N, H, len(d), 11); out = []
    P5 = dict(RT.PLANES); P5["Lucid Flex 50K consistencia 50 %"] = RT.lflex(3000, 2000, 1200, 150, 2000, 97.6, cons_e=.5, dmin=2)
    for niv, m in NIVELES.items():
        for ex, tk in EXTRA.items():
            corr = np.where(op, base[op].mean() * (1 - m / media) + tk * .5 * d.ops, 0.0); p, lo = (d[c].to_numpy() * d.usd.to_numpy() - corr for c in ("R", "lo")); lo = np.minimum(np.minimum(lo, p), 0); P, L = np.stack([p, p]), np.stack([lo, lo])
            for pl in ("Lucid Flex 25K", "Lucid Flex 50K consistencia 50 %", "Lucid Flex 100K", "Lucid Flex 150K", "Tradeify Select Flex 50K", "MFFU Rapid EOD 50K", "Topstep Combine 50K"):
                for n in (1, 2, 3):
                    for k, b in ((1, 500), (2, 1000)):
                        R = RT.rotar(J, P, L, np.stack([P5[pl]] * k), np.zeros(k, np.int64), np.ones(k) * n, np.ones(k) * n, float(b), 1.0, 1, 10, 10, 0, 1e18, 0, 0., 0., 0., -1, 10, 0); x = R[:, 1]
                        out.append(dict(nivel=niv, costo=ex, plan=pl, micros=n, cuentas=k, bolsillo=b, neto12=x.mean(), mediana12=np.median(x), pierde=(x < 0).mean(), cobra=(R[:, 7] >= 0).mean(), compradas=R[:, 3].mean(), gastado=R[:, 10].mean(), dia_1er_cobro=np.median(R[R[:, 7] >= 0, 7]) if (R[:, 7] >= 0).any() else np.nan, usd_dia_micro=p[op].mean(), sharpe=p.mean() / p.std() * 252 ** .5))
    pd.DataFrame(out).round(3).to_csv(DIR / "CUENTAS.csv", index=False, lineterminator="\n")


if __name__ == "__main__": main()
