"""K68: excluye — no opera el día del empalme ni el siguiente; el cierre previo de cada mercado sale vacío si hubo empalme. Doce combinaciones con motivo de IDEAS.md: hecho central y cuatro condiciones, sólo DESC."""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk import en_cuenta as E, senales as S
AQUI = Path(__file__).parent; sys.path.insert(0, str(AQUI))
from puntaje import pendiente, t_dia
IND, OTROS = ("NQ", "ES", "RTY", "YM"), ("GC", "SI", "CL", "NG", "HG", "6E", "6B", "6J", "ZN", "ZB", "NKD")
class Dato:
    def __init__(s, sym):
        M = s.M = S.cargar_con_pasado(sym, ("DESC",)); s.sym, s.ses = sym, M.ses; s.malo = M.empalme.copy(); s.malo[1:] |= M.empalme[:-1]; s.ancho = S.ancho_sesion(M); s.cierre = M.ultimo(960); s.previo = np.where(M.empalme, np.nan, M.previo(s.cierre)); d = np.nan_to_num(s.cierre - s.previo); s.dia = (s.cierre - s.previo) / s.ancho; h, l = M.rango(570, 960); s.rango = (h - l) / s.ancho; s.lugar = (s.cierre - l) / np.maximum(h - l, 1e-9)
        s.tend = pd.Series(d).rolling(20).sum().shift(1).to_numpy(); s.C, s.O = {}, {}
    def u(s, m):
        if m not in s.C: s.C[m] = s.M.ultimo(m, max(m - 60, S.M0))
        return s.C[m]
    def o(s, m):
        if m not in s.O: s.O[m] = s.M.primera(s.M.O, m, 3)
        return s.O[m]
    def desde_ayer(s, m): return (s.u(m) - s.previo) / s.ancho
    def tramo(s, a, b): return (s.u(b) - s.o(a)) / s.ancho
