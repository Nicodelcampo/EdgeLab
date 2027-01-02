"""Bloque F (RUPTURA_NY con filtros), combinaciones posteriores (V), curva de costos y corrección por lo mirado.  python medir3.py <carpeta_temporal>"""
from comun import *
import types
from math import erfc
pd.set_option("display.width", 330, "display.max_columns", 60, "display.max_rows", 200)
# ---- RUPTURA_NY con el código del estudio original; sólo open y close de 15 min
q = CA / "_cache"; q.mkdir(exist_ok=True); D3 = AQUI.parent / "opus_nuevo_cripto_20261222"
for s in ("BTCUSDT", "ETHUSDT"):
    x = pd.read_parquet(CA.parent / f"{s}_15m.parquet"); x = x[[hd[i] if i >= 0 else True for i in H.get_indexer(x.index.floor("h"))]]; pd.DataFrame(dict(open=x.open, high=np.nan, low=np.nan, close=x.close, quote_volume=np.nan, taker_quote=np.nan)).to_parquet(q / f"{s}_15m.parquet")
b = types.ModuleType("base"); b.__file__ = str(CA / "base.py"); exec((D3 / "base.py").read_text(encoding="utf8"), b.__dict__); sys.modules["base"] = b; rp = trae(D3 / "ruptura.py", "ruptura")
o = rp.ambos(k=2., stop=1.); print("ruptura rehecha", b.medir(o)); o = o[o.t >= "2022-01-01"].copy(); di = DD.get_indexer(o.t.dt.normalize()); jm = np.where(o.s == "BTCUSDT", 0, 1); jj = [COL.index("BTCUSDT"), COL.index("ETHUSDT")]
u = np.flatnonzero(DIAS22); pos_u = {x: i for i, x in enumerate(u)}; o = o[np.isin(di, u)]; jm = jm[np.isin(di, u)]; iu = np.array([pos_u[x] for x in di if x in pos_u]); neto = o.neto.to_numpy()
fila = lambda S: np.vstack([np.full((1, N), np.nan), S[2::6]])[1:]                  # puntaje al cierre de la vela 08-12 UTC
P3 = {k: P[:, 3][:, jj] for k, P in PD.items()}; f1 = pd.DataFrame(d4["F"].to_numpy()[::6][:ND][:, jj]).shift(1); r1 = pd.DataFrame(np.log(C[:, 23]), DD); mom = (r1.shift(1) - r1.shift(15)).to_numpy(); gan = pd.read_csv(ROOT / "docs/research/cripto_tope_moneda_20261224/SERIES_DESC.csv.gz", index_col=0, parse_dates=True).sin_tope.reindex(DD).shift(1).rolling(5, min_periods=3).sum().to_numpy()
el = E4.reshape(ND, 6, N)[:, 0]; dis = pd.Series(pd.DataFrame(np.where(el, r1.shift(1) - r1.shift(15), np.nan)).std(axis=1).to_numpy()); neg = sum((P3[k] < 0).astype(int) for k in P3); dos = np.ones((1, 2))
ac = {k: ACT[k][:, None] * dos > 0 for k in PD}
FI = {"peso COMBO > 0": (P3["COMBO"] > 0, ac["COMBO"]), "peso FC84 > 0": (P3["FC84"] > 0, ac["FC84"]), "peso OFI > 0": (P3["OFI"] > 0, ac["OFI"]), "puntaje FC84 > 0": (fila(SF)[:, jj] > 0, ac["FC84"]), "puntaje OFI > 0": (np.nan_to_num(fila(SO)[:, jj]) > 0, ac["OFI"]),
      "funding bajo su mediana de 30 días": ((f1 <= f1.rolling(30, min_periods=15).median()).to_numpy(), f1.rolling(30, min_periods=15).median().notna().to_numpy()), "tendencia de 14 días a favor": (mom[:, jj] > 0, np.isfinite(mom[:, jj])), "COMBO ganó en 5 días": ((gan > 0)[:, None] * dos > 0, np.isfinite(gan)[:, None] * dos > 0),
      "dispersión alta": ((dis > dis.rolling(365, min_periods=60).median().shift(1)).to_numpy()[:, None] * dos > 0, dis.notna().to_numpy()[:, None] * dos > 0), "a lo sumo una canasta la vende": (neg <= 1, ac["COMBO"])}
