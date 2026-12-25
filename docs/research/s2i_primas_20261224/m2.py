"""I4 pre-FOMC, I5 temporada internacional, I6 último día hábil en bonos."""
from base import *
from edgelab.calendario_fomc import anuncios
from edgelab import noticias
import warnings; warnings.simplefilter("ignore", RuntimeWarning)
rng = np.random.default_rng(5); SAL = []; A = anuncios()
vx = pd.read_parquet(ROOT / "data/m1nt8/cboe_volatility_daily.parquet", columns=["vix_close"]).vix_close.dropna(); vx.index = pd.to_datetime(vx.index).tz_localize(None).normalize(); vx = vx[vx.index < "2026-10-01"]; vx = vx[desc(vx.index.strftime("%Y%m%d"))]
sube = (vx / vx.rolling(10, min_periods=6).mean() - 1)
def vispera(p, x): t = p.dt.to_numpy(); k = np.searchsorted(x.index.to_numpy(), t, "left") - 1; ok = k >= 0; k = np.maximum(k, 0); return np.where(ok & ((t - x.index.to_numpy()[k]) / np.timedelta64(1, "D") <= 4), x.to_numpy(float)[k], np.nan)
def mide(id_, W, meses, val=None, desde=0, reps=1000, **k):
    """W: {mercado: [(señal bool por sesión, lado, t0, t1), ...]}. Placebo: misma cantidad de fechas al azar entre las válidas del mismo mercado, iguales para todos los mercados."""
    X = pd.concat([M[s].ops(np.where(a, l, 0), t0, t1, **k).assign(pata=i) for s, Z in W.items() for i, (a, l, t0, t1) in enumerate(Z)]); X = X[X.f >= desde]
    r = dict(id=id_, **res(X, meses[meses >= desde // 100]))
    if len(X) >= 15:
        T = pd.concat([M[s].ops(np.full(M[s].n, l), t0, t1, **k).assign(pata=i).loc[lambda d: d.f.isin(M[s].fe[val[s]] if val else M[s].fe)] for s, Z in W.items() for i, (a, l, t0, t1) in enumerate(Z)]); T = T[T.f >= desde]
        D = T.groupby("f").neto.mean(); obs = X.groupby("f").neto.mean(); n = len(obs); pl = np.array([rng.choice(D.to_numpy(), min(n, len(D)), replace=False).mean() for _ in range(reps)]); r["placebo"] = round(pl.mean(), 4); r["p_plac"] = round((1 + (pl >= obs.mean()).sum()) / (reps + 1), 3)
    SAL.append(r); return X
# ---------- I4
M = {s: P(s) for s in ("ES", "NQ", "YM", "RTY")}; I = ("ES", "NQ", "YM"); mes = np.unique(M["ES"].mes)
n = noticias.cargar(); conf = set(n[n.evento.eq("FOMC_PRESS_CONFERENCE")].ts_utc.dt.tz_convert("America/New_York").dt.strftime("%Y%m%d").astype(int))
def fo(p, filtro="todos", tarde=False):
    d = np.isin(p.fe, [f for f, m in A.items() if m >= 835])
    if filtro in ("conf", "conf+miedo"): d &= np.isin(p.fe, list(conf))
    if filtro in ("miedo", "conf+miedo"): d &= vispera(p, sube) > 0
    return d
def ayer(p, d): e = np.zeros(p.n, bool); e[:-1] = d[1:] & p.contig[1:]; return e
for f in ("todos", "conf", "miedo", "conf+miedo"):
    mide(f"I4|noche 18:05-13:55|{f}", {s: [(fo(M[s], f), 1, "18:05", "13:55")] for s in I}, mes)
for f in ("todos", "conf"):
    mide(f"I4|víspera 09:30-15:55 + noche|{f}", {s: [(ayer(M[s], fo(M[s], f)), 1, "09:30", "15:55"), (fo(M[s], f), 1, "18:05", "13:55")] for s in I}, mes)
    mide(f"I4|víspera 14:00-16:30 + noche|{f}", {s: [(ayer(M[s], fo(M[s], f)), 1, "14:00", "16:30"), (fo(M[s], f), 1, "18:05", "13:55")] for s in I}, mes)
    mide(f"I4|pasa el anuncio 18:05-15:55|{f}", {s: [(fo(M[s], f), 1, "18:05", "15:55")] for s in I}, mes)
mide("I4|conferencia 14:30-15:30|conf", {s: [(fo(M[s], "conf"), 1, "14:30", "15:30")] for s in I}, mes); mide("I4|día 09:30-15:55|conf", {s: [(fo(M[s], "conf"), 1, "09:30", "15:55")] for s in I}, mes)
V2 = lambda s, d, **k: [(ayer(M[s], d), 1, "09:30", "15:55"), (d, 1, "18:05", "13:55")]
for st in (1.0, 1.5): mide(f"I4x|víspera + noche|stop {st}", {s: V2(s, fo(M[s])) for s in I}, mes, stop=st)
mide("I4x|víspera + noche|sólo RTY", {"RTY": V2("RTY", fo(M["RTY"]))}, np.unique(M["RTY"].mes)); mide("I4x|víspera sola 09:30-15:55", {s: V2(s, fo(M[s]))[:1] for s in I}, mes)
mide("I4x|noche con miedo contra noches con miedo sin Fed", {s: V2(s, fo(M[s], "miedo"))[1:] for s in I}, mes, {s: vispera(M[s], sube) > 0 for s in I}); mide("I4x|noche sin miedo", {s: V2(s, fo(M[s]) & (vispera(M[s], sube) <= 0))[1:] for s in I}, mes, {s: vispera(M[s], sube) <= 0 for s in I})
for st in (1.0, 1.5): mide(f"I4x|noche con miedo|stop {st}", {s: V2(s, fo(M[s], "miedo"))[1:] for s in I}, mes, {s: vispera(M[s], sube) > 0 for s in I}, stop=st)
# referencia swing 14:00 víspera a 13:55 en DESC
for f in ("todos", "conf"):
    g = pd.concat([pd.Series(np.where(fo(p, f)[1:] & p.contig[1:], (p.px("13:55")[1:] - p.px("14:00")[:-1]) / p.atr[1:], np.nan), p.fe[1:]) for p in (M[s] for s in I)], axis=1).mean(axis=1).dropna(); print(f"swing pre-FOMC {f}: n {len(g)} bruto {g.mean():+.4f} R t {g.mean() / g.std() * len(g) ** .5:.2f}")
# ---------- I5
M = {s: P(s) for s in CFD}; mes = np.unique(np.concatenate([M[s].mes for s in CFD])); DS = 20160101
def temp(p):
    lu = p.dt - pd.to_timedelta(p.dow, unit="D"); q = pd.to_datetime(dict(year=lu.year, month=(lu.month - 1) // 3 * 3 + 1, day=1)) - pd.Timedelta(days=1); d = (lu - pd.DatetimeIndex(q)).days.to_numpy(); return (d >= 10) & (d <= 45)
def cond(p, c):
    r = np.r_[np.nan, p.r1[:-1]]; r = np.where(p.contig, r, np.nan)
    if c == "todos": return np.ones(p.n, bool)
    if c == "ayer baja": return r < -.3
    if c == "5 días bajos":
        s5 = pd.Series(np.nan_to_num(p.r1)).rolling(5).sum().shift(1).to_numpy(); return s5 < -1
    return vispera(p, sube) > 0
LARGA = {s: ("02:05", "15:50") if s[:3] in ("DEU", "FRA") else ("20:05", "15:50") for s in CFD}; USA = {s: ("09:30", "15:55") for s in CFD if s != "AUSIDXAUD"}   # el tramo más largo que cotizó todos los años; Australia no cotiza bien de 15:30 a 16:00
for v, W in (("tramo largo", LARGA), ("eeuu", USA)):
    for c in ("todos", "ayer baja", "5 días bajos", "miedo"): mide(f"I5|{v}|{c}", {s: [(temp(M[s]) & cond(M[s], c), 1, *W[s])] for s in W}, mes, {s: cond(M[s], c) & ~temp(M[s]) for s in W}, DS)
    for k in (.25, .5): mide(f"I5|{v}|límite {k}", {s: [(temp(M[s]), 1, *W[s])] for s in W}, mes, {s: ~temp(M[s]) for s in W}, DS, lim=k, stop=1.5)
# mercado propio: Japón y Australia en su sesión de contado, juntos con DAX y CAC en la suya
for c in ("todos", "miedo"): mide(f"I5|contado local|{c}", {s: [(temp(M[s]) & cond(M[s], c), 1, *(("03:00", "11:30") if s[:3] in ("DEU", "FRA") else ("19:00", "02:00")))] for s in CFD}, mes, {s: cond(M[s], c) & ~temp(M[s]) for s in CFD}, DS)
g = pd.concat([pd.Series(np.where(temp(p), p.r1, np.nan), p.fe) for p in M.values()], axis=1).sort_index().loc[DS:].mean(axis=1).dropna(); print(f"swing temporada (16:00 a 16:00 por día): n {len(g)} bruto {g.mean():+.4f} R/día t {g.mean() / g.std() * len(g) ** .5:.2f}")
# ---------- I6
M = {s: P(s) for s in ("ZN", "ZB")}; mes = np.unique(M["ZN"].mes)
def ultimo(p):
    from pandas.tseries.holiday import USFederalHolidayCalendar
    B = pd.bdate_range("2005-12-01", "2026-10-30").difference(USFederalHolidayCalendar().holidays("2005-12-01", "2026-10-30")); u = pd.Series(B).groupby(B.year * 100 + B.month).max(); return p.dt.isin(pd.DatetimeIndex(u))
foto = lambda p, nueva: p.fe >= 20210114 if nueva else p.fe < 20210114
def dos(a0, a1, lado):   # hora de foto 15:00 antes de 2021 y 16:00 después
    return {s: [(ultimo(M[s]) & foto(M[s], False), lado, a0[0], a0[1]), (ultimo(M[s]) & foto(M[s], True), lado, a1[0], a1[1])] for s in M}
for nom, a0, a1, l in (("18:05 a foto", ("18:05", "15:00"), ("18:05", "16:00"), 1), ("08:20 a foto", ("08:20", "15:00"), ("08:20", "16:00"), 1), ("2 h antes de la foto", ("13:00", "15:00"), ("14:00", "16:00"), 1), ("1 h antes de la foto", ("14:00", "15:00"), ("15:00", "16:00"), 1),
                       ("hora cambiada: 2 h", ("14:00", "16:00"), ("13:00", "15:00"), 1), ("corto tras la foto", ("15:00", "16:30"), ("16:00", "16:30"), -1)): mide(f"I6|{nom}", dos(a0, a1, l), mes)
for x in (.25, .5): mide(f"I6|08:20 a foto, límite {x}", dos(("08:20", "15:00"), ("08:20", "16:00"), 1), mes, lim=x, stop=1.5)
if __name__ == "__main__":
    d = pd.DataFrame(SAL); d.to_csv(Path(__file__).parent / "I4_I6.csv", index=False); pd.set_option("display.width", 290, "display.max_columns", 40, "display.max_colwidth", 60); print(d.drop(columns=["dias"]).to_string())
