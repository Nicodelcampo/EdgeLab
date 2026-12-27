"""Fechas con gente obligada contra los demás días. Uso: fechas.py → CELDAS.csv, POR_MERCADO.csv, AZAR.json. Sólo DESC.

K68: excluye — «ayer» no se usa tras empalme ni hueco; cada retorno vive dentro de una sesión, de un solo contrato."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.sdk import fichas as F, senales as S  # noqa: E402

I5 = ("ES", "NQ", "YM", "RTY", "EMD"); FORMAS = ("compra_noche", "compra_rueda", "compra_todo", "rueda_sigue_ayer", "rueda_sigue_noche", "todo_sigue_ayer")
MERC = {"ROLL_INDICE": ("CL", "NG", "GC", "SI", "HG"), "AVISO": ("GC", "SI", "HG", "ZN", "ZB"), "VENCE_ENERGIA": ("CL", "NG"), "ROLL_ACCIONES": I5, "ROLL_DIVISAS": ("6E", "6B", "6J"), "REBAL_SP": I5, "REBAL_SP_LUNES": I5, "RUSSELL": ("RTY", "EMD", "ES", "NQ"), "MSCI": (*I5, "NKD"), "VIX_VENCE": I5, "COLLAR": ("ES", "NQ", "YM"), "IMPUESTOS": (*I5, "ZN", "ZB"), "JAPON": ("6J", "NKD"), "OPCIONES_METAL": ("GC", "SI", "HG")}


def calendario(h):
    """h: días hábiles (fechas ordenadas). Devuelve {(fecha, mercado): conjunto de sesiones}."""
    h = pd.DatetimeIndex(h); pos = lambda d: int(h.searchsorted(pd.Timestamp(d), "right")) - 1; dias = lambda i, a, b: h[max(i + a, 0):max(i + b + 1, 0)]; E = {}
    def pon(k, m, d): E.setdefault((k, m), set()).update(int(x.strftime("%Y%m%d")) for x in d)
    def nth(a, m, wd, n): d = pd.Timestamp(a, m, 1); return d + pd.Timedelta(days=(wd - d.weekday()) % 7 + 7 * (n - 1))
    for p in pd.period_range(h[0], h[-1] + pd.offsets.MonthEnd(2), freq="M"):
        a, m = p.year, p.month; ini, fin = p.start_time.normalize(), p.end_time.normalize(); q = h[(h >= ini) & (h <= fin)]
        if fin > h[-1]: continue
        for s in MERC["ROLL_INDICE"]: pon("ROLL_INDICE", s, q[4:9])
        sig = m % 12 + 1; u = pos(fin)
        for s, mm in (("GC", (2, 4, 6, 8, 12)), ("SI", (3, 5, 7, 9, 12)), ("HG", (3, 5, 7, 9, 12)), ("ZN", (3, 6, 9, 12)), ("ZB", (3, 6, 9, 12))):
            if sig in mm: pon("AVISO", s, dias(u, -3, -1))
        for s in ("GC", "SI", "HG"): pon("OPCIONES_METAL", s, dias(u, -5, -3))
        k = pos(pd.Timestamp(a, m, 25)); k -= h[k] == pd.Timestamp(a, m, 25); hab = pd.Timestamp(a, m, 25) in h; ult = k - 2 if hab else k - 3   # CL: 3 hábiles antes del 25; si no es hábil, del hábil previo
        pon("VENCE_ENERGIA", "CL", dias(ult, -5, -1)); pon("VENCE_ENERGIA", "NG", dias(u - 2, -5, -1)); v3 = nth(a, m, 4, 3)
        if m in (3, 6, 9, 12):
            j = v3 - pd.Timedelta(days=8); mx = nth(a, m, 2, 3) - pd.Timedelta(days=2)
            for s in I5: pon("ROLL_ACCIONES", s, h[(h >= j) & (h <= j + pd.Timedelta(days=6))]); pon("REBAL_SP", s, [h[pos(v3)]]); pon("REBAL_SP_LUNES", s, [h[pos(v3) + 1]])
            for s in MERC["ROLL_DIVISAS"]: pon("ROLL_DIVISAS", s, dias(pos(mx), -5, -1))
            for s in MERC["COLLAR"]: pon("COLLAR", s, q[-3:])
        if m == 6:
            for s in MERC["RUSSELL"]: pon("RUSSELL", s, dias(pos(nth(a, 6, 4, 4)), -4, 0))
        if m in (2, 5, 8, 11):
            for s in MERC["MSCI"]: pon("MSCI", s, q[-1:])
        n = ini + pd.offsets.MonthBegin(1); w = pos(nth(n.year, n.month, 4, 3) - pd.Timedelta(days=30))
        for s in I5: pon("VIX_VENCE", s, dias(w, -1, 0))
        if m in (1, 4, 6, 9):
            for s in MERC["IMPUESTOS"]: pon("IMPUESTOS", s, dias(pos(pd.Timestamp(a, m, 15)), -2, 0))
        if m == 3:
            for s in MERC["JAPON"]: pon("JAPON", s, q[-5:])
    return E


def mercado(sym):
    M = S.cargar_con_pasado(sym, ("DESC",)); at = np.asarray(S.ancho_sesion(M), float); a, b, c, d = M.primera(M.O, -355, 5), M.primera(M.O, 570, 5), M.primera(M.O, 571, 5), M.primera(M.O, 955, 5); cc = M.S.c16.to_numpy(float); ay = M.previo(np.sign(cc / np.where(M.empalme, np.nan, M.previo(cc)) - 1))
    ay[M.empalme] = np.nan; n, r, t = (b - a) / at, (d - c) / at, (d - a) / at; X = np.c_[n, r, t, r * ay, r * np.sign(b - a), t * ay]; X[~M.pedidas()] = np.nan; return M.ses, X, F.costo_puntos(sym, "base") / at


def tabla(L, E, celdas, corr=0, ses=None):
    """Exceso por celda y día (media entre mercados)."""
    out = {}
    for k in MERC:
        P = []
        for s in MERC[k]:
            i, X, _, y = L[s]; ev = ses[np.minimum(np.flatnonzero(np.isin(ses, list(E[k, s]))) + corr, len(ses) - 1)] if corr else np.fromiter(E[k, s], np.int64); q = np.isin(i, ev)
            m = pd.DataFrame(np.where(q[:, None], np.nan, X)).groupby(y).transform("mean").to_numpy(); P.append(pd.DataFrame((X - m)[q], index=i[q]))
        out[k] = pd.concat(P).groupby(level=0).mean()
    return out


def te(d): n = np.isfinite(d).sum(); return np.nanmean(d) / np.nanstd(d) * n ** .5 if n > 20 else np.nan


def _azar(c): T = tabla(G_["L"], G_["E"], None, c, G_["ses"]); return [[te(T[k][j].to_numpy()) for j in range(6)] for k in MERC]


G_ = {}
if __name__ == "__main__":
    sy = sorted({s for v in MERC.values() for s in v})
    with ProcessPoolExecutor(4) as ex: R = dict(zip(sy, ex.map(mercado, sy)))
    ses = np.unique(np.concatenate([R[s][0] for s in ("ES", "ZN", "GC")])); f = pd.to_datetime(pd.Series(ses).astype(str)); hab = f[f.dt.dayofweek < 5]; E = calendario(hab); ses = hab.dt.strftime("%Y%m%d").astype(int).to_numpy(); G_.update(L={s: (i, X, c, i // 10000) for s, (i, X, c) in R.items()}, E=E, ses=ses); T = tabla(G_["L"], E, None); fil, por = [], []
    with ProcessPoolExecutor(4) as ex: N = np.array(list(ex.map(_azar, np.random.default_rng(8).integers(-1500, 1500, 500), chunksize=10)))
    mx = np.nanmax(np.abs(N), (1, 2))
    for a, k in enumerate(MERC):
        d = T[k]; y = d.index.to_numpy() // 10000
        for j, fo in enumerate(FORMAS):
            x = d[j].to_numpy(); ops = []; cos = []
            for s in MERC[k]:
                i, X, c, _ = G_["L"][s]; q = np.isin(i, list(E[k, s])) & np.isfinite(X[:, j]); ops.append(X[q, j]); cos.append(c[q]); por.append(dict(fecha=k, forma=fo, mercado=s, ops=int(q.sum()), bruto=X[q, j].mean(), costo=c[q].mean(), t=te(X[q, j])))
            o, c = np.concatenate(ops), np.concatenate(cos); t = te(x); sg = np.sign(np.nanmean(x)); fil.append(dict(fecha=k, forma=fo, dias=int(np.isfinite(x).sum()), ops=len(o), bruto=o.mean(), exceso=np.nanmean(x), costo=c.mean(), neto_mejor_lado=sg * o.mean() - c.mean(), t=t, p_celda=np.nanmean(np.abs(N[:, a, j]) >= abs(t)), p_mejor=np.mean(mx >= abs(t)), par=np.nanmean(x[y % 2 == 0]), impar=np.nanmean(x[y % 2 == 1]), hasta_2016=np.nanmean(x[y < 2017]), desde_2017=np.nanmean(x[y >= 2017])))
    C = pd.DataFrame(fil); C.round(4).to_csv(DIR / "CELDAS.csv", index=False, lineterminator="\n"); pd.DataFrame(por).round(4).to_csv(DIR / "POR_MERCADO.csv", index=False, lineterminator="\n"); J = dict(celdas=len(C), con_t_mayor_2=int((C.t.abs() > 2).sum()), azar_con_t_mayor_2=float(np.mean(np.nansum(np.abs(N) > 2, (1, 2)))), liston_95=float(np.quantile(mx, .95)), p_mejor=float(C.p_mejor.min())); (DIR / "AZAR.json").write_text(json.dumps(J, indent=1) + "\n"); print(J)
    pd.set_option("display.width", 260); print(C.reindex(C.t.abs().sort_values(ascending=False).index).head(26).round(3).to_string()); print({k: sorted(E[k, MERC[k][0]])[-4:] for k in MERC})
