"""C (índices de fuera de EE. UU. en su sesión) y E (orden límite en hora flaca). Uso: R2_c_e.py C|E (años impares, mercados que eligen)."""
import warnings; warnings.filterwarnings("ignore")
from R2_base import *


def reglas_c(L, atraso=0):
    """dict nombre -> operaciones. Señales con la última apertura anterior a la entrada."""
    a, z = L.a, L.z; cie = lpx(L, z - 5); ab = lpx(L, a + 4, 1); prev = np.where(L.cont, np.r_[np.nan, cie[:-1]], np.nan); salto = (ab - prev) / L.u; h1 = (lpx(L, a + 59, 1) - lpx(L, a)) / L.u
    ayer = np.where(L.cont, np.r_[np.nan, ((cie - lpx(L, a)) / L.u)[:-1]], np.nan); R = {}; sg = lambda x, u: np.where(np.abs(x) > u, np.sign(x), 0); F = z - 5
    for u in (.3, .6): R[f"salto>{u} sigue al cierre"] = lop(L, a + 5, F, sg(salto, u), atraso)
    for u in (.2, .4):
        R[f"1a hora>{u} al cierre"] = lop(L, a + 60, F, sg(h1, u), atraso); R[f"1a hora>{u} con el salto"] = lop(L, a + 60, F, np.where(np.sign(salto) == np.sign(h1), sg(h1, u), 0), atraso)
    for w in (60, 30):
        d = (lpx(L, z - w - 1, 1) - lpx(L, a)) / L.u
        for u in (.5, 1): R[f"últimos {w} con día>{u}"] = lop(L, z - w, F, sg(d, u), atraso)
    for u in (.5, 1): R[f"ayer<-{u} compra"] = lop(L, a + 5, F, np.where(ayer < -u, 1, 0), atraso)
    R["PLACEBO compra siempre"] = lop(L, a + 5, F, np.ones(L.n), atraso); return R


def partes(sym):
    """(costo completo, costo entrando con límite) en puntos: con límite se ahorra la mitad del spread y del deslizamiento."""
    s = MICRO.get(sym, sym); t = costos.friccion_rt_puntos(s); com = costos.comision_rt_usd(s) / costos.tick_value_usd(s) * costos.tick_size(s); return t, com + (t - com) / 2


def limite(s, ini, fin, k, sal, mercado=False):
    """Compra a P0−k·ATR y vende a P0+k·ATR, la primera que el precio atraviesa por al menos un tick entre ini+1 y fin; sale a mercado en sal.
    mercado=True: mismos días y mismo lado, pero entrando a mercado cuando se la atraviesa (placebo de ejecución)."""
    p = panel(s); z = np.load(OHLCV / f"{s}.npz"); t = float(z["tick"]); O = p.P; i0, i1 = ini + 1 - M0, fin - M0; p0 = p.px(ini)
    H = O[:, i0:i1] + z["dH"][:, i0:i1] * t; B = O[:, i0:i1] + z["dL"][:, i0:i1] * t; lo, hi = (p0 - k * p.u)[:, None], (p0 + k * p.u)[:, None]
    with np.errstate(invalid="ignore"): c, v = B <= lo - t, H >= hi + t
    jc, jv = np.where(c.any(1), c.argmax(1), 9999), np.where(v.any(1), v.argmax(1), 9999); lado = np.where(jc < jv, 1, np.where(jv < jc, -1, 0)); j = np.minimum(jc, jv)
    ent = np.where(lado > 0, lo[:, 0], hi[:, 0])
    if mercado: ent = p.px(np.where(lado != 0, ini + 2 + j, np.nan))
    g = lado * (p.px(sal) - ent) / p.u; tot, lim = partes(s); q = (lado != 0) & np.isfinite(g) & ~p.mala & (p.u > 0)
    return pd.DataFrame(dict(sym=s, ses=p.ses[q], g=g[q], c=((tot if mercado else lim) / p.u)[q], pts=(g * p.u)[q], full=(tot / p.u)[q]))


ELIGE_E = "6E 6B GC SI HG".split(); VENT_E = {"noche": (-355, -240, (-240, 120)), "mediodía": (720, 810, (840, 955)), "PLACEBO 09:30": (570, 660, (690, 805))}

if __name__ == "__main__":
    T = []
    if sys.argv[1] == "C":
        R = [reglas_c(local(s)) for s in ("DAX", "CAC", "NIK")]
        for k in R[0]:
            d = pd.concat([r[k] for r in R]); d = d[IMPAR(d.ses)]; r = med(d, k); r["mes"] = round(len(d) / d.ses.floordiv(100).nunique(), 1); r.update({s: round(x.g.mean(), 3) for s, x in d.groupby("sym")}); T.append(r)
    else:
        for v, (a, b, ss) in VENT_E.items():
            for k in (.1, .2, .3):
                for sal in ss:
                    d = pd.concat([limite(s, a, b, k, sal) for s in ELIGE_E]); d = d[IMPAR(d.ses)]; m = pd.concat([limite(s, a, b, k, sal, True) for s in ELIGE_E]); m = m[IMPAR(m.ses)]
                    r = med(d, f"{v} k{k} sale {sal}"); r["mes"] = round(len(d) / d.ses.floordiv(100).nunique(), 1); r["a_mercado"] = med(m)["bruto"]; r["neto_costo_completo"] = round((d.g - d.full).mean(), 4); r.update({s: round(x.g.mean(), 3) for s, x in d.groupby("sym")}); T.append(r)
    ver(T); pd.DataFrame(T).to_csv(f"R2_{sys.argv[1]}_impares.csv", index=False)
