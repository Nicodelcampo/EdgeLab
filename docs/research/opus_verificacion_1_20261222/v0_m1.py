"""Lector propio M1 -> matriz sesion x minuto (solo DESC), en carpeta temporal. Uso: v0_m1.py <tmp>"""
import sys, gc, numpy as np, pandas as pd, pyarrow.parquet as pq
from edgelab.holdout import a5_bloque
from edgelab.research import catalogo_condiciones as CC
from edgelab.metasimu import roll_nt8 as RN
T = sys.argv[1]; B = "E:/EdgeLab-rev1206/data/m1nt8/"
for s in ("6J", "CL", "ZB", "ZN", "ES"):
    f = pq.ParquetFile(B + f"{s}_M1_nonadj_utc.parquet"); A = []; memo = {}
    for i in range(f.num_row_groups):
        for b in f.iter_batches(batch_size=500_000, row_groups=[i], columns=["datetime", "open", "high", "low", "close"]):
            d = b.to_pandas().reset_index(); d["datetime"] = d.datetime.astype("datetime64[ns]"); d = d[d.datetime < "2026-09-30 22:00"]
            if not len(d): continue
            ny = pd.DatetimeIndex(d.datetime).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
            ds = (ny + pd.Timedelta(hours=6)).normalize()               # 18:00 abre la sesion siguiente
            k = np.asarray(ds.year * 10000 + ds.month * 100 + ds.day)
            for x in np.unique(k): memo.setdefault(int(x), a5_bloque(int(x)) == "DESC")
            ok = np.array([memo[int(x)] for x in k]); m = np.asarray((ny - ds).total_seconds() // 60).astype(int)
            A.append(pd.DataFrame(dict(k=k, m=m, o=d.open.to_numpy("f8"), h=d.high.to_numpy("f8"), l=d.low.to_numpy("f8"), c=d.close.to_numpy("f8")), index=ny)[ok])
    D = pd.concat(A).sort_index(); D = D[~D.index.duplicated(keep="last")]; del A; gc.collect()
    ro = CC.saltos_por_empalme(D[["o", "h", "l", "c"]], s, RN); D = D[(D.m >= -360) & (D.m < 1020)]
    S = np.unique(D.k); i = np.searchsorted(S, D.k); j = D.m.to_numpy() + 360; X = {}
    for q in "ohl": X[q] = np.full((len(S), 1380), np.nan); X[q][i, j] = D[q]
    np.savez(f"{T}/{s}.npz", ses=S, roll=np.isin(S, list(ro)), **X); print(s, len(S), S[0], S[-1], "empalmes", len(ro), flush=True); del D, X; gc.collect()
