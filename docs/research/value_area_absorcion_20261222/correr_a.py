"""Parte A + B(M1). Uso: python correr_a.py SYM  -> res/trades_SYM.parquet, res/salidas_SYM.parquet. Sólo DESC A5, 2018-01..2026-09."""
import sys, json, itertools, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd
import va_retest as V
from edgelab import costos
from edgelab.holdout import a5_bloque, HOLDOUT_APERTURA_UTC_NS
from edgelab.research import catalogo_condiciones as CC

AQUI = Path(__file__).parent; RES = AQUI / "res"; RES.mkdir(exist_ok=True)

def cargar(sym):
    f = f"E:/EdgeLab-rev1206/data/m1nt8/{sym}_M1_nonadj_utc.parquet"
    D = pd.read_parquet(f, columns=["open","high","low","close","volume"],
                        filters=[("datetime",">=",pd.Timestamp("2017-12-28")),("datetime","<",pd.Timestamp(HOLDOUT_APERTURA_UTC_NS))])
    ny = D.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    D = D.set_axis(ny, axis=0); D.columns = ["o","h","l","c","v"]
    fe = CC.fecha_operativa(ny)
    ok = {f for f in np.unique(fe) if 20180101 <= f < 20261001 and a5_bloque(int(f)) == "DESC"}
    return D[np.isin(fe, list(ok))]

def variantes():
    """Lista fija de variantes de entrada (declarada antes de correr)."""
    L = []
    for fu, tf, te, d in itertools.product(("rth_prev","full_prev","dev"), (1,5), ("no","ema"), (0.25,1.0)):
        for r in V.RECHAZOS:
            L.append(("retest", V.Cfg(fu,tf,te,d,rechazo=r)))
        L.append(("sin_retest", V.Cfg(fu,tf,te,d,retesteo=False)))
    solas = [("abs",tf,dict(rvol=rv)) for tf in (1,5) for rv in (1.5,2.5)]
    solas += [(t,tf,dict(rvol=rv)) for t in ("vol_sin_abs",) for tf in (1,5) for rv in (1.5,2.5)]
    solas += [("mecha_sin_vol",tf,{}) for tf in (1,5)]
    solas += [("abs",tf,dict(rvol=1.35, mecha=0.38, ext=1.2)) for tf in (1,5)]      # parámetros de absorcion_climax
    return L, solas

SALIDAS = [dict(rr=1.0), dict(rr=2.0), dict(rr=3.0), dict(t_max=60), dict(t_max=120), dict()]
CFG_SAL = [V.Cfg(fu,5,"ema",0.25) for fu in ("rth_prev","full_prev","dev")]

def main(sym):
    P = V.preparar(cargar(sym), sym)
    dia, cierre = V.matriz_dia(P)
    coste = costos.friccion_rt_puntos(sym)
    anio = P["fe"] // 10000
    # base (iii): media de cada horizonte por (año, minuto de entrada) sobre todos los días DESC
    todo = np.flatnonzero((P["mn"] >= V.ENTRADA_DESDE) & (P["mn"] < V.ENTRADA_HASTA) & np.isfinite(P["atr5"]) & (P["atr5"] > 0))
    R = V.retornos(P, todo, dia, cierre)
    base = pd.DataFrame(R).assign(k=anio[todo]*10000 + P["mn"][todo]).groupby("k").mean()
    bk, bv = base.index.to_numpy(), base.to_numpy()
    filas = []
    def medir(S, vid, nivel):
        e = S["e"]
        sel = P["atr5"][e] > 0
        e, s = e[sel], S["lado"][sel]
        if not len(e): return
        r = V.retornos(P, e, dia, cierre) * s[:,None]
        b = bv[np.searchsorted(bk, anio[e]*10000 + P["mn"][e])] * s[:,None]
        d = dict(vid=vid, nivel=nivel, fecha=P["fe"][e].astype(np.int32), mn=P["mn"][e].astype(np.int16), lado=s.astype(np.int8),
                 coste=(coste / P["atr5"][e]).astype(np.float32))
        for j,H in enumerate((15,30,60,120,"c")):
            d[f"r{H}"] = r[:,j].astype(np.float32); d[f"x{H}"] = (r[:,j]-b[:,j]).astype(np.float32)
        filas.append(pd.DataFrame(d))
    L, solas = variantes()
    for vid, (tipo, c) in enumerate(L):
        medir(V.senales(P, c), vid, "real")
        for m in ("+","-","otro"):
            medir(V.senales(P, c, V.nivel_falso(P, c.fuente, m)), vid, m)
    for k, (t, tf, kw) in enumerate(solas):
        medir(V.absorcion_sola(P, tf, t, **kw), 1000+k, "real")
    pd.concat(filas, ignore_index=True).to_parquet(RES / f"trades_{sym}.parquet")
    sal = []
    for i, c in enumerate(CFG_SAL):
        for nivel in ("real","+","-","otro"):
            S = V.senales(P, c, None if nivel == "real" else V.nivel_falso(P, c.fuente, nivel))
            for stop in ("extremo","nivel"):
                for j, kw in enumerate(SALIDAS):
                    pts, ries, ok = V.salidas(P, S, dia, cierre, stop, **kw)
                    sal.append(pd.DataFrame(dict(cfg=i, nivel=nivel, stop=stop, sal=j, fecha=P["fe"][S["e"][ok]].astype(np.int32),
                        R_bruto=(pts[ok]/ries[ok]).astype(np.float32), R_neto=((pts[ok]-coste)/ries[ok]).astype(np.float32))))
    pd.concat(sal, ignore_index=True).to_parquet(RES / f"salidas_{sym}.parquet")
    (RES / f"meta_{sym}.json").write_text(json.dumps(dict(sym=sym, dias=int(len(P["dias"])), primero=int(P["dias"][0]),
        ultimo=int(P["dias"][-1]), empalmes=len(P["empalme"]), coste_pts=coste, coste_atr5_mediana=float(np.nanmedian(coste/P["atr5"][todo])))))

if __name__ == "__main__":
    main(sys.argv[1])
