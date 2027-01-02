"""Prueba 3 y repaso de la 1 y la 2. Elige en años impares, comprueba en pares. Uso: variantes.py <matrices> <tabla.pkl>."""
# K68: ajusta — matrices con el salto de contrato quitado.
import sys
import numpy as np, pandas as pd
import versiones as V, prueba as Z
N, B, M0, m = V.N, V.B, V.M0, V.m; t = Z.t
MESES = 0; CO = [f"{v}|0.25" for v in V.VER]


def consenso(x, im):
    """Media de rangos de las 22 versiones, con los rangos y la mediana tomados sólo de los años impares."""
    s = np.zeros(len(x))
    for c in CO: a = np.sort(x[c].to_numpy()[im]); s += np.searchsorted(a, x[c].to_numpy()) / len(a)
    return s > np.median(s[im])


def fila(nom, d, n, tar, base):
    """d: día; n: neto; por día."""
    q = pd.Series(n, index=d).groupby(level=0).mean(); y = q.index // 10000; i, p = q[y % 2 == 1], q[y % 2 == 0]; j = pd.concat([q, base], axis=1, join="inner"); c = pd.concat([q, base], axis=1).fillna(0); return dict(variante=nom, ops=len(n), por_mes=len(n) / MESES, neto=q.mean(), t=t(q), impar=i.mean(), t_i=t(i), par=p.mean(), t_p=t(p), de2016=q[y >= 2016].mean(), tarde=np.nanmean(tar), corr=c.corr().iloc[0, 1], coinciden=len(j) / len(q))


