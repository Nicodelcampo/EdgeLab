"""K68: no aplica — operaciones publicadas de U1 cruzado, sólo sesiones DESC; el camino dentro del día sale de los minutos de NQ. Recupera el peor momento de cada operación y prueba el manejo."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).parent; sys.path[:0] = [str(AQUI.parent / "u1_cruzado_en_prop_20261227"), str(AQUI.parent / "combinaciones_intradia_20261227")]
import medir as U
from edgelab.holdout import a5_bloque
from edgelab.sdk.datos import raiz_datos
from puntaje import t_dia
FRACCION = []
def main():
    L = []
    for f in ("topes/U1_TOPES_US_20230101_20240331", "topes/U1_TOPES_US_20240401_20250731", "topes/U1_TOPES_NQ_20250805_20260331", "topes/U1_TOPES_NQ_20260401_20260930"):
        d = pd.read_csv(U.U / f"{f}_operaciones.csv"); d = d[(d.ejecucion == "E1A/T3/S3") & (d.tope == "mult:3") & d.neto.notna()]; nq = "entrada_plan" in d; L.append(pd.DataFrame(dict(nq=nq, ses=d.ses, t=d.t, l=np.sign(d.entrada_plan - d.stop) if nq else np.sign(d.e - d.st), e=d.entrada_plan if nq else d.e, st=d.stop if nq else d.st, tp=d.tp, bruto=d.bruto, neto=d.neto)))
    o = pd.concat(L, ignore_index=True); n0 = len(o); o = o[[a5_bloque(int(s)) == "DESC" for s in o.ses]].reset_index(drop=True); m = pd.read_parquet(raiz_datos() / "m1nt8" / "NQ_M1_nonadj_utc.parquet", columns=["open", "high", "low", "close"], filters=[("datetime", ">=", pd.Timestamp("2023-01-01")), ("datetime", "<", pd.Timestamp("2026-10-01"))]).sort_index(); ts = m.index.tz_localize(None).asi8 // (10 ** 9 if m.index.unit == "ns" else 10 ** 6 if m.index.unit == "us" else 1000 if m.index.unit == "ms" else 1); H, Lo, C = m.high.to_numpy(), m.low.to_numpy(), m.close.to_numpy(); R = []
    for r in o.itertuples():
        k = np.searchsorted(ts, r.t); base = 0.0 if r.nq else C[k - 1] - r.e; e = r.e + base; h, b, c = (z[k:k + 240] for z in (H, Lo, C)); toca = np.flatnonzero((b <= e) if r.l > 0 else (h >= e))
        if not r.nq: toca = np.array([0])
        if not len(toca): R.append((np.nan,) * 4); continue
        j = toca[0]; sale = e + r.l * r.bruto; q = np.flatnonzero((h[j:] >= sale) if (sale - e) > 0 else (b[j:] <= sale)) if r.l > 0 else np.flatnonzero((b[j:] <= sale) if (sale - e) < 0 else (h[j:] >= sale)); f = j + (q[0] if len(q) else len(h) - j - 1); z = (b[j:f + 1] - e) if r.l > 0 else (e - h[j:f + 1]); g = (h[j:f + 1] - e) if r.l > 0 else (e - b[j:f + 1]); R.append((-min(z.min(), 0), g.max(), f - j, len(q)))
    o[["mae", "mfe", "dura", "llega"]] = R; o["riesgo"] = (o.e - o.st).abs(); print("operaciones", n0, "en DESC", len(o), "salida reconocida", o.llega.mean().round(2))
    for k, x in o.groupby("nq"):
        g = x[x.neto > 0]; print("NQ" if k else "CFD", len(x), "neto", x.neto.mean().round(1), "t", t_dia(x.neto, x.ses).round(2), "| gana", (x.neto > 0).mean().round(2), "| peor momento / stop, ganadoras: mediana", (g.mae / g.riesgo).median().round(2), "p90", (g.mae / g.riesgo).quantile(.9).round(2), "| peor momento USD p50 p90", (x.mae * 2).quantile([.5, .9]).round().tolist(), "| dura", x.dura.median())
        if k: FRACCION.extend((g.mae / g.riesgo).clip(0, 1).dropna())
        for c in (.25, .5, .75): y = np.where(x.mae >= c * x.riesgo, -c * x.riesgo, x.bruto) - (x.bruto - x.neto); print(f"   cortar a {c} del stop: {y.mean():+.1f}  diferencia {np.mean(y - x.neto):+.1f} t {t_dia(pd.Series(y - x.neto, x.index), x.ses):.2f}")
        for a in (30, 60, 120): v = x[x.dura > a]; print(f"   las que siguen abiertas a los {a} min: {len(v)} neto {v.neto.mean():+.1f}; las resueltas antes: {x[x.dura <= a].neto.mean():+.1f}")
        z = x.sort_values("ses"); p = z.groupby("ses").cumcount(); print("   primera del día", z.neto[p == 0].mean().round(1), "siguientes", z.neto[p > 0].mean().round(1), "| compras", x.neto[x.l > 0].mean().round(1), "ventas", x.neto[x.l < 0].mean().round(1))
def cuenta_media():
    """La cuenta de `medir.py` de U1 con un peor momento realista: las ganadoras tocan la fracción del stop medida en DESC (sorteada), las perdedoras el stop entero."""
    g = np.random.default_rng(2); o = U.leer(); o = o[o.de != "CFD"].reset_index(drop=True); fr = np.where(o.neto > 0, g.choice(FRACCION, len(o)), 1.0); o["riesgo"] = o.riesgo * fr; med = o.neto.mean()
    for n, q in (("como hasta hoy", 0), ("queda la mitad", med / 2), ("queda el 30 %", med * .7)):
        F = U.dias(o, 20250805, 20261204, q); print(n, {k: tuple(np.round(U.cuenta(F, k, "Lucid Flex 50K")[:2], 2)) for k in (1, 2)})
if __name__ == "__main__": main(); cuenta_media()
