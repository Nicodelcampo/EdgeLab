"""¿Conviene que las reglas sean propias de un período? Dos listas (caída en índices más específica; todos los mercados). Sólo DESC. Uso: periodo.py
K68: excluye — una operación no se abre si dentro del tope cae un cambio de contrato."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

import familias as FA
import generar as G

CTX = {"": lambda t: t.c.notna(), "VIX sube": lambda t: t.vix >= 1, "VIX baja": lambda t: t.vix < 1, "sobre MA200": lambda t: t.d200 > 0, "bajo MA200": lambda t: t.d200 < 0}
PERIODOS = {"2006-2012": (0, 201301), "2013-2019": (201301, 202001), "2020+": (202001, 999999)}; ELEGIDAS, MINIMO = 5, 15


def _dias(o):
    """Neto medio de cada día de señal (promedio entre mercados y vecinos)."""
    return pd.Series(o[:, 1] - o[:, 2]).groupby(o[:, 0].astype(int)).mean()


def caidas(T):
    A = {(f, j): {s: fn(t, ps[j]).to_numpy(bool) for s, (t, _) in T.items()} for f, (fn, ps) in G.FORMAS.items() for j in range(3)}; C = {c: {s: cx(t).to_numpy(bool) for s, (t, _) in T.items()} for c, cx in CTX.items()}; out = {}
    for f in G.FORMAS:
        for c in CTX: out[f"{f} {c}".strip()] = _dias(np.concatenate([G.correr(T, {s: A[f, j][s] & C[c][s] for s in T})[1] for j in range(3)]))
    for f, g in combinations(G.FORMAS, 2): out[f"{f} y {g}"] = _dias(np.concatenate([G.correr(T, {s: A[f, j][s] & A[g, j][s] for s in T})[1] for j in range(3)]))
    return out


def clase(a):
    n, T = a; out = {}
    if n == "caídas": return caidas(G.preparar({s: t.copy() for s, t in T.items()}))
    E = {s: FA.espejo(t) for s, t in T.items()}
    for l, (esp, seguir) in FA.LOGICAS.items():
        v = G.preparar({s: t.copy() for s, t in (E if esp else T).items()}); q = G.preparar({s: (t.assign(x=0.0) if seguir else t.copy()) for s, t in (E if esp != seguir else T).items()})
        for f, (fn, ps) in G.FORMAS.items(): out[f"{l} · {n} · {f}"] = _dias(np.concatenate([G.correr(q, {s: fn(v[s][0], p).to_numpy(bool) for s in q})[1] for p in ps]))
    return out


def tabla(R):
    """Por mes y regla: cuenta, suma y suma de cuadrados del neto por día de señal."""
    X = pd.DataFrame(R); m = X.index // 100; return X.notna().groupby(m).sum(), X.fillna(0).groupby(m).sum(), (X.fillna(0) ** 2).groupby(m).sum()


def elegir(N, S, Q, en):
    n, s, q = en @ N, en @ S, en @ Q; m = s / np.maximum(n, 1); se = np.sqrt(np.maximum(q / np.maximum(n, 1) - m ** 2, 0) / np.maximum(n - 1, 1)); piso = np.where(n >= MINIMO, m - se, -np.inf); k = np.argsort(-piso)[:ELEGIDAS]; k = k[np.isfinite(piso[k])]; return k, float(m[k].mean()) if len(k) else np.nan


def fuera(N, S, k, en): n = (en @ N[:, k]).sum(); return (en @ S[:, k]).sum() / n if n else np.nan, n / max(len(k), 1) / en.sum()


def prueba_a(N, S, Q, per, reps, rng):
    """Por período: elegida con su otra mitad, con los otros años, sin elegir y lo que prometía adentro. Todo medido en la misma mitad."""
    out = np.full((3, 5, reps), np.nan)
    for p in range(3):
        i = np.flatnonzero(per == p)
        for r in range(reps):
            z = rng.permutation(i); a, b = np.zeros(len(per)), np.zeros(len(per)); a[z[:len(i) // 2]] = 1; b[z[len(i) // 2:]] = 1; k, dentro = elegir(N, S, Q, a); g, _ = elegir(N, S, Q, (per != p).astype(float)); x, f = fuera(N, S, k, b)
            out[p, :, r] = x, fuera(N, S, g, b)[0], fuera(N, S, np.arange(N.shape[1]), b)[0], dentro, f
    return np.nanmean(out, axis=2)


def _azar(a): N, S, Q, per, k = a; rng = np.random.default_rng(k); z = prueba_a(N, S, Q, rng.permutation(per), 25, rng); return z[:, 0] - z[:, 1]


def main():
    pd.set_option("display.width", 230, "display.max_rows", 200, "display.max_columns", 30); syms = [s for c in FA.CLASES.values() for s in c]
    with ProcessPoolExecutor(3) as ex: T = dict(ex.map(G.futuro, syms))
    with ProcessPoolExecutor(4) as ex: L = list(ex.map(clase, [("caídas", {s: T[s] for s in G.US4})] + [(c, {s: T[s] for s in m}) for c, m in FA.CLASES.items()]))
    filas, vivo = [], []
    for nombre, R in (("caída en índices", L[0]), ("todos los mercados", {k: v for d in L[1:] for k, v in d.items()})):
        Nn, Ss, Qq = tabla(R); mes = Nn.index.to_numpy(); N, S, Q = (x.to_numpy(float) for x in (Nn, Ss, Qq)); per = np.array([next(i for i, (a, b) in enumerate(PERIODOS.values()) if a <= m < b) for m in mes]); rng = np.random.default_rng(11); z = prueba_a(N, S, Q, per, 200, rng)
        with ProcessPoolExecutor(4) as ex: nul = np.array(list(ex.map(_azar, [(N, S, Q, per, k) for k in range(300)], chunksize=10)))
        d = z[:, 0] - z[:, 1]; print(f"\n{nombre}: {N.shape[1]} reglas, {len(mes)} meses. Prueba A")
        for i, p in enumerate(PERIODOS): filas.append(dict(lista=nombre, periodo=p, promete_adentro=z[i, 3], propia=z[i, 0], de_otros_anios=z[i, 1], sin_elegir=z[i, 2], dias_mes=z[i, 4], ventaja=d[i], p=(1 + (nul[:, i] >= d[i]).sum()) / 301))
        print(pd.DataFrame(filas[-3:]).drop(columns="lista").round(3).to_string(index=False)); print(f"ventaja media {d.mean():+.3f}, con los años mezclados {nul.mean():+.3f}, p {(1 + (nul.mean(axis=1) >= d.mean()).sum()) / 301:.3f}")
        anio = mes // 100; V = {}
        for y in range(2011, 2027):
            b = (anio == y).astype(float)
            for w in (2, 3, 5, 8, 99): k, dentro = elegir(N, S, Q, ((anio < y) & (anio >= y - w)).astype(float)); x, f = fuera(N, S, k, b); V[y, w] = (x, f, dentro)
            V[y, 0] = (*fuera(N, S, np.arange(N.shape[1]), b), np.nan)
        V = pd.DataFrame(V, index=["neto", "dias_mes", "prometia"]).T; X = V.neto.unstack(); X.columns = ["sin elegir", "2 años", "3 años", "5 años", "8 años", "toda la historia"]; print("Prueba B: neto por día de señal en el año siguiente"); print(X.round(2).T.to_string())
        for c in X: e = X[c] - X["toda la historia"]; vivo.append(dict(lista=nombre, ventana=c, neto=X[c].mean(), anios_positivos=(X[c] > 0).mean(), contra_toda=e.mean(), t=e.mean() / e.std() * len(e) ** .5 if e.std() > 0 else np.nan, desde_2020=X[c][X.index >= 2020].mean()))
        print(pd.DataFrame(vivo[-6:]).drop(columns="lista").round(3).to_string(index=False))
        for i, p in enumerate(PERIODOS):
            k, dentro = elegir(N, S, Q, (per == i).astype(float)); print(f"  mejores de {p}:"); [print(f"    {Nn.columns[j]}: " + ", ".join(f"{q} {S[per == u, j].sum() / max(N[per == u, j].sum(), 1):+.2f} ({int(N[per == u, j].sum())} días)" for u, q in enumerate(PERIODOS))) for j in k]
    pd.DataFrame(filas).round(4).to_csv(Path(__file__).parent / "PERIODO_A.csv", index=False, lineterminator="\n"); pd.DataFrame(vivo).round(4).to_csv(Path(__file__).parent / "PERIODO_B.csv", index=False, lineterminator="\n")


if __name__ == "__main__": main()