def a_favor(L, x): return np.where(np.isfinite(x), L * x > 0, np.nan)
def si(c, x): return np.where(np.isfinite(x), c, np.nan)
def fuerte(x, k=.25): return np.where(np.abs(np.nan_to_num(x)) >= k, np.sign(np.nan_to_num(x)), 0.0)
def armar(D):
    v = S._cboe(); vix = v.vix_close.dropna(); rk = vix.rolling(250, min_periods=120).rank(pct=True); salto = (v.vix_open - v.vix_close.shift(1)).dropna()
    def en(sym, x):          # serie de otro mercado llevada a las sesiones de `sym` (vacío si ese día falta)
        def f(q, y): return pd.Series(np.where(D[q].M.empalme, np.nan, y), index=D[q].ses).reindex(D[sym].ses).to_numpy(float)
        return f(x[0], x[1])
    R = []
    def poner(n, sym, L, conds, a, b): R.append((n, sym, np.where(D[sym].malo | ~D[sym].M.pedidas(), 0.0, np.nan_to_num(L)), np.array(conds, float), a, b))
    flujo = pd.read_csv(AQUI.parent / "cadenas_causales_20261227" / "SERIES.csv.gz", parse_dates=["fecha"]).set_index("fecha")
    for s in IND:
        d = D[s]; rv = S._de_la_vispera(d.M, rk); hoy = pd.Series(salto.to_numpy(), index=salto.index.strftime("%Y%m%d").astype(int)).reindex(d.ses).to_numpy(float); ab = d.o(570) - d.previo; h, l = d.M.rango(S.M0, 570); medio = d.u(570) - (h + l) / 2; bono = en(s, ("ZN", D["ZN"].desde_ayer(570)))
        L = np.where((rv > 2 / 3) & (ab > 0), 1.0, np.where((rv < 1 / 3) & (ab < 0), -1.0, 0.0)); poner(1, s, L, [a_favor(L, -hoy), a_favor(L, medio), a_favor(L, d.M.previo(d.lugar) - .5), si(L * bono <= 0, bono)], 571, 955)
        otros = np.array([en(s, (x, D[x].desde_ayer(900))) for x in IND if x != s]); m = d.desde_ayer(900); L = fuerte(m); tam = S._de_la_vispera(d.M, flujo["tamano_" + s].replace(0, np.nan)); vol = S.media_previa(np.nansum(d.M.V, 1), d.M.contigua, 20, 10); ob = pd.Series(tam * np.abs(d.u(900) / d.previo - 1) / vol / d.previo); oq = ob.rolling(250, min_periods=120).rank(pct=True).to_numpy()
        poner(2, s, L, [si(oq > .5, oq), si((L * otros > 0).sum(0) == np.isfinite(otros).sum(0), otros[0]), si(rv > .5, rv), a_favor(L, d.u(900) - d.u(840))], 900, 955)
        otros = np.array([en(s, (x, D[x].desde_ayer(720))) for x in IND if x != s]); m = d.desde_ayer(720); f = fuerte(m); solo = np.nanmax(np.where(np.isfinite(otros), f * otros, -9), 0) < np.abs(m) / 2; L = np.where(solo & (np.isfinite(otros).sum(0) >= 2), -f, 0.0)
        ayer = d.M.previo(d.dia - np.nanmean(np.array([en(s, (x, D[x].dia)) for x in IND if x != s]), 0)); bz = np.abs(en(s, ("ZN", D["ZN"].tramo(570, 720)))); bq = pd.Series(bz).rolling(250, min_periods=120).rank(pct=True).to_numpy(); noche = d.desde_ayer(570) - np.nanmean(np.array([en(s, (x, D[x].desde_ayer(570))) for x in IND if x != s]), 0)
        poner(3, s, L, [si(rv < .5, rv), a_favor(-L, ayer), si(bq < .5, bq), si(-L * noche <= 0, noche)], 721, 955)
    for s, otro in (("GC", "SI"), ("SI", "GC")):
        d = D[s]; L = fuerte(en(s, ("6E", D["6E"].desde_ayer(500)))); r = d.M.previo(d.rango); poner(4, s, L, [a_favor(L, en(s, ("ZN", D["ZN"].desde_ayer(500)))), a_favor(L, d.tend), a_favor(L, en(s, (otro, D[otro].desde_ayer(500)))), si(r < 1, r)], 501, 810)
    es = {m: D["ES"].desde_ayer(m) for m in (570, 645, 660)}
    for n, s, fin in ((5, "GC", 810), (9, "6J", 900)):
        d = D[s]; L = -fuerte(en(s, ("ES", es[570]))); rv = S._de_la_vispera(d.M, rk); poner(n, s, L, [a_favor(L, en(s, ("ZN", D["ZN"].desde_ayer(570)))), si(rv > .5, rv), a_favor(L, d.tend), a_favor(L, d.desde_ayer(570))], 571, fin)
    dia = lambda d: pd.to_datetime(d.ses.astype(str)).dayofweek.to_numpy()
    d = D["CL"]; L = np.where(dia(d) == 2, fuerte(d.tramo(630, 645)), 0.0); poner(6, "CL", L, [a_favor(L, d.tend), a_favor(L, en("CL", ("ES", es[645]))), a_favor(L, en("CL", ("6E", D["6E"].desde_ayer(645)))), a_favor(L, d.desde_ayer(570))], 646, 870)
    d = D["NG"]; L = np.where(dia(d) == 3, fuerte(d.tramo(630, 645)), 0.0); poner(7, "NG", L, [a_favor(L, d.tend), a_favor(L, d.desde_ayer(540)), a_favor(L, d.M.previo(d.dia)), a_favor(L, d.o(570) - d.previo)], 646, 870)
    for s in ("6E", "6B"):
        d = D[s]; L = fuerte(d.tramo(510, 525)); poner(8, s, L, [a_favor(L, en(s, ("ZN", D["ZN"].tramo(510, 525)))), a_favor(L, en(s, ("GC", D["GC"].tramo(510, 525)))), a_favor(L, d.tend), a_favor(L, d.tramo(180, 510))], 526, 720)
    for s in ("ZN", "ZB"):
        d = D[s]; L = -fuerte(en(s, ("ES", es[660]))); rv = S._de_la_vispera(d.M, rk); poner(10, s, L, [a_favor(L, d.desde_ayer(660)), si(rv > .5, rv), a_favor(L, en(s, ("GC", D["GC"].desde_ayer(660)))), a_favor(L, d.tend)], 661, 895)
    for s in ("HG", "CL"):
        d = D[s]; L = fuerte(en(s, ("ES", es[570]))); hoy = pd.Series(salto.to_numpy(), index=salto.index.strftime("%Y%m%d").astype(int)).reindex(d.ses).to_numpy(float); x, y = en(s, ("HG", D["HG"].desde_ayer(570))), en(s, ("CL", D["CL"].desde_ayer(570))); poner(11, s, L, [a_favor(L, en(s, ("6E", D["6E"].desde_ayer(570)))), si((L * x > 0) & (L * y > 0), x + y), a_favor(L, d.tend), a_favor(L, -hoy)], 571, 780)
    s = "NKD"; d = D[s]; L = fuerte(en(s, ("ES", es[570]))); q = np.array([en(s, (x, D[x].desde_ayer(570))) for x in IND]); poner(12, s, L, [a_favor(-L, en(s, ("6J", D["6J"].desde_ayer(570)))), a_favor(L, d.tend), si((L * q > 0).sum(0) == np.isfinite(q).sum(0), q[1]), a_favor(L, d.tramo(-240, 120))], 571, 955)
    return R
