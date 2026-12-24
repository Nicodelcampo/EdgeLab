"""Definiciones causales de aglomeración HFT sobre zonas de UNA sesión. Cada evento usa sólo zonas con t_ns <= el del evento.
E = Envolvente de Nico (aprox., sin paridad), O = Overlap violeta (aprox., sin paridad), K4/K8 = hft_clusters_info, P10 = GCClusterP10."""
import sys
import numpy as np, pandas as pd
sys.path.insert(0, "E:/EdgeLab-sistema")
from edgelab.bridge.indicators import hftzones_nq_rangos_pct_v2 as HZ
from edgelab.bridge.indicators.hft_gc_cluster_p10 import evaluar_clusters_p10_causal
from edgelab.research.hft_clusters_info import CLUSTERS, CLUSTERS_B, VIDA_CLUSTER_S

NS = 1_000_000_000

def _rasgos(m, lo, hi, t_ini, t, tk_lo, tk_hi):
    o = np.argsort(lo[m]); a, b = lo[m][o], hi[m][o]
    gap = np.max(np.r_[0, a[1:] - np.maximum.accumulate(b)[:-1]]) if len(a) > 1 else 0
    return dict(n=len(m), gap=float(max(gap, 0)), dur=float((t - t_ini[m].min()) / NS), lo=tk_lo, hi=tk_hi, t_ns=int(t))

def envolvente(Z, tick, k=3, ancho=40, vida_s=6000, **_):
    lo = np.round(Z.lo.to_numpy() / tick).astype(np.int64); hi = np.round(Z.hi.to_numpy() / tick).astype(np.int64)
    t = Z.t_ns.to_numpy(); ti = Z.t_ini.to_numpy(); vol = Z.vol.to_numpy()
    out = []; i0 = 0
    for i in range(len(t)):
        while t[i] - t[i0] > vida_s * NS: i0 += 1
        w = np.arange(max(i0, i - 119), i + 1)
        best = None
        for piso in np.unique(lo[w][(lo[w] <= lo[i]) & (lo[w] >= hi[i] - ancho)]):
            m = w[(lo[w] >= piso) & (hi[w] <= piso + ancho)]
            if len(m) >= k and i in m:
                key = (len(m), -(hi[m].max() - lo[m].min()), vol[m].sum())
                if best is None or key > best[0]: best = (key, m)
        if best is None: continue
        m = best[1]; a, b = lo[m].min(), hi[m].max()
        if any(t[i] - e["t_ns"] <= vida_s * NS and a <= e["hi"] and b >= e["lo"] for e in out[-40:]): continue
        out.append(_rasgos(m, lo, hi, ti, t[i], a, b))
    return out

def overlap(Z, tick, k=4, vida_s=6000, **_):
    lo = np.round(Z.lo.to_numpy() / tick).astype(np.int64); hi = np.round(Z.hi.to_numpy() / tick).astype(np.int64)
    t = Z.t_ns.to_numpy(); ti = Z.t_ini.to_numpy()
    out = []; i0 = 0
    for i in range(len(t)):
        while t[i] - t[i0] > vida_s * NS: i0 += 1
        w = np.arange(i0, i + 1)
        m = w[(lo[w] <= hi[i]) & (hi[w] >= lo[i])]
        if len(m) < k: continue
        base = lo[w].min(); cov = np.zeros(hi[w].max() - base + 2, np.int32)
        np.add.at(cov, lo[w] - base, 1); np.add.at(cov, hi[w] - base + 1, -1)
        cov = np.cumsum(cov)
        x = np.flatnonzero(cov[lo[i] - base:hi[i] - base + 1] >= k)
        if not len(x): continue
        a = b = lo[i] - base + x[0]
        while a > 0 and cov[a - 1] >= k: a -= 1
        while b < len(cov) - 1 and cov[b + 1] >= k: b += 1
        a += base; b += base
        if any(t[i] - e["t_ns"] <= vida_s * NS and a <= e["hi"] and b >= e["lo"] for e in out[-40:]): continue
        mm = w[(lo[w] <= b) & (hi[w] >= a)]
        out.append(_rasgos(mm, lo, hi, ti, t[i], a, b))
    return out

