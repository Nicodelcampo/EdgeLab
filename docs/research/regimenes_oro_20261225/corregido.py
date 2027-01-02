"""Rehace la reapertura (base y V1) con el rango medio calculado SÓLO con sesiones seguidas (antes cruzaba los huecos entre tramos DESC) y el spread nocturno medido de SIL y MHG. Uso: corregido.py <carpeta OANDA>."""
import importlib.util, json, sys
from pathlib import Path
import numpy as np, pandas as pd
R = Path("/home/user/EdgeLab/docs/research"); s_ = importlib.util.spec_from_file_location("motor", R / "metales_reapertura_maximizar_20261225/motor.py"); mot = importlib.util.module_from_spec(s_); s_.loader.exec_module(mot)
L2 = json.loads((R / "spread_no_equity_20261217/RESULTADO_LOTE2.json").read_text())["instrumentos"]
for a, b in (("SI", "SIL"), ("HG", "MHG")): mot._J[a] = L2[b]
def t(x): x = pd.Series(x).dropna(); return x.mean() / x.std() * len(x) ** .5 if len(x) > 5 else np.nan
def f(x): return f"{x.mean():+.4f} (t {t(x):.1f}, {len(x)})"
def arregla(p, per=20, mn=10):
    d = pd.Series(pd.to_datetime(p.ses.astype(str))); g = (d.diff() > pd.Timedelta(days=5)).cumsum().to_numpy(); p.u_viejo = p.u.copy()
    p.u = pd.Series(p.rango).groupby(g).transform(lambda x: x.rolling(per, min_periods=mn).mean().shift(1)).to_numpy(); p.tramos = g.max() + 1; return p
def reap(P, k, v, at=1):
    O = []
    for s, p in P.items():
        d = mot.ops(p, k=k, atraso=at); i = d.i.to_numpy(); pr = np.where((i > 0) & p.sig[i] & ~p.emp[i], p.rango[i - 1] / p.u[i], np.nan); cie = pd.Series([x[np.isfinite(x)][-1] if np.isfinite(x).any() else np.nan for x in p.C]); d = d.assign(esc=(cie.shift(1) / cie.iloc[-1]).to_numpy()[i], pts=(d.g - d.c) * d.u); O.append(d[(pr >= v)] if v else d)
    return pd.concat(O)
w = lambda d, x: x.groupby(d.ses).mean()
def cuenta(n, d, fut=True):
    a = d.ses // 10000; v = a < 2025; print(f"  {n}: bruto {f(w(d, d.g))}", end="")
    if fut: y = (d.g - d.c * d.esc)[v].groupby(a[v]).mean(); print(f" | neto {f(w(d, d.g - d.c))} | 2019+ {f(w(d[a>=2019], (d.g-d.c)[a>=2019]))} | pares {f(w(d[a%2==0], (d.g-d.c)[a%2==0]))}\n      A PRECIO DE HOY sin 2025-26 {f(w(d[v], (d.g-d.c*d.esc)[v]))} años+ {(y>0).sum()}/{len(y)} | costo doble {f(w(d[v], (d.g-2*d.c*d.esc)[v]))} | sin 10 mejores {w(d[v], (d.g-d.c*d.esc)[v]).sort_values().iloc[:-10].mean():+.4f} | 2025-26 neto {f(w(d[~v], (d.g-d.c)[~v]))}")
    else: print(f" | hasta 2011 {f(w(d[a<2012], d.g[a<2012]))} | 2012-18 {f(w(d[(a>=2012)&(a<2019)], d.g[(a>=2012)&(a<2019)]))} | 2019+ {f(w(d[a>=2019], d.g[a>=2019]))}")
if __name__ == "__main__":
    F3 = {s: arregla(mot.futuro(s)) for s in ("GC", "SI", "HG")}; print("tramos DESC en GC", F3["GC"].tramos, "| sesiones con rango", int(np.isfinite(F3["GC"].u).sum()), "de", F3["GC"].n)
    USD = mot.USD
    for n, k, v in (("BASE", .2, 0), ("V1", .3, 1), ("0,3 sin filtro", .3, 0)):
        print("\n==", n); d = reap(F3, k, v); cuenta("tres metales", d)
        for s in F3: cuenta(s, d[d.sym == s])
        for at in (5, 15): q = reap(F3, k, v, at); q = q[q.ses < 20250101]; print(f"  {at} min tarde, a precio de hoy sin 2025-26 {f(w(q, q.g - q.c * q.esc))}")
        z = d[d.ses >= 20190000]; print("  USD por micro 2019+:", {mot.MICRO[s]: f"media {(g.pts*USD[s]).mean():.0f}, mediana {(g.pts*USD[s]).median():.0f}, ops {len(g)}, sin 2025-26 {(g.pts*USD[s])[g.ses<20250101].mean():.0f}" for s, g in z.groupby("sym")})
    PR = {s: arregla(mot.oanda(s, sys.argv[1])) for s in ("XPTUSD", "XPDUSD")}; SE = {s: arregla(mot.oanda(s, sys.argv[1])) for s in ("XAUUSD", "XAGUSD", "XCUUSD")}
    for n, k, v in (("BASE", .2, 0), ("V1", .3, 1)):
        print("\n== AFUERA (OANDA, bruto)", n); d = reap(PR, k, v); cuenta("platino+paladio", d, False); [cuenta(s, d[d.sym == s], False) for s in PR]; cuenta("oro+plata+cobre antes", reap(SE, k, v), False)
