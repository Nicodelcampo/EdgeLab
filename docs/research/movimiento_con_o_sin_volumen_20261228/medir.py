"""Movimiento de horas calificado por su volumen contra la misma medida sin volumen. Uso: medir.py <matrices> [control]. Escribe VARIANTES.csv."""
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan.
import sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ.parent / "momentum_con_motivo_20261226"))
import base as B
GR = {"todos": B.TODOS, "índices": (*B.INDICES, "EMD", "NKD"), "metales y energía": (*B.METALES, *B.ENERGIA), "bonos": B.BONOS, "divisas": B.DIVISAS}
VEN = {"noche": (B.M0, 570, 570), "apertura": (570, 630, 630), "mediodía": (B.M0, 720, 720), "tarde": (B.M0, 870, 870), "ayer": (570, 960, 570)}   # desde, hasta, decisión
MED = ("V", "E", "A", "S")


def rasgos(M, ven, V=None):
    """Movimiento en ATR y las ocho medidas, conocidas antes del minuto de decisión."""
    a, b, _ = VEN[ven]; w = slice(a - B.M0, b - B.M0); V = np.asarray(M.V if V is None else V)[:, w].astype(float); C, H, L, O = (np.asarray(x[:, w], float) for x in (M.C, M.H, M.L, M.O)); u = M.u[:, None]
    fin = M.p(b); ini = M.ayer(M.p(960)) if ven in ("noche", "mediodía", "tarde") else M.p(a); D = (fin - ini) / M.u; hi, lo = M.rango(a, b); R = (hi - lo) / M.u; g = np.sign(D)[:, None]; tot = V.sum(1)
    with np.errstate(all="ignore"):
        T = np.isfinite(C); nt = T.sum(1); cerca = np.abs((H + L + C) / 3 - fin[:, None]) <= .10 * u; r1 = (H - L) / u; paso = np.sign(C - O) * g
        rel = lambda x: x / M.ventana(np.where(x > 0, x, np.nan), 20, "median", 10); vr = rel(tot); act = np.nansum(r1, 1)
        X = dict(V=vr, E=vr / R, A=(V * cerca).sum(1) / tot, S=np.nansum(V * paso, 1) / tot, V0=R, E0=rel(act) / R, A0=(cerca & T).sum(1) / nt, S0=np.nansum(paso, 1) / nt)
    if ven == "ayer": D, X = M.ayer(D), {k: M.ayer(x) for k, x in X.items()}
    return D, X


def tercio(x, q):
    """+1 alto, −1 bajo, contra los 120 movimientos previos; 0 en el medio o sin historia."""
    s = np.zeros(len(x)); y = pd.Series(x[q]); r = y.rolling(120, min_periods=60); hi, lo = r.quantile(2 / 3).shift(1), r.quantile(1 / 3).shift(1); s[np.flatnonzero(q)] = np.where(y > hi, 1, np.where(y < lo, -1, 0)); return s


def mercado(x):
    sym, d = x; M = B.Mkt(sym, d); L = []
    for v, (_, _, dec) in VEN.items():
        D, X = rasgos(M, v); q = np.abs(D) > (.5 if v == "ayer" else .3); q &= np.all([np.isfinite(z) for z in X.values()], 0); f = np.flatnonzero(q); Z = {k: tercio(z, q)[f] for k, z in X.items()}
        for nm, s in (("120", dec + 121), ("cierre", 955)):
            if v == "tarde" and nm == "120": continue
            T = B.operar(M, f, dec + 1, s, np.sign(D[f]), 1.0); j = np.searchsorted(M.ses[f], T.fecha); L.append(pd.DataFrame(dict(sym=sym, fecha=T.fecha, ven=v, sal=nm, b=T.bruto, c=T.costo, **{k: z[j].astype(np.int8) for k, z in Z.items()})))
    return pd.concat(L)


