"""LuxAlgo: un mercado por proceso, sólo DESC A5 (y sin fechas >= 2026-10-01, lo corta el SDK). Salida: sumas por día."""
import sys, time, os
os.environ.setdefault("EDGELAB_DATOS", "E:/EdgeLab-rev1206/data")
import numpy as np, pandas as pd
from hl import *
from edgelab import costos, holdout
from edgelab.sdk import datos

def cargar(sym):
    S, D = datos.sesiones_y_velas_nt8(sym, ("DESC",))
    atr = S.atr.reindex(D.f.to_numpy()).to_numpy(float)
    f = D.f.to_numpy(np.int64)
    assert holdout.mascara_a5_limpia(np.unique(f)).all() and {holdout.a5_bloque(int(x)) for x in np.unique(f)} == {"DESC"} and f.max() < 20261001
    return Serie(D.t.to_numpy("datetime64[ns]").astype(np.int64), D.o.to_numpy(), D.h.to_numpy(), D.l.to_numpy(), D.c.to_numpy(), f, D.m.to_numpy(np.int64), atr)

CORTES = [(2006, 2008), (2009, 2011), (2012, 2014), (2015, 2017), (2018, 2019), (2020, 2021), (2022, 2023), (2024, 2026)]

def bloque(sym, S0, desde, hasta, tf):
    ix = np.flatnonzero((S0.ses >= desde * 10000) & (S0.ses <= hasta * 10000 + 9999))
    if len(ix) < 5000: return None
    minuto = (S0.ms + 17 * 60) % 1440
    S = Serie(S0.t[ix], S0.o[ix], S0.h[ix], S0.l[ix], S0.c[ix], S0.ses[ix], minuto[ix], S0.atr[ix])
    tick, fr = costos.tick_size(sym), costos.friccion_rt_puntos(sym)
    E, T = lux(S, tfs=(tf,), tick=tick, seed=desde)
    T["costo"] = (fr / T.atrx).astype(np.float32)
    T = T.drop(columns="atrx")
    for c in ("tf", "fam", "d", "tend"): T[c] = E[c].to_numpy()[T.ev].astype(np.int8)
    T["per"] = "2006-17" if desde < 2018 else ("2018-21" if desde < 2022 else "2022-26")
    main = sumas(T, ["tf", "fam", "prof", "toque", "per"])
    for col in ("ancho", "imp"):
        q = pd.qcut(E[col], 3, labels=False, duplicates="drop").to_numpy()
        T["q_" + col] = q[T.ev]
    T["b_edad"] = np.select([T.edad <= 15, T.edad <= 60], ["a<=15m", "b15-60m"], "c>60m")
    T["lado"] = np.where(T.d > 0, "alcista", "bajista")
    T["ctend"] = np.where(T.tend > 0, "a_favor", "en_contra")
    out = []
    for attr in ("q_ancho", "q_imp", "b_edad", "lado", "ctend"):
        x = sumas(T, [attr, "prof", "toque", "per"]).rename(columns={attr: "nivel"}); x["nivel"] = x.nivel.astype(str); x["attr"] = attr
        x["tf"] = tf; out.append(x)
    return main, pd.concat(out), len(E), len(T)

if __name__ == "__main__":
    sym, tfs = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
    t0 = time.time()
    S0 = cargar(sym)
    for desde, hasta in CORTES:
        for tf in tfs:
            f = f"out/main_{sym}_{desde}_{tf}.parquet"
            if os.path.exists(f): continue
            r = bloque(sym, S0, desde, hasta, tf)
            if r is None: continue
            r[1].to_parquet(f"out/attr_{sym}_{desde}_{tf}.parquet"); r[0].to_parquet(f)
            print(sym, desde, tf, "zonas", r[2], "toques", r[3], f"{time.time()-t0:.0f}s", flush=True)
    print(sym, "LISTO", f"{time.time()-t0:.0f}s")
