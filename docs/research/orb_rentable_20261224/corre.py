import json, sys, time
import numpy as np, pandas as pd
sys.dont_write_bytecode = True
from motor import *

def variantes():
    V = [("base", "base", {})]
    def a(f, n, **k): V.append((f, n, k))
    a("a_salida", "solo_cierre_1555", vw=0); a("a_salida", "vwap_1_cierre", vw=1); a("a_salida", "vwap_3_cierres", vw=3)
    for h, m in (("1100", 1020), ("1200", 1080), ("1300", 1140), ("1400", 1200), ("1500", 1260)):
        a("a_salida", f"hora_{h}", vw=0, tsal_hora=m)
    for n in (30, 60, 120, 240): a("a_salida", f"dura_{n}m", vw=0, dura=n)
    for k in (.2, .3, .4, .6, .8):
        a("a_salida", f"trail_{k}atr", vw=0, trail_atr=k); a("a_salida", f"trail_{k}atr+vwap", trail_atr=k)
    for x in (.5, 1, 1.5, 2, 3): a("a_salida", f"parcial50_{x}R", tgt=x, frac=.5)
    for x in (1, 2): a("a_salida", f"parcial50_{x}R_be", tgt=x, frac=.5, be=True)
    for x in (1, 1.5, 2, 3, 4, 6): a("a_salida", f"objetivo_{x}R", tgt=x)
    for s in ("extremo", "mitad", .2, .25, .3, .5, .6, .8): a("b_stop", f"stop_{s}", stop=s)
    a("b_stop", "stop_sin(R=.4)", stop=50.0, peso=lambda d, st: st/(.4*d["atr"]))
    for re_ in ("cierre", "dentro", "precio"): a("c_reentrada", f"re_{re_}_con_stop0.2", re=re_, stop=.2)
    a("c_reentrada", "re_cierre_fuera", re="cierre"); a("c_reentrada", "re_dentro_y_fuera", re="dentro"); a("c_reentrada", "re_precio_entrada", re="precio")
    for n in (15, 30, 60, 90, 120):
        for x in (0, .25, .5): a("d_tiempo", f"sale_{n}m_si<={x}R", ts=(n, x))
    for e in (-1, -.5, .5, 1): a("e_tamano", f"peso_(atr/med)^{e}", peso=lambda d, st, e=e: d["volr"]**e)
    for e in (-.5, .5): a("e_tamano", f"peso_(rango15)^{e}", peso=lambda d, st, e=e: min(max(d["r15"], .25), 4)**e)
    a("f_entrada", "orden_stop_en_rango", entrada="stop")
    for esp in (30, 60, 390):
        for v in (0, .5): a("f_entrada", f"limite_rango+{v}_{esp}m", entrada="limite", lim=("rango", v, esp))
        for v in (.05, .1): a("f_entrada", f"limite_-{v}atr_{esp}m", entrada="limite", lim=("atr", v, esp))
    return V

def corre_v(D, k):
    k = dict(k)
    if "tsal_hora" in k or "dura" in k or "trail_atr" in k:
        h, du, tr = k.pop("tsal_hora", None), k.pop("dura", None), k.pop("trail_atr", None)
        return correr_dyn(D, h, du, tr, k)
    return correr(D, **k)

def correr_dyn(D, h, du, tr, k):
    """Salidas cuyo parámetro depende del día o de la entrada."""
    import motor
    orig = motor.salir
    def f(d, m, s, p, st, **kw):
        if h is not None and m < h: kw["tsal"] = h
        if du is not None: kw["tsal"] = m + du
        if tr is not None: kw["trail"] = tr*d["atr"]
        return orig(d, m, s, p, st, **kw)
    motor.salir = f
    try: return motor.correr(D, **k)
    finally: motor.salir = orig

def mensual(o, meses, mult=1.0, col="costo"):
    n = o.bruto - mult*o[col]
    return n.groupby(o.fecha//100).sum().reindex(meses, fill_value=0.0), n
sh = lambda v: float(v.mean()/v.std()*12**.5) if v.std() > 0 else np.nan
tt = lambda v: float(v.mean()/v.std()*len(v)**.5) if v.std() > 0 else 0.0
def dd(o, n):
    c = n.groupby(o.fecha).sum().sort_index().cumsum(); return float((c - c.cummax().clip(lower=0)).min())

if __name__ == "__main__":
    t0 = time.time(); D = cargar(); meses = sorted({d["fe"]//100 for d in D}); par = np.array([(m//100) % 2 == 0 for m in meses])
    V = variantes(); S = {}; T = {}; filas = []
    for fam, nom, k in V:
        o = corre_v(D, k); mm, n = mensual(o, meses); S[nom] = mm; T[nom] = o
        if nom == "base": b = mm; bsd = mm.std()
        dif = mm - b; igual = mm*bsd/mm.std() - b     # mismo desvío mensual que la base
        filas.append(dict(fam=fam, v=nom, ops=len(o), ops_mes=len(o)/len(meses), bruto=o.bruto.mean(), neto=n.mean(), neto_mes=mm.mean(),
            neto15_mes=mensual(o, meses, 1.5)[0].mean(), neto_adv_mes=mensual(o, meses, 1, "costo_adv")[0].mean(),
            bruto_mes=o.bruto.sum()/len(meses), sharpe=sh(mm), sharpe15=sh(mensual(o, meses, 1.5)[0]),
            peor_dia=n.groupby(o.fecha).sum().min(), caida=dd(o, n), dif=dif.mean(), t=tt(dif), dif_igual=igual.mean(), t_igual=tt(igual),
            sh_par=sh(mm[par]), sh_impar=sh(mm[~par]), dif_par=dif[par].mean(), dif_impar=dif[~par].mean()))
    F = pd.DataFrame(filas); F.to_csv("variantes.csv", index=False); pd.DataFrame(S).to_csv("mensual.csv")
    pd.to_pickle(T, "ops.pkl")
    pd.set_option("display.width", 320); pd.set_option("display.max_rows", 200)
    print("dias DESC", len(D), "meses", len(meses), "variantes sin base", len(V)-1, "costo pts", C1, C2)
    print(F.round(3).to_string(index=False)); print(round(time.time()-t0, 1), "s")
