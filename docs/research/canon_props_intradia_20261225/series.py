"""Series diarias DESC (cierre y mínimo del día, USD por unidad a precio actual). Sale a un temporal: no se guarda en el repo."""
import sys, numpy as np, pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, "/home/user/EdgeLab")
from edgelab.holdout import a5_bloque
from edgelab.costos import friccion_rt_puntos
B = "/home/user/EdgeLab/docs/research/"; SAL = sys.argv[1]
desc = lambda i: a5_bloque(int(i)) == "DESC"
cal = [int(x.strftime("%Y%m%d")) for x in pd.bdate_range("2019-01-02", "2026-09-30")]; cal = [x for x in cal if desc(x)]
ix = {x: i for i, x in enumerate(cal)}; n = len(cal); VP = {"NQ": 2.0, "ES": 5.0, "YM": 0.5, "RTY": 5.0}; MIC = {"NQ": "MNQ", "ES": "MES", "YM": "MYM", "RTY": "M2K"}
MIN = {}
def sesion(m):
    """Apertura 09:30, mínimo hasta 15:55 y cierre 15:55, sólo días DESC."""
    ini, fin = pd.Timestamp("2019-01-01"), pd.Timestamp("2026-09-30 23:00")
    d = pq.read_table(f"/home/user/EdgeLab/data/m1nt8/{m}_M1_nonadj_utc.parquet", columns=["datetime", "open", "high", "low", "close"], filters=[("datetime", ">=", ini), ("datetime", "<", fin)]).to_pandas()
    if "datetime" not in d: d = d.reset_index()
    t = d.datetime.dt.tz_localize("UTC").dt.tz_convert("America/New_York"); mm = t.dt.hour * 60 + t.dt.minute
    d["f"] = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).to_numpy(); d["mm"] = mm.to_numpy()
    d = d[(d.mm > 570) & (d.mm <= 955)]; d = d[d.f.isin(ix)]
    if m == "NQ": MIN.update({k: g.set_index("mm")[["open", "high", "low"]].to_numpy() for k, g in d.groupby("f") if len(g) == 385})
    return d.groupby("f").agg(o=("open", "first"), lo=("low", "min"), c=("close", "last"))
S = {m: sesion(m) for m in VP}; REF = {m: float(S[m].c.iloc[-1]) for m in VP}; print("precio de referencia", REF)
px = S["NQ"].o.reindex(cal).ffill().bfill()
out = {}
# T, R, Z: por operación, en puntos; el mínimo es pesimista = salida o stop entero si perdió; si ganó, el min_pts diario medido
d = pd.read_csv(B + "cartera_nt8_20261125/paridad_intradia/broker_diario.csv.gz"); fr = friccion_rt_puntos("MNQ")
for k in "TRZ":
    x = d[(d.raiz == "NQ") & d.estrategia.str.startswith(k + "_") & d.dia.isin(ix)]
    p = np.zeros(n); lo = np.zeros(n)
    for r in x.itertuples():
        i = ix[r.dia]; e = REF["NQ"] / px.iloc[i]
        p[i] += (r.real_pts * e - fr * r.n) * 2; lo[i] += (min(r.min_pts, 0) * e - fr * r.n) * 2
    out[k] = (p, np.minimum(lo, np.minimum(p, 0)))
o = pd.read_csv(B + "orb_contexto_nq_rep_20261223/OPS.csv.gz"); o = o[(o.bloque == "DESC") & (o.clase == "EVENTO") & o.fecha.isin(ix)]
p = np.zeros(n); lo = np.zeros(n); sin = 0
for r in o.sort_values(["fecha", "minuto"]).itertuples():
    # peor recorrido en contra desde la entrada hasta la última vez que el precio de salida coincide con una apertura de 5 minutos (cota alta)
    i = ix[r.fecha]; e = REF["NQ"] / px.iloc[i]; g = r.bruto * r.riesgo_pts; mae = r.riesgo_pts; X = MIN.get(r.fecha)
    if X is not None and not r.stop:
        k = r.minuto - 930; y = X[k:]; sal = y[0, 0] + r.lado * g; c = [j for j in range(5, len(y), 5) if abs(y[j, 0] - sal) < 1e-6]; y = y[:c[-1]] if c else y
        mae = min(mae, max(0.0, (y[0, 0] - y[:, 2].min()) if r.lado > 0 else (y[:, 1].max() - y[0, 0])))
    else: sin += 1
    lo[i] = min(lo[i], p[i] + (-mae * e - fr) * 2); p[i] += (g * e - fr) * 2
print("ORB con el stop entero como mínimo (paró o faltan minutos)", sin, "de", len(o))
out["O"] = (p, np.minimum(lo, np.minimum(p, 0)))
q = pd.read_csv(B + "ibs_dia_siguiente_rth_20261217/OPS.csv.gz"); q = q[(q.bloque == "DESC") & q.fecha.isin(ix)]; ch = []
for ms, nom in ((["NQ"], "I"), (["NQ", "ES", "YM", "RTY"], "I4")):
    p = np.zeros(n); lo = np.zeros(n)
    for r in q[q.mercado.isin(ms)].itertuples():
        i = ix[r.fecha]; s = S[r.mercado].loc[r.fecha]; e = REF[r.mercado] / s.o; f = friccion_rt_puntos(MIC[r.mercado])
        b = r.bruto * r.unidad_pb / 1e4 * REF[r.mercado]; ch.append((b, (s.c - s.o) * e))
        p[i] += (b - f) * VP[r.mercado]; lo[i] += (min((s.lo - s.o) * e, 0) - f) * VP[r.mercado]
    out[nom] = (p, np.minimum(lo, np.minimum(p, 0)))
ch = np.array(ch); print("IBS: correlación entre bruto guardado y apertura->15:55", np.corrcoef(ch.T)[0, 1].round(4))
for k, (p, lo) in out.items():
    print(k, "días", (p != 0).sum(), "media/día", p.mean().round(2), "desvío", p.std().round(1), "Sharpe", (p.mean() / p.std() * 252 ** .5).round(2), "peor día", p.min().round(0), "peor mínimo", lo.min().round(0), "mín medio en días ganadores", lo[p > 0].mean().round(1))
print("días DESC", n); np.savez(SAL, cal=np.array(cal), **{f"{k}_{a}": v for k, (p, lo) in out.items() for a, v in (("p", p), ("lo", lo))})
