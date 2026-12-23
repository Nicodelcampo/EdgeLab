"""Aglomeraciones HFT y cruce con Lux, sobre las zonas y velas de 1 s de cache/ (sólo DESC). uso: python run_hft.py NQ"""
import sys, os, time, glob
os.environ.setdefault("EDGELAB_DATOS", "E:/EdgeLab-rev1206/data")
import numpy as np, pandas as pd
from numba import njit
from hl import *
from cumulos import eventos_dia, NS
from edgelab import costos, holdout
from edgelab.sdk import datos

@njit(cache=True)
def salida_de_zona(t, h, l, t0, lo, hi, sep, vida_ns, fin):
    """Primer segundo después de t0 con el precio a >= sep fuera de [lo,hi]: (índice, lado)."""
    n = len(t0); a = np.full(n, -1); d = np.zeros(n, np.int64)
    for q in range(n):
        i = np.searchsorted(t, t0[q], side="right")
        if i >= len(t): continue
        e = fin[i]
        while i <= e and t[i] <= t0[q] + vida_ns:
            up = h[i] >= hi[q] + sep[q]; dn = l[i] <= lo[q] - sep[q]
            if up or dn:
                a[q] = i; d[q] = 1 if up and not dn else (-1 if dn and not up else 0)
                break
            i += 1
    return a, d

def cargar(sym):
    B = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"cache/s_{sym}_*.parquet"))]).sort_values("t")
    Z = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"cache/z_{sym}_*.parquet"))]).sort_values("t_ns")
    assert B.dia.max() < 20261001 and {holdout.a5_bloque(int(x)) for x in B.dia.unique()} == {"DESC"}
    Sd, _ = datos.sesiones_y_velas_nt8(sym, ("DESC",))
    atr = Sd.atr.reindex(B.dia.to_numpy()).to_numpy(float)
    ny = pd.to_datetime(B.t.to_numpy(), utc=True).tz_convert("America/New_York")
    minuto = np.asarray(ny.hour * 60 + ny.minute, np.int64)
    return B, Z, atr, minuto

def serie(t, o, h, l, c, dia, minuto, atr, paso):
    return Serie(np.ascontiguousarray(t), np.ascontiguousarray(o), np.ascontiguousarray(h), np.ascontiguousarray(l), np.ascontiguousarray(c),
                 np.ascontiguousarray(dia), minuto, atr, paso)

