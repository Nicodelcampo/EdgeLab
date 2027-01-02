"""Qué agranda un movimiento: 20 razones conocidas al entrar, medidas sobre «seguir el movimiento del día» en 16 mercados y cuatro horas.

Uso: contextos.py MATRICES SALIDA.pkl. Se eligen en años impares y se comprueban en pares; el azar sale de correr las razones a otra fecha."""
# K68: ajusta — trabaja sobre las matrices de base.py, sin escalones de contrato.
from __future__ import annotations
import sys, pickle
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import base as B, reglas as R
from base import m, M0
from edgelab.sdk import senales as Q

CLASE = {s: c for c in (B.INDICES + ("EMD",), B.METALES, B.ENERGIA, B.BONOS, B.DIVISAS) for s in c}
RIESGO = {**{s: 1 for s in (*B.INDICES, "EMD", "NKD", "HG", "CL", "6E", "6B")}, **{s: -1 for s in ("ZN", "ZB", "6J")}}


@lru_cache(maxsize=1)
def _macro():
    from edgelab import noticias; d = noticias.cargar(); return d


def _vispera(M, x: pd.Series) -> np.ndarray:
    x = x.dropna(); k = np.searchsorted(x.index.to_numpy(), M.fecha.to_numpy(), side="left") - 1; return np.where(k >= 0, x.to_numpy(float)[np.maximum(k, 0)], np.nan)


@lru_cache(maxsize=64)
def _diario(sym):
    """Lo que ya se sabe antes de abrir la sesión, por sesión."""
    M = R.mk(sym); c = M.p(960); cp = M.ayer(c); hi, lo = M.rango(M0, m("16:59")); r = hi - lo; v = np.asarray(M.V, float); X = {}
    vix = Q._cboe(); vx = _vispera(M, vix.vix_close); X["vix_alto"] = _vispera(M, vix.vix_close.rolling(250, min_periods=120).rank(pct=True)) > 0.7
    X["vix_invertido"] = _vispera(M, (vix.vix9d_close / vix.vix_close)) > 1; X["vix_sube"] = _vispera(M, vix.vix_close / vix.vix_close.rolling(10).mean()) > 1.05
    X["comprimido"] = np.nanmean([M.ayer(r, k) for k in (1, 2, 3)], 0) / M.u < 0.8; X["vol_expande"] = np.nanmean([M.ayer(r, k) for k in (1, 2, 3)], 0) / M.u > 1.15
    X["_d1"] = (cp - M.ayer(c, 2)) / M.u; X["_d5"] = (cp - M.ayer(c, 6)) / M.u; X["_m20"] = cp - M.ventana(c, 20, "mean"); X["_m100"] = cp - M.ventana(c, 100, "mean"); X["_cp"] = cp
    X["_h20"], X["_e_h"], _ = R._extremo(M, 20, 1); X["_l20"], X["_e_l"], _ = R._extremo(M, 20, -1)
    o = np.searchsorted(M.fecha.to_numpy(), R._vencimientos()["is_monthly_opex"].to_numpy()); post, pre = np.zeros(len(c), bool), np.zeros(len(c), bool)
    for k in range(1, 5): i = o + k; post[i[i < len(c)]] = True
    for k in range(0, 5): i = o - k; pre[i[(i >= 0) & (i < len(c))]] = True
    X["post_venc"], X["semana_venc"] = post, pre
    try: q = R._carga(sym, 156); k = np.searchsorted(q.index.to_numpy(), M.fecha.to_numpy(), side="left") - 1; X["_cot"] = np.where(k >= 0, q.to_numpy()[np.maximum(k, 0)], np.nan)
    except StopIteration: X["_cot"] = np.full(len(c), np.nan)
    V = np.cumsum(v, 1).astype(np.float32); X["_V"] = V; X["_Vh"] = {}; return X


