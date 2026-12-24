"""Datos del caché, calendario del Tesoro (fechas públicas de antemano) y retornos por tramo en unidades de ATR20 previo."""
# K68: excluye — sesión con empalme y la siguiente quedan afuera (`limpia`).
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.research import catalogo_condiciones as CC
from edgelab.sdk.senales import MICRO, minuto
D = Path(__file__).parent; CAL = D.parent / "subastas_tesoro_20261211" / "subastas_tesoro.csv"
class Mk:
    def __init__(s, sym):
        z = np.load(D / f"c_{sym}.npz"); s.sym = sym; s.ses, s.k, s.O, s.H, s.L = z["ses"], z["k"], z["O"].astype(float), z["H"].astype(float), z["L"].astype(float)
        s.limpia, s.contigua, s.empalme = z["limpia"], z["contigua"], z["empalme"]; s.u = pd.Series(z["rango"]).rolling(20, min_periods=10).mean().shift(1).to_numpy()
        s.ini, s.fin = np.zeros(len(s.ses), int), np.zeros(len(s.ses), int); memo = {}
        for i, f in enumerate(s.ses):
            y, m = int(f) // 10000, int(f) // 100 % 100; h = memo.setdefault((y, m), habiles(y, m)); j = int(np.searchsorted(h, f)); s.ini[i], s.fin[i] = j + 1, len(h) - j
        s.c = costos.friccion_rt_puntos(MICRO.get(sym, sym)); s.ca = costos.friccion_rt_puntos(MICRO.get(sym, sym), "adverso")
    def px(s, h): return s.O[:, (minuto(h) + 330) // 5]
    def tramo(s, a, b, stop=None, lado=1):
        """Bruto en ATR20 (o en R de stop*ATR); stop con hueco: sale en la apertura del bloque de 5 min si ya lo pasó."""
        i, j = (minuto(a) + 330) // 5, (minuto(b) + 330) // 5; p = s.O[:, i]; r = lado * (s.O[:, j] - p)
        if stop:
            adv = np.where(lado > 0, p[:, None] - s.L[:, i:j], s.H[:, i:j] - p[:, None]); d = stop * s.u; T = adv >= d[:, None]; to = T.any(1); t = T.argmax(1)
            ab = (lado * (s.O[:, i:j] - p[:, None]))[np.arange(len(p)), t]; r = np.where(to, np.minimum(-d, ab), r) / d; r[~s.limpia | ~np.isfinite(s.u)] = np.nan; return r
        r = r / s.u; r[~s.limpia] = np.nan; return r
def habiles(y, m): return [d.year * 10000 + d.month * 100 + d.day for d in CC._habiles_del_mes(y, m)]
TODOS = np.array([d for y in range(2005, 2027) for m in range(1, 13) for d in habiles(y, m)])
def corre(fechas, k):
    """k días hábiles después (o antes)."""
    i = np.searchsorted(TODOS, np.asarray(sorted(set(fechas)))) + k; return set(TODOS[i[(i >= 0) & (i < len(TODOS))]])
def calendario():
    c = pd.read_csv(CAL); f = lambda x: pd.to_datetime(x).dt.strftime("%Y%m%d").astype(int); c["a"], c["i"] = f(c.auction_date), f(c.issue_date); c = c[(c.a < 20261001)]
    c["plazo"] = c.security_term.map(lambda t: round(int(t.split("-")[0]) + (int(t.split()[1].split("-")[0]) / 12 if "Month" in t else 0)))
    c["tips"] = c.inflation_index_security == "Yes"; c["frn"] = c.floating_rate == "Yes"; return c
def est(x):
    x = x[np.isfinite(x)]; return (np.nan, np.nan, len(x)) if len(x) < 15 else (x.mean(), x.mean() / x.std(ddof=1) * len(x) ** .5, len(x))
