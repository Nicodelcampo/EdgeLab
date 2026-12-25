"""Bloques H, A, B, B2, B3 y E de LECTURA.md.  python medir1.py <carpeta_temporal>"""
from comun import *
F = []; pd.set_option("display.width", 330, "display.max_columns", 60, "display.max_rows", 200)
def add(b, v, k, W, V, act, B=300): r, s = mide(W, V, act, B); F.append(dict(bloque=b, variante=v, canasta=k, **r)); return s
# control: la canasta sin aplanar
pub = pd.read_csv(ROOT / "docs/research/cripto_tope_moneda_20261224/SERIES_DESC.csv.gz", index_col=0, parse_dates=True).sin_tope; fc = pd.read_csv(ROOT / "docs/research/opus_cripto_20261222/SERIE_FC84_DESC.csv", index_col=0, parse_dates=True).iloc[:, 0]; SW = {}
R1 = np.nan_to_num(C / O - 1); Hh = np.nan_to_num(np.concatenate([np.full((1, 1, N), np.nan), C.reshape(-1, N)[:-1][None]], 1).reshape(ND, 24, N)); RT = np.nan_to_num(np.where(Hh > 0, C / np.where(Hh > 0, Hh, 1) - 1, 0))
perf = []
for k, P in PD.items():
    a = ACT[k]; w = np.repeat(P, 4, 1); bh = (w * RT).sum(2); g = bh.sum(1) - (P.mean(1) * FUN).sum(1); q = P.reshape(-1, N); dq = np.abs(np.diff(q, axis=0, prepend=np.zeros((1, N)))); rot = dq.reshape(ND, 6, N).sum((1, 2)); cs = (dq * COSTO / 2).reshape(ND, 6, N).sum((1, 2)); s = pd.Series((g - cs)[a], DD[a]); SW[k] = dict(bruto_dia_pb=g[a].mean() * 1e4, neto_dia_pb=s.mean() * 1e4, sh_bruto=sh(g[a]), sh=sh(s), dias=int(a.sum()), expo=np.abs(P[a]).sum(2).mean(), rot_dia=rot[a].mean()); ref = pub if k == "COMBO" else fc if k == "FC84" else None
    if ref is not None: j = s.index.intersection(ref.index); SW[k]["corr_publicada"] = s[j].corr(ref[j])
    e = np.abs(w).sum(2)
    for h in range(24): x = bh[a, h]; y = DD[a].year; perf.append(dict(canasta=k, hora=h, pb=x.sum() / e[a, h].sum() * 1e4, t=sh(x, len(x)), pb_22_23=x[y <= 2023].sum() / e[a, h][y <= 2023].sum() * 1e4, pb_24_26=x[y >= 2024].sum() / e[a, h][y >= 2024].sum() * 1e4))
print(pd.DataFrame(SW).T.round(3).to_string()); pf = pd.DataFrame(perf); pf.round(2).to_csv(AQUI / "PERFIL_HORA.csv", index=False); print(pf.pivot(index="hora", columns="canasta", values=["pb", "t", "pb_22_23", "pb_24_26"]).round(1).to_string())
for k in PD: x = pf[pf.canasta == k]; print(k, "correlación del perfil 22-23 contra 24-26:", round(x.pb_22_23.corr(x.pb_24_26), 2))
ini = lambda P, a: P[np.arange(ND), np.broadcast_to(a, ND) // 4]
TR = {"00-24": (0, 24), "00-08": (0, 8), "08-16": (8, 16), "16-24": (16, 24), "00-12": (0, 12), "12-24": (12, 24), "NY 08-17": (8 + OFF, 17 + OFF), "NY 10-17": (10 + OFF, 17 + OFF)}; VT = {n: tramo(*ab) for n, ab in TR.items()}; SER = {}
for k, P in PD.items():
    for n, ab in TR.items(): SER[f"{k} {n}"] = add("A tramo", n, k, ini(P, ab[0]), VT[n], ACT[k])
def top(W, n, crit=None):
    c = np.abs(W) if crit is None else crit; X = np.zeros_like(W)
    for l in (1, -1):
        z = np.where(l * W > 0, c, -np.inf); o = np.argsort(-z, 1)[:, :n]; np.put_along_axis(X, o, np.where(np.isfinite(np.take_along_axis(z, o, 1)), np.take_along_axis(W, o, 1), 0), 1)
    return X
for k, P in PD.items():
    W = P[:, 0]; V = VT["00-24"]; a = ACT[k]; add("B pocas", "3 por lado, mayor peso", k, top(W, 3), V, a); add("B pocas", "1 por lado, mayor peso", k, top(W, 1), V, a)
    r = pd.DataFrame(np.where(W != 0, LIQ, np.nan)).rank(axis=1, ascending=False).to_numpy(); add("B pocas", "10 más líquidas", k, np.where(r <= 10, W, 0), V, a); X = np.zeros_like(W); jj = [COL.index("BTCUSDT"), COL.index("ETHUSDT")]; X[:, jj] = W[:, jj]; add("B pocas", "sólo BTC y ETH", k, X, V, a, 0)
    W1 = np.vstack([np.zeros((1, N)), W[:-1]]); inc = np.sign(W) * (W - W1); act2 = a & np.r_[False, a[:-1]]; add("B pocas", "3 por lado, mayor aumento", k, top(np.where(inc > .002, W, 0), 3, inc), V, act2)
    vm = np.nansum(np.abs(W) * np.nan_to_num(SD), 1) / np.maximum(np.abs(W).sum(1), 1e-9); vm = np.where(a, vm, np.nan); med = pd.Series(vm).rolling(365, min_periods=40).median().shift(1).to_numpy(); add("B2 volátil", "días sobre la mediana", k, W * (vm > med)[:, None], V, a)
a3 = ACT["COMBO"] & ACT["FC84"] & ACT["OFI"]
for n, h in (("00-24", 0), ("12-24", 3)): W = [P[:, h] for P in PD.values()]; g = (np.sign(W[0]) == np.sign(W[1])) & (np.sign(W[1]) == np.sign(W[2])); SER[f"3 {n}"] = add("B3 coinciden", n, "las tres", np.where(g, sum(W) / 3, 0), VT[n], a3)
for ks in (1., 2.):          # stop por moneda sobre velas de 1 hora: se ejecuta en el stop, o en el open si abrió pasado
    b = O[:, 0]; Z = {}
    for l, q in ((1, "L"), (-1, "S")):
        lim = b * (1 - l * ks * SD); ex = np.where(np.isfinite(C[:, 23]), C[:, 23], np.nan); hx = np.full(b.shape, 24)
        for h in range(23, -1, -1): toca = (LO[:, h] <= lim) if l > 0 else (HI[:, h] >= lim); px = np.minimum(O[:, h], lim) if l > 0 else np.maximum(O[:, h], lim); ex = np.where(toca, px, ex); hx = np.where(toca, h + 1, hx)
        f = (((hx > 8) * 1. + (hx > 16)) / 3) * FUN; r = l * (ex / b - 1) - l * f; ok = np.isfinite(r); Z[q] = np.where(ok, r, 0.); Z["O" + q] = ok * 1.; Z["F" + q] = np.where(ok, -l * f, 0.)
    for k, P in PD.items(): add("E stop", f"00-24, stop {ks:.0f} desvío(s)", k, P[:, 0], Z, ACT[k])
T = pd.DataFrame(F); print(T.drop(columns=["neto_par", "neto_impar"]).to_string()); T.to_csv(AQUI / "TABLA1.csv", index=False); pd.DataFrame(SW).T.round(3).to_csv(AQUI / "SWING.csv")
