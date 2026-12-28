"""K68: rehace aparte, desde las velas crudas y sin el motor, señal y resultado de cada operación; la sesión con cambio de contrato no está entre ellas. Uso: verificar.py (lo ya leído) | verificar.py ensayo.pkl (sólo DESC, antes de leer)."""
# RECORRIDO: segunda cuenta independiente del motor, a propósito.
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).resolve().parent; R = D.parents[2] / "data/m1nt8"; T = pd.read_pickle(sys.argv[1]) if len(sys.argv) > 1 else pd.read_csv(D / "OPS_LECTURA.csv.gz"); fs = set(T.fecha)


def crudo(s):
    m = pd.read_parquet(R / f"{s}_M1_nonadj_utc.parquet", columns=["open", "high", "low", "close"]); t = m.index.tz_localize("UTC").tz_convert("America/New_York"); m = m.assign(f=t.year * 10000 + t.month * 100 + t.day, mi=t.hour * 60 + t.minute); return m[(m.f < 20261001) & (m.mi < 960)]


def cierres(m): return m[m.mi >= 570].groupby("f").close.last()


z = crudo("ZN"); cz = cierres(z); z10 = z[z.mi < 600].groupby("f").close.last(); v = pd.read_parquet(R / "cboe_volatility_daily.parquet").vix_close.dropna(); v.index = pd.to_datetime(v.index).tz_localize(None).strftime("%Y%m%d").astype(int); F = []
for s, x in T.groupby("sym"):
    m = crudo(s); c = cierres(m); G = {k: g for k, g in m[m.f.isin(fs) & (m.mi >= 601)].groupby("f")}
    for o in x.itertuples():
        g = G[o.fecha]; e = g.iloc[0].open; niv = e - o.lado * o.u; w = g[g.mi < 955]; q = w[(w.low <= niv) if o.lado > 0 else (w.high >= niv)]; b = g[g.mi >= 955]
        sale = (min(niv, q.iloc[0].open) if o.lado > 0 else max(niv, q.iloc[0].open)) if len(q) and q.iloc[0].mi > g.iloc[0].mi else niv if len(q) else b.iloc[0].open if len(b) else g.iloc[-1].close
        pa, pz = c[c.index < o.fecha].iloc[-2:], cz[cz.index < o.fecha].iloc[-1]; vv = v[v.index < o.fecha].iloc[-250:]; F.append(dict(sym=s, fecha=o.fecha, mio=o.lado * (sale - e) / o.u, motor=o.bruto, bono=np.sign(z10[o.fecha] - pz) == -o.lado, ayer=np.sign(pa.iloc[1] - pa.iloc[0]) == -o.lado, miedo=(vv <= vv.iloc[-1]).mean() > .66))
F = pd.DataFrame(F); d = (F.mio - F.motor).abs(); out = dict(operaciones=len(F), iguales=int((d < .01).sum()), mayor_diferencia=round(float(d.max()), 3), bruto_a_mano=round(float(F.mio.mean()), 4), bruto_motor=round(float(F.motor.mean()), 4), bono_igual=int(F.bono.sum()), ayer_igual=int(F.ayer.sum()), miedo_igual=int(F.miedo.sum()))
print(F[(d >= .01) | ~F.bono | ~F.ayer | ~F.miedo].round(3).to_string()); print(out)
if len(sys.argv) == 1: (D / "VERIFICACION.json").write_text(json.dumps(out, indent=1) + "\n")
