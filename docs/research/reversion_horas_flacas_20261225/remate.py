"""Remate de N2 (todos los años; ya abierta la prueba), mecanismo en pares y prueba OANDA de N1. Escribe T5, T6, T7 y la serie."""
from base import *
from prueba import general, n2, extra
from mecanismo_f import reg
I4 = CLASE["indices"]; F = []; pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
def pone(n, d): F.append(fila(d, corte=n) | extra(d))
B = pd.concat([n2(panel(s)) for s in I4]); B.to_pickle(TMP / "n2.pkl"); pone("N2 todos", B); an = B.ses // 10000
print("salida mediana", B.ms.quantile([.05, .5, .95]).tolist(), "entrada", B.me.quantile([.05, .5, .95]).tolist())
for n, k in {"compras": B.lado > 0, "ventas": B.lado < 0, "2006-2012": an < 2013, "2013-2018": (an > 2012) & (an < 2019), "2019-2026": an > 2018, "2019+ compras": (an > 2018) & (B.lado > 0), "2019+ ventas": (an > 2018) & (B.lado < 0), "dos o mas indices": B.groupby("ses").sym.transform("size") > 1, "domingo": B.dow == 0, "poco acompanado <1,6": B.vol < 1.6, "muy acompanado >4": B.vol > 4}.items(): pone("N2 " + n, B[k])
V = {"R 22:00": dict(R=-120), "R 22:30": dict(R=-90), "R 23:30": dict(R=-30), "R 00:00": dict(R=0, T=120), "T 90": dict(T=90), "T 210": dict(T=210), "K 0,15": dict(K=.15), "K 0,25": dict(K=.25), "K 0,3": dict(K=.3), "sale 03:30": dict(sal=210), "sale 05:00": dict(sal=300), "sale 07:00": dict(sal=420), "sale 08:25": dict(sal=505), "sale 09:25": dict(sal=565), "sale 10:30": dict(sal=630), "5 min tarde": dict(atraso=5), "15 min tarde": dict(atraso=15), "placebo R 09:35": dict(R=575, sal=905), "placebo R 03:30": dict(R=210), "placebo R 05:00": dict(R=300), "placebo R 18:05": dict(R=-355), "placebo R 20:00": dict(R=-240)}
for n, k in V.items(): pone("vecina " + n, pd.concat([n2(panel(s), **k) for s in I4]))
T = pd.DataFrame(F); T.to_csv(AQUI / "T5_REMATE_N2.csv", index=False); print(T.to_string(index=False))
# mejor de 370 filas en impares ya informada en elegir.py. Mismo día al azar: salida y horas de N2 en días sin golpe, con lado al azar
rng = np.random.default_rng(3); d = dia(B.g, B.ses); s = [tt(d * rng.choice([-1, 1], len(d)))[0] for _ in range(5000)]; print("lado al azar: p bruto", np.mean(np.array(s) >= d.mean()))
# mecanismo en pares
L = []
for s in FUT:
    p = panel(s)
    for R in range(-330, 841, 30):
        for K in (.2, .5): x = golpe(p, R, 90, K, min(R + 180, 995)); L.append(x[(x.ses // 10000) % 2 == 0].assign(K=K))
D = pd.concat(L); D = D[D.flaca > 0]; D["lf"], D["lv"], D["clase"] = np.log(D.flaca), np.log(D.vol.clip(.05, 20)), D.sym.map(DE); D["qf"] = pd.cut(D.flaca, [0, .15, .4, 1, 2, 99], labels=["<0,15", "0,15-0,4", "0,4-1", "1-2", ">2"]); D["qv"] = pd.cut(D.vol, [-1, .8, 1.6, 1e9], labels=["poco", "normal", "mucho"]); M = []
for K in (.2, .5):
    for n, k in (("todos", D.clase != ""), ("sin metales", D.clase != "metales")): x = D[(D.K == K) & k]; M.append(dict(K=K, corte=n, ops=len(x), pend_flaca=reg(x, "lf")[0], t_flaca=reg(x, "lf")[1], pend_acomp=reg(x, "lv")[0], t_acomp=reg(x, "lv")[1]) | {q: dia(y.g, y.ses).mean() for q, y in x.groupby("qf")} | {q: dia(y.g, y.ses).mean() for q, y in x.groupby("qv")})
M = pd.DataFrame(M).round(4); M.to_csv(AQUI / "T6_MECANISMO_PARES.csv", index=False); print(M.to_string(index=False))
