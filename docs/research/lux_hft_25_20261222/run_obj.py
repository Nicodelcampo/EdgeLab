"""uso: python run_obj.py lux NQ 2018 2021 | python run_obj.py o2 NQ 2018 2021 | python run_obj.py hft NQ. Sólo DESC."""
import sys, os, time, glob
os.environ.setdefault("EDGELAB_DATOS", "E:/EdgeLab-rev1206/data")
import numpy as np, pandas as pd
from obj import *
from hl import detectar, resample, MIN, FAM
from run_lux import cargar
from edgelab import costos, holdout
from edgelab.sdk import datos

TOPE = 1500
def per_de(d): return "2006-17" if d < 20180000 else ("2018-21" if d < 20220000 else "2022-26")

def guardar(T, clave, ops, sums, difs):
    T["per"] = per_de(int(T.dia.iloc[0]))
    T["per"] = np.where(T.dia < 20180000, "2006-17", np.where(T.dia < 20220000, "2018-21", "2022-26"))
    sums.append(sumar(T)); d = pares(T)
    if len(d): difs.append(d)
    o = T[(T.grupo == "R") & (T.obj == 2) & (T.stop < 3)]
    ops.append(o[["fuente", "ent", "stop", "dia", "lado", "bruto", "costo", "neto"]].copy())

def bloque_barras(sym, desde, hasta):
    S0 = cargar(sym)
    ix = np.flatnonzero((S0.ses >= desde * 10000) & (S0.ses <= hasta * 10000 + 9999))
    minuto = (S0.ms + 17 * 60) % 1440
    B = Barras(S0.t[ix], S0.o[ix], S0.h[ix], S0.l[ix], S0.c[ix], S0.ses[ix], minuto[ix], S0.atr[ix])
    assert {holdout.a5_bloque(int(x)) for x in B.dias} == {"DESC"} and B.dias.max() < 20261001
    return B

def lux_src(B, sym, sums, difs, ops):
    tick, fr = costos.tick_size(sym), costos.friccion_rt_puntos(sym)
    base = dict(end_ns=B.t + MIN, o=B.o, h=B.h, l=B.l, c=B.c, v=np.zeros(len(B.t)), session=B.ses)
    rng = np.random.default_rng(int(B.dias[0]) % 100000)
    for tf in (1, 5, 15, 60):
        b = resample(base, tf); z = detectar(b)
        a = b["known_idx"][z["i"]]
        ok = (B.ses[a] == b["session"][z["i"]]) & np.isfinite(B.atr[a])
        for f in (0, 1, 2):
            m = ok & (z["fam"] == f)
            if m.sum() < 30: continue
            o_ = np.argsort(a[m], kind="mergesort")
            A, D = a[m][o_], z["d"][m][o_]
            P = np.where(D > 0, z["top"][m][o_], z["bot"][m][o_]); W = (z["top"][m] - z["bot"][m])[o_]
            sel = np.sort(rng.choice(len(A), min(TOPE, len(A)), replace=False))
            T = correr(B, A[sel], D[sel], P[sel], W[sel], 500, tick, fr, FRAC_O1, todas=(A, D, P, W), seed=tf * 10 + f)
            if not len(T): continue
            T["fuente"] = f"{FAM[f]}_{tf}m"
            guardar(T, None, ops, sums, difs)

def o2_src(B, sym, sums, difs, ops):
    from edgelab.research import luximb_grilla as LG
    tick, fr = costos.tick_size(sym), costos.friccion_rt_puntos(sym)
    Sd, D_ = datos.sesiones_y_velas_nt8(sym, ("DESC",))
    bid = Sd.bid.reindex(B.ses).to_numpy()
    cortes = np.r_[0, np.flatnonzero(bid[1:] != bid[:-1]) + 1, len(bid)]
    ev = []
    for a0, b0 in zip(cortes[:-1], cortes[1:]):
        if b0 - a0 < 2000: continue
        M = LG.marcas_segmento((B.t[a0:b0] + MIN) / 1e9, B.o[a0:b0], B.h[a0:b0], B.l[a0:b0], B.c[a0:b0], tick,
                               atr_k=3.0, max_bars=20, amp=((60.0, 0.0),), zon=((0.0, 0),))
        if len(M): M["k"] = M.k.astype(np.int64) + a0; ev.append(M)
    M = pd.concat(ev, ignore_index=True).drop_duplicates(["k", "d"]).sort_values("k")
    M = M[np.isfinite(B.atr[M.k])]
    for nombre, cond in (("O2_n1", M.nini25 >= 1), ("O2_n3", M.nini25 >= 3)):
        partes = []
        for grupo, G in (("R", M[cond]), ("C3", M[M.nini25 == 0])):
            if len(G) < 30: continue
            d = G.d.to_numpy(np.int64); W = .25 * G.rg.to_numpy(float)
            P = np.round((G.pa.to_numpy(float) + d * W) / tick) * tick
            T = correr(B, G.k.to_numpy(np.int64), d, P, W, 500, tick, fr, FRAC_O2, todas=(np.zeros(0, np.int64),) * 2 + (np.zeros(0),) * 2, falso=False, seed=3)
            if grupo == "C3": T = T[T.grupo == "R"].assign(grupo="C3", ev=lambda x: x.ev + 10_000_000)
            partes.append(T)
        T = pd.concat(partes, ignore_index=True); T["fuente"] = nombre
        guardar(T, None, ops, sums, difs)