def operar(D, n, s, L, X, a, b, stop=.4):
    d = D[s]; M = d.M; e = d.o(a); i = np.flatnonzero((L != 0) & np.isfinite(e) & np.isfinite(d.ancho) & np.isfinite(X).all(0)); w = slice(a - S.M0, b - S.M0); l, e, k = L[i], e[i], stop * d.ancho[i]
    H, Lo, O = M.H[i][:, w], M.L[i][:, w], M.O[i][:, w]; peor = np.where(l[:, None] > 0, Lo - e[:, None], e[:, None] - H); toca = np.nan_to_num(peor, nan=1e9) <= -k[:, None]; hay = toca.any(1); j = toca.argmax(1); r = np.arange(len(i)); ab = l * (O[r, j] - e); fin = l * (M.ultimo(b)[i] - e)
    bruto = np.where(hay, np.minimum(-k, np.nan_to_num(ab, nan=0)), fin); mae = np.where(hay, k, -np.minimum(np.nanmin(peor, 1), 0)); c = E.contrato(s); v = costos.tick_value_usd(c) / costos.tick_size(c); hoy = d.cierre[np.isfinite(d.cierre) & M.pedidas()][-1]; f = (hoy / e if s != "NG" else 1.0) * v; co = costos.friccion_rt_usd(c, "base")
    return pd.DataFrame(dict(n=n, mercado=s, fecha=d.ses[i], lado=l, puntaje=X[:, i].sum(0), **{f"c{q + 1}": X[q, i] for q in range(4)}, R=bruto / d.ancho[i], bruto=bruto * f, mae=mae * f, costo_usd=co, costoR=co / f / d.ancho[i], usd=1.0, clase="EVENTO", sale=b)).dropna(subset=["R"])
def main():
    sm = IND + OTROS
    with ThreadPoolExecutor(4) as ex: D = dict(zip(sm, ex.map(Dato, sm)))
    T = pd.concat([operar(D, *r) for r in armar(D)], ignore_index=True); T.to_csv(AQUI / "OPERACIONES_COMBINACIONES.csv.gz", index=False, float_format="%.5g", compression={"method": "gzip", "mtime": 0}); q, F = E.conservacion()["otra"], []; g = np.random.default_rng(7); A = []
    for n, x in T.groupby("n"):
        for ver, y in (("hecho solo", x), ("3 o más", x[x.puntaje >= 3]), ("las 4", x[x.puntaje == 4])):
            net = y.R - y.costoR; an = y.fecha // 10000; j = E.juzgar(y[y.fecha >= 20180101], q) or {}; F.append(dict(n=n, version=ver, ops=len(y), bruto=y.R.mean(), costo=y.costoR.mean(), neto=net.mean(), t=t_dia(net, y.fecha), pares=net[an % 2 == 0].mean(), impares=net[an % 2 == 1].mean(), desde2018=net[y.fecha >= 20180101].mean(), dias_mes=j.get("dias_mes"), neto_usd=j.get("neto_usd"), sharpe=j.get("sharpe_hoy"), corr_orb=j.get("corr_orb"), sola=j.get("sola_neto"), con_orb=j.get("con_orb_neto"), veredicto=j.get("veredicto")))
        dias = x.drop_duplicates("fecha"); az = []          # el puntaje entero de un día se cambia por el de otro día del mismo año
        P = x.set_index(["fecha", "mercado"]).puntaje.unstack(); an = (P.index // 10000).to_numpy(); RR = (x.R).set_axis(pd.MultiIndex.from_frame(x[["fecha", "mercado"]])).unstack().reindex(P.index)[P.columns].to_numpy()
        for _ in range(300): o = np.lexsort((g.random(len(an)), an)); w = P.to_numpy()[o] >= 3; az.append(np.nanmean(np.where(w, RR, np.nan)))
        F[-2]["p_azar"] = np.mean(np.array(az) >= F[-2]["bruto"])
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "COMBINACIONES.csv", index=False); pd.set_option("display.width", 250, "display.max_columns", 40); print(F.round(3).to_string())
    for e, y in (("toda la historia", T), ("2018+", T[T.fecha >= 20180101]), ("antes", T[T.fecha < 20180101])): b, t, m = pendiente(y.R, y.puntaje, y.fecha, y.n.astype(str) + y.mercado); print(f"LAS DOCE {e}: por condición {b:+.4f} t {t:.2f} ops {m} costo {y.costoR.mean():.3f} |", y.groupby("puntaje").R.mean().round(4).to_dict())
if __name__ == "__main__": main()
