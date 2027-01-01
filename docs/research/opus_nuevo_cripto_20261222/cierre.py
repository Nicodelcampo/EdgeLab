"""Correlación mensual con IBS10 por sesión, mínimos diarios para la cuenta HyroTrader y versión con costo de micro bitcoin de CME."""
from ruptura import *
from edgelab.sdk import fichas as F
REG = dict(k=2., stop=1.); P = ("BTCUSDT", "ETHUSDT"); b = ambos(**REG); R = []
z = b.groupby(b.sal.dt.normalize()).neto.sum().reindex(DIAS, fill_value=0.) / 2
mn = pd.Series(0., index=DIAS)                                    # peor momento del día con ambas posiciones (mínimo de cada vela, simultáneo)
for d, g in b.groupby(b.sal.dt.normalize()):
    i0, i1 = G.get_indexer([g.t.min()])[0], G.get_indexer([g.sal.max()])[0]; pn = np.zeros(i1 - i0)
    for r in g.itertuples():
        a, c = G.get_indexer([r.t, r.sal]); q = np.full(i1 - i0, r.neto); q[:a - i0] = 0; q[a - i0:c - i0] = X[r.s]["L"][a:c] / X[r.s]["O"][a] - 1 - COSTO; pn += q / 2
    mn[d] = min(0, pn.min())
pd.DataFrame(dict(neto=z, minimo=mn)).to_csv(DIR / "SERIE_RUPTURA_NY_DESC.csv", index_label="fecha")
O = F.avisos(F.operaciones([dict(id="IBS10", senal="IBS10", ventana=["18:30", "16:30"], mercados=["ES", "NQ", "YM", "RTY"], parametros=dict(tope=.10))]))["IBS10"]; print(O.columns.tolist())
cf = [c for c in O if c in ("ses", "fecha", "sesion", "trade_date")][0]; cr = [c for c in O if c in ("neto_r", "neto", "r_neto", "R")][0]
s = O.groupby(pd.to_datetime(O[cf].astype(str))).agg(v=(cr, "mean")).v; m1 = z.groupby(z.index.to_period("M")).sum(); m2 = s.groupby(s.index.to_period("M")).sum().reindex(m1.index).fillna(0); out = dict(corr_mensual_IBS10=round(float(m1.corr(m2)), 3), col=cr)
for nm, ss, c in (("BTC a 5 pb (MBT) 9:30-16:30", P[:1], 5e-4), ("BTC a 8 pb (MBT con deslizamiento) 9:30-16:30", P[:1], 8e-4), ("BTC a 12 pb 9:30-16:30", P[:1], 12e-4), ("BTC 12 pb hasta 17:00", P[:1], 12e-4), ("ETH 12 pb hasta 17:00", P[1:], 12e-4)):
    R.append(dict(fam="cme", v=nm, **medir(pd.concat([ruptura(X[s_], s_, 2., stop=1., hasta=990 if "16:30" in nm else 1020, costo=c) for s_ in ss]), len(ss))))
d = guarda("CIERRE_VARIANTES.json", R); pd.set_option("display.width", 250); print(d.to_string()); json.dump(out, open(DIR / "CORRELACION.json", "w")); print(out)
Fc = pd.read_csv(DIR.parent / "opus_cripto_20261222/SERIE_FC84_DESC.csv", index_col=0, parse_dates=True).iloc[:, 0]; w = z.reindex(Fc.index).fillna(0); sh = lambda x: float(x.mean() / x.std() * 365**.5)
out["mezcla_FC84"] = dict(FC84=round(sh(Fc), 2), ruptura=round(sh(w), 2), mitad_riesgo=round(sh(Fc / Fc.std() + w / w.std()), 2), dos_a_uno=round(sh(2 * Fc / Fc.std() + w / w.std()), 2)); json.dump(out, open(DIR / "CORRELACION.json", "w"), indent=1); print(out)