R = []; rg = np.random.default_rng(7)
for n, (si, hay) in FI.items():
    ok = np.flatnonzero(hay[u].any(1)); m = si[u]; h = hay[u][iu, jm]; s = m[iu, jm] & h; ga = pd.Series(np.bincount(iu[s], neto[s], len(u))[ok] / 2, DD[u][ok]); tod = pd.Series(np.bincount(iu[h], neto[h], len(u))[ok] / 2, DD[u][ok]); pl = []
    for g in range(5, len(ok) - 5): z = np.zeros_like(m); z[ok] = np.roll(m[ok], g, 0); w = z[iu, jm] & h; pl.append(neto[w].mean() - neto[h & ~w].mean() if w.any() and (h & ~w).any() else np.nan)
    dif = neto[s].mean() - neto[h & ~s].mean(); y = o.t.dt.year.to_numpy(); R.append(dict(filtro=n, n=int(s.sum()), n_resto=int((h & ~s).sum()), ops_mes=round(s.sum() / len(ok) * 30.4, 1), bruto_pb=round(o.bruto.to_numpy()[s].mean() * 1e4, 1), neto_pb=round(neto[s].mean() * 1e4, 1), resto_pb=round(neto[h & ~s].mean() * 1e4, 1), t_dif=round(dif / np.sqrt(neto[s].var() / s.sum() + neto[h & ~s].var() / (h & ~s).sum()), 2), p_plac=round(float(np.nanmean(np.array(pl) >= dif)), 3), sh=round(sh(ga), 2), sh_todas=round(sh(tod), 2), dif_22_23=round((neto[s & (y <= 2023)].mean() - neto[h & ~s & (y <= 2023)].mean()) * 1e4, 1), dif_24_26=round((neto[s & (y >= 2024)].mean() - neto[h & ~s & (y >= 2024)].mean()) * 1e4, 1), sin3=round(sh(ga[~ga.index.to_period("M").isin(ga.groupby(ga.index.to_period("M")).sum().nlargest(3).index)]), 2)))
TF = pd.DataFrame(R); print("todas desde 2022", len(neto), round(neto.mean() * 1e4, 1)); print(TF.to_string()); TF.to_csv(AQUI / "TABLA_RUPTURA.csv", index=False)
# ---- posteriores: coinciden × límite, stop, mitades de costo
def limite(kd, hasta=23, ks=None):
    b0 = O[:, 0]; Z = {}
    for l, q_ in ((1, "L"), (-1, "S")):
        lim = b0 * (1 - l * kd * SD); st = b0 * (1 - l * (kd + (ks or 99)) * SD); px = np.full(b0.shape, np.nan); e = np.full(b0.shape, 24); x = np.full(b0.shape, 24); viv = np.zeros(b0.shape, bool); fue = viv.copy(); sal = C[:, 23].copy()
        for h in range(24):
            nuevo = ~fue & (h < hasta) & ((LO[:, h] < lim * .9999) if l > 0 else (HI[:, h] > lim * 1.0001)); viv |= nuevo; fue |= nuevo; e = np.where(nuevo, h, e)
            c = viv & ((LO[:, h] <= st) if l > 0 else (HI[:, h] >= st)); p = np.where(nuevo, st, np.minimum(O[:, h], st) if l > 0 else np.maximum(O[:, h], st)); sal = np.where(c, p, sal); x = np.where(c, h + 1, x); viv &= ~c     # si se llena y toca el stop en la misma hora, cuenta el stop
        r = np.where(fue, l * (sal / lim - 1), np.nan); f = cortes(e, x) * FUN; ok = np.isfinite(r); Z[q_] = np.where(ok, r - l * f, 0.); Z["O" + q_] = ok * 1.; Z["F" + q_] = np.where(ok, -l * f, 0.)
    return Z
S0 = {k: P[:, 0] for k, P in PD.items()}; g = [np.sign(v) for v in S0.values()]; todos = ACT["COMBO"] & ACT["FC84"] & ACT["OFI"]; X = np.where((g[0] == g[1]) & (g[1] == g[2]), sum(S0.values()) / 3, 0); T = []; VV = {}
def add(v, k, W, V, act): r, s = mide(W, V, act); T.append(dict(bloque="V posterior", variante=v, canasta=k, **r)); VV[v + " " + k] = (W, V, act)
for kd in (.1, .25, .4): add(f"límite a {kd}", "las tres", X, limite(kd), todos)
L2 = limite(.25, ks=2.); L1_ = limite(.25, ks=1.); add("límite a 0.25, stop 2 desvíos", "las tres", X, L2, todos); add("límite a 0.25, stop 1 desvío", "las tres", X, L1_, todos)
for ks in (1., 2., 3.):          # sin límite: entra 00 UTC con stop
    add(f"00-24, stop {ks:.0f}", "las tres", X, limite(-1e-9, 1, ks), todos)
