"""Junta las series netas corregidas. Uso: S=<temporal> INTA=<S>/intA python series.py (después de indices.py, gas.py y flujos_hora.py)"""
from comun import *
import pickle
I = pickle.load(open(TMP / "remedir/indices.pkl", "rb")); F = pickle.load(open(TMP / "remedir/flujos.pkl", "rb")); G = pickle.load(open(TMP / "remedir/gas.pkl", "rb"))
sys.path.insert(0, str(R / "s2i_reversion_20261224")); import medir as SR; B = SR.B
sys.argv = ["x"]; src = (AQUI / "indices.py").read_text().split("\nO = {}")[0].split('"""', 2)[2]; exec(src)
p = B.P("NQ"); nuevo = media(np.load(TMP / "remedir/NQ.npz")["tr"], np.load(TMP / "remedir/NQ.npz")["bid"]); v3 = ops(p, -1. * CAL.is_monthly_opex.reindex(p.fe).eq(True).to_numpy(), "09:31", "11:00"); sin = ~np.isfinite(nuevo[np.searchsorted(p.fe, v3.f)]); n3 = I["TERCER VIERNES"].set_index("f")
v3["g"] = v3.f.map(n3.g); v3["c"] = v3.f.map(n3.c); assert (v3.g.isna() == sin).all()
L = [("DEVUELVE", I["DEVUELVE congelada"]), ("REVERSION_DIA", I["REVERSION DE DIA"]), ("TERCER_VIERNES", v3), ("GAS", G), ("YEN", F["YEN"])]; MI = dict(NQ="MNQ", ES="MES", YM="MYM", RTY="M2K", NG="NG", **{"6J": "6J"})
X = pd.concat([d.assign(pata=n) for n, d in L]); X["contrato"] = X.sym.map(MI); X["bruto_atr"] = X.g.round(4); X["neto_atr"] = (X.g - X.c).round(4)
for c in ("bruto_usd", "neto_usd", "minimo_usd"): X[c] = X[c].round(1)
X["lado"] = X.lado.astype(int); X = X.rename(columns=dict(f="fecha"))[["pata", "contrato", "fecha", "lado", "bruto_atr", "neto_atr", "bruto_usd", "neto_usd", "minimo_usd"]].sort_values(["pata", "contrato", "fecha"]); assert all(a5_bloque(int(f)) == "DESC" for f in X.fecha.unique()) and not X.duplicated(["pata", "contrato", "fecha"]).any()
X.to_csv(AQUI / "SERIES_DIARIAS.csv", index=False); print(X.isna().sum().to_dict(), len(X)); Q = X.assign(m=X.fecha // 100)
for (a, c), d in X.groupby(["pata", "contrato"]): e = d[d.fecha > 20190000]; print(a, c, "ops", len(d), "USD neto/op", round(d.neto_usd.mean(), 1), "t", round(t(d.neto_usd), 2), "| 2019+ ops", len(e), round(e.neto_usd.mean(), 1), "t", round(t(e.neto_usd), 2), "peor", d.neto_usd.min(), "peor minimo", d.minimo_usd.min(), "| sin 2025-26", round(d.neto_usd[d.fecha < 20250101].mean(), 1))