def razones(sym: str, fila: np.ndarray, ent: np.ndarray, lado: np.ndarray, fdia: np.ndarray | None = None) -> pd.DataFrame:
    """Razones por operación, conocidas al minuto `ent`. `fdia` cambia la sesión de donde salen las razones diarias (azar)."""
    M = R.mk(sym); X = _diario(sym); i = np.asarray(fila); d = i if fdia is None else fdia; g = np.asarray(lado, float); e = np.asarray(ent, int); p = np.asarray(M.F[i, e - M0 - 1], float); u = M.u[i]; Z = {}
    for k in ("vix_alto", "vix_invertido", "vix_sube", "comprimido", "vol_expande", "post_venc", "semana_venc"): Z[k] = X[k][d]
    Z["ayer_a_favor"] = g * X["_d1"][d] > 0.3; Z["ayer_en_contra"] = g * X["_d1"][d] < -0.3; Z["semana_a_favor"] = g * X["_d5"][d] > 1; Z["tendencia_20"] = g * X["_m20"][d] > 0; Z["tendencia_100"] = g * X["_m100"][d] > 0
    q = X["_cot"][d]; Z["cargados_en_contra"] = np.where(g > 0, q <= 0.2, q >= 0.8)
    niv = np.where(g > 0, X["_h20"][i], X["_l20"][i]); ed = np.where(g > 0, X["_e_h"][i], X["_e_l"][i]); f = g * (niv - p) / u; Z["stops_cerca"] = (f > 0) & (f < 0.3) & (ed >= 5); Z["paso_extremo"] = f < 0
    mov = g * (p - X["_cp"][i]) / u; Z["mov_grande"] = mov > 0.6
    for a in np.unique(e):
        if a not in X["_Vh"]: X["_Vh"][a] = M.ventana(X["_V"][:, a - M0 - 1], 20, "mean", 10)
    vr = X["_V"][i, e - M0 - 1] / np.array([X["_Vh"][a][j] for a, j in zip(e, i)]); Z["volumen_alto"] = vr > 1.3; Z["volumen_bajo"] = vr < 0.8
    hh, ll = np.full(len(i), np.nan), np.full(len(i), np.nan)
    for a in np.unique(e): h, l = M.rango(M0, int(a)); w = e == a; hh[w], ll[w] = h[i[w]], l[i[w]]
    Z["en_el_extremo"] = np.where(g > 0, (p - ll) / (hh - ll), (hh - p) / (hh - ll)) > 0.85
    par = [s for s in CLASE.get(sym, ()) if s != sym]; n = np.zeros(len(i)); k = np.zeros(len(i))
    for s in par: Y = R.mk(s); j = np.searchsorted(Y.ses, M.ses[i]); j = np.minimum(j, len(Y.ses) - 1); ok = Y.ses[j] == M.ses[i]; z = (np.asarray(Y.F[j, e - M0 - 1], float) - Y.ayer(Y.p(960))[j]) / Y.u[j]; z = np.where(ok, z, np.nan); n += np.isfinite(z); k += np.nan_to_num(g * z) > 0.3
    Z["pares_confirman"] = (n > 0) & (k >= np.maximum(1, 0.6 * n))
    if sym in RIESGO and sym not in B.INDICES + ("EMD", "NKD"):
        Y = R.mk("ES"); j = np.minimum(np.searchsorted(Y.ses, M.ses[i]), len(Y.ses) - 1); z = np.where(Y.ses[j] == M.ses[i], (np.asarray(Y.F[j, e - M0 - 1], float) - Y.ayer(Y.p(960))[j]) / Y.u[j], np.nan); Z["bolsa_confirma"] = g * RIESGO[sym] * z > 0.3
    elif sym in B.INDICES + ("EMD", "NKD"):
        k = 0
        for s in ("ZN", "6J", "HG", "CL"): Y = R.mk(s); j = np.minimum(np.searchsorted(Y.ses, M.ses[i]), len(Y.ses) - 1); z = np.where(Y.ses[j] == M.ses[i], (np.asarray(Y.F[j, e - M0 - 1], float) - Y.ayer(Y.p(960))[j]) / Y.u[j], np.nan); k = k + (np.nan_to_num(g * RIESGO[s] * z) > 0.1)
        Z["bolsa_confirma"] = k >= 3
    else: Z["bolsa_confirma"] = np.zeros(len(i), bool)
    return pd.DataFrame({k: np.asarray(v, bool) for k, v in Z.items()})