def hft_src(sym, sums, difs, ops):
    from cumulos import eventos_dia, DEFS
    tick, fr = costos.tick_size(sym), costos.friccion_rt_puntos(sym)
    S = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"cache/s_{sym}_*.parquet"))]).sort_values("t")
    Z = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"cache/z_{sym}_*.parquet"))]).sort_values("t_ns")
    nombres = ["envolvente", "overlap", "K4_PK085_V900"]
    if sym == "ES":
        E = pd.read_parquet("cache/crudo_ES.parquet"); E = E[E.def_.isin(nombres)]
        S = S[S.dia.isin(E.dia.unique())]
    else:
        E = pd.DataFrame([e for _, z in Z.groupby("dia") for e in eventos_dia(z, tick, {k: DEFS[k] for k in nombres})])
    S["m"] = S.t // (60_000_000_000)
    M = S.groupby("m", sort=True).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), dia=("dia", "first"))
    t = M.index.to_numpy(np.int64) * 60_000_000_000
    ny = pd.to_datetime(t, utc=True).tz_convert("America/New_York")
    Sd, _ = datos.sesiones_y_velas_nt8(sym, ("DESC",))
    B = Barras(t, M.o.to_numpy(), M.h.to_numpy(), M.l.to_numpy(), M.c.to_numpy(), M.dia.to_numpy(np.int64),
               np.asarray(ny.hour * 60 + ny.minute, np.int64), Sd.atr.reindex(M.dia.to_numpy()).to_numpy(float))
    assert {holdout.a5_bloque(int(x)) for x in B.dias} == {"DESC"} and B.dias.max() < 20261001
    for nombre, G in E.groupby("def_"):
        G = G.sort_values("t_ns")
        a = np.searchsorted(B.t + MIN, G.t_ns.to_numpy(np.int64), "left")     # primera vela M1 que cierra con el racimo ya conocido
        ok = a < len(B.t) - 1
        ok[ok] &= (B.ses[a[ok]] == G.dia.to_numpy()[ok]) & np.isfinite(B.atr[a[ok]])
        a = a[ok]; lo = G.lo.to_numpy()[ok] * tick; hi = G.hi.to_numpy()[ok] * tick
        d = np.where(B.c[a] >= (lo + hi) / 2, 1, -1)
        P = np.where(d > 0, hi, lo); W = np.maximum(hi - lo, tick)
        T = correr(B, a, d, P, W, 100, tick, fr, FRAC_O1, todas=(a, d, P, W), seed=21)
        T["fuente"] = nombre
        guardar(T, None, ops, sums, difs)

if __name__ == "__main__":
    modo, sym = sys.argv[1], sys.argv[2]; t0 = time.time()
    tag = f"{modo}_{sym}" + ("_" + sys.argv[3] if len(sys.argv) > 3 else "")
    os.makedirs("obj_out", exist_ok=True)
    sums, difs, ops = [], [], []
    if modo == "hft": hft_src(sym, sums, difs, ops)
    else:
        B = bloque_barras(sym, int(sys.argv[3]), int(sys.argv[4]))
        (lux_src if modo == "lux" else o2_src)(B, sym, sums, difs, ops)
    pd.concat(sums, ignore_index=True).assign(inst=sym).to_parquet(f"obj_out/sum_{tag}.parquet")
    pd.concat(difs, ignore_index=True).assign(inst=sym).to_parquet(f"obj_out/dif_{tag}.parquet")
    pd.concat(ops, ignore_index=True).assign(inst=sym).to_parquet(f"obj_out/ops_{tag}.parquet")
    print(tag, "LISTO", f"{time.time()-t0:.0f}s", flush=True)
