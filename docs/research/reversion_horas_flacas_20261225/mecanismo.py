"""¿Ordena el volumen? Superficie mercado x hora, sólo impares. Escribe T2_MECANISMO.csv y T3_FLACA_GENERAL.csv."""
from base import *
f = TMP / "sup_impar.parquet"
if not f.exists():
    L = []
    for s in FUT:
        p = panel(s)
        for R in range(-330, 841, 30):
            for K in (.2, .3, .5):
                for sal in (R + 180, "vuelve"):
                    if isinstance(sal, str) and K == .2: continue
                    d = golpe(p, R, 90, K, min(sal, 995) if not isinstance(sal, str) else sal); d = d[(d.ses // 10000) % 2 == 1]; L.append(d.assign(R=R, K=K, sal=str(sal) if isinstance(sal, str) else "3h")[["sym", "ses", "R", "K", "sal", "me", "ms", "g", "c", "sp", "vol", "flaca", "lado", "pts", "cpts"]])
    pd.concat(L).to_parquet(f)
D = pd.read_parquet(f); D = D[np.isfinite(D.flaca) & (D.flaca > 0)]; D["clase"] = D.sym.map(DE)
from mecanismo_f import reg
D["lf"] = np.log(D.flaca); D["lv"] = np.log(D.vol.clip(.05, 20)); D["rel"] = D.g + 0; F = []
D["qf"] = pd.cut(D.flaca, [0, .15, .4, 1, 2, 99], labels=["1 <0,15", "2 0,15-0,4", "3 0,4-1", "4 1-2", "5 >2"]); D["qv"] = pd.cut(D.vol, [-1, .8, 1.6, 1e9], labels=["poco <0,8", "normal", "mucho >1,6"])
for K in (.2, .3, .5):
    d = D[(D.K == K) & (D.sal == "3h")]
    for n, g in [("todos", d)] + [(c, d[d.clase == c]) for c in CLASE] + [("sin metales", d[d.clase != "metales"])]:
        b1, t1 = reg(g, "lf"); b2, t2 = reg(g, "lv"); F.append(dict(K=K, corte=n, ops=len(g), pend_flaca=b1, t_flaca=t1, pend_acomp=b2, t_acomp=t2, **{str(q): round(tt(dia(x.g, x.ses))[0], 3) for q, x in g.groupby("qf")}, **{str(q): round(tt(dia(x.g, x.ses))[0], 3) for q, x in g.groupby("qv")}))
F = pd.DataFrame(F).round(4); F.to_csv(AQUI / "T2_MECANISMO.csv", index=False); pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); print(F.to_string(index=False))
d = D[(D.K == .3) & (D.sal == "3h")]; print("flaca x acompañado, K .3 (bruto, t, n)"); print(d.groupby(["qf", "qv"]).apply(lambda x: pd.Series([*tt(dia(x.g, x.ses)), len(x)])).round(3).unstack().to_string())
# regla general: primera señal del día y mercado con franja esperada flaca
F = []
for K in (.3, .5):
    for sal in ("3h", "vuelve"):
        for q in (.1, .2, .4):
            for vmax in (99, 1.6):
                for n, sel in (("todos", D.clase != ""), ("sin metales", D.clase != "metales"), ("sin metales ni bonos", ~D.clase.isin(["metales", "bonos"]))):
                    for alto in (0, 1):
                        x = D[(D.K == K) & (D.sal == sal) & sel & ((D.flaca > 1.5) if alto else (D.flaca < q)) & (D.vol < vmax)].sort_values(["ses", "me"]).drop_duplicates(["ses", "sym"]); (alto and q > .1) or F.append(fila(x, corte=n, K=K, sal=sal, flaca="placebo >1,5" if alto else q, vmax=vmax))
F = pd.DataFrame(F); F.to_csv(AQUI / "T3_FLACA_GENERAL.csv", index=False); print(len(F)); print(F.sort_values("tn", ascending=False).head(24).to_string(index=False)); print(F[F.flaca == "placebo >1,5"].sort_values("tn").tail(4).to_string(index=False))
