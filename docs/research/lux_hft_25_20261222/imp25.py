"""25 % inicial del IMPULSO (regla del visor, zonas OG/VI de Lux): fade a mercado hacia A. Con >= n zonas en ese 25 % contra los demás impulsos. Sólo DESC."""
import sys, os, time
import numpy as np, pandas as pd
from run_lux import *
from edgelab.research import luximb_grilla as LG

N = (1, 3)
if __name__ == "__main__":
    t0 = time.time(); partes = []
    for sym in ["NQ", "ES", "YM", "RTY", "GC", "CL", "6E"]:
        S = cargar(sym)
        Sd, D = datos.sesiones_y_velas_nt8(sym, ("DESC",))
        bid = Sd.bid.reindex(D.f.to_numpy()).to_numpy()
        tick, fr = costos.tick_size(sym), costos.friccion_rt_puntos(sym)
        cortes = np.r_[0, np.flatnonzero(bid[1:] != bid[:-1]) + 1, len(bid)]
        ev = []
        for a0, b0 in zip(cortes[:-1], cortes[1:]):
            if b0 - a0 < 2000: continue
            M = LG.marcas_segmento((S.t[a0:b0] + MIN) / 1e9, S.o[a0:b0], S.h[a0:b0], S.l[a0:b0], S.c[a0:b0], tick,
                                   atr_k=3.0, max_bars=20, amp=((60.0, 0.0),), zon=((0.0, 0),) + tuple((0.25, n) for n in N))
            if len(M): M["k"] = M.k.astype(np.int64) + a0; M["i0"] = M.i0.astype(np.int64) + a0; ev.append(M)
        M = pd.concat(ev, ignore_index=True)
        base = M[M.zon == 0].drop_duplicates(["k", "d", "i0"]).reset_index(drop=True)
        base = base[np.isfinite(S.atr[base.k])].reset_index(drop=True)
        k = base.k.to_numpy(); s = -base.d.to_numpy(np.int64); px = S.o[np.minimum(k + 1, len(S.o) - 1)]
        rg = base.rg.to_numpy(float)
        J, R = S.run(k, s, s * 1e9, px, px - s * .35 * rg, 500 * MIN, tick)
        m = J[:, 0] >= 0
        T = pd.DataFrame(R[m, 0], columns=MET); T["ev"] = np.flatnonzero(m); T["dia"] = S.ses[J[m, 0]]; T["costo"] = fr / S.atr[J[m, 0]]
        clave = pd.MultiIndex.from_frame(base[["k", "d", "i0"]])
        for j, n in enumerate(N, start=1):
            con = clave.isin(pd.MultiIndex.from_frame(M[M.zon == j][["k", "d", "i0"]]))
            x = T.copy(); x["grupo"] = np.where(con[x.ev], "R", "D"); x["n_zonas"] = n; x["inst"] = sym
            x["per"] = np.where(x.dia < 20180000, "2006-17", np.where(x.dia < 20220000, "2018-21", "2022-26"))
            partes.append(x.drop(columns="ev"))
        print(sym, "impulsos", len(base), f"{time.time()-t0:.0f}s", flush=True)
    T = pd.concat(partes, ignore_index=True)
    out = []
    for claves in (["n_zonas"], ["n_zonas", "per"], ["n_zonas", "inst"]):
        D_ = sumas(T, claves)
        for met in MET:
            r = resumen(D_, claves, met, neto=True); r["metrica"] = met; out.append(r)
    pd.concat(out).to_csv("impulso25.csv", index=False, float_format="%.5f")
    print("LISTO")
