"""Tras el golpe de 10:30-10:35 del informe de inventarios: ¿sigue o devuelve? Entrada a la apertura de 10:36, salida 12:00 o 14:28, sin stop, costo doble. Resultado en ATR (rango medio de 20 sesiones previas).
Las velas llevan la hora de inicio: la de 10:30 es la columna 630. Uso: PYTHONPATH=. python medir.py"""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
t = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 5 else np.nan; T = []; rng = np.random.default_rng(7)
for m, mi, dia in (("CL", "MCL", 2), ("NG", "NG", 3)):
    M = Q.cargar(m); assert set(M.bloque) == {"DESC"} and M.ses.max() < 20261001
    u = np.asarray(Q.ancho_sesion(M), float); w = pd.to_datetime(M.ses.astype(str)).dayofweek.to_numpy(); c = 2 * costo_puntos(mi, "base") / u
    i = M.col(630); R = M.H - M.L; pub = (R[:, i] > 2 * np.nanmean(R[:, i - 15:i - 1], 1)) & (M.V[:, i] > 3 * np.nanmean(M.V[:, i - 15:i - 1], 1))
    x = (M.ultimo(635, 630) - M.ultimo(630, 615)) / u; v = Q.volatilidad_propia(M, .7); alta = np.where(v["valida"], v["activa"], np.nan); e = M.primera(M.O, 636, 2)
    print(m, "informe detectado por día de la semana (lun-vie)", [f"{pub[w == k].mean():.0%}" for k in range(5)])
    for sal, s in (("12:00", 720), ("14:28", 868)):
        D = pd.DataFrame(dict(ses=M.ses, w=w, pub=pub, x=x, alta=alta, c=c, b=np.sign(x) * (M.primera(M.O, s, 2) - e) / u))[~M.empalme].dropna(subset=["x", "b", "c"]); D = D[D.x != 0]; g = D.x.abs()
        ev = (D.w == dia) & D["pub"]; pl = ~D.w.isin([2, 3])
        for n, q in (("todos", g > 0), ("vol. alta", D.alta == 1), ("vol. baja/media", D.alta == 0), ("golpe <0,05", g < .05), ("golpe 0,05-0,12", (g >= .05) & (g < .12)), ("golpe >0,12", g >= .12), ("golpe >0,12 y vol. alta", (g >= .12) & (D.alta == 1))):
            a, p = D[ev & q], D[pl & q]; n1 = a.b - a.c; n2 = -a.b - a.c; z = (a.b.mean() - p.b.mean()) / (a.b.var() / len(a) + p.b.var() / len(p)) ** .5; mejor = n1 if a.b.mean() > 0 else n2; h = a.ses >= 20200000
            T.append((m, sal, n, len(a), a.b.mean(), t(a.b), n1.mean(), t(n1), n2.mean(), t(n2), p.b.mean(), len(p), z, "sigue" if a.b.mean() > 0 else "vuelve", mejor[~h].mean(), mejor[h].mean(), t(mejor[h]), h.sum(), mejor.sort_values().iloc[:-10].mean()))
    del M
F = pd.DataFrame(T, columns="mercado salida grupo n bruto_sigue t_bruto neto_sigue t_sigue neto_vuelve t_vuelve otros_bruto n_otros t_dif mejor_lado neto_antes20 neto_desde20 t_desde20 n_desde20 neto_sin10".split()).round(3)
F.to_csv("docs/research/energia_inventarios_20261226/TABLA.csv", index=False); pd.set_option("display.width", 260); print(F.to_string(index=False))
