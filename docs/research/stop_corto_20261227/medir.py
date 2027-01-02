"""Entradas con stop corto dado por el mercado y salida horas después. Uso: medir.py MATRICES SALIDA.parquet → CELDAS.csv, AZAR.json. Sólo DESC.

MATRICES es la carpeta que arma `momentum_con_motivo_20261226/base.py`. K68: ajusta — series sin escalones de contrato; la sesión del empalme y la siguiente no se operan."""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

DIR = Path(__file__).resolve().parent; sys.path[:0] = [str(DIR.parents[2]), str(DIR.parent / "momentum_con_motivo_20261226")]
import base as B  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

CHICO = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K", "GC": "MGC", "SI": "SIL", "HG": "MHG", "CL": "MCL"}; GRUPO = {"indices": ("ES", "NQ", "YM", "RTY"), "metales": ("GC", "SI", "HG"), "petroleo": ("CL",)}
FRANJA = {"19-02": (-300, 120), "02-08": (120, 480), "08:30-11:30": (510, 690), "11:30-14:30": (690, 870)}; ENTRADA = ("calma rota", "golpe sostenido", "primer retroceso", "nivel vuelto a tocar", "calma de varias sesiones"); FIN = 990


@njit(cache=True)
def _movil(H, L, n):
    """Máximo y mínimo de las últimas n columnas, incluida la actual; vacío si faltan más de la mitad."""
    f, c = H.shape; A = np.full((f, c), np.nan, np.float32); Z = np.full((f, c), np.nan, np.float32)
    for i in range(f):
        for j in range(n - 1, c):
            a, z, k = -1e18, 1e18, 0
            for q in range(j - n + 1, j + 1):
                if H[i, q] == H[i, q]:
                    k += 1
                    if H[i, q] > a: a = H[i, q]
                    if L[i, q] < z: z = L[i, q]
            if 2 * k >= n: A[i, j] = a; Z[i, j] = z
    return A, Z


def habitual(X, cont, n=20):
    """Media de las n sesiones previas a la misma hora, sin cruzar huecos."""
    g = np.cumsum(~cont); V = np.isfinite(X); S = np.cumsum(np.where(V, X, 0), 0, dtype=np.float64); K = np.cumsum(V, 0, dtype=np.int32); ini = np.maximum.accumulate(np.r_[0, np.where(np.diff(g) != 0, np.arange(1, len(g)), 0)]); i = np.arange(len(X)); a = np.maximum(ini, i - n)
    en = lambda Y, k: np.where((k > 0)[:, None], Y[np.maximum(k - 1, 0)], 0); s, m = en(S, i) - en(S, a), en(K, i) - en(K, a); return np.where(m >= 10, s / np.maximum(m, 1), np.nan)


