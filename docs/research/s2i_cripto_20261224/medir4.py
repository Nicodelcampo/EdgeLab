"""Vecinos posteriores del único filtro que se movió: RUPTURA_NY con el funding de ayer bajo. Suma 2020-21, que no se usó para verlo.  python medir4.py <carpeta_temporal>"""
from comun import *
import types
from edgelab.holdout import a5_bloque
pd.set_option("display.width", 300, "display.max_columns", 60)
D3 = AQUI.parent / "opus_nuevo_cripto_20261222"; b = types.ModuleType("base"); b.__file__ = str(CA / "base.py"); exec((D3 / "base.py").read_text(encoding="utf8"), b.__dict__); sys.modules["base"] = b; rp = trae(D3 / "ruptura.py", "ruptura")
dd = pd.date_range("2019-09-01", "2026-09-30"); de = np.array([a5_bloque(int(x.strftime("%Y%m%d"))) == "DESC" for x in dd]); fu = {}
for s in ("BTCUSDT", "ETHUSDT"):
    q = pd.read_parquet(ROOT / f"data/crypto_binance_pit_1d/{s}_1d_funding.parquet", columns=["funding"]).funding; q.index = pd.DatetimeIndex(q.index).tz_localize(None); q = q[q.index.isin(dd[de])]; fu[s] = q.groupby(q.index.normalize()).last().reindex(dd); print(s, "funding desde", q.index[0].date(), "mediana diaria pb", round(q.median() * 1e4, 2))
def mira(o, regla, n, y0=2022, y1=2026):
    x = o[(o.t.dt.year >= y0) & (o.t.dt.year <= y1)]; d = x.t.dt.normalize(); m = pd.Series(np.nan, x.index); q = np.full(len(x), np.nan)
    for s in fu: z = regla(fu[s].shift(1)); k = (x.s == s).to_numpy(); q[k] = z.reindex(d[k]).to_numpy()
    a, c = x.neto[q == 1], x.neto[q == 0]; dias = b.DIAS[(b.DIAS.year >= y0) & (b.DIAS.year <= y1)]; g = x[q == 1].groupby(d[q == 1]).neto.sum().reindex(dias, fill_value=0.) / 2; t = x[q >= 0].groupby(d[q >= 0]).neto.sum().reindex(dias, fill_value=0.) / 2; cd = lambda z: round(float((z.cumsum() - z.cumsum().cummax()).min() * 100), 1)
    return dict(regla=n, anios=f"{y0}-{y1}", n=len(a), resto=len(c), neto_pb=round(a.mean() * 1e4, 1), resto_pb=round(c.mean() * 1e4, 1), t_dif=round((a.mean() - c.mean()) / np.sqrt(a.var() / len(a) + c.var() / len(c)), 2), sh=round(sh(g), 2), sh_todas=round(sh(t), 2), suma=round(g.sum() * 100, 1), suma_todas=round(t.sum() * 100, 1), caida=cd(g), caida_todas=cd(t)), g
