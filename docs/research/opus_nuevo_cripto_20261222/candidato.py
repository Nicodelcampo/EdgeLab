"""RUPTURA_NY_ALCISTA en BTC/ETH: vecinos, placebos, costos, meses y años. Elegida después de ver EXP1-EXP5."""
from ruptura import *
from panel import D, dd
R = []; P = ("BTCUSDT", "ETHUSDT"); REG = dict(k=2., stop=1.)
def add(f, v, o, n=2, dias=DIAS, **e): R.append(dict(fam=f, v=v, **medir(o, n, dias, e)))
def dia(o, n=2): return o.groupby(o.sal.dt.normalize()).neto.sum().reindex(DIAS, fill_value=0.) / n
b = ambos(**REG); add("candidato", "BTC+ETH 9:30 k2 stop en la apertura, sale 17:00", b)
for an in (540, 570, 600):
    for k in (1.5, 2., 2.5):
        for h in (990, 1020, 1140):
            add("vecino", f"ancla {an//60}:{an%60:02d} k{k} sale {h//60}:{h%60:02d}", ambos(ancla=an, k=k, hasta=h, stop=1.))
for c in (0, 20e-4, 30e-4): add("costo", f"{c*1e4:.0f} pb ida y vuelta", ambos(**REG, costo=c))
add("atraso", "15 min", ambos(**REG, atraso=1)); add("corto", "espejo corto", ambos(**REG, lado=-1))
Y = {}
for f in sorted((D / "crypto_binance_15m_calib").glob("*.parquet")):
    s = f.name.split("_")[0]
    if s not in P: x = pd.read_parquet(f, columns=["open", "high", "low", "close"]); x = x[x.index.normalize().isin(dd)].reindex(G); Y[s] = X[s] = {k: x[c].to_numpy() for k, c in zip("OHLC", x.columns)}
DA = DIAS[(DIAS >= "2024-01-01") & (DIAS <= "2025-11-27")]; add("alts", "13 altcoins 2024-01→2025-11, misma regla, 20 pb", pd.concat([ruptura(Y[s], s, **REG, costo=20e-4) for s in Y]), len(Y), DA)
a24 = b[(b.sal >= "2024-01-01") & (b.sal <= "2025-11-28")]; add("alts", "BTC+ETH en esas mismas fechas", a24, 2, DA)
# Placebo 1: mismas horas, stop y cantidad, en días al azar. Placebo 2: sube pero sin romper la zona. 
rng = np.random.default_rng(20261222); ob = medir(b); nul = []; nb = []
A = {}
for s in P:
    x = b[b.s == s]; e = G.get_indexer(x.t); a = np.flatnonzero(MN == 570); aa = a[np.searchsorted(a, e, "right") - 1]; A[s] = (a[np.isfinite(X[s]["O"][a]) & (a + 40 < len(G))], e - aa)
def ciego(s, a, d):
    e = a + d; sal = a + 30; O, C = X[s]["O"], X[s]["C"]
    for q in range(len(e)):
        w = np.flatnonzero(C[e[q]:sal[q]] < O[e[q]] - .012); 
        if len(w): sal[q] = e[q] + w[0] + 1
    return oper(e, sal, 1, s)
for _ in range(400):
    dif = {s: ciego(s, rng.choice(A[s][0], len(A[s][1]), replace=False), A[s][1]) for s in P}; o = pd.concat(dif.values()); z = dia(o); nul.append(z.mean() / z.std() * 365**.5); nb.append(o.bruto.mean() * 1e4)
sin = pd.concat([ruptura(X[s], s, .3, stop=1., filtro=lambda ii, a, M, V: M <= 1.0 * V) for s in P]); add("placebo", "sube entre 0,3 y 1 de la zona (sin ruptura)", sin)
pl = dict(ciego_sh_media=float(np.mean(nul)), ciego_sh_p95=float(np.quantile(nul, .95)), ciego_bruto_pb=float(np.mean(nb)), p_placebo=float((1 + np.sum(np.array(nul) >= ob["sh"])) / 401))
z = dia(b); mes = z.groupby(z.index.to_period("M")).sum(); tm = mes.mean() / mes.std() * len(mes)**.5; bl = [rng.choice(mes.to_numpy(), len(mes)).mean() for _ in range(5000)]
F = pd.read_csv(DIR.parent / "opus_cripto_20261222/SERIE_FC84_DESC.csv", index_col=0, parse_dates=True); w = z.reindex(F.index.tz_localize(None) if F.index.tz is not None else F.index)
res = dict(cand=ob, **pl, t_mensual=float(tm), p_boot_mes=float(np.mean(np.array(bl) <= 0)), meses_pos=float((mes > 0).mean()), anios={int(k): round(float(v) * 100, 1) for k, v in z.groupby(z.index.year).sum().items()}, mdd=float((z.cumsum() - z.cumsum().cummax()).min()), corr_FC84={c: float(w.corr(F[c])) for c in F.select_dtypes("number").columns}, stop_frac=float(((b.sal - b.t) < pd.Timedelta("1h")).mean()), ganadoras=float((b.neto > 0).mean()), peor_op=float(b.neto.min()))
z.to_csv(DIR / "SERIE_RUPTURA_NY_DESC.csv", header=["neto"]); mes.to_csv(DIR / "_cache/mes.csv")
d = guarda("CANDIDATO.json", R); T = pd.concat([pd.read_json(DIR / f"EXP{i}.json") for i in range(1, 6)] + [d]); T = T[T.p.notna()]; res["variantes_total"] = int(sum(len(pd.read_json(DIR / f"EXP{i}.json")) for i in range(1, 6)) + len(d)); res["q_total"] = float(bh(np.r_[T.p.to_numpy(), ob["p"]])[-1]); v = d[d.fam == "vecino"]; res["vecinos"] = dict(media=float(v.sh.mean()), min=float(v.sh.min()), pos=int((v.sh > 0).sum()), n=len(v))
json.dump(res, open(DIR / "RESUMEN_CANDIDATO.json", "w", encoding="utf8"), indent=1, ensure_ascii=False); pd.set_option("display.width", 250, "display.max_rows", 400); print(d.to_string()); print(json.dumps(res, indent=1))