def cruce(P, sigue, solo_asia):
    """Entra con orden de stop al cruzar el pico más cercano (giro de 15 min, k 8) entre las 15:05 de Shanghái y las 09:00 NY."""
    f, j, l, _ = V.senal(P, "Asia"); Sh = {i: (a, b) for i, a, b in zip(f, j, l)}; sh = N.Q.minuto_en_zona(P, "15:00", "Asia/Shanghai") - M0 + 5; F = V.marcos(P); h, w = F[15][0], F[15][1]; R = []; fin = m("16:30") - M0; tope = m("09:00") - M0
    for i in np.flatnonzero(P.ok & P.cad):
        if solo_asia and i not in Sh: continue
        e = int(Sh[i][0]) if solo_asia else int(sh[i]); e0 = P.F[i, e - 1]; u = P.u[i]; H = np.concatenate([h[i - 5:i].ravel(), h[i, :e // 15]]); L = np.concatenate([w[i - 5:i].ravel(), w[i, :e // 15]]); ok = np.isfinite(H) & np.isfinite(L); H, L = H[ok], L[ok]; nv = {}
        for g in ((Sh[i][1],) if solo_asia else (1, -1)):
            X = H if g > 0 else -L; W = np.lib.stride_tricks.sliding_window_view(X, 17); c = W[:, 8]; p = c[(W[:, :8].max(1) < c) & (W[:, 9:].max(1) <= c)]; p = p[(p > g * e0 + .02 * u) & (p <= g * e0 + .25 * u)]
            if len(p): nv[g] = g * p.min()
        for k in range(e, tope):
            z = [g for g, x in nv.items() if (P.H[i, k] > x if g > 0 else P.L[i, k] < x)]
            if len(z) == 2: break
            if z: R.append((i, k, z[0], nv[z[0]])); break
    if not R: return None
    R = np.array(R); f, k, g = (R[:, a].astype(np.int64) for a in range(3)); g = g * sigue; n = np.full(len(f), np.nan); r = N.salir(P.O, P.H, P.L, P.C, P.u, f, k + 1, g, fin, np.full(len(f), .75), n, 0., 0); r1 = N.salir(P.O, P.H, P.L, P.C, P.u, f, k + 6, g, fin, np.full(len(f), .75), n, 0., 0); q = np.isfinite(r[:, 0]); c, _ = B.costo(P.sym, r[q, 1] + M0, r[q, 2] + M0); c = c / P.u[f[q]]; return P.ses[f[q]], r[q, 0] - c, r1[q, 0] - c


if __name__ == "__main__":
    pd.set_option("display.width", 240); pd.set_option("display.max_rows", 200); T = pd.read_pickle(sys.argv[2]); T["neto"] = (T.bruto - T.costo).astype(float); T["im"] = T.dia // 10000 % 2 == 1; G = T[T.sym == "GC"]; MESES = G.dia.floordiv(100).nunique(); b = G[(G.mom == "Asia") & (G.sigue == 1)]; base = b.set_index("dia").neto.rename("base"); L = []
    for (mo, sg), x in G.groupby(["mom", "sigue"], sort=False):
        h = consenso(x, x.im.to_numpy()); nm = f"{'sigue' if sg == 1 else 'contra'} {mo}"
        for f, q in (("", np.ones(len(x), bool)), (", con picos", h), (", sin picos", ~h)): L.append(fila(nm + f, x.dia[q], x.neto.to_numpy()[q], (x.tarde - x.costo)[q], base))
    P = V.panel("GC", sys.argv[1])
    for n, s, a in (("cruce del pico, a favor de Asia", 1, True), ("cualquier cruce, a favor", 1, False), ("cualquier cruce, en contra", -1, False)): d, r, r1 = cruce(P, s, a); L.append(fila(n, d, r, r1, base))
    L = pd.DataFrame(L).sort_values("t_i", ascending=False); L.round(4).to_csv(V.AQ / "VARIANTES.csv", index=False); print(len(L), "variantes en oro; ordenadas por años impares"); print(L.head(16).round(3).to_string(index=False)); print("\nrelación impar–par entre variantes:", round(np.corrcoef(L.t_i, L.t_p)[0, 1], 2)); print(L[L.variante.str.contains("cruce")].round(3).to_string(index=False))
    # picos cercanos en el tiempo y viejos: dos días distintos
    x = b.reset_index(drop=True); a, v = (Z.mitad(x[c]) == 1 for c in ("giro 15m k8|0.25", "de 6 a 15 sesiones|0.25")); y = x.neto; print("\nOro, picos de 5 sesiones y picos de 6 a 15"); 
    for n, q in (("los dos", a & v), ("sólo recientes", a & ~v), ("sólo viejos", ~a & v), ("ninguno", ~a & ~v), ("al menos uno", a | v)): print(f"  {n:16s} ops {q.sum():4d} neto {y[q].mean():+.3f} (t {t(y[q]):.1f}) impar {y[q & x.im].mean():+.3f} par {y[q & ~x.im].mean():+.3f} desde 2016 {y[q & (x.dia > 20160101)].mean():+.3f}")
    # la noche en todos los mercados, sin el oro
    print("\nMovimientos de la noche, sin el oro: consenso, por día"); R = []
    for mo in ("Asia", "18:00 a 03:00"):
        S = []
        for s, x in T[(T.mom == mo) & (T.sigue == 1)].groupby("sym"):
            h = consenso(x, x.im.to_numpy()); S.append(x.assign(h=h, d=(x.bruto - x.bruto.mean()) * np.where(h, 1, -1)))
        S = pd.concat(S)
        for n, q in (("todos sin oro", S.sym != "GC"), ("índices", S.grupo == "índices"), ("energía", S.grupo == "energía"), ("plata y cobre", S.sym.isin(["SI", "HG"])), ("bonos", S.grupo == "bonos"), ("divisas", S.grupo == "divisas"), ("oro", S.sym == "GC")):
            z = S[q]; w = z.groupby("dia").d.mean(); hh = z[z.h].groupby("dia").neto.mean(); y = hh.index // 10000 % 2 == 1; R.append(dict(tramo=mo, grupo=n, ops=int(z.h.sum()), dif=z.bruto[z.h].mean() - z.bruto[~z.h].mean(), t_dif=t(w), neto_hay=hh.mean(), t=t(hh), impar=hh[y].mean(), par=hh[~y].mean(), t_par=t(hh[~y]), neto_no=z[~z.h].groupby("dia").neto.mean().mean()))
    R = pd.DataFrame(R); R.round(4).to_csv(V.AQ / "NOCHE.csv", index=False); print(R.round(3).to_string(index=False))