md = lambda n, p=.5: (lambda f: (f <= f.rolling(n, min_periods=n // 2).quantile(p)).astype(float).where(f.notna() & f.rolling(n, min_periods=n // 2).median().notna()))
o = rp.ambos(k=2., stop=1.).reset_index(drop=True); R = []
for y in ((2022, 2026), (2020, 2021), (2020, 2026)): R.append(mira(o, md(30), "mediana 30 d", *y)[0])
for n, p in ((14, .5), (60, .5), (90, .5), (30, .33), (30, .67)): R.append(mira(o, md(n, p), f"{n} d, cuantil {p}")[0])
for v in (1.5, 3.): R.append(mira(o, lambda f, v=v: (f * 1e4 <= v).astype(float).where(f.notna()), f"funding diario ≤ {v} pb")[0])
for k in (1.5, 2.5): R.append(mira(rp.ambos(k=k, stop=1.).reset_index(drop=True), md(30), f"mediana 30 d, ruptura k{k}")[0])
for a_, h_, p_ in ((540, 1020, 30), (555, 1020, 15), (600, 1020, 30), (570, 990, 30), (570, 1140, 30), (570, 1020, 15), (570, 1020, 60), (540, 1020, 60)): R.append(mira(rp.ambos(k=2., stop=1., ancla=a_, hasta=h_, paso=p_).reset_index(drop=True), md(30), f"mediana 30 d, ancla {a_ // 60}:{a_ % 60:02d}, sale {h_ // 60}:{h_ % 60:02d}, mira cada {p_} min")[0])
for s in fu: R.append(mira(o[o.s == s].reset_index(drop=True), md(30), f"mediana 30 d, sólo {s[:3]}")[0])
for c in (20e-4,): R.append(mira(rp.ambos(k=2., stop=1., costo=c).reset_index(drop=True), md(30), "mediana 30 d, 20 pb")[0])
R.append(mira(rp.ambos(k=2., stop=1., lado=-1).reset_index(drop=True), lambda f: 1 - md(30)(f), "espejo: ruptura bajista, funding alto")[0])
T = pd.DataFrame(R); print(T.to_string()); T.to_csv(AQUI / "TABLA_FUNDING.csv", index=False)
_, g = mira(o, md(30), ""); print("por año %", (g.groupby(g.index.year).sum() * 100).round(1).to_dict()); m = g.groupby(g.index.to_period("M")).sum(); print("Sharpe mensual", round(sh(m, 12), 2), "t mensual", round(sh(m, len(m)), 2), "t diaria", round(sh(g, len(g)), 2)); print("pares/impares", round(sh(g[g.index.year % 2 == 0]), 2), round(sh(g[g.index.year % 2 == 1]), 2)); g.rename("neto").round(6).to_csv(CA / "ruptura_funding.csv")
pub = pd.read_csv(ROOT / "docs/research/cripto_tope_moneda_20261224/SERIES_DESC.csv.gz", index_col=0, parse_dates=True).sin_tope
for n, z in (("filtrada", g), ("todas", o[o.t >= "2022-01-01"].groupby(o.t.dt.normalize()).neto.sum().reindex(g.index, fill_value=0.) / 2)): j = z.index.intersection(pub.index); a, c = z[j] / z[j].std(), pub[j] / pub[j].std(); print("con COMBO 2 a 1,", n, "Sharpe", round(sh(2 * c + a), 2), "correlación", round(a.corr(c), 2), "COMBO solo", round(sh(c), 2))
# ¿pasa lo mismo en las altcoins? velas de 1 h, 09 a 17 NY, comprar la ruptura k 2 en las elegibles (sin BTC ni ETH), 20 pb
V = rompe(9 + OFF, 17 + OFF, 2.); el = E4.reshape(ND, 6, N)[:, 2] & DIAS22[:, None]; ff = d4["F"].iloc[::6].iloc[:ND].shift(1); mm = ff.rolling(30, min_periods=15).median(); bajo = (ff <= mm).to_numpy(); hay = mm.notna().to_numpy() & ff.notna().to_numpy(); A = []
for n, js in (("altcoins", [j for j in range(N) if COL[j] not in ("BTCUSDT", "ETHUSDT")]), ("BTC y ETH a 1 h", [COL.index("BTCUSDT"), COL.index("ETHUSDT")])):
    q = np.zeros((ND, N), bool); q[:, js] = True; s = el & q & hay & (V["OL"] > 0)
    for nom, z in (("bajo", bajo), ("alto", ~bajo)): r = np.where(s & z, V["L"], np.nan); di_ = pd.Series(np.nansum(r, 1)[DIAS22] / len(js)); por = pd.Series(np.nanmean(np.where((s & z).any(1)[:, None], r, 0), 1)[(s & z).any(1)]); A.append(dict(grupo=n, funding=nom, n=int((s & z).sum()), dias=len(por), bruto_pb=round(np.nanmean(r) * 1e4, 1), media_por_dia_pb=round(por.mean() * 1e4, 1), t_dias=round(sh(por, len(por)), 2)))
A = pd.DataFrame(A); print(A.to_string()); A.to_csv(AQUI / "TABLA_FUNDING_ALTCOINS.csv", index=False)
