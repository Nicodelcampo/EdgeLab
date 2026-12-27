"""Cruce a ciegas de las series raras contra 16 futuros y 5 formas de operar, elegido en una mitad de los años y probado en la otra, contra series corridas en el tiempo.
Uso: ciego.py series.parquet panel.npz → CIEGO.json, ELEGIDAS.csv

K68: excluye — cada retorno vive dentro de una sesión; la sesión con cambio de contrato, la siguiente y las que siguen a un hueco quedan afuera."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.sdk import senales as S  # noqa: E402

VENT = ("noche_y_dia", "noche", "dia", "sigue_1h", "sigue_noche")


def _mercado(sym):
    M = S.cargar_con_pasado(sym, ("DESC",)); u = S.ancho_sesion(M); a, b, c, d, e = (M.primera(M.O, m, 5) for m in (-355, 565, 571, 631, 955))
    R = np.c_[e - a, b - a, e - c, np.sign(d - c) * (e - d), np.sign(b - a) * (e - c)] / u[:, None]; ok = M.pedidas() & M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]
    return pd.DataFrame(R[ok], index=M.ses[ok], columns=[f"{sym}|{v}" for v in VENT])


def panel(sal):
    with ProcessPoolExecutor(4) as ex: P = pd.concat(ex.map(_mercado, S.FUTUROS_16), axis=1).sort_index()
    np.savez(sal, x=P.to_numpy(np.float32), ses=P.index.to_numpy(), col=np.array(P.columns)); return P


def senales(ser, lag, ses, extra):
    """Tres transformaciones por tres condiciones, con el último valor publicado antes de operar. Devuelve sesiones × señal en {−1, 0, 1}."""
    f = pd.to_datetime([str(s) for s in ses]); out, nom = [], []
    for k in ser:
        x = ser[k].dropna(); z = {}
        for t, y in (("nivel", x), ("cambio", x.diff()), ("media5", x.rolling(5).mean())): p = y.shift(1).rolling(60, min_periods=40); z[t] = ((y - p.mean()) / p.std().where(lambda s: s > 1e-9)).clip(-9, 9)
        i = x.index.searchsorted(f - pd.Timedelta(days=lag[k] + extra), side="right") - 1; viejo = np.array([(f[n] - x.index[j]).days if j >= 0 else 999 for n, j in enumerate(i)]) > lag[k] + extra + 7
        for t, y in z.items():
            v = np.where(viejo, np.nan, y.to_numpy()[np.maximum(i, 0)]); alto, bajo = (v > 1), (v < -1)
            for c, g in (("alto", alto * 1.), ("bajo", bajo * 1.), ("ambos", alto * 1. - bajo)): out.append(g); nom.append(f"{k}|{t}|{c}")
    return np.array(out, np.float32).T, nom


def tes(G, R, R2, N):
    """t de cada señal contra cada retorno (suma del retorno con signo sobre la raíz de la suma de cuadrados)."""
    g2 = np.abs(G); s = G.T @ R; v = g2.T @ R2; n = g2.T @ N; t = s / np.sqrt(np.maximum(v, 1e-9)); t[n < 60] = 0; return t, s / np.maximum(n, 1), n


def cruce(Ga, Gb, R, par, esnoche, k=50):
    """Elige en una mitad y prueba en la otra, en los dos sentidos. Devuelve correlación entre mitades y promedio de prueba de las k elegidas (bruto en ATR, con signo)."""
    N = np.isfinite(R).astype(np.float32); X = np.nan_to_num(R); r = {}; T = []
    for m in (par, ~par):
        a = tes(Ga[m], X[m], X[m] ** 2, N[m]); b = tes(Gb[m], X[m], X[m] ** 2, N[m]); T.append([np.where(esnoche, p, q) for p, q in zip(a, b)])
    (t0, b0, n0), (t1, b1, n1) = T; ok = (n0 >= 60) & (n1 >= 60); r["corr"] = float(np.corrcoef(t0[ok], t1[ok])[0, 1]); r["celdas"] = int(ok.sum()); r["max_t"] = float(max(np.abs(t0[ok]).max(), np.abs(t1[ok]).max())); el = []
    r["ambas_t2"] = int((ok & (t0 * t1 > 4) & (np.abs(t0) > 2) & (np.abs(t1) > 2)).sum()); r["min_t"] = float(np.where(ok & (t0 * t1 > 0), np.minimum(np.abs(t0), np.abs(t1)), 0).max())
    for ta, tb, bb in ((t0, t1, b1), (t1, t0, b0)): i = np.argsort(-np.abs(np.where(ok, ta, 0)), axis=None)[:k]; el.append(np.sign(ta.flat[i]) * np.c_[tb.flat[i], bb.flat[i]].T)
    e = np.concatenate(el, 1); r["prueba_t"], r["prueba_atr"] = float(e[0].mean()), float(e[1].mean()); return r, (t0, b0, n0, t1, b1, n1, ok)


if __name__ == "__main__":
    P = panel(sys.argv[2]) if not Path(sys.argv[2]).exists() else None; z = np.load(sys.argv[2], allow_pickle=True); ses, col, R = z["ses"], list(z["col"]), z["x"].astype(np.float32); y = ses // 10000
    R = R - pd.DataFrame(R).groupby(y).transform("mean").to_numpy(np.float32); R = np.clip(R, -3, 3); par = y % 2 == 0; esn = np.array(["|noche" in c and "sigue" not in c for c in col])[None, :]
    D = pd.read_parquet(sys.argv[1]); lag = json.loads(Path(sys.argv[1]).with_suffix(".json").read_text()); Ga, nom = senales(D, lag, ses, 1); Gb, _ = senales(D, lag, ses, 0); real, T = cruce(Ga, Gb, R, par, esn); fam = np.array([n.split("|")[0].split("_")[0] for n in nom])
    def familias(T):
        t0, b0, n0, t1, b1, n1, ok = T; return {f: dict(celdas=int(ok[fam == f].sum()), corr=float(np.corrcoef(t0[fam == f][ok[fam == f]], t1[fam == f][ok[fam == f]])[0, 1]), min_t=float(np.where(ok & (t0 * t1 > 0), np.minimum(abs(t0), abs(t1)), 0)[fam == f].max()), ambas_t2=int((ok & (t0 * t1 > 0) & (abs(t0) > 2) & (abs(t1) > 2))[fam == f].sum())) for f in np.unique(fam)}
    fr = familias(T); rng = np.random.default_rng(20261227); nul, nf = [], []
    for s in rng.integers(100, len(ses) - 100, 300): r, Q = cruce(np.roll(Ga, s, 0), np.roll(Gb, s, 0), R, par, esn); nul.append(r); nf.append(familias(Q))
    n = pd.DataFrame(nul); out = dict(sesiones=len(ses), series=D.shape[1], senales=len(nom), real=real, nulo={k: dict(media=n[k].mean(), p95=n[k].quantile(.95), p=float((1 + (n[k] >= real[k]).sum()) / (1 + len(n)))) for k in ("corr", "max_t", "ambas_t2", "min_t", "prueba_t", "prueba_atr")}, familias={f: {**fr[f], **{"p_" + k: float((1 + sum(q[f][k] >= fr[f][k] for q in nf)) / (1 + len(nf))) for k in ("corr", "min_t", "ambas_t2")}} for f in fr})
    (DIR / "CIEGO.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"); t0, b0, n0, t1, b1, n1, ok = T; m = np.where(ok & (t0 * t1 > 0), np.minimum(abs(t0), abs(t1)), 0); i = np.argsort(-m, axis=None)[:150]; a, b = np.unravel_index(i, m.shape)
    E = pd.DataFrame(dict(senal=[nom[k] for k in a], resultado=[col[k] for k in b], t_par=t0[a, b], t_impar=t1[a, b], atr_par=b0[a, b], atr_impar=b1[a, b], n_par=n0[a, b], n_impar=n1[a, b])); E.round(3).to_csv(DIR / "ELEGIDAS.csv", index=False, lineterminator="\n")
    print(json.dumps({k: out[k] for k in ("sesiones", "series", "senales", "real", "nulo")}, indent=0)); print(pd.DataFrame(out["familias"]).T.round(3).to_string()); print(E.head(40).round(2).to_string())
