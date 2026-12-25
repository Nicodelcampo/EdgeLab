"""Ver LECTURA.md. Uso: medir.py. Reusa las reglas congeladas de las carpetas de literatura y de reapertura."""
import importlib.util, sys
from pathlib import Path
import numpy as np, pandas as pd
R = Path("/home/user/EdgeLab/docs/research"); AQUI = Path(__file__).parent; sys.path.insert(0, "/home/user/EdgeLab")
def modulo(n, f):
    s = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
sys.path.insert(0, str(R / "metales_literatura_20261225")); sub = modulo("a_subasta", R / "metales_literatura_20261225/a_subasta.py"); mot = modulo("motor", R / "metales_reapertura_maximizar_20261225/motor.py")
def t(x): x = x.dropna(); return x.mean() / x.std() * len(x) ** .5 if len(x) > 5 else np.nan
def f(x): return f"{x.mean():+.4f} (t {t(x):.1f}, {len(x)})"
P = {s: mot.futuro(s) for s in ("GC", "SI", "HG")}; REG = {}
for s, p in P.items():
    c = pd.Series([v[np.isfinite(v)][-1] if np.isfinite(v).any() else np.nan for v in p.C]).shift(1); e = pd.DataFrame(dict(ses=p.ses, px=c, u=p.u)); e["r"] = e.u / e.px; e["rr"] = e.r / e.r.rolling(250, min_periods=120).median().shift(1); e["ten"] = e.px / e.px.shift(120) - 1; REG[s] = e
HOY = {s: e.px.iloc[-1] for s, e in REG.items()}; print("última sesión DESC", {s: (int(e.ses.iloc[-1]), round(float(e.px.iloc[-1]), 3), f"rango {e.r.iloc[-1]*100:.2f}%") for s, e in REG.items()})
def une(d): return pd.concat([g.merge(REG[s][["ses", "px", "r", "rr", "ten"]].rename(columns=dict(px="pc")), on="ses", how="left").assign(esc=lambda z, s=s: z.pc / HOY[s]) for s, g in d.groupby("sym")])
a = sub.corta(sub.G, 10, 30); a = a.assign(g=a.b, k=a.c / a.u)[["sym", "ses", "g", "k"]]
def reap(k, v, at=1):
    O = []
    for s, p in P.items():
        d = mot.ops(p, k=k, atraso=at); i = d.i.to_numpy(); ok = (i > 0) & p.sig[i] & ~p.emp[i]; pr = np.where(ok, p.rango[i - 1] / p.u[i], np.nan); O.append(d[(pr >= v) if v else np.ones(len(d), bool)])
    return pd.concat(O).assign(k=lambda z: z.c)[["sym", "ses", "g", "k"]]
RG = {"subasta Londres (MGC)": une(a), "reapertura base": une(reap(.2, 0)), "reapertura V1": une(reap(.3, 1))}; F = []
for n, d in RG.items():
    d["n"] = d.g - d.k; d["nh"] = d.g - d.k * d.esc; d["an"] = d.ses // 10000; viejo = d.an < 2025; w = lambda z, c: z.groupby("ses")[c].mean(); y = d[viejo].groupby("an").nh.mean()
    print(f"\n== {n}\nbruto sin 2025-26 {f(w(d[viejo],'g'))} | 2025-26 {f(w(d[~viejo],'g'))}\nneto real sin 2025-26 {f(w(d[viejo],'n'))} | 2025-26 {f(w(d[~viejo],'n'))}\nNETO A PRECIO DE HOY sin 2025-26 {f(w(d[viejo],'nh'))} | desde 2017 {f(w(d[viejo&(d.an>=2017)],'nh'))} | años+ {(y>0).sum()}/{len(y)}")
    print("  por año a precio de hoy:", y.round(3).to_dict())
    for c, et in (("r", "rango relativo"), ("rr", "rango contra su mediana"), ("ten", "tendencia 120 ses")):
        q = d[viejo & d[c].notna()].copy(); q["T"] = q.groupby("sym")[c].transform(lambda x: pd.qcut(x, 3, labels=False)); b = "nh"
        print(f"  {et}: " + " | ".join(f"{['bajo','medio','alto'][i]} bruto {f(w(g,'g'))} a precio de hoy {w(g,b).mean():+.4f}" for i, g in q.groupby("T")))
        F += [dict(regla=n, corte=et, tercil=int(i), dias=g.ses.nunique(), bruto=round(w(g, "g").mean(), 4), t=round(t(w(g, "g")), 1), neto_hoy=round(w(g, b).mean(), 4), t_neto=round(t(w(g, b)), 1)) for i, g in q.groupby("T")]
pd.DataFrame(F).to_csv(AQUI / "REGIMEN.csv", index=False)
e = REG["GC"].dropna(subset=["r"]); v = e[e.ses < 20250101]; print("\n== Oro: rango diario/precio, %", (e.groupby(e.ses // 10000).r.mean() * 100).round(2).to_dict()); print("precio", e.groupby(e.ses // 10000).px.mean().round(0).to_dict())
for usd in (58, 75):
    m = usd / HOY["GC"]; print(f"rango de {usd} USD = {m*100:.2f} % del precio actual | sesiones arriba: todo {(e.r>m).mean():.0%}, sin 2025-26 {(v.r>m).mean():.0%}")
    x = pd.DataFrame(dict(d=pd.to_datetime(e.ses.astype(str)), up=(e.r > m).astype(float))).set_index("d").up; x = x[~x.index.duplicated()]
    for mes in (1, 3, 6, 12, 24):
        z = x.reindex(x.index + pd.DateOffset(months=mes), method="nearest", tolerance=pd.Timedelta(days=4)).to_numpy(); ok = np.isfinite(z) & (x.to_numpy() == 1); print(f"   si hoy está arriba, a {mes} meses sigue arriba {np.nanmean(z[ok]):.0%} ({ok.sum()} pares)")
l = np.log(e.r); l.index = pd.to_datetime(e.ses.astype(str)); l = l[~l.index.duplicated()]
print("correlación del log rango", {m: round(float(np.corrcoef(*(lambda A, B: (A[np.isfinite(B)], B[np.isfinite(B)]))(l.to_numpy(), l.reindex(l.index + pd.DateOffset(months=m), method="nearest", tolerance=pd.Timedelta(days=4)).to_numpy()))[0, 1]), 2) for m in (1, 3, 6, 12, 24)})
print("\n== Control de rebote bid-ask: entrar más tarde, sin 2025-26, a precio de hoy; y sin los 10 mejores días; y costo doble")
for n, k, v in (("base", .2, 0), ("V1", .3, 1)):
    for at in (1, 5, 15):
        d = une(reap(k, v, at)); d = d[d.ses < 20250101]; x = (d.g - d.k * d.esc).groupby(d.ses).mean(); y = (d.g - 2 * d.k * d.esc).groupby(d.ses).mean(); print(f"  {n} {at} min: {f(x)} | sin 10 mejores {x.sort_values().iloc[:-10].mean():+.4f} | costo doble {f(y)}" + (" | por metal " + str({s: f(g.g - g.k * g.esc) for s, g in d.groupby("sym")}) if at == 1 else ""))