@njit(cache=True)
def _buscar(C, H, L, F, A60, Z60, H60, M5, u, ah, al, chica, tipo, a, b):
    """Primera señal de la franja: columna, lado y nivel de stop. Usa sólo velas cerradas hasta esa columna."""
    n = len(u); R = np.full((n, 3), np.nan); c = C.shape[1]
    for i in range(n):
        if not u[i] > 0: continue
        toco = np.zeros(2); fue = np.zeros(2)
        for j in range(max(a, 125), min(b, c)):
            x = C[i, j]
            if x != x: continue
            g = 0; st = np.nan
            if tipo == 0:
                if H60[i, j - 1] > 0 and A60[i, j - 1] - Z60[i, j - 1] < .5 * H60[i, j - 1]:
                    if x > A60[i, j - 1]: g = 1; st = Z60[i, j - 1]
                    elif x < Z60[i, j - 1]: g = -1; st = A60[i, j - 1]
            elif tipo == 1:
                k = j - 15; d = F[i, k] - F[i, k - 5]
                if M5[i, k] > 0 and abs(d) >= 4 * M5[i, k] and abs(d) >= .05 * u[i]:
                    s = 1 if d > 0 else -1
                    if s * (x - (F[i, k - 5] + d / 2)) > 0: g = s; st = F[i, k - 5] + d / 2
            elif tipo == 2:
                hi, lo, jh, jl = -1e18, 1e18, -1, -1
                for q in range(j - 120, j):
                    if H[i, q] == H[i, q]:
                        if H[i, q] > hi: hi = H[i, q]; jh = q
                        if L[i, q] < lo: lo = L[i, q]; jl = q
                if hi - lo >= .4 * u[i]:
                    s = 1 if jl < jh else -1; e = 1e18; m = -1e18
                    for q in range((jh if s > 0 else jl) + 1, j):
                        if H[i, q] == H[i, q]: e = min(e, s * (L[i, q] if s > 0 else H[i, q]))
                    for q in range(j - 5, j):
                        if H[i, q] == H[i, q]: m = max(m, s * (H[i, q] if s > 0 else L[i, q]))
                    if e < 1e17 and e <= (s * (hi + lo) / 2) and e > s * (lo if s > 0 else hi) and s * x > m: g = s; st = s * e
            elif tipo == 3:
                for w in range(2):
                    s = 1 - 2 * w; niv = ah[i] if w == 0 else al[i]
                    if niv != niv: continue
                    if toco[w] == 1 and s * ((L[i, j] if s > 0 else H[i, j]) - niv) <= 0:
                        if s * (x - niv) > 0: g = s; st = niv - s * .1 * u[i]; break
                        if s * (x - niv) < -.1 * u[i]: toco[w] = 2
                    if toco[w] == 0 and s * (x - niv) >= .1 * u[i]: toco[w] = 1
            else:
                if chica[i]:
                    if x > ah[i] and F[i, j - 1] <= ah[i]: g = 1; st = x - .15 * u[i]
                    elif x < al[i] and F[i, j - 1] >= al[i]: g = -1; st = x + .15 * u[i]
            if g != 0: R[i, 0] = j; R[i, 1] = g; R[i, 2] = st; break
    return R


def mercado(x):
    s, d = x; M = B.Mkt(s, Path(d)); O, H, L, C, F = (np.asarray(v, np.float64) for v in (M.O, M.H, M.L, M.C, M.F)); u = np.asarray(M.u, float); A, Z = _movil(H, L, 60); H60 = habitual((A - Z).astype(float), M.cont); d5 = np.full(F.shape, np.nan); d5[:, 5:] = np.abs(F[:, 5:] - F[:, :-5]); M5 = habitual(d5, M.cont); hi, lo = M.rango(B.M0, 1019); ah, al = M.ayer(hi), M.ayer(lo)
    r3 = pd.Series(np.fmax.reduce([M.ayer(hi, k) for k in (1, 2, 3)]) - np.fmin.reduce([M.ayer(lo, k) for k in (1, 2, 3)])) / u; chica = (r3.rolling(250, min_periods=120).rank(pct=True) <= .2).to_numpy(); c = M.p(960); ay = (M.ayer(c) - M.ayer(c, 2)) / u; vc = M.ayer(c); f = costos.friccion_rt_puntos(CHICO[s], "base"); fa = costos.friccion_rt_puntos(CHICO[s], "adverso"); z = np.load(Path(d) / f"{s}_s.npz"); sin = np.asarray(M.O, float); hoy = B.Q.cargar_con_pasado(s).S.c16.to_numpy(float); real = pd.Series(hoy).ffill().to_numpy(); ref = real[M.ok][-1]; L_ = []; g = np.random.default_rng(3); val = np.flatnonzero(M.ok & (M.ses >= 20080101))
    for t, nt in enumerate(ENTRADA):
        for fr, (a, b) in FRANJA.items():
            R = _buscar(C, H, L, F, A, Z, H60, M5, u, ah, al, chica, t, a - B.M0, b - B.M0); i = np.flatnonzero(np.isfinite(R[:, 0]) & M.ok & (M.ses >= 20080101)); e, la = R[i, 0].astype(np.int64) + 1, R[i, 1]; dist = np.clip(la * (F[i, e - 1] - R[i, 2]) / u[i], .08, .20); 
            for ns, sal in (("16:30", np.full(len(i), FIN - B.M0)), ("3 horas", np.minimum(e + 180, FIN - B.M0))):
                X = B._ejecutar(O, H, L, C, i, e, sal, la, dist * u[i], 5); cc = []
                for _ in range(4): k = g.choice(val, len(i)); y = B._ejecutar(O, H, L, C, k, e, sal, la, dist * u[k], 5); cc.append(la * (y[:, 1] - y[:, 0]) / u[k] / dist)
                L_.append(pd.DataFrame(dict(sym=s, fecha=M.ses[i], entrada=nt, franja=fr, salida=ns, lado=la, min=e + B.M0, sal=X[:, 3] + B.M0, dist=dist, R=la * (X[:, 1] - X[:, 0]) / u[i] / dist, costo=f * real[i] / ref / u[i] / dist, adverso=fa * real[i] / ref / u[i] / dist, control=np.nanmean(cc, 0) if len(i) else np.zeros(0), fresco=la * ay[i] <= .3, a_favor=la * (F[i, e - 1] - vc[i]) > 0, usd=dist * u[i] / real[i] * ref * costos.tick_value_usd(CHICO[s]) / costos.tick_size(CHICO[s]))))
    return pd.concat(L_).dropna(subset=["R"])


