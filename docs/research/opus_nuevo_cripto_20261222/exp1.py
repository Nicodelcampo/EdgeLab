"""BTC/ETH: hora del día, máximos/mínimos de N días, zona de ruido, cierre de NY, fin de semana y cascadas."""
from base import *
R = []; S2 = ("BTCUSDT", "ETHUSDT")
def corre(fam, v, sel, hold, lado=1, control=None, salida=None):
    L = []
    for s in S2:
        i = np.flatnonzero(sel[s] if isinstance(sel, dict) else sel); l = lado[s][i] if isinstance(lado, dict) else lado; i2 = i + 1; j = i2 + hold if salida is None else salida(i2); L.append(oper(i2, j, l, s))
    o = sin_solape(pd.concat(L)); c = {}
    if control is not None:
        k = np.flatnonzero(control); c["ctrl_pb"] = round(float(np.mean([oper(k + 1, (k + 1 + hold) if salida is None else salida(k + 1), 1, s).bruto.mean() for s in S2])) * 1e4, 1)
    R.append(dict(fam=fam, v=v, **medir(o, extra=c))); return o
fin = lambda m: MN == (m - 15) % 1440            # la señal cierra en el minuto m de NY
# T1 hora del día (NY)
for h in range(0, 24, 2):
    for nom, d in (("todos", DN >= 0), ("habil", DN < 5), ("finde", DN >= 5)): corre("hora", f"NY{h:02d}+2h {nom}", fin(h * 60) & d, 8)
# T2 extremos de N días
for nom, base in (("00utc", MU == 1425), ("17ny", fin(1020))):
    for N in (5, 10, 20):
        hi, lo = {}, {}
        for s in S2:
            c = pd.Series(X[s]["C"][base]); hi[s] = np.zeros(len(G), bool); lo[s] = hi[s].copy(); hi[s][base] = (c >= c.rolling(N).max()).to_numpy(); lo[s][base] = (c <= c.rolling(N).min()).to_numpy()
        for H in (32, 96):
            corre("extremo", f"{nom} max{N} largo {H//4}h", hi, H, 1, base); corre("extremo", f"{nom} min{N} largo {H//4}h", lo, H, 1, base)
# T3 zona de ruido
def ruido(ancla, k, lado, paso=2, desde=4):
    L = []
    for s in S2:
        C, O = X[s]["C"], X[s]["O"]; a = np.flatnonzero(MU == 0) if ancla == "utc" else np.flatnonzero((MN == 570)); n = 96 if ancla == "utc" else 30   # NY: 9:30→17:00
        ii = a[:, None] + np.arange(n); ii = np.minimum(ii, len(G) - 1); M = C[ii] / O[a][:, None] - 1; V = pd.DataFrame(np.abs(M)).rolling(14, min_periods=14).mean().shift(1).to_numpy()
        z = lado * M > k * V; z[:, :desde] = False; z[:, np.arange(n) % paso != paso - 1] = False; z[:, n - 5:] = False; hay = z.any(1); i = a[hay] + z.argmax(1)[hay] + 1
        L.append(oper(i, a[hay] + n, lado, s))
    return pd.concat(L)
for an in ("utc", "ny"):
    for k in (1, 1.5, 2):
        for l in (1, -1): R.append(dict(fam="ruido", v=f"{an} k{k} {'largo' if l > 0 else 'corto'}", **medir(ruido(an, k, l))))
# T4 cierre de NY (fijación de los ETF)
for k in (.5, 1.):
    for nom, sm, n, H in (("15a16", 900, 22, 4), ("16a24", 960, 26, 32), ("16a9:30", 960, 26, 70)):
        sel, ld = {}, {}
        for s in S2:
            r = X[s]["C"] / lag(X[s]["O"], n - 1) - 1; b = fin(sm) & (DN < 5); w = pd.Series(r[b]); sg = w.rolling(20, min_periods=15).std().shift(1); q = np.zeros(len(G), bool); q[b] = (w.abs() > k * sg).to_numpy(); sel[s] = q; ld[s] = np.sign(r)
        corre("cierre_ny", f"{nom} k{k} sigue", sel, H, ld)
# T5 fin de semana
for k in (0., .5, 1.):
    for nom, H in (("lun9:30", 62), ("lun16", 88), ("8h", 32)):
        sel, ld = {}, {}
        for s in S2:
            r = X[s]["C"] / lag(X[s]["O"], 49 * 4 - 1) - 1; b = fin(1080) & (DN == 6); w = pd.Series(r[b]); sg = w.rolling(12, min_periods=6).std().shift(1); q = np.zeros(len(G), bool); q[b] = (w.abs() > k * sg).to_numpy(); sel[s] = q; ld[s] = np.sign(r)
        corre("finde", f"dom18 a {nom} k{k} sigue", sel, H, ld)
# T6 cascadas
for w in (4, 16):
    for k in (3, 4, 5):
        for l, nm in ((1, "caida"), (-1, "suba")):
            sel = {}
            for s in S2:
                r = pd.Series(X[s]["C"] / lag(X[s]["O"], w - 1) - 1); sg = r.rolling(96 * 14, min_periods=96 * 10).std().shift(w); sel[s] = (-l * r > k * sg).to_numpy()
            for H in (16, 48, 96): corre("cascada", f"{nm} {w//4}h k{k} contra {H//4}h", sel, H, l)
d = guarda("EXP1.json", R)
if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_rows", 400); print(len(d)); print(d.drop(columns=["ctrl_pb"]).to_string())