def control(x):
    """Cambia todo lo posterior a la decisión en unas sesiones: ninguna medida de esa sesión puede moverse."""
    sym, d = x; M = B.Mkt(sym, d); n = mal = 0; dia = np.arange(300, len(M.ses), 250)
    for v, (_, _, dec) in VEN.items():
        D, X = rasgos(M, v); N = B.Mkt(sym, d); c = dec - B.M0
        for k in "OHLCVF": z = np.array(getattr(N, k)); z[dia, c:] *= 1.5 if k != "V" else 9; setattr(N, k, z)
        E, Y = rasgos(N, v); n += len(dia) * 9; mal += int((~np.isclose(D[dia], E[dia], equal_nan=True)).sum() + sum((~np.isclose(X[k][dia], Y[k][dia], equal_nan=True)).sum() for k in X))
    return sym, n, mal


def celdas(T, sin=False):
    z = "0" if sin else ""; r = {}
    for k in MED: r[k + " alto"], r[k + " bajo"] = T[k + z] > 0, T[k + z] < 0
    r["VACÍO"], r["ACEPTADO"] = (T["V" + z] < 0) & (T["A" + z] < 0), (T["V" + z] > 0) & (T["A" + z] > 0); r["cualquiera"] = np.ones(len(T), bool); return r


if __name__ == "__main__":
    t0 = time.time(); d = Path(sys.argv[1]); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200); f = control if len(sys.argv) > 2 else mercado
    with Pool(4) as p: R = p.map(f, [(s, d) for s in B.TODOS if (d / f"{s}_s.npz").exists()], chunksize=1)
    if f is control: print("medidas revisadas", sum(r[1] for r in R), "| cambiadas por el futuro", sum(r[2] for r in R)); sys.exit()
    T = pd.concat(R, ignore_index=True); T["y"] = T.fecha // 10000; meses = len(np.unique(T.fecha // 100)); dias = np.unique(T.fecha); az = np.random.default_rng(7).choice([-1., 1.], (500, len(dias))); mejor = np.zeros(500); F = []
    for (v, s), G in T.groupby(["ven", "sal"], sort=False):
        for g, ms in GR.items():
            P = G[G.sym.isin(ms)]; c1, c0 = celdas(P), celdas(P, True)
            for r, m in c1.items():
                E, N = P[m], P[c0[r]]
                if len(E) < 100: continue
                b = E.b.mean(); lado = 1 if b > 0 else -1; nt = lambda z: float((lado * z.b - z.c).mean()); t = B.t_dia(E.b, E.fecha); z = E.groupby("sym")[["b", "c"]].mean()
                F.append(dict(ven=v, sal=s, grupo=g, celda=r, lado="sigue" if b > 0 else "vuelve", n=len(E), mes=len(E) / meses, bruto=abs(b), t=lado * t, costo=E.c.mean(), neto=nt(E), t_n=B.t_dia(lado * E.b - E.c, E.fecha), gemela=lado * N.b.mean(), impar=nt(E[E.y % 2 == 1]), par=nt(E[E.y % 2 == 0]), de20=nt(E[E.y >= 2020]), merc=float((lado * z.b > z.c).mean())))
                e = E.assign(e=E.b).groupby("fecha").e.sum(); a = az[:, np.searchsorted(dias, e.index)] * e.to_numpy(); mejor = np.maximum(mejor, np.abs(a.sum(1)) / np.sqrt((a ** 2).sum(1)))
    F = pd.DataFrame(F); F.round(4).to_csv(AQ / "VARIANTES.csv", index=False); um = float(np.quantile(mejor, .95)); ok = (F.neto > 0) & (F.bruto > F.gemela) & (F[["impar", "par", "de20"]].min(axis=1) > 0) & (F.merc > .5) & (F.mes >= 4)
    print("celdas", len(F), "| mejor |t| por azar 95 %:", round(um, 2), "| netas positivas", int((F.neto > 0).sum()), "| pasan todo menos el azar", int(ok.sum()), "| pasan todo", int((ok & (F.t > um)).sum()))
    print("\n== hipótesis principal, todos los mercados"); print(F[(F.grupo == "todos") & F.celda.isin(["VACÍO", "ACEPTADO", "cualquiera"])].round(3).to_string(index=False))
    print("\n== pasan todo menos el azar"); print(F[ok].sort_values("t_n", ascending=False).round(3).head(40).to_string(index=False)); print("\n== mayores t"); print(F.nlargest(20, "t").round(3).to_string(index=False)); print(round(time.time() - t0), "s")
