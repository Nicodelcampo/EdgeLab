"""Gas: panel de 5 minutos y versión desde el minuto crudo, rango viejo y por tramo. Uso: S=<temporal> python gas.py"""
from comun import *
import pickle
sys.path.insert(0, str(R / "intradia_nuevas_otras_clases_20261224")); import base as G; from edgelab import costos; from edgelab.sdk.datos import raiz_datos
T = []; z = G.Panel(TMP / "intB", "NG"); q = np.load(TMP / "remedir/NG.npz"); assert (q["fe"] == z.f).all(); viejo = z.atr.copy(); assert np.allclose(viejo, pd.Series(q["tr"]).rolling(20, min_periods=15).mean().shift(1), equal_nan=True)
g_ = tramo(z.f); assert (np.diff(g_) == np.diff(q["bid"])).all(); hoy = z.ccrudo[-1]; EXTRA = (1.75 + 1.06 - 2 * 1.067) / 2 * .001      # spread medido 18:30 y 14:25 NY contra el canónico, en puntos
de = lambda x, seg, n=60, mn=30: x / (pd.Series(x).groupby(g_ if seg else np.zeros(len(x))).transform(lambda y: y.rolling(n, min_periods=mn).std().shift(1))).to_numpy()


def panel(u, seg):
    z.atr = u; y = z.prev(de(z.mv("14:30", "16:55"), seg)); s = np.where(np.abs(y) > .8, np.sign(y), 0.); d = z.mide(s, "18:30", "14:25"); i = np.searchsorted(z.f, d.f); e = z.o[i, G.k("18:30")]; sa = z.crudo[i, G.k("14:25") - 1]; l = d.lado.to_numpy(); w = slice(G.k("18:30"), G.k("14:25"))
    mae = np.nanmin(np.where(l[:, None] > 0, z.l[i, w] - e[:, None], e[:, None] - z.h[i, w]), 1); es = e / hoy; pts = l * (sa - e); c = costos.friccion_rt_usd("NG")
    return pd.DataFrame(dict(sym="NG", f=d.f.to_numpy(), lado=l, g=d.g.to_numpy(), c=(d.g - d.R).to_numpy(), extra=EXTRA / u[i], esc=es, bruto_usd=pts / es * 1e4, neto_usd=pts / es * 1e4 - c - EXTRA * 1e4, minimo_usd=np.minimum(mae, np.minimum(pts, 0)) / es * 1e4 - c - EXTRA * 1e4)), z.f[np.isfinite(y) & np.isfinite(u)]


N = media(q["tr"], g_); N10 = media(q["tr"], g_, minimo=10); v, _ = panel(viejo, False); n, dias = panel(N, False); n10, _ = panel(N10, False); ns, _ = panel(N, True); mm = G.meses_de([z]); print("control publicado 753 / 0,104 / 0,075 / 2,98:", G.resumen(v.assign(s="NG", R=v.g - v.c, pb=0.), sorted({int(x) // 100 for x in z.f[np.isfinite(viejo)]})))
for a, d in (("VIEJO", v), ("VIEJO MISMOS DIAS", v[v.f.isin(dias)]), ("NUEVO", n), ("NUEVO min 10", n10), ("NUEVO y desvios por tramo", ns), ("NUEVO con spread medido por hora", n.assign(c=n.c + n.extra))): T.append(fila("GAS panel", a, d))
pickle.dump(n, open(TMP / "remedir/gas.pkl", "wb"))
# --- minuto crudo: misma cuenta que verificar_gas.py, con F[i-20:i] viejo o sólo del tramo
M = pd.read_parquet(raiz_datos() / "m1nt8/NG_M1_nonadj_utc.parquet"); t_ = pd.DatetimeIndex(M.pop("datetime") if "datetime" in M else M.index).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); f = (t_ + pd.Timedelta(hours=6)).strftime("%Y%m%d").astype(int).to_numpy(); b = {int(x): a5_bloque(int(x)) == "DESC" for x in np.unique(f)}; ok = np.array([b[int(x)] for x in f]); M = M[ok]; M.index = t_[ok]; M["f"] = f[ok]
g = dict(list(M.groupby("f"))); F = np.array(sorted(g)); g2 = tramo(F); rg = np.array([g[d].high.max() - g[d].low.min() for d in F])
def antes(x, h): y = x[x.index < pd.Timestamp(str(x.f.iloc[0]) + " " + h)]; return y.close.iloc[-1] if len(y) else np.nan
mov = np.array([antes(g[d], "16:55") - antes(g[d], "14:30") for d in F]); C = {}
for i, d in enumerate(F):
    if i < 61: continue
    x = g[d]; w = x[(x.index >= pd.Timestamp(str(d)) - pd.Timedelta(hours=5, minutes=30)) & (x.index < pd.Timestamp(str(d) + " 14:25"))]
    if len(w) >= 30: C[i] = (w.open.iloc[0], w.close.iloc[-1], abs(x.open.iloc[0] - g[F[i - 1]].close.iloc[-1]))


def crudo(modo):
    G0 = np.zeros(len(F), int) if modo == "viejo" else g2; mn = 15 if modo == "nuevo15" else 20; u = media(rg, G0, minimo=mn); r = mov / u; L = []; vive = []
    if modo == "viejo": r = np.array([mov[j] / np.mean(rg[max(0, j - 20):j]) if j > 0 else np.nan for j in range(len(F))])
    for i, (e, s, salto) in C.items():
        if (pd.Timestamp(str(F[i])) - pd.Timestamp(str(F[i - 1]))).days > 4 or not np.isfinite(u[i]) or not np.isfinite(u[i - 1]) or salto / u[i] > 1 or not np.isfinite(mov[i - 1]): continue
        sd = np.nanstd([r[j] for j in range(i - 61, i - 1) if j > 20]); vive.append(F[i])
        if abs(mov[i - 1] / u[i - 1] / sd) > .8: l = np.sign(mov[i - 1]) or 1; L.append((F[i], l, l * (s - e) / u[i], costos.friccion_rt_puntos("NG") / u[i], e / hoy))
    return pd.DataFrame(L, columns="f lado g c esc".split()), vive


v, _ = crudo("viejo"); n, dias = crudo("nuevo"); n15, _ = crudo("nuevo15")
for a, d in (("VIEJO", v), ("VIEJO MISMOS DIAS", v[v.f.isin(dias)]), ("NUEVO", n), ("NUEVO min 15", n15)): T.append(fila("GAS minuto crudo", a, d))
T = pd.DataFrame(T); T.to_csv(AQUI / "T_GAS.csv", index=False); pd.set_option("display.width", 300); pd.set_option("display.max_columns", 40); print(T.to_string(index=False))
