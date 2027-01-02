"""Fórmulas al azar que ordenan 16 futuros cada día. Elegir en una mitad de los años, probar en la otra, contra las mismas posiciones corridas en el tiempo. Uso: formulas.py → FORMULAS.json, FORMULAS_ELEGIDAS.csv

K68: excluye — cada dato vive dentro de una sesión; los días de empalme, el siguiente y los que siguen a un hueco no operan."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.sdk import fichas as F, senales as S  # noqa: E402

DATOS = ("noche", "dia", "total", "rango", "cierre_en_rango", "volumen", "primera_hora", "tarde", "mecha_arriba", "mecha_abajo", "ultima_hora", "abs_total"); K = (2, 3, 5, 10, 20, 40)


def _mercado(sym):
    M = S.cargar_con_pasado(sym, ("DESC",)); u = S.ancho_sesion(M); a, c, d, t, l, e = (M.primera(M.O, m, 5) for m in (-355, 571, 631, 780, 895, 955)); h, lo = M.rango(S.M0, 955); v = np.log(np.maximum(np.nansum(M.V, 1), 1)) if M.V is not None else np.full(len(a), np.nan)
    v = v - pd.Series(v).shift(1).rolling(20, min_periods=10).mean().to_numpy(); r = h - lo
    X = np.c_[(c - a) / u, (e - c) / u, (e - a) / u, r / u, (e - lo) / r - .5, v, (d - c) / u, (e - t) / u, (h - np.maximum(a, e)) / u, (np.minimum(a, e) - lo) / u, (e - l) / u, np.abs(e - a) / u]
    ok = M.pedidas() & M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]; costo = F.costo_puntos(S.MICRO.get(sym, sym), "base") / u
    return M.ses, X.astype(np.float32), np.where(ok, (e - c) / u, np.nan), np.where(ok, (e - a) / u, np.nan), np.where(ok, costo, np.nan)


def _rolar(x, k, f): return getattr(pd.DataFrame(x).rolling(k, min_periods=max(2, k // 2)), f)().to_numpy()


def formula(B, rng, prof=0):
    """Una fórmula al azar: (nombre, matriz sesión × mercado). Sólo usa la sesión de la fila y las anteriores."""
    if prof == 3 or (prof and rng.random() < .3): n = rng.integers(len(DATOS)); return DATOS[n], B[:, :, n]
    k = int(rng.choice(K)); op = rng.choice(["media", "desvio", "rango_t", "delta", "atraso", "signo", "por", "menos", "sobre", "corr", "si"])
    n, x = formula(B, rng, prof + 1)
    if op == "media": return f"media{k}({n})", _rolar(x, k, "mean")
    if op == "desvio": return f"desvio{k}({n})", _rolar(x, max(k, 5), "std")
    if op == "rango_t": return f"puesto{k}({n})", pd.DataFrame(x).rolling(max(k, 5), min_periods=3).rank(pct=True).to_numpy() - .5
    if op == "delta": return f"delta{k}({n})", x - pd.DataFrame(x).shift(k).to_numpy()
    if op == "atraso": return f"atraso{k}({n})", pd.DataFrame(x).shift(k).to_numpy()
    if op == "signo": return f"signo({n})", np.sign(x)
    m, y = formula(B, rng, prof + 1)
    if op == "por": return f"({n} * {m})", x * y
    if op == "menos": return f"({n} - {m})", x - y
    if op == "sobre": return f"({n} / {m})", x / (np.abs(y) + .1)
    if op == "si": return f"({n} si {m} > 0)", np.where(y > 0, x, 0) + 0 * y
    q = max(k, 10); return f"corr{q}({n}, {m})", ((_rolar(x * y, q, "mean") - _rolar(x, q, "mean") * _rolar(y, q, "mean")) / (_rolar(x, q, "std") * _rolar(y, q, "std") + 1e-6)).clip(-1, 1)


def pesos(x, opera):
    """Puesto entre los mercados que operan ese día, centrado y con suma de valores absolutos igual a 1."""
    p = pd.DataFrame(np.where(opera, x, np.nan)).rank(axis=1).to_numpy(); p = p - np.nanmean(p, 1, keepdims=True); s = np.nansum(np.abs(p), 1, keepdims=True); return np.nan_to_num(np.where(s > 0, p / np.maximum(s, 1e-9), 0)).astype(np.float32)


def _lote(a):
    semilla, n, B, op = a; rng = np.random.default_rng(semilla); N, W = [], []
    while len(N) < n:
        nom, x = formula(B, rng); x = np.where(np.isfinite(x), x, np.nan).astype(float)
        if nom in N or np.isfinite(x[op.any(1)]).mean() < .8: continue
        w = pesos(np.r_[np.full((1, x.shape[1]), np.nan), x[:-1]], op)                          # la fila de hoy usa la fórmula de la sesión anterior
        if (np.abs(w).sum(1) > 0).mean() > .5 * op.any(1).mean(): N.append(nom); W.append(w)
    return N, np.array(W)


def resumen(P, par, k=40):
    """P: fórmula × día. t en cada mitad, correlación entre mitades y prueba de las k elegidas."""
    t = lambda m: P[:, m].mean(1) / (P[:, m].std(1) + 1e-9) * m.sum() ** .5; a, b = t(par), t(~par); i, j = np.argsort(-abs(a))[:k], np.argsort(-abs(b))[:k]
    return dict(corr=float(np.corrcoef(a, b)[0, 1]), min_t=float(np.where(a * b > 0, np.minimum(abs(a), abs(b)), 0).max()), prueba_t=float(np.r_[np.sign(a[i]) * b[i], np.sign(b[j]) * a[j]].mean()), prueba_atr=float(np.r_[np.sign(a[i]) * P[i][:, ~par].mean(1), np.sign(b[j]) * P[j][:, par].mean(1)].mean())), a, b


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: L = list(ex.map(_mercado, S.FUTUROS_16))
    ses = np.unique(np.concatenate([x[0] for x in L])); n = len(ses); B = np.full((n, 16, len(DATOS)), np.nan, np.float32); R = np.full((2, n, 16), np.nan); C = np.full((n, 16), np.nan)
    for j, (s, X, d, nd, c) in enumerate(L): i = np.searchsorted(ses, s); B[i, j], R[0, i, j], R[1, i, j], C[i, j] = X, d, nd, c
    B = np.clip(B, -8, 8); op = np.isfinite(R).all(0); op &= (op.sum(1) >= 8)[:, None]; out, tab = {}, []
    with ProcessPoolExecutor(4) as ex: Q = list(ex.map(_lote, [(100 + s, 500, B, op) for s in range(8)]))
    nom = sum((q[0] for q in Q), []); W = np.concatenate([q[1] for q in Q]); f = op.any(1); W, R, C, y = W[:, f], R[:, f], C[f], ses[f] // 10000; par = y % 2 == 0; costo = np.nansum(np.abs(W) * np.nan_to_num(C), (1, 2)) / f.sum(); rng = np.random.default_rng(5); des = rng.integers(60, f.sum() - 60, 200)
    for v, nv in enumerate(("dia", "noche_y_dia")):
        X = np.clip(np.nan_to_num(R[v]), -3, 3).astype(np.float32); X -= (X.sum(1, keepdims=True) / np.maximum(op[f].sum(1, keepdims=True), 1)) * op[f]; P = np.einsum("fdm,dm->fd", W, X); r, a, b = resumen(P, par)
        nul = pd.DataFrame([resumen(np.einsum("fdm,dm->fd", W, np.roll(X, int(s), 0)), par)[0] for s in des]); out[nv] = dict(formulas=len(nom), dias=int(f.sum()), real=r, nulo={k: dict(media=nul[k].mean(), p95=nul[k].quantile(.95), p=float((1 + (nul[k] >= r[k]).sum()) / 201)) for k in r}, costo_atr=float(np.median(costo)))
        i = np.argsort(-np.where(a * b > 0, np.minimum(abs(a), abs(b)), 0))[:25]; tab.append(pd.DataFrame(dict(ventana=nv, formula=[nom[k] for k in i], t_par=a[i], t_impar=b[i], bruto_atr=np.abs(P[i].mean(1)), costo_atr=costo[i])))
    (DIR / "FORMULAS.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8"); T = pd.concat(tab); T.round(4).to_csv(DIR / "FORMULAS_ELEGIDAS.csv", index=False, lineterminator="\n"); print(json.dumps(out, indent=0)); print(T.groupby("ventana").head(10).to_string())