def t(x): return x.mean() / x.std(ddof=1) * len(x) ** .5 if len(x) > 40 else np.nan


def main(d, sale):
    with Pool(4) as p: T = pd.concat(p.map(mercado, [(s, d) for s in CHICO], chunksize=1), ignore_index=True)
    assert all(a5_bloque(int(x)) == "DESC" for x in T.fecha.unique()); T["neto"] = T.R - T.costo; T["exceso"] = T.R - T.control; T.to_parquet(sale); f, S = [], {}; meses = np.unique(T.fecha // 100)
    for (en, fr, sa), v in T.groupby(["entrada", "franja", "salida"], sort=False):
        for cx, q in {"ninguno": v.R == v.R, "fresco": v.fresco, "a favor": v.a_favor}.items():
            for gr, ms in {"los ocho": tuple(CHICO), **GRUPO}.items():
                w = v[q & v.sym.isin(ms)]; h = w.groupby("fecha")[["R", "neto", "exceso"]].mean(); y = h.index // 10000; f.append(dict(grupo=gr, entrada=en, franja=fr, salida=sa, contexto=cx, ops=len(w), dias_mes=len(h) / len(meses), stop=w.dist.mean(), usd=w.usd.mean(), bruto=w.R.mean(), costo=w.costo.mean(), neto=w.neto.mean(), t=t(h.neto), exceso=w.exceso.mean(), t_exceso=t(h.exceso), acierto=(w.neto > 0).mean(), par=h.neto[y % 2 == 0].mean(), impar=h.neto[y % 2 == 1].mean(), antes_2018=h.neto[y < 2018].mean(), desde_2018=h.neto[y >= 2018].mean(), adverso=(w.R - w.adverso).mean()))
                if gr == "los ocho" and len(h) > 40: S[len(f) - 1] = h.neto
    K = pd.DataFrame(f); K.round(4).to_csv(DIR / "CELDAS.csv", index=False, lineterminator="\n"); P = pd.DataFrame(S); mes = pd.factorize(P.index // 100)[0]; Y = (P - P.mean()).fillna(0).to_numpy(); G = np.stack([np.bincount(mes, Y[:, k]) for k in range(Y.shape[1])], 1); se = (P.std() / P.notna().sum() ** .5 * P.notna().sum()).to_numpy(); g = np.random.default_rng(5); az = np.array([(g.choice([-1, 1], len(G)) @ G / se).max() for _ in range(4000)]); m = K.loc[list(S)].t.max()
    J = dict(celdas=len(K), pool=len(S), netos_positivos=int((K[K.grupo == "los ocho"].neto > 0).sum()), mejor_t=float(m), p_mejor=float((az >= m).mean()), liston_95=float(np.quantile(az, .95))); (DIR / "AZAR.json").write_text(json.dumps(J, indent=1) + "\n"); print(J); pd.set_option("display.width", 280); c = ["grupo", "entrada", "franja", "salida", "contexto", "ops", "dias_mes", "stop", "usd", "bruto", "costo", "neto", "t", "exceso", "t_exceso", "par", "impar", "antes_2018", "desde_2018"]; print(K[(K.grupo == "los ocho") & (K.contexto == "ninguno")][c].round(3).to_string()); print(K[K.dias_mes > 2].sort_values("t").tail(22)[c].round(3).to_string())


if __name__ == "__main__": main(*sys.argv[1:3])
