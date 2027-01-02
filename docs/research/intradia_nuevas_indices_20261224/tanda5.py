"""Tanda 5: azar por cambio de signo diario (respeta dias violentos) sobre las 184 variantes, solape con IBS y PANICO, y resultado por anio."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from tanda4 import *
fe = np.unique(np.concatenate([p.fe for p in Ps[:4]])); pos = [np.searchsorted(fe, p.fe) for p in Ps[:4]]
D = []; nom = []
for i in range(nv):
    for g in (1, 4):
        s = np.zeros(len(fe)); c = s.copy()
        for p, v, q in zip(Ps[:g], VV[:g], pos):
            y = rr(p, v[i][2], v[i][3]); l = np.nan_to_num(v[i][1].astype(float)); m = (l != 0) & np.isfinite(y); s[q[m]] += l[m] * y[m]; c[q[m]] += 1
        D.append(s); nom.append((VV[0][i][0], g, int((c > 0).sum())))       # suma por dia: pesa mas el dia en que varios indices coinciden
D = np.array(D); t = lambda M: M.sum(1) / np.sqrt((M ** 2).sum(1)); T0 = t(D); rng = np.random.default_rng(3); mx = np.array([np.abs(t(D * rng.choice([-1., 1.], len(fe)))).max() for _ in range(2000)])
print("max |t| azar p50, p95:", np.quantile(mx, [.5, .95]).round(2))
for j in np.argsort(-np.abs(T0))[:22]: print(nom[j], "t bruto", T0[j].round(2), "p corr", ((mx >= abs(T0[j])).mean()).round(4))
for n in ("A ayer 15:30-15:50 devuelve >0.15", "B 3er viernes corto 11:00", "C vie VIX>20 largo 14:00"):
    for j, x in enumerate(nom):
        if x[0] == n: print(x, "t bruto", T0[j].round(2), "p corr", ((mx >= abs(T0[j])).mean()).round(4))
def dia(f, t0="09:31", sy=("NQ",)): return pd.concat([ops(p, f(p), t0, "15:55") for p in Ps if p.sym in sy]).groupby("f").neto.sum()
B, B4 = dia(base), dia(base, sy=SYMS[:4]); I = dia(lambda p: ev(ibs(p) < .1, 1)); I18 = dia(lambda p: ev(ibs(p) < .1, 1), "18:05"); K = dia(lambda p: ev((ibs(p) < .3) & mied(p) & (rd(p) < 0), 1), "18:05")
Z = pd.concat(dict(u20_NQ=B, u20_c4=B4, ibs10=I, ibs10_18=I18, panico_aprox_18=K), axis=1).fillna(0); print(Z.groupby(Z.index // 100).sum().corr().round(2).to_string())
for nm, q in (("IBS<0,1", I), ("panico aprox", K)): b = B[~B.index.isin(q.index)]; print("NQ sin dias de", nm, len(b), b.mean().round(4), "t", (b.mean() / b.std() * len(b) ** .5).round(2))
print(pd.concat(dict(n=B.groupby(B.index // 10000).size(), NQ=B.groupby(B.index // 10000).sum().round(2), c4=B4.groupby(B4.index // 10000).sum().round(2)), axis=1).T.to_string())
X = ops(Ps[0], base(Ps[0]), "09:31", "15:55"); x = X.neto.sort_values(); print("NQ sin 5 y 10 mejores ops", x[:-5].mean().round(4), x[:-10].mean().round(4), "acierto", (x > 0).mean().round(3))
for k in (2, 3, 4): r = fila(f"movimiento de hace {k} dias", lambda p: -sg(p.prev((p.sig("15:50") - p.px("15:30")) / p.atr, k), .15), syms=("NQ",)); print(r)