for k in PD: add("límite a 0.25, stop 2 desvíos", k, S0[k], L2, ACT[k])
E0 = E4.reshape(ND, 6, N)[:, 0]; U = E0 / np.maximum(E0.sum(1, keepdims=True), 1); LV = limite(.25); lados = {q_: mide(sg * U, LV, ACT["COMBO"], 0)[0] for q_, sg in (("comprar", 1), ("vender", -1))}; print("límite 0.25 sin señal, todas las elegibles:", {k: (v["bruto_pb"], v["sh_bruto"], v["neto_22_23"], v["neto_24_26"]) for k, v in lados.items()})
T.extend(dict(bloque="V posterior", variante="límite a 0.25 sin señal", canasta=k, **v) for k, v in lados.items())
TV = pd.DataFrame(T); print(TV.drop(columns=["neto_par", "neto_impar"]).to_string()); TV.to_csv(AQUI / "TABLA3.csv", index=False)
V = tramo(0, 24); VV["00-24 COMBO"] = (S0["COMBO"], V, ACT["COMBO"]); VV["00-24 FC84"] = (S0["FC84"], V, ACT["FC84"]); VV["00-24 OFI"] = (S0["OFI"], V, ACT["OFI"]); VV["00-24 las tres"] = (X, V, todos); VV["límite 0.25 COMBO"] = (S0["COMBO"], LV, ACT["COMBO"]); VV["límite 0.25 OFI"] = (S0["OFI"], LV, ACT["OFI"]); W2 = np.zeros((ND, N)); W2[:, jj] = S0["COMBO"][:, jj]; VV["BTC y ETH COMBO"] = (W2, V, ACT["COMBO"]); cu = []
for n, (W, Z, a) in VV.items():
    b_, t_, *_ = (x[a] for x in cuenta(W, Z)); e = b_.sum() / t_.sum() * 1e4; cu.append(dict(regla=n, equilibrio_pb=round(e, 1), **{f"sh_{c}pb": round(sh(b_ - t_ * c / 1e4), 2) for c in (4, 8, 12, 16, 20, 30)}))
CU = pd.DataFrame(cu); print(CU.to_string()); CU.to_csv(AQUI / "COSTOS.csv", index=False)
# la misma canasta «las tres», mantenida como swing en esos días
w = pd.DataFrame(X, DD); prev = w.shift(1).fillna(0.); rot = (w - prev).abs(); c4 = C[:, 23] / pd.DataFrame(C[:, 23]).shift(1).to_numpy() - 1; g3 = (X * (np.nan_to_num(c4) - FUN)).sum(1); sw = (g3 - (rot.to_numpy() * COSTO / 2).sum(1))[todos]; print("las tres como swing: bruto/día pb", round(g3[todos].mean() * 1e4, 1), "neto", round(sw.mean() * 1e4, 1), "Sharpe", round(sh(sw), 2), "rotación/exposición", round(rot.to_numpy()[todos].sum() / np.abs(X[todos]).sum(), 2))
for k, P in PD.items(): x = (np.repeat(P, 4, 1) * np.nan_to_num(np.concatenate([np.full((1, N), np.nan), C.reshape(-1, N)[1:] / C.reshape(-1, N)[:-1] - 1]).reshape(ND, 24, N))).sum((1, 2)); print("bruto como swing en los días de «las tres»:", k, round(sh(x[todos]), 2))
# corrección por lo mirado
A = pd.concat([pd.read_csv(AQUI / f) for f in ("TABLA1.csv", "TABLA2.csv", "TABLA3.csv")]); p = np.r_[[.5 * erfc(x / 2 ** .5) for x in A.t.fillna(0)], [.5 * erfc(x / 2 ** .5) for x in TF.t_dif]]; od = np.argsort(p); qv = np.minimum.accumulate((p[od] * len(p) / np.arange(1, len(p) + 1))[::-1])[::-1]; print("filas miradas", len(p), "p mínima", p.min().round(4), "q mínima", qv.min().round(3), "Bonferroni", min(1, p.min() * len(p)).round(2))
