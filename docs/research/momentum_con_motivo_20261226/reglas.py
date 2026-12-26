"""Las doce reglas de IDEAS.md. COT_LEGADO = tabla pública «legacy» de la CFTC en CSV. Cada una recibe el mercado y sus parámetros y devuelve operaciones con motivo (clase 1) y de control (clase 0).

Uso: reglas.py MATRICES SALIDA.pkl [base|grilla] [REGLA ...]"""
# K68: ajusta — trabaja sobre las matrices de base.py, sin escalones de contrato; la sesión del empalme y la siguiente no se operan.
from __future__ import annotations
import sys, os, pickle, itertools
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import base as B
from base import m, M0, Mkt, operar
from edgelab.sdk import cot as COT, senales as Q

DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
FIN = m("15:55")


@lru_cache(maxsize=6)
def mk(sym: str) -> Mkt: return Mkt(sym, DIR)


def en(M: Mkt, ses: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Serie de otro mercado puesta en las sesiones de M (misma fecha)."""
    return pd.Series(x, index=ses).reindex(M.ses).to_numpy(float)


def cruce(M: Mkt, nivel: np.ndarray, g: int, a: int, b: int) -> np.ndarray:
    """Primer minuto de [a, b) en que el precio pasa `nivel` hacia g, si no lo había pasado antes en la sesión; -9999 si no hay."""
    X = M.H if g > 0 else M.L; w = np.asarray(X[:, a - M0:b - M0], float); hi, lo = M.rango(M0, a); antes = (hi > nivel) if g > 0 else (lo < nivel)
    T = g * (w - nivel[:, None]) > 0; return np.where(T.any(1) & ~antes & np.isfinite(nivel), a + T.argmax(1), -9999)


def abre(M: Mkt) -> int: return m("09:31") if M.sym in (*B.INDICES, "EMD", "NKD") else m("08:21")


def armar(M, act, ctrl, lado, ent, sal, stop, tol=5):
    """Une con motivo y control; `ent` puede ser un minuto por sesión."""
    act, ctrl = np.asarray(act, bool), np.asarray(ctrl, bool); q = np.flatnonzero((act | ctrl) & np.isfinite(lado)); e = np.broadcast_to(ent, len(M.ses))
    return operar(M, q, e[q], sal, np.asarray(lado)[q], stop, act[q].astype(int), tol)


def control_vol(M, dias=20, z=1.0, ent="09:31", tope=1.5, stop=0.5):
    c = M.p(960); r = (c - M.ayer(c)) / M.ayer(c); vol = pd.Series(r).rolling(dias, min_periods=dias // 2).std().to_numpy() * 252 ** .5
    w = np.minimum(tope, 0.12 / vol); d = w - M.ayer(w); s = M.ayer(d / M.ventana(d, 250, "std", 120)); act = np.abs(s) > z
    return armar(M, act, np.isfinite(s) & (np.abs(s) < 0.5) & (s != 0), np.sign(s), m(ent), FIN, stop)


def giro_tendencia(M, medias=(10, 20, 50, 100, 200), cruces=2, hora="11:00", minimo=0.3, stop=0.5):
    c = M.p(960); cp = M.ayer(c); p = M.p(m(hora)); X = np.array([M.ventana(c, n, "mean") for n in medias]); d = (np.sign(p - X) - np.sign(cp - X)).sum(0) / 2; mov = (p - cp) / M.u
    g = np.sign(mov); grande = np.abs(mov) >= minimo; return armar(M, grande & (d * g >= cruces), grande & (d == 0), g, m(hora), FIN, stop)


def cierre_apalancados(M, ent="15:30", corte=0.67, mov_min=0.3, stop=0.35, sal="15:59"):
    c = M.p(960); cp = M.ayer(c); p = M.p(m(ent)); mov = (p - cp) / cp; v = np.asarray(M.V[:, m("15:30") - M0:m("16:00") - M0], float).sum(1); hab = M.ventana(v, 20, "mean", 10) * cp
    f = np.abs(mov) * 1e12 / hab; r = pd.Series(f); alto = f >= r.shift(1).rolling(250, min_periods=120).quantile(corte).to_numpy(); bajo = f < r.shift(1).rolling(250, min_periods=120).quantile(1 - corte).to_numpy()
    g = np.sign(mov); return armar(M, alto & (np.abs(p - cp) / M.u >= mov_min), bajo, g, m(ent), m(sal), stop)


def _extremo(M, n, g):
    """Extremo de las n sesiones previas y hace cuántas sesiones se hizo."""
    hi, lo = M.rango(M0, m("16:59")); x = hi if g > 0 else -lo; W = np.array([M.ayer(x, 1)] + [None] * (n - 1), dtype=object); cols = [M.ayer(x, 1)]
    for _ in range(n - 1): cols.append(M.ayer(cols[-1], 1))
    W = np.array(cols); ok = np.isfinite(W).sum(0) >= n * 0.9; Z = np.where(np.isfinite(W), W, -np.inf); return np.where(ok, g * Z.max(0), np.nan), Z.argmax(0) + 1, W


def stops_viejos(M, n=20, edad=5, hasta="14:00", stop=0.5):
    S = []
    for g in (1, -1):
        niv, ed, W = _extremo(M, n, g); t = cruce(M, niv, g, abre(M), m(hasta)); S.append(armar(M, (t > -9999) & (ed >= edad), (t > -9999) & (ed <= 2), np.full(len(t), g), t + 1, FIN, stop))
    return pd.concat(S)


@lru_cache(maxsize=32)
def _carga(sym, semanas):
    d = pd.read_csv(os.environ["COT_LEGADO"], usecols=["report_date_as_yyyy_mm_dd", "cftc_contract_market_code", "open_interest_all", "noncomm_positions_long_all", "noncomm_positions_short_all"], dtype={"cftc_contract_market_code": str})
    cod = next(v[sym] for v in COT.CODIGOS.values() if sym in v); d = d[d.cftc_contract_market_code.str.strip().isin(cod)]; d["f"] = pd.to_datetime(d.report_date_as_yyyy_mm_dd.str[:10]); d = d[d.f < "2026-09-23"].sort_values("open_interest_all").drop_duplicates("f", keep="last").set_index("f").sort_index()
    x = ((d.noncomm_positions_long_all - d.noncomm_positions_short_all) / d.open_interest_all).dropna(); r = x.rolling(semanas, min_periods=semanas // 2).rank(pct=True)
    for a, b in COT.CON_ATRASO: r = r[(r.index < a) | (r.index > b)]
    r.index = r.index + pd.to_timedelta(6 - r.index.dayofweek, unit="D"); return r[~r.index.duplicated(keep="last")]


def squeeze_cot(M, n=5, corte=0.2, semanas=156, hasta="14:00", stop=0.5):
    r = _carga(M.sym, semanas); k = np.searchsorted(r.index.to_numpy(), M.fecha.to_numpy(), side="left") - 1; edad = (M.fecha.to_numpy() - r.index.to_numpy()[np.maximum(k, 0)]) / np.timedelta64(1, "D"); v = np.where((k >= 0) & (edad <= 5), r.to_numpy()[np.maximum(k, 0)], np.nan); S = []
    for g in (1, -1):
        niv, _, _ = _extremo(M, n, g); t = cruce(M, niv, g, abre(M), m(hasta)); contra = v <= corte if g > 0 else v >= 1 - corte
        S.append(armar(M, (t > -9999) & contra, (t > -9999) & np.isfinite(v) & ~contra, np.full(len(t), g), t + 1, FIN, stop))
    return pd.concat(S)


def margen(M, golpe=1.5, ent="08:21", sal="15:55", lado=0, stop=0.5):
    c = M.p(960); d = M.ayer((c - M.ayer(c)) / M.u); q = np.isfinite(d) & ((lado == 0) | (np.sign(d) == lado)); return armar(M, q & (np.abs(d) >= golpe), q & (np.abs(d) < 0.75) & (d != 0), np.sign(d), m(ent), m(sal), stop)


def noche_atrapada(M, noche=0.3, hasta="12:00", nivel="cierre", stop=0.5):
    cp = M.ayer(M.p(960)); d = (M.p(570) - cp) / M.u; ab = M.p(m("18:06")); niv = cp if nivel == "cierre" else ab; S = []
    for g in (1, -1):                                            # la noche fue hacia -g y se da vuelta hacia g
        X = M.H if g > 0 else M.L; w = np.asarray(X[:, 570 - M0:m(hasta) - M0], float); T = g * (w - niv[:, None]) > 0; t = np.where(T.any(1), 570 + T.argmax(1), -9999); q = (t > 570)
        S.append(armar(M, q & (-g * d >= noche), q & (-g * d > 0.05) & (-g * d < 0.2), np.full(len(t), g), t + 1, FIN, stop))
    return pd.concat(S)


@lru_cache(maxsize=1)
def _vencimientos():
    d = pd.read_parquet(Q.raiz_datos() / "m1nt8" / "us_market_events_calendar_2006_2026.parquet"); d = d[d.index < "2026-10-01"]; return {k: pd.DatetimeIndex(d.index[d[k].astype(bool)]) for k in ("is_monthly_opex", "is_vix_expiry")}


def post_vencimiento(M, desde=1, hasta=4, hora="10:30", minimo=0.3, stop=0.5):
    v = np.searchsorted(M.fecha.to_numpy(), _vencimientos()["is_monthly_opex"].to_numpy()); q = np.zeros(len(M.ses), bool)
    for k in range(desde, hasta + 1): i = v + k; q[i[(i >= 0) & (i < len(q))]] = True
    mov = (M.p(m(hora)) - M.ayer(M.p(960))) / M.u; g = np.abs(mov) >= minimo; return armar(M, g & q, g & ~q, np.sign(mov), m(hora), FIN, stop)


def cobertura_diaria(M, minimo=0.5, ent="10:00", sal="11:00", desde="11:00", stop=0.5):
    E = mk("ES"); r = (E.p(m(ent)) - E.ayer(E.p(m(desde)))) / E.u; x = en(M, E.ses, r); return armar(M, np.abs(x) >= minimo, np.abs(x) < 0.25, np.sign(x), m(ent), m(sal), stop)


def acuerdo(M, hora="10:00", minimo=0.25, votos=3, stop=0.5):
    N = 0; a = m(hora)
    for s, g in (("ZN", -1), ("6J", -1), ("HG", 1), ("CL", 1)): X = mk(s); z = g * (X.p(a) - X.ayer(X.p(960))) / X.u; N = N + np.nan_to_num(np.sign(np.where(np.abs(z) > 0.1, en(M, X.ses, z), 0)) if len(z) == len(M.ses) else _signo(M, X, z))
    E = mk("ES"); e = en(M, E.ses, (E.p(a) - E.ayer(E.p(960))) / E.u); g = np.sign(e); G = np.abs(e) >= minimo; return armar(M, G & (N * g >= votos), G & (N * g <= 0), g, a, FIN, stop)


def _signo(M, X, z): return np.sign(en(M, X.ses, np.where(np.abs(z) > 0.1, z, np.where(np.isfinite(z), 0.0, np.nan))))


def retroceso_vwap(M, tend=0.4, corte="11:00", hasta="14:30", stop=0.3):
    a, b = m(corte), m(hasta); w = slice(570 - M0, b - M0); C, V = np.nan_to_num(np.asarray(M.C[:, w], float)), np.asarray(M.V[:, w], float); V = np.where(C != 0, V, 0); W = np.cumsum(C * V, 1) / np.maximum(np.cumsum(V, 1), 1e-9)
    F = np.asarray(M.F[:, w], float); p = M.p(a); d = (p - M.F[:, 570 - M0]) / M.u; g = np.sign(d); j1, j2 = m("10:00") - 570, a - 570; firme = (g[:, None] * (F[:, j1:j2] - W[:, j1:j2]) > 0).all(1)
    X = np.where(g[:, None] > 0, M.L[:, w], M.H[:, w]).astype(float); T = g[:, None] * (X[:, j2:] - W[:, j2 - 1:-1]) <= 0; hay = T.any(1); t = np.where(hay, a + T.argmax(1), -9999)
    return armar(M, hay & firme & (np.abs(d) >= tend), hay & (np.abs(d) < 0.2) & (d != 0), g, t + 1, FIN, stop)


def margen_japon(M, golpe=1.0, ent="18:05", sal="02:00", signo=1, stop=0.5):
    c = M.p(960); d = M.ayer((c - M.ayer(c)) / M.u); return armar(M, signo * d >= golpe, -signo * d >= golpe, np.sign(d), m(ent), m(sal), stop, 15)


COTM = ("ES", "NQ", "YM", "RTY", "EMD", *B.METALES, *B.ENERGIA, *B.BONOS, *B.DIVISAS)
REGLAS = dict(CONTROL_VOL=(control_vol, B.INDICES, dict(dias=(10, 20, 40), z=(0.5, 1.0, 1.5), ent=("09:31", "13:00", "18:05"))),
              GIRO_TENDENCIA=(giro_tendencia, B.TODOS, dict(cruces=(1, 2, 3), hora=("10:00", "11:00", "13:00"), minimo=(0.2, 0.3, 0.5))),
              CIERRE_APALANCADOS=(cierre_apalancados, B.INDICES, dict(ent=("14:30", "15:00", "15:30", "15:45"), corte=(0.5, 0.67, 0.8), mov_min=(0.0, 0.3, 0.6))),
              STOPS_VIEJOS=(stops_viejos, B.TODOS, dict(n=(10, 20, 50), edad=(3, 5, 10), hasta=("11:00", "14:00"))),
              SQUEEZE_COT=(squeeze_cot, COTM, dict(n=(3, 5, 10, 20), corte=(0.1, 0.2, 0.3), semanas=(52, 156))),
              MARGEN=(margen, ("GC", "SI", "HG", "CL", "NG"), dict(golpe=(1.0, 1.5, 2.0), ent=("18:05", "08:21"), sal=("11:00", "15:55"), lado=(0, 1, -1))),
              NOCHE_ATRAPADA=(noche_atrapada, B.INDICES, dict(noche=(0.2, 0.3, 0.45), hasta=("10:30", "12:00", "14:00"), nivel=("cierre", "apertura"))),
              POST_VENCIMIENTO=(post_vencimiento, B.INDICES, dict(hasta=(2, 4, 6), hora=("10:00", "10:30", "12:00"), minimo=(0.2, 0.3, 0.5))),
              COBERTURA_DIARIA=(cobertura_diaria, B.DIVISAS, dict(minimo=(0.3, 0.5, 0.8), ent=("08:00", "09:00", "10:00"), sal=("11:00", "12:00"))),
              ACUERDO_DE_CLASES=(acuerdo, B.INDICES, dict(hora=("09:45", "10:00", "11:00"), minimo=(0.15, 0.25, 0.4), votos=(2, 3, 4))),
              RETROCESO_VWAP=(retroceso_vwap, B.INDICES, dict(tend=(0.25, 0.4, 0.6), corte=("10:30", "11:00", "12:00"), stop=(0.2, 0.3, 0.5))),
              MARGEN_JAPON=(margen_japon, ("6J",), dict(golpe=(0.75, 1.0, 1.5), ent=("18:05", "19:00", "20:00"), sal=("22:00", "02:00", "08:20"))))


def tarea(x):
    nombre, sym, celdas = x; f = REGLAS[nombre][0]; M = mk(sym); return nombre, sym, [f(M, **c).assign(celda=i) for i, c in enumerate(celdas)]


def correr(nombres, modo):
    C = {n: [{}] if modo == "base" else [dict(zip(REGLAS[n][2], v)) for v in itertools.product(*REGLAS[n][2].values())] for n in nombres}; R = {n: [] for n in nombres}
    with Pool(4) as p:
        for n, s, L in p.imap_unordered(tarea, sorted([(n, s, C[n]) for n in nombres for s in REGLAS[n][1]], key=lambda t: t[1]), chunksize=1): R[n] += L
    return C, {n: pd.concat(L, ignore_index=True) for n, L in R.items()}


if __name__ == "__main__":
    modo = sys.argv[3] if len(sys.argv) > 3 else "base"; nombres = sys.argv[4:] or list(REGLAS); C, R = correr(nombres, modo); pickle.dump((C, R), open(sys.argv[2], "wb")); pd.set_option("display.width", 320)
    if modo == "base": print(B.tabla([dict(regla=n, **B.medir(T)) for n, T in R.items()]))
    else:
        for n in nombres:
            F = [dict(**{"_" + k: v for k, v in c.items()}, **B.medir(R[n][R[n].celda == i])) for i, c in enumerate(C[n])]; D = pd.DataFrame(F); k = D[D.get("neto").notna()] if "neto" in D else D
            print(f"\n== {n}: {len(D)} celdas; bruto>0 {(k.bruto > 0).mean():.0%}; neto>0 {(k.neto > 0).mean():.0%}; mediana neta {k.neto.median():.3f}; gana al control {(k.t_dif > 0).mean():.0%}; neto>0 en impares y pares {((k.impar > 0) & (k.par > 0)).mean():.0%}")
            print(B.tabla(k.sort_values("neto", ascending=False).head(6).to_dict("records")))
