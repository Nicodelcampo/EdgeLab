"""Única lectura de V1 y V2 en OANDA. Uso: probar.py <carpeta con los parquet de OANDA>. Escribe PRUEBA.csv."""
from motor import *
C0 = .045


def corrido(p, m0):
    """El mismo panel mirado desde otra hora (placebo): el minuto 5 pasa a ser m0."""
    q = Panel(); q.__dict__.update(p.__dict__); d = m0 - 5
    for c in ("O", "H", "L", "C", "F"): x = np.full(getattr(p, c).shape, np.nan); x[:, :NM - d] = getattr(p, c)[:, d:]; setattr(q, c, x)
    q.q0 = px(q.O, 5)[1]; return q


def grupos(P, ms, sal=480, euro=True):
    """base, V1 y V2 con su contexto; se quitan las noches sin víspera (V1) o sin euro (V2)."""
    T = {k: pd.concat([ops(P[s], k=k, sal=sal) for s in ms], ignore_index=True) for k in (.2, .25, .3)}
    def vis(d): return np.array([P[s].rango[i - 1] / P[s].u[i] if i > 0 and P[s].sig[i] and not P[s].emp[i] else np.nan for s, i in zip(d.sym, d.i)])
    a, b = T[.2].assign(v=vis(T[.2])), T[.3].assign(v=vis(T[.3])); R = {"V1": (a[a.v.notna()], b[b.v >= 1])}
    if euro:
        e = P["6E"]
        def eur(d): return np.array([-l * (e.F[e.pos[x], j] - e.F[e.pos[x], 5]) / e.u[e.pos[x]] if x in e.pos else np.nan for x, j, l in zip(d.ses, d.j, d.lado)])
        a, b = T[.2].assign(e=eur(T[.2])), T[.25].assign(e=eur(T[.25])); R["V2"] = (a[a.e.notna()], b[b.e < .1])
    return R


def fila(n, base, v, c=None):
    """c: costo por operación en ATR; None = el de cada operación."""
    cb, cv = (base.c, v.c) if c is None else (c, c); llave = set(zip(v.sym, v.ses)); deja = base[[k not in llave for k in zip(base.sym, base.ses)]]
    x, y = v.groupby("ses").g.mean(), deja.groupby("ses").g.mean(); q = np.sqrt(x.var() / len(x) + y.var() / len(y)); B, W = (base.g - cb).groupby(base.ses).sum(), (v.g - cv).groupby(v.ses).sum()
    z = W.sub(B, fill_value=0); mes = lambda s: s.groupby(s.index // 100).sum(); m = pd.concat([mes(B), mes(W)], axis=1).fillna(0); m = m.reindex(sorted(set(m.index))); sh = m.mean() / m.std() * 12 ** .5; b0 = base.groupby("ses").g.mean()
    return dict(corte=n, ops_base=len(base), ops=len(v), bruto_base=b0.mean(), t_base=tt(b0), bruto=x.mean(), t=tt(x), bruto_deja=y.mean(), queda_menos_deja=x.mean() - y.mean(), t_qd=(x.mean() - y.mean()) / q, neto_op=(v.g - cv).mean(), dif_noche=z.mean(), t_dif=tt(z), sh_base=sh.iloc[0], sh_var=sh.iloc[1], sin10=x.sort_values().iloc[:-10].mean())


if __name__ == "__main__":
    T, PR, SE, F3 = sys.argv[1], ["XPTUSD", "XPDUSD"], ["XAUUSD", "XAGUSD", "XCUUSD"], ["GC", "SI", "HG"]; P = {s: oanda(s, T) for s in PR + SE} | {s: futuro(s) for s in F3 + ["6E"]}; R = []
    A = {"elección GC+SI+HG": (grupos(P, F3), None), "PRINCIPAL platino+paladio": (grupos(P, PR), C0), "oro+plata+cobre viejos": (grupos(P, SE), C0)} | {s: (grupos(P, [s]), C0) for s in PR}
    for n, (g, c) in A.items(): R += [fila(f"{v} {n}", *g[v], c) for v in g]
    for v, (a, b) in A["PRINCIPAL platino+paladio"][0].items():
        for n, x, y in (("2005-2018", 0, 20190101), ("2019-2026", 20190101, 99999999)): R.append(fila(f"{v} platino+paladio {n}", a[(a.ses >= x) & (a.ses < y)], b[(b.ses >= x) & (b.ses < y)], C0))
    for n, ms in (("platino+paladio", PR), ("GC+SI+HG", F3)): Q = {s: corrido(P[s], 1080) for s in ms}; R.append(fila(f"placebo 12:00 V1 {n}", *grupos(Q, ms, 280, False)["V1"], C0))
    R = pd.DataFrame(R).round(3); R.to_csv(AQUI / "PRUEBA.csv", index=False); print(R.to_string(index=False))