def _packing(Z, tick, c):
    lo = np.round(Z.lo.to_numpy() / tick).astype(np.int64); hi = np.round(Z.hi.to_numpy() / tick).astype(np.int64)
    t = Z.t_ns.to_numpy(); n = len(t)
    ki, kf = HZ.evaluar_clusters_causales_nb(t // NS, t, lo, hi, Z.vol.to_numpy(float), Z.dirz.to_numpy(np.int64), Z.bkt.to_numpy(np.int64),
        Z.dia.to_numpy(np.int64), Z.esc.to_numpy(float), tick_size=tick, mostrar_absorb=True, extension_dibujo=c["vida_zona_s"],
        pct_extension_bars=VIDA_CLUSTER_S, min_zonas_cluster=c["k"], min_packing=c["min_packing"], modo_compresion=HZ.MODO_PACKING_PURO, inmutable_en_detect=True)
    ti = Z.t_ini.to_numpy(); out = []
    for q in range(len(ki)):
        a, b, td = int(round(kf[q, 0] / tick)), int(round(kf[q, 1] / tick)), int(ki[q, 2])
        m = np.flatnonzero((t <= td) & (t >= td - c["vida_zona_s"] * NS) & (lo >= a) & (hi <= b))
        if len(m): out.append(_rasgos(m, lo, hi, ti, td, a, b))
        else: out.append(dict(n=int(ki[q, 3]), gap=np.nan, dur=np.nan, lo=a, hi=b, t_ns=td))
    return out

def p10(Z, tick, **_):
    lo = np.round(Z.lo.to_numpy() / tick).astype(np.int64); hi = np.round(Z.hi.to_numpy() / tick).astype(np.int64)
    t = Z.t_ns.to_numpy(); n = len(t)
    if n < 25: return []
    idx = np.arange(n, dtype=np.int64)
    _, C = evaluar_clusters_p10_causal(idx, idx, t, lo, hi, Z.bkt.to_numpy(np.int64), Z.vol.to_numpy(float), (t - t[0]) / NS, tick=tick)
    if not len(C): return []
    C = C.sort_values("event_seq").drop_duplicates("cluster_id")
    ti = Z.t_ini.to_numpy(); out = []
    for r in C.itertuples():
        td = int(r.t_ns); a, b = int(r.lo_tk), int(r.hi_tk)
        m = np.flatnonzero((t <= td) & (t >= td - 360 * 60 * NS) & (lo >= a) & (hi <= b))
        out.append(_rasgos(m, lo, hi, ti, td, a, b) if len(m) else dict(n=int(r.zone_count), gap=np.nan, dur=np.nan, lo=a, hi=b, t_ns=td))
    return out

def sueltas(Z, tick, **_):
    return [dict(n=1, gap=0.0, dur=float((r.t_ns - r.t_ini) / NS), lo=int(round(r.lo / tick)), hi=int(round(r.hi / tick)), t_ns=int(r.t_ns)) for r in Z.itertuples()]

def aisladas(Z, tick, cerca=40, vida_s=6000, **_):
    """Zona sin ninguna otra ANTERIOR viva (<=100 min) a 40 ticks o menos: sólo con lo conocido al nacer."""
    lo = np.round(Z.lo.to_numpy() / tick).astype(np.int64); hi = np.round(Z.hi.to_numpy() / tick).astype(np.int64)
    t = Z.t_ns.to_numpy(); S = sueltas(Z, tick); out = []; i0 = 0
    for i in range(len(t)):
        while t[i] - t[i0] > vida_s * NS: i0 += 1
        if not ((lo[i0:i] <= hi[i] + cerca) & (hi[i0:i] >= lo[i] - cerca)).any(): out.append(S[i])
    return out

DEFS = {"suelta": sueltas, "aislada": aisladas, "envolvente": envolvente, "overlap": overlap,
        "K4_PK085_V900": lambda Z, tick: _packing(Z, tick, CLUSTERS["K4_PK085_V900"]),
        "K8_V1800": lambda Z, tick: _packing(Z, tick, CLUSTERS_B["K8_A000_V1800"]),
        "P10": p10}

def eventos_dia(Z, tick, defs=DEFS):
    Z = Z.sort_values("t_ns", kind="mergesort").reset_index(drop=True)
    out = []
    for nombre, f in defs.items():
        for e in f(Z, tick): e["def_"] = nombre; e["dia"] = int(Z.dia.iloc[0]); out.append(e)
    return out
