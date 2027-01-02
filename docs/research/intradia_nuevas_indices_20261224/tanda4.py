"""Tanda 4: acuerdo entre indices, control dentro de los dias de miedo, y p corregido por TODO lo mirado (misma fecha corrida para todas las variantes, maximo |z|)."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from tanda3 import *
import tanda2
f0 = Ps[0].fe; W = {}
def comun(a="15:30", b="15:50"):
    d = pd.concat([pd.Series(mov(p, a, b), index=p.fe) for p in Ps[:4]], axis=1); return d
U = comun(); med = U.mean(axis=1); nac = lambda u, k: ((U > u).sum(axis=1) >= k).astype(int) - ((U < -u).sum(axis=1) >= k).astype(int)
A = []
def add(n, s, sy=("NQ",), **k): W[n] = s; A.append(fila(n, lambda p: s.reindex(p.fe).to_numpy(float), syms=sy, **k))
for u in (.06, .08, .1, .12, .15, .2): add(f"media de 4 >{u} NQ", -pd.Series(sg(med.to_numpy(), u), index=med.index)); 
for u in (.08, .1, .12, .15): add(f"media de 4 >{u} canasta", -pd.Series(sg(med.to_numpy(), u), index=med.index), SYMS[:4])
for u, k in ((.1, 2), (.1, 3), (.15, 2), (.15, 3)): add(f"{k} de 4 con >{u} NQ", -nac(u, k))
fear = pd.Series(mied(Ps[0]), index=f0).reindex(med.index, fill_value=False).astype(bool); s = -pd.Series(sg(med.to_numpy(), .1), index=med.index)
add("media>0,1 con miedo NQ", s.where(fear, 0)); add("media>0,1 sin miedo NQ", s.where(~fear, 0)); add("CONTROL: largo todo dia de miedo NQ", fear.astype(int)); add("CONTROL: largo miedo sin caida 15:30-50 NQ", (fear & (med > -.1)).astype(int)); add("largo miedo con caida 15:30-50 NQ", (fear & (med < -.1)).astype(int)); add("corto con suba y miedo NQ", -1 * (fear & (med > .1)).astype(int))
A = pd.DataFrame(A); A.to_csv(Path(__file__).parent / "TANDA4.csv", index=False); print(A.to_string(index=False))
# --- maximo sobre todo lo mirado
def ret(p, t0, t1):
    a, b = p.px(t0), p.px(t1); ok = np.isfinite(a) & np.isfinite(b) & np.isfinite(p.atr) & (p.atr > 0) & p.entera & ~p.emp; return np.where(ok, (b - a) / p.atr, np.nan)
RC = {}
def rr(p, t0, t1): return RC.setdefault((p.sym, t0, t1), ret(p, t0, t1))
L = []
VV = [tanda1.ideas(p) + tanda2.ideas2(p) + [(f"m {a}-{b} {u}", -sg(mov(p, a, b), u), "09:31", "15:55") for a in ("15:15", "15:20", "15:25", "15:30", "15:35", "15:40") for b in ("15:45", "15:50", "15:55", "16:00") for u in (.1, .15, .2)]
      + [(n, v.reindex(p.fe).to_numpy(float), "09:31", "15:55") for n, v in W.items()] for p in Ps[:4]]
rng = np.random.default_rng(7); ks = np.unique(rng.integers(5, 1290, 500)); nv = len(VV[0]); Zs = np.zeros((len(ks) + 1, nv * 2))
for i in range(nv):
    for g, (ps, vs) in enumerate(((Ps[:1], VV[:1]), (Ps[:4], VV))):
        num = np.zeros(len(ks) + 1); den = num.copy()
        for p, v in zip(ps, vs):
            y = rr(p, v[i][2], v[i][3]); l = np.nan_to_num(v[i][1].astype(float))
            for q, k in enumerate(np.r_[0, ks]): w = np.roll(l, k); m = (w != 0) & np.isfinite(y); num[q] += (w[m] * y[m]).sum(); den[q] += m.sum()
        x = num / np.maximum(den, 1); Zs[:, 2 * i + g] = (x - x[1:].mean()) / x[1:].std()
mx = np.abs(Zs[1:]).max(1); print("variantes", nv, "x2 canastas; corridas", len(ks), "max |z| azar: mediana", np.median(mx).round(2), "p95", np.quantile(mx, .95).round(2))
o = np.argsort(-np.abs(Zs[0]))[:40]
for j in o: print(VV[0][j // 2][0], VV[0][j // 2][2:], ["NQ", "c4"][j % 2], "z", Zs[0, j].round(2), "p corr", round((1 + (mx >= abs(Zs[0, j])).sum()) / (len(mx) + 1), 3))
