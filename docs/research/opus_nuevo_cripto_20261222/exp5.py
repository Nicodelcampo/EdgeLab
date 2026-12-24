"""Ruptura NY: réplica en 13 altcoins a 15 min (2024-01→2025-11), condición y liderazgo del NQ, y continuación tras dato macro."""
from ruptura import *
from panel import D, dd
from edgelab.sdk.senales import cargar
R = []; Y = {}
def add(f, v, o, n, dias=DIAS, **e): R.append(dict(fam=f, v=v, **medir(o, n, dias, e)))
for f in sorted((D / "crypto_binance_15m_calib").glob("*.parquet")):
    s = f.name.split("_")[0]
    if s in ("BTCUSDT", "ETHUSDT"): continue
    x = pd.read_parquet(f, columns=["open", "high", "low", "close"]); x = x[x.index.normalize().isin(dd)].reindex(G); Y[s] = {k: x[c].to_numpy() for k, c in zip("OHLC", x.columns)}; X[s] = Y[s]
DA = DIAS[(DIAS >= "2024-01-01") & (DIAS <= "2025-11-27")]; al = lambda **kw: pd.concat([ruptura(Y[s], s, costo=20e-4, **kw) for s in Y])
for h in (0, 180, 360, 480, 570, 660, 780, 900, 1080, 1260):
    for l in (1, -1): add("alts15 ancla", f"{h//60:02d}:{h%60:02d} +7,5h k2 lado{l}", al(ancla=h, hasta=(h + 450) % 1440, lado=l), len(Y), DA)
for k in (1.5, 2.5, 3): add("alts15 k", f"09:30 k{k} largo", al(k=k), len(Y), DA)
for nm, h in (("16:30", 990), ("19:00", 1140)): add("alts15 salida", nm, al(hasta=h), len(Y), DA)
# NQ
M = cargar("NQ"); mi = (MN[(MN >= 570) & (MN <= 1005)] - 570) // 15; ses = pd.to_datetime(M.ses.astype(str), format="%Y%m%d"); O930 = M.primera(M.O, 570, 5); nc = np.array([M.primera(M.O, min(570 + 15 * (q + 1), 1012), 5) for q in range(30)]).T; rn = nc / O930[:, None] - 1; rn[M.empalme] = np.nan
vn = pd.DataFrame(np.abs(rn)).rolling(14, min_periods=14).mean().shift(1).to_numpy(); pos = {d: i for i, d in enumerate(ses)}
def nq(tipo):
    def f(ii, a, M_, V):
        j = np.array([pos.get(d, -1) for d in pd.DatetimeIndex(NY[a].tz_localize(None).normalize())]); z = np.where(j[:, None] >= 0, rn[j][:, :M_.shape[1]], np.nan); v = np.where(j[:, None] >= 0, vn[j][:, :M_.shape[1]], np.nan)
        return {"sube": z > 0, "baja": z < 0, "rompe": z > v, "norompe": z <= v}[tipo]
    return f
P = ("BTCUSDT", "ETHUSDT"); am = lambda t, **kw: pd.concat([ruptura(X[s], s, filtro=nq(t), **kw) for s in P])
for t in ("sube", "baja", "rompe", "norompe"): add("NQ condiciona", f"ruptura k2 largo y NQ {t}", am(t), 2)
for l in (1, -1):
    for k in (1, 1.5, 2):
        L = []
        for s in P:
            a = np.flatnonzero(MN == 570); j = np.array([pos.get(d, -1) for d in pd.DatetimeIndex(NY[a].tz_localize(None).normalize())]); z = (j[:, None] >= 0) & (l * rn[j] > k * vn[j]); q = (np.arange(30) + 1) * 15; z[:, (q < 60) | (q % 30 != 0) | (q > 330)] = False; h = z.any(1); L.append(oper(a[h] + z.argmax(1)[h] + 1, a[h] + 30, l, s))
        add("NQ lidera", f"NQ rompe k{k} lado{l}: BTC/ETH a 17:00", pd.concat(L), 2)
# macro
from edgelab import noticias
c = noticias.cargar(); print(c.evento.unique()); c["d"] = c.ts_utc.dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
def dias_de(pat): return set(c.d[c.evento.str.contains(pat, case=False)])
FD = pd.DatetimeIndex(NY.tz_localize(None).normalize())
for nm, pat, h in (("CPI", "CPI", 510), ("NFP", "NFP|EMPLOY", 510), ("FOMC", "FOMC", 840), ("CPI+NFP+PPI+GDP", "CPI|NFP|EMPLOY|PPI|GDP", 510)):
    dq = dias_de(pat); b = np.flatnonzero((MN == h) & FD.isin(dq))
    for esp in (2, 6):
        for sal in (960, 1200):
            L = [oper(b + esp, b + (sal - h) // 15, np.sign(px(s, b + esp) / px(s, b) - 1), s) for s in P]; add("macro", f"{nm}: sigue los primeros {esp*15} min hasta {sal//60}:00", pd.concat(L), 2)
d = guarda("EXP5.json", R); pd.set_option("display.width", 250, "display.max_rows", 400); print(len(d)); print(d.to_string())
