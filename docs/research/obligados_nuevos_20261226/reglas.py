"""Doce reglas de IDEAS.md, versión base. Uso: reglas.py MATRICES (las arma `momentum_con_motivo_20261226/base.py`)."""
# K68: ajusta — usa las matrices de base.py, sin escalones de contrato ni sesiones de empalme.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent.parent / "momentum_con_motivo_20261226"))
import base as B
from base import m
RAIZ = Path(__file__).parents[3]; I = B.INDICES


def calendario():
    """Días hábiles de EE. UU., feriados con futuros abiertos se deducen después; eventos por fecha de Nueva York."""
    c = pd.read_parquet(RAIZ / "data/m1nt8/us_market_events_calendar_2006_2026.parquet"); h = pd.DatetimeIndex(pd.to_datetime(c.index)).tz_localize(None).normalize()
    e = pd.read_csv(RAIZ / "config/noticias/calendario_usd_tier1.csv"); f = pd.to_datetime(e.ts_utc, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    return h, set(h[c.is_vix_expiry.to_numpy(bool)]), {k: set(f[e.evento == k]) for k in ("CPI", "NFP_EMPLOYMENT_SITUATION")}


H, VIXV, EV = calendario(); HS = set(H)
def en(M, S): return np.array([f in S for f in M.fecha])
def pos_mes(M):
    """Cuántos días hábiles faltan para el fin del mes: 1 = último."""
    s = pd.Series(np.arange(len(H)), H); k = H.year * 100 + H.month; r = pd.Series(1, H).groupby(k).transform(lambda x: np.arange(len(x), 0, -1)); return r.reindex(M.fecha).to_numpy(float)


def armar(M, q, ctrl, lado, a, b, stop):
    x = np.where(q, 1, np.where(ctrl, 0, -1)); i = np.flatnonzero(x >= 0); lado = np.broadcast_to(lado, len(x)); return B.operar(M, i, a, b, lado[i], stop, x[i])


def oro_liquidado(M, D, es=1.0, met=0.5):
    E = B.Mkt("ES", D); c = E.p(955); de = pd.Series((c - E.ayer(c)) / E.u, E.ses).reindex(M.ses).to_numpy(); c = M.p(955); dm = (c - M.ayer(c)) / M.u; de, dm = M.ayer(de), M.ayer(dm)
    return armar(M, (de <= -es) & (dm <= -met), (de > -0.2) & (dm <= -met), 1, m("18:05"), 955, 1.0)
def opciones_metal(M, D, k=4, x=0.2, sal="13:25"):
    d = (M.p(600) - M.p(m("18:06"))) / M.u; r = pos_mes(M); return armar(M, (r == k) & (np.abs(d) >= x), (r != k) & (np.abs(d) >= x), -np.sign(d), 600, m(sal), 0.5)
def vence_petroleo(M, antes=3):
    """El futuro vence 3 hábiles antes del 25 (4 si el 25 no es hábil); la opción, `antes` hábiles antes que el futuro."""
    S = set()
    for y in range(2006, 2027):
        for me in range(1, 13):
            v = pd.Timestamp(y, me, 25); j = H.searchsorted(v); f = j - 3 if v in HS else j - 4; S.add(H[f - antes]) if 0 <= f - antes < len(H) else None
    return en(M, S)
def opciones_petroleo(M, D, x=0.2): d = (M.p(600) - M.p(m("18:06"))) / M.u; v = vence_petroleo(M); q = np.abs(d) >= x; return armar(M, v & q, ~v & q, -np.sign(d), 600, m("14:25"), 0.5)
def api_martes(M, D, x=0.1):
    g = M.ayer((M.p(1005) - M.p(989)) / M.u); w = M.fecha.dayofweek; lun = np.array([(f - pd.Timedelta(days=2)) in HS for f in M.fecha]); q = np.abs(g) >= x; return armar(M, q & (w == 2) & lun, q & np.isin(w, (1, 3, 4)), np.sign(g), m("18:05"), 625, 0.5)
def gas_fin(M, D, k=5): r = pos_mes(M); return armar(M, r <= k, r > k, -1, m("09:05"), m("14:25"), 0.5)
def viernes(M, D, x=1.0):
    w = M.fecha.dayofweek; iso = M.fecha.isocalendar(); k = (iso.year * 100 + iso.week).to_numpy(); ab = M.p(m("18:06")); ab = np.where(np.isfinite(ab), ab, M.p(571)); p0 = pd.Series(ab).groupby(k).transform("first").to_numpy(); d = (M.p(720) - p0) / M.u; q = np.abs(d) >= x
    return armar(M, q & (w == 4), q & np.isin(w, (2, 3)), -np.sign(d), 720, 955, 0.5)
def vix_alto(M):
    v = pd.read_parquet(RAIZ / "data/m1nt8/cboe_volatility_daily.parquet").vix_close; v.index = pd.DatetimeIndex(pd.to_datetime(v.index)).tz_localize(None).normalize(); r = (v / v.rolling(10).mean()).shift(1); return r.reindex(M.fecha).to_numpy(float)
def alivio(M, D): r = vix_alto(M); e = en(M, EV["CPI"] | EV["NFP_EMPLOYMENT_SITUATION"]); return armar(M, e & (r > 1), e & (r <= 1), 1, 600, 955, 0.5)
def vispera(M, D):
    t = EV["CPI"] | EV["NFP_EMPLOYMENT_SITUATION"]; S = {H[H.searchsorted(f) - 1] for f in t if H[0] < f <= H[-1]}; v = en(M, S); return armar(M, v, ~v & ~en(M, t), -1, 571, 955, 0.5)
def feriado(M, D, x=0.2):
    """El feriado puede venir como sesión propia o pegado a la siguiente: el movimiento va del último cierre de contado (15:55) a las 09:30 de hoy."""
    c = M.p(955); hab = en(M, HS); s = pd.Series(np.where(hab, c, np.nan)).ffill().shift(1).to_numpy(); d = (M.p(570) - s) / M.u; j = H.searchsorted(M.fecha); previo = np.array([H[max(i - 1, 0)] for i in np.minimum(j, len(H) - 1)]); dias = np.busday_count(previo.astype("datetime64[D]"), M.fecha.to_numpy().astype("datetime64[D]"))
    ok = np.array([True] * len(c)); bl = np.cumsum(~M.cont); pi = pd.Series(np.where(hab, bl, np.nan)).ffill().shift(1).to_numpy(); ok = pi == bl; q = hab & ok & (np.abs(d) >= x); return armar(M, q & (dias >= 2), q & (dias == 1), np.sign(d), 571, 955, 0.5)
def recompras(M, D, x=0.3):
    f = M.fecha; me, di = f.month, f.day; cerrado = ((me % 3 == 0) & (di >= 16)) | ((me % 3 == 1) & (di <= 24)); q = (M.p(630) - M.p(571)) / M.u <= -x; return armar(M, q & ~cerrado, q & cerrado, 1, 630, 945, 0.5)
def liq_vix(M, D, x=0.1): d = (M.p(570) - M.p(510)) / M.u; v = en(M, VIXV); q = np.abs(d) >= x; return armar(M, v & q, ~v & q & en(M, HS), -np.sign(d), 571, 720, 0.5)
def emision(M, D):
    f = M.fecha; w = f.dayofweek; tras = (w == 1) & np.array([(x - pd.Timedelta(days=1)) not in HS for x in f]); q = tras | ((w == 1) & (f.day <= 7)); return armar(M, q, (w == 1) & ~q, -1, m("08:05"), 720, 0.5)


MET = B.METALES
REGLAS = dict(ORO_LIQUIDADO=(oro_liquidado, ("GC", "SI")), OPCIONES_METAL=(opciones_metal, MET), OPCIONES_PETROLEO=(opciones_petroleo, ("CL",)), API_MARTES=(api_martes, ("CL",)), GAS_FIN_DE_MES=(gas_fin, ("NG",)),
              VIERNES_CIERRA=(viernes, tuple(s for s in B.TODOS if s != "EMD")), ALIVIO_DEL_DATO=(alivio, I), VISPERA_DEL_DATO=(vispera, I), FERIADO_AL_DIA=(feriado, (*I, *B.BONOS, *MET, *B.ENERGIA)),
              RECOMPRAS_ABIERTAS=(recompras, I), LIQUIDACION_VIX=(liq_vix, I), EMISION_BONOS=(emision, B.BONOS))


def tarea(x): s, D = x; M = B.Mkt(s, D); return [(n, f(M, D)) for n, (f, L) in REGLAS.items() if s in L]


def todas(D):
    A = {n: [] for n in REGLAS}
    with Pool(4) as p:
        for r in p.imap_unordered(tarea, [(s, D) for s in B.TODOS if s != "EMD"], chunksize=1):
            for n, T in r: A[n].append(T)
    return {n: pd.concat(L) for n, L in A.items()}


if __name__ == "__main__":
    A = todas(Path(sys.argv[1])); pd.to_pickle(A, Path(sys.argv[1]).parent / "w/obligados.pkl"); F = []
    for n, T in A.items():
        P = T[(T.fecha // 10000) % 2 == 0]; r = B.medir(P); F.append(dict(regla=n, n=r["n"], mes=r.get("mes"), bruto=r.get("bruto"), t=r.get("t_b"), costo=r.get("costo"), razon=r.get("bruto", np.nan) / r.get("costo", np.nan), ctrl=r.get("ctrl"), t_dif=r.get("t_dif")))
    print("AÑOS PARES"); print(B.tabla(F))
