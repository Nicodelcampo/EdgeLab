"""Segunda implementación, sin matrices ni piezas del SDK: recorre sesión por sesión velas con hora de reloj. Y controles finales del hueco rechazado.
Uso: PYTHONPATH=. python verifica.py <z.pkl de reglas.py>"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from edgelab import costos, holdout
from edgelab.research.m1_intradia import leer_m1nt8
from edgelab.sdk.datos import raiz_datos
from edgelab.sdk.senales import cargar, _cboe
t_ = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 8 else np.nan
T = pd.Timedelta


def sesiones(s):
    D = leer_m1nt8(raiz_datos() / "m1nt8" / f"{s}_M1_nonadj_utc.parquet"); f = (D.index + T(hours=6)).normalize(); k = f.strftime("%Y%m%d").astype(int); b = {x: holdout.a5_bloque(int(x)) == "DESC" for x in np.unique(k)}; m = np.array([b[x] for x in k]); return D[m].groupby(f[m])


def abre(g, d, hhmm, tol=5):
    t = d + T(f"{hhmm}:00"); x = g.o[(g.index >= t) & (g.index <= t + T(minutes=tol))]; return x.iloc[0] if len(x) else np.nan


def cierra(g, d, a, b): x = g.c[(g.index >= d + T(f"{a}:00")) & (g.index < d + T(f"{b}:00"))]; return x.iloc[-1] if len(x) else np.nan


def rehacer(s, modo):
    J = cargar(s); bien = dict(zip(pd.to_datetime(J.ses.astype(str)), zip(J.contigua, J.empalme))); del J          # de acá sólo salen contigüidad y cambio de contrato
    vix = _cboe()["vix_close"].dropna(); sube = vix.pct_change(); c = costos.friccion_rt_puntos({"NQ": "MNQ", "ES": "MES"}.get(s, s)); R, rangos, previo, ant, emp_ant = {}, [], np.nan, np.nan, False
    for d, g in sesiones(s):
        con, emp = bien.get(d, (False, True)); g = g[g.index < d + T(hours=17)]
        if not con: rangos, previo, ant = [], np.nan, np.nan
        u = np.mean(rangos[-20:]) if len(rangos) >= 10 else np.nan; hoy = cierra(g, d, "15:00", "16:00"); mov = np.nan if emp else hoy - previo
        if con and not emp and u == u:
            if modo == "hueco":
                o = abre(g, d, "09:30"); x = cierra(g, d, "10:00", "10:30") - o; h = o - previo
                if abs(h) > .2 * u and x * np.sign(h) < -.1 * u: R[int(d.strftime("%Y%m%d"))] = (np.sign(x) * (abre(g, d, "15:55") - abre(g, d, "10:31")) - c) / u
            else:
                v = sube[sube.index < d]; v = v.iloc[-1] if (d - v.index[-1]).days <= 4 else np.nan
                if v > .08 and ant > .2 * u:
                    q = d - T(days=1); e = g.o[(g.index >= q + T("18:30:00")) & (g.index <= q + T("18:35:00"))]; R[int(d.strftime("%Y%m%d"))] = (((e.iloc[0] if len(e) else np.nan) - abre(g, d, "15:55")) - c) / u
        gg = g[g.index < d + T("16:59:00")]; rangos.append(gg.h.max() - gg.l.min()); previo, ant = hoy, mov
    return pd.Series(R).dropna()


H = {s: rehacer(s, "hueco") for s in ("NQ", "ES")}
for s, x in H.items(): print("hueco", s, "todo", len(x), round(x.mean(), 4), round(t_(x), 2), "| 2020+", len(x[x.index >= 20200101]), round(x[x.index >= 20200101].mean(), 4), round(t_(x[x.index >= 20200101]), 2))
for s in ("ZN", "ZB"): x = rehacer(s, "refugio"); print("refugio", s, len(x), round(x.mean(), 4), round(t_(x), 2))

import importlib.util, pathlib
sp = importlib.util.spec_from_file_location("tabla", pathlib.Path(__file__).with_name("tabla.py")); tb = importlib.util.module_from_spec(sp); sp.loader.exec_module(tb)
Z = pd.read_pickle(sys.argv[1]); Z = {k: {m: x[x.index >= 20200101] for m, x in d.items()} for k, d in Z.items()}
for k in [k for k in Z if k[0].startswith("05")]: Z["05 NQ", k[1]] = {"NQ": Z[k]["NQ"]}; Z["05 NQ y ES", k[1]] = {m: Z[k][m] for m in ("NQ", "ES")}
reglas = sorted(Z); A, _ = tb.azar(Z, reglas, np.random.default_rng(5)); mx = np.nanmax(A, 1); print("desde 2020, %d variantes, máximo del azar: mediana %.2f, 95%% %.2f" % (len(reglas), np.nanmedian(mx), np.nanquantile(mx, .95)))
G = {}
for k in reglas:
    if k[0].startswith("05"): ses, M = tb.matrices(Z[k]); y = pd.Series(tb.dia(M, np.nan_to_num(M["s"]))[0], ses).dropna(); G[k] = y; print(k, "t %.2f p corregido %.3f" % (t_(y), (1 + (mx >= t_(y)).sum()) / 501))
sg = np.random.default_rng(3); L = sorted(Z); Y = pd.DataFrame({k: pd.Series(tb.dia(m := tb.matrices(Z[k])[1], np.nan_to_num(m["s"]))[0], tb.matrices(Z[k])[0]) for k in L}); W = Y.to_numpy(); B = []
for _ in range(1000):
    q = W * sg.choice((-1, 1), len(W))[:, None]; n = np.isfinite(q).sum(0); B.append(np.nanmax(np.where(n > 15, np.nanmean(q, 0) / np.nanstd(q, 0) * n ** .5, np.nan)))
print("signo sorteado por día (¿paga?), p corregido:", {str(k): round((1 + sum(b >= t_(G[k]) for b in B)) / 1001, 3) for k in G if k[1] == 0})
for n in ("05 NQ", "05 NQ y ES"):
    g = {k: y for k, y in G.items() if k[0] == n}
    for e, l in ((0, 1), (1, 0)): f = lambda y, r: t_(y[y.index // 10000 % 2 == r]); k = max(g, key=lambda k: f(g[k], e)); print("cruzada", n, "elige", "pares" if e == 0 else "impares", k, "t %.1f -> otra mitad %.1f, neto %.3f" % (f(g[k], e), f(g[k], l), g[k][g[k].index // 10000 % 2 == l].mean()))
o = {e: pd.read_csv(f"docs/estrategias/{e}.csv.gz").query("sesion>=20200101 and mercado=='NQ'").groupby("sesion").R_bruto.sum() for e in ("ORB_NQ", "RUPTURA_PREVIA")}
q = Z["05 NQ", 0]["NQ"]; val = q.index[np.isfinite(q.g)]; print("ops por mes NQ", round(len(G["05 NQ", 0]) / len(val) * 21, 1)); F = pd.DataFrame({"hueco": G["05 NQ", 0], **o}).reindex(val).fillna(0); print(F.corr().round(2).to_string())
u = costos.friccion_rt_puntos("MNQ") / q.c; x = G["05 NQ", 0]; print("USD por MNQ (2 USD por punto):", round((x * u.reindex(x.index) * 2).mean(), 1), "desvío", round((x * u.reindex(x.index) * 2).std(), 1), "peor", round((x * u.reindex(x.index) * 2).min(), 1), "| acierto", round((x > 0).mean(), 2), "| ganancia media", round(x[x > 0].mean(), 2), "pérdida media", round(x[x < 0].mean(), 2))