if __name__ == "__main__":
    sym = sys.argv[1]; t0 = time.time(); tick = costos.tick_size(sym); fr = costos.friccion_rt_puntos(sym)
    B, Z, atr, minuto = cargar(sym)
    if sym == "ES":                                   # ES: ~4800 zonas/día; se usa 1 de cada 3 sesiones para entrar en el turno
        dias = np.sort(Z.dia.unique())[::3]; Z = Z[Z.dia.isin(dias)]; m_ = np.isin(B.dia, dias); B, atr, minuto = B[m_], atr[m_], minuto[m_]
    S = serie(B.t.to_numpy(), B.o.to_numpy(), B.h.to_numpy(), B.l.to_numpy(), B.c.to_numpy(), B.dia.to_numpy(np.int64), minuto, atr, NS)
    from cumulos import DEFS
    fev = f"cache/crudo_{sym}.parquet"
    if os.path.exists(fev):
        E = pd.read_parquet(fev)
    else:
        partes = []
        for nombre, f in DEFS.items():
            if nombre == "P10" and sym == "ES": continue        # P10 es cuadrático con miles de zonas/día (es una definición de GC)
            x = pd.DataFrame([e for _, z in Z.groupby("dia") for e in eventos_dia(z, tick, {nombre: f})])
            partes.append(x); print(sym, nombre, len(x), f"{time.time()-t0:.0f}s", flush=True)
        E = pd.concat(partes, ignore_index=True); E.to_parquet(fev)
    CL = E[E.def_.isin(["envolvente", "overlap"])].copy()
    print(sym, "eventos", E.def_.value_counts().to_dict(), f"{time.time()-t0:.0f}s", flush=True)
    # se muestrean las zonas sueltas (son cientos por día): 1 de cada k, fijo
    TOPE = 8000                                       # tope por definición, muestra fija (semilla 3)
    E = E.groupby("def_", group_keys=False).apply(lambda g: g.sample(min(len(g), TOPE), random_state=3).assign(def_=g.name)).sort_values(["def_", "t_ns"]).reset_index(drop=True)
    E["atr"] = pd.Series(atr).groupby(B.dia.to_numpy()).first().reindex(E.dia).to_numpy()
    E = E[np.isfinite(E.atr)].reset_index(drop=True)
    lo, hi = E.lo.to_numpy() * tick, E.hi.to_numpy() * tick
    sep = np.fmax(hi - lo, .02 * E.atr.to_numpy())
    a, d = salida_de_zona(S.t, S.h, S.l, E.t_ns.to_numpy(np.int64), lo, hi, sep, 6000 * NS, S.fin)
    E["a"] = a; E["d"] = d
    E = E[(E.a >= 0) & (E.d != 0)].reset_index(drop=True)
    E["ancho"] = (E.hi - E.lo).astype(float)
    res, evs = [], []
    for nombre, G in E.groupby("def_"):
        G = G.reset_index(drop=True)
        T = evaluar(S, G.a, G.d, G.hi * tick, G.lo * tick, (0.0, 0.25, 0.5), 6000 * NS, tick, seed=7)
        T["costo"] = fr / T.atrx
        T = T.join(G[["n", "ancho", "gap", "dur", "d"]], on="ev"); T["def_"] = nombre
        res.append(sumas(T, ["def_", "prof", "toque"]))
        for attr in ("n", "ancho", "gap", "dur"):
            q = G[attr].rank(method="average", pct=True)
            T["nivel"] = pd.cut(q, [0, 1/3, 2/3, 1.0], labels=["bajo", "medio", "alto"]).astype(str).to_numpy()[T.ev]
            x = sumas(T, ["def_", "nivel", "prof"]); x["attr"] = attr; evs.append(x)
        T["nivel"] = np.where(T.d > 0, "soporte", "resistencia"); x = sumas(T, ["def_", "nivel", "prof"]); x["attr"] = "lado"; evs.append(x)
        print(nombre, "toques R", int((T.grupo == "R").sum()), f"{time.time()-t0:.0f}s", flush=True)
    r = pd.concat(res); r["inst"] = sym; r.to_parquet(f"out/hft_main_{sym}.parquet")
    x = pd.concat(evs); x["inst"] = sym; x.to_parquet(f"out/hft_attr_{sym}.parquet")
    desc = E.groupby("def_").agg(eventos=("n", "size"), dias=("dia", "nunique"), n_med=("n", "median"), ancho_ticks_med=("ancho", "median"),
                                 gap_ticks_med=("gap", "median"), formacion_s_med=("dur", "median"))
    desc.to_csv(f"out/hft_desc_{sym}.csv")
    E.to_parquet(f"cache/ev_{sym}.parquet")
    # ---- cruce Lux x racimo (velas M1 armadas de los mismos ticks)
    B["m"] = B.t // (60 * NS)
    M = B.assign(minuto=minuto, atr=atr).groupby("m", sort=True).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), dia=("dia", "first"), minuto=("minuto", "first"), atr=("atr", "first"))
    SM = serie(M.index.to_numpy(np.int64) * 60 * NS, M.o.to_numpy(), M.h.to_numpy(), M.l.to_numpy(), M.c.to_numpy(), M.dia.to_numpy(np.int64), M.minuto.to_numpy(np.int64), M.atr.to_numpy(float), MIN)
    EL, TL = lux(SM, tfs=(1, 5, 15), profs=(0.0, 0.25, 0.5), tick=tick, seed=11)
    tk = SM.t[EL.a.to_numpy()] + MIN
    flag = np.zeros(len(EL), bool); dia = EL.dia.to_numpy()
    por_dia = {k: (g.t_ns.to_numpy(), g.lo.to_numpy() * tick, g.hi.to_numpy() * tick) for k, g in CL.groupby("dia")}
    for i, (top, bot, t_, d_) in enumerate(zip(EL.top.to_numpy(), EL.bot.to_numpy(), tk, dia)):
        if d_ not in por_dia: continue
        ct, clo, chi = por_dia[d_]
        m = (ct <= t_) & (ct >= t_ - 6000 * NS)
        flag[i] = bool(((clo[m] <= top) & (chi[m] >= bot)).any())
    TL["costo"] = fr / TL.atrx
    TL["cruce"] = np.where(flag[TL.ev], "con_racimo", "sin_racimo")
    x = sumas(TL, ["cruce", "prof", "toque"]); x["inst"] = sym; x.to_parquet(f"out/cruce_{sym}.parquet")
    print(sym, "lux", len(EL), "con racimo", float(flag.mean()), "LISTO", f"{time.time()-t0:.0f}s")
