"""K68: no aplica — no lee precios: usa las operaciones ya publicadas de U1-CRUZADO (regla congelada E1A/T3/S3, tope 3x) y pregunta si entran en una cuenta prop. Uso: medir.py"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.propfirm import rotacion as RT
AQUI = Path(__file__).parent; U = AQUI.parent / "areas_expansion_20261022/u1"; USD = 2.0
def leer():
    L = []
    for f, de in (("topes/U1_TOPES_US_20230101_20240331", "CFD"), ("topes/U1_TOPES_US_20240401_20250731", "CFD"), ("topes/U1_TOPES_NQ_20250805_20260331", "NQ"), ("topes/U1_TOPES_NQ_20260401_20260930", "NQ")):
        d = pd.read_csv(U / f"{f}_operaciones.csv"); d = d[(d.ejecucion == "E1A/T3/S3") & (d.tope == "mult:3") & d.neto.notna()]; e, s = (d.entrada_plan, d.stop) if de == "NQ" else (d.e, d.st); L.append(pd.DataFrame(dict(de=de, ses=d.ses, t=d.t, neto=d.neto, riesgo=(e - s).abs(), lado=d.lado if de == "NQ" else d.s)))
    o = json.loads((U / "RESULTADO_APERTURA_U1_CRUZADO_20261207.json").read_text())["operaciones"]; L.append(pd.DataFrame(dict(de="NQ sellado", ses=o["ses"], t=o["t"], neto=o["neto"], riesgo=o["riesgo"], lado=0))); return pd.concat(L, ignore_index=True).sort_values("t")
def dias(o, desde, hasta, quita=0.0):
    """Por día hábil: suma en dólares de un micro, y el peor momento contando el stop entero de cada operación (duro) o sólo lo realizado (blando)."""
    cal = [int(x.strftime("%Y%m%d")) for x in pd.bdate_range(str(desde), str(hasta))]; F = pd.DataFrame(0.0, index=cal, columns=["p", "duro", "blando"])
    for s, g in o[(o.ses >= desde) & (o.ses <= hasta)].groupby("ses"):
        n = (g.neto.to_numpy() - quita) * USD; a = np.r_[0, np.cumsum(n)]; k = min(cal, key=lambda c: abs(c - s)) if s not in F.index else s; F.loc[k] = [F.p[k] + a[-1], min(F.duro[k], (a[:-1] - g.riesgo.to_numpy() * USD).min()), min(F.blando[k], a.min())]
    return F
PLANES = {"Lucid Flex 50K": RT.lflex(3000, 2000, 1200, 150, 2000, 97.6, cons_e=.5, dmin=2), "Lucid Flex 25K": RT.lflex(1250, 1000, 600, 100, 1000, 59.1, cons_e=.5, dmin=3)}
def cuenta(F, k, plan, peor="duro", tramo=10, n=2000):
    p, q = F.p.to_numpy() * k, F[peor].to_numpy() * k; g = np.random.default_rng(5); m = len(p); c = ((g.integers(0, m, (n, 252 // tramo + 1))[:, :, None] + np.arange(tramo)) % m).reshape(n, -1)[:, :252]
    r = RT.rotar(c, np.stack([p, p]), np.stack([q, q]), np.stack([PLANES[plan]]), np.zeros(1, np.int64), np.ones(1), np.ones(1), 500.0, 1.0, 1, 10, 10, 0, 1e18, 0, 0., 0., 0., -1, 10, 0)[:, 1]; return r.mean(), (r < 0).mean(), np.median(r)
def main():
    o = leer(); h = pd.to_datetime(o.t, unit="s", utc=True).dt.tz_convert("America/New_York"); o["min"] = h.dt.hour * 60 + h.dt.minute; o["anio"] = o.ses // 10000; o["tri"] = pd.PeriodIndex(pd.to_datetime(o.ses.astype(str)), freq="Q").astype(str)
    print(o.groupby("de").neto.agg(["size", "mean", "median", "std", "min"]).round(1)); print(o.groupby(["tri", "de"]).neto.agg(["size", "mean", "sum", "min"]).round(1).to_string())
    n = o[o.de != "CFD"]; print("horas de entrada", (n["min"] // 60).value_counts().sort_index().to_dict(), "| entre 12:45 y 16:45", ((n["min"] > 765) & (n["min"] < 1005)).mean().round(2), "| 16:30 a 18:00", ((n["min"] >= 990) & (n["min"] < 1080)).sum()); dt = n.t.diff().to_numpy() / 60; print("a menos de 4 h de la anterior", np.nanmean(dt < 240).round(2), "| por día con señal", n.groupby("ses").size().describe()[["mean", "max"]].to_dict(), "| riesgo USD por micro: mediana, p90, máx", (n.riesgo * USD).quantile([.5, .9, 1]).round().tolist())
    x = n.groupby("ses").neto.sum() * USD; m = x.mean(); print("NQ: días con señal", len(x), "USD/día", round(m, 1), "desvío", round(x.std()), "t", round(m / x.std() * len(x) ** .5, 2), "sin los 5 mejores", round(x.sort_values()[:-5].mean(), 1), "peores", x.sort_values().head(5).round().tolist())
    med = n.neto.mean(); casos = {"como en NQ desde agosto de 2025": dias(n, 20250805, 20261204), "sólo el tramo sellado": dias(n, 20261001, 20261204), "queda la mitad": dias(n, 20250805, 20261204, med / 2), "queda el 30 % (promedio del repo)": dias(n, 20250805, 20261204, med * .7), "sin ventaja (paga el costo)": dias(n, 20250805, 20261204, med + 1.5), "todo desde 2023 (CFD hasta julio de 2025)": dias(o, 20230103, 20261204), "2023 a julio de 2025": dias(o, 20230103, 20250731)}
    R = []
    for c, F in casos.items():
        for plan in PLANES:
            for k in (1, 2, 3, 4, 6):
                a, b = cuenta(F, k, plan), cuenta(F, k, plan, "blando"); R.append(dict(caso=c, plan=plan, micros=k, usd_mes=F.p.mean() * 21 * k, neto=a[0], pierde=a[1], mediana=a[2], neto_blando=b[0], pierde_blando=b[1]))
    R = pd.DataFrame(R); R.round(3).to_csv(AQUI / "CUENTAS.csv", index=False); pd.set_option("display.width", 220); print(R.round(2).to_string())
if __name__ == "__main__": main()