def costo_hoy(T: pd.DataFrame) -> pd.Series:
    """Costo en ATR de los últimos años DESC de cada mercado: lo que se paga hoy, no con los precios de 2009."""
    c = T[T.fecha >= 20230101].groupby("sym").costo.median(); return T.sym.map(c).fillna(T.costo)


def universo(sym):
    M = R.mk(sym); cp = M.ayer(M.p(960)); L = []
    for h in ("10:00", "11:00", "12:30", "14:00"):
        a = m(h); mov = (M.p(a) - cp) / M.u; q = np.flatnonzero(np.abs(mov) >= 0.3); t = B.operar(M, q, a, R.FIN, np.sign(mov[q]), 0.5).assign(hora=h); i = np.searchsorted(M.ses, t.fecha.to_numpy())
        Z = razones(sym, i, np.full(len(t), a), t.lado.to_numpy()); L.append(pd.concat([t.reset_index(drop=True), Z.add_prefix("z_")], axis=1))
    return pd.concat(L, ignore_index=True)


if __name__ == "__main__":
    with Pool(4) as p: U = pd.concat(p.map(universo, B.TODOS, chunksize=1), ignore_index=True)
    U["hoy"] = costo_hoy(U); pickle.dump(U, open(sys.argv[2], "wb")); K = [c for c in U if c.startswith("z_")]; y = U.fecha // 10000; F = []
    print("universo", len(U), "bruto", round(U.bruto.mean(), 4), "t", round(B.t_dia(U.bruto, U.fecha), 2), "costo", round(U.costo.mean(), 4), "costo hoy", round(U.hoy.mean(), 4))
    for k in K:
        r = dict(razon=k[2:], n=int(U[k].sum()))
        for nom, w in (("imp", y % 2 == 1), ("par", y % 2 == 0), ("de18", y >= 2018)):
            a, b = U[w & U[k]], U[w & ~U[k]]; r["b_" + nom] = a.bruto.mean(); r["dif_" + nom] = a.bruto.mean() - b.bruto.mean(); r["t_" + nom] = r["dif_" + nom] / np.hypot(a.bruto.mean() / B.t_dia(a.bruto, a.fecha), b.bruto.mean() / B.t_dia(b.bruto, b.fecha))
        F.append(r)
    pd.set_option("display.width", 250); print(pd.DataFrame(F).sort_values("t_imp", ascending=False).to_string(index=False, float_format="%.3f"))
    S = pd.DataFrame(F); print("correlación entre impares y pares de lo que agrega cada razón:", round(np.corrcoef(S.t_imp, S.t_par)[0, 1], 2)); buenas = S[S.t_imp > 1].razon.tolist(); malas = S[S.t_imp < -1].razon.tolist(); print("a favor:", buenas, "\nen contra:", malas)
    v = sum(U["z_" + k].astype(int) for k in buenas) - sum(U["z_" + k].astype(int) for k in malas); U["votos"] = v
    for nom, w in (("impares (elige)", y % 2 == 1), ("pares (examen)", y % 2 == 0), ("pares desde 2018", (y % 2 == 0) & (y >= 2018))):
        print(nom); g = U[w].groupby(U.votos.clip(-3, 5)); print(pd.DataFrame(dict(n=g.size(), bruto=g.bruto.mean(), t=g.apply(lambda x: B.t_dia(x.bruto, x.fecha)), neto=g.apply(lambda x: (x.bruto - x.costo).mean()), neto_hoy=g.apply(lambda x: (x.bruto - x.hoy).mean()))).T.to_string(float_format="%.3f"))
