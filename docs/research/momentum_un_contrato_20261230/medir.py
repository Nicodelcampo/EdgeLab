"""K68: ajusta — matrices de base.py; entra y sale en la misma sesión. Las seis de momentum en un contrato por día. Uso: medir.py MATRICES, después de `queda_por_devolver_20261230/momentum.py` (deja momentum6.pkl). Sólo DESC. RECORRIDO: motivo"""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; _s = spec_from_file_location("base_mom", AQ.parent / "momentum_con_motivo_20261226/base.py"); B = module_from_spec(_s); sys.modules["base_mom"] = B; _s.loader.exec_module(B)
from edgelab.sdk import en_cuenta as EC, senales as S  # noqa: E402
from edgelab.sdk.tanda import primeras_del_dia  # noqa: E402
ORDEN = ("RTY", "YM", "ES"); STOP = .5; SORTEOS = 500


def peor(K, T):
    """Lo peor en contra desde la entrada hasta la salida, en rangos, con tope en el stop."""
    r = np.zeros(len(T))
    for k, (s, f, e, z, g, p, u) in enumerate(zip(T.sym, T.fecha, T.ent.astype(int), T.sal.astype(int), T.lado, T.pe, T.u)):
        M = K[s]; i = np.searchsorted(M.ses, f); w = np.asarray((M.L if g > 0 else M.H)[i, e - B.M0:z - B.M0 + 1], float); r[k] = np.nanmax(np.r_[0., -g * (w - p) / u])
    return np.minimum(r, np.maximum(STOP, -T.bruto.to_numpy()))


def dolares(K, Q, T):
    T = T.assign(mae=peor(K, T), unidad=T.u, clase="EVENTO", mercado=T.sym); return pd.concat([EC.en_dolares(Q[s], {}, x) for s, x in T.groupby("sym")]).sort_values(["fecha", "ent"])


def placebo(K, T, az):
    """Neto medio con cada aviso llevado a otro día del mismo año, con el mismo mercado, hora, lado y stop."""
    L = np.zeros(SORTEOS); n = np.zeros(SORTEOS)
    for s, x in T.groupby("sym"):
        M = K[s]; ok = np.flatnonzero(M.ok); a = M.ses[ok] // 10000; F = np.empty((SORTEOS, len(x)), np.int64)
        for y in np.unique(x.fecha // 10000): q = (x.fecha // 10000 == y).to_numpy(); F[:, q] = az.choice(ok[a == y], (SORTEOS, q.sum()))
        R = B.operar(M, F.ravel(), np.tile(x.ent.to_numpy(int), SORTEOS), 955, np.tile(x.lado.to_numpy(), SORTEOS), STOP); k = R.index.to_numpy() // len(x); L += np.bincount(k, R.bruto - R.costo, SORTEOS); n += np.bincount(k, minlength=SORTEOS)
    return L / n


def fila(que, T, D, queda, pl=None):
    y = T.fecha // 10000; e = lambda a, b: T.neto[(y >= a) & (y <= b)].mean(); d = D.assign(n=D.neto * D.usd).groupby("fecha").n.sum()
    r = dict(que=que, ops=len(T), compras=(T.lado > 0).mean(), bruto=T.bruto.mean(), neto=T.neto.mean(), t=B.t_dia(T.neto, T.fecha), antes18=e(0, 2017), a18_19=e(2018, 2019), a20_22=e(2020, 2022), a23_26=e(2023, 2026), usd_sin_10=np.sort(d)[:-10].mean())
    if pl is not None: r |= dict(placebo=pl.mean(), p=(1 + (pl >= T.neto.mean()).sum()) / (1 + len(pl)))
    j = EC.juzgar(D, queda) or {}; return r | {k: j.get(k) for k in ("dias_mes", "bruto_usd", "neto_usd", "desvio_usd", "t", "corr_orb", "con_orb_neto", "con_orb_pierde", "veredicto") if k != "t"}


def principal(d):
    X = pd.read_pickle(d / "momentum6.pkl"); X = X[X.sym.isin((*ORDEN, "NQ"))]; K = {s: B.Mkt(s, d) for s in (*ORDEN, "NQ")}; Q = {s: S.cargar_con_pasado(s, ("DESC",)) for s in K}; E, C = X[X.clase == 1], X[X.clase == 0]; az = np.random.default_rng(30); q = EC.conservacion()["otra"]
    ctx, sin = E[E.contexto == 1], lambda x: x[x.sym != "NQ"]; V = {"A, principal": primeras_del_dia(sin(ctx), ORDEN), "B, sin contexto": primeras_del_dia(sin(E), ORDEN), "C, con Nasdaq": primeras_del_dia(ctx, ("NQ", *ORDEN)), "E, hasta dos": primeras_del_dia(sin(ctx), ORDEN, 2), "control sin motivo, con contexto": primeras_del_dia(sin(C[C.contexto == 1]), ORDEN)}; F = []
    for n, T in V.items(): D = dolares(K, Q, T); F.append(fila(n, T, D, q, placebo(K, T, az))); D.assign(neto_usd=D.neto * D.usd).to_pickle(d / f"unc_{n[0]}.pkl")
    D = dolares(K, Q, V["A, principal"]); k = np.clip(240 // (STOP * D.usd), 1, 20); D = D.assign(usd=D.usd * k, costo_usd=D.costo_usd * k); F.insert(3, fila("D, riesgo parejo", V["A, principal"], D, q)); print("contratos en D:", k.describe().round(1).to_dict())
    for r in sorted(V["A, principal"].regla.unique()): T = V["A, principal"].query("regla == @r"); F.append(fila("en A: " + r, T, dolares(K, Q, T), q))
    F = pd.DataFrame(F).round(4); F.to_csv(AQ / "TABLA.csv", index=False); pd.set_option("display.width", 330); print(F.round(3).to_string())


if __name__ == "__main__": principal(Path(sys.argv[1]))
