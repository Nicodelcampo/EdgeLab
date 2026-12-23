"""Paso 1 HFT: zonas Z_CERT (detector certificado del repo) y velas de 1 s por sesión DESC, desde los ticks en disco. Sin 12-26, sin >= 2026-10-01.
uso: python hft_zonas.py NQ 0 2   (instrumento, parte, partes)"""
import sys, json, time, glob
import numpy as np, pandas as pd, pyarrow.parquet as pq
sys.path.insert(0, "E:/EdgeLab-sistema")
from edgelab import holdout
from edgelab.bridge.indicators import hftzones_nq_rangos_pct_v2 as HZ
from edgelab.research.hft_clusters_info import ZONAS

def plan(sym):
    best = {}
    for raiz in (f"E:/EdgeLab/data/nt8_overlap_2025_2026/{sym}_parquet", f"E:/EdgeLab/data/nt8_ext_2026q3/{sym}_parquet", f"E:/EdgeLab/data/nt8_reexport_20261005/{sym}"):
        for js in glob.glob(raiz + "/*_sessions_ext.json"):
            if "12-26" in js: continue
            pf = js.replace("_sessions_ext.json", "_ticks_ext.parquet")
            for k, v in json.load(open(js)).items():
                d = int(k)
                if d < 20261001 and holdout.a5_bloque(d) == "DESC" and v["ticks"] > best.get(d, (0,))[0]:
                    best[d] = (v["ticks"], pf, v["first"], v["last"])
    return best

def main(sym, parte, partes, tick=0.25):
    pl = plan(sym)
    dias = sorted(pl)[parte::partes]
    Z_, B_ = [], []
    abierto, pfo = None, None
    t0 = time.time()
    for d in dias:
        nt, pf, first, last = pl[d]
        if nt < 20000: continue                       # sesión incompleta (feriado / contrato lejano)
        if pf != abierto:
            pfo = pq.ParquetFile(pf); abierto = pf
            ic = pfo.schema_arrow.names.index("ts_utc_ns")
            st = [(pfo.metadata.row_group(g).column(ic).statistics.min, pfo.metadata.row_group(g).column(ic).statistics.max) for g in range(pfo.num_row_groups)]
        gs = [g for g, (a, b) in enumerate(st) if b >= first and a <= last]
        T = pfo.read_row_groups(gs, columns=["ts_utc_ns", "price_ticks", "volume"], use_threads=False)
        ts = T.column(0).to_numpy(); m = (ts >= first) & (ts <= last)
        ts = ts[m].astype(np.int64); pt = T.column(1).to_numpy()[m].astype(np.int64); v = T.column(2).to_numpy()[m].astype(float)
        o = np.argsort(ts, kind="stable"); ts, pt, v = ts[o], pt[o], v[o]
        ses = np.full(len(ts), d, np.int64)
        barra = HZ.construir_barras_ticks(ts, pt, ses, ticks_per_bar=5, tick_size=tick)[-1]
        ci, cf = HZ.detectar_candidatos_nb(ts, pt, v, ses, barra, max_pausa_ms=100.0, retro_floor_ticks=2.0, retro_pct_height=50.0,
                                           has_prev_session_close=False, prev_session_close_ticks=0)
        z = ZONAS["Z_CERT"]
        acc, bk, _ = HZ.filtrar_zonas_nb(ci, cf, max_avg_ms=z["max_avg_ms"], min_total_volume=z["min_total_volume"], detect_absorb=z["detect_absorb"])
        zi = ci[acc]
        bh, bl = HZ.construir_barras_ticks(ts, pt, ses, ticks_per_bar=5, tick_size=tick)[1:3]
        esc = np.full(len(bh) + 1, 24.0); e = 24.0          # escala conocida al abrir la barra (igual que hft_clusters_info)
        for b in range(len(bh)):
            r = (bh[b] - bl[b]) / tick
            if r > 0: e = 0.98 * e + 0.02 * max(16.0, r * 2.5)
            esc[b + 1] = e
        Z_.append(pd.DataFrame(dict(dia=d, t_ns=zi[:, 5], t_ini=zi[:, 3], lo=zi[:, 11] * tick, hi=zi[:, 10] * tick, dirz=zi[:, 7], vol=cf[acc][:, 3], bkt=np.asarray(bk)[:len(zi)] if len(bk) == len(zi) else np.asarray(bk)[acc], esc=esc[np.clip(zi[:, 17], 0, len(esc) - 1)])))
        s = ts // 1_000_000_000
        ini = np.r_[0, np.flatnonzero(np.diff(s)) + 1]; fin = np.r_[ini[1:], len(s)] - 1
        px = pt * tick
        B_.append(pd.DataFrame(dict(dia=d, t=s[ini] * 1_000_000_000, o=px[ini], h=np.maximum.reduceat(px, ini), l=np.minimum.reduceat(px, ini), c=px[fin])))
    pd.concat(Z_).to_parquet(f"cache/z_{sym}_{parte}.parquet"); pd.concat(B_).to_parquet(f"cache/s_{sym}_{parte}.parquet")
    print(sym, parte, "dias", len(Z_), "zonas", sum(map(len, Z_)), "velas1s", sum(map(len, B_)), min(dias), max(dias), f"{time.time()-t0:.0f}s")

if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
