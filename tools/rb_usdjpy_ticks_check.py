#!/usr/bin/env python3
"""Chequeo de artefacto (sin selección, sin P&L nuevo de diseño): re-simula tick a tick las operaciones DESC 2016–2022 de RB-USDJPY
(OPS_RB-USDJPY_DESC.csv.gz, simuladas en M1) con el mismo rango y compara R bruto por operación. Si el M1 inventa el positivo,
la versión tick lo pierde. Lee los parquet de ticks por lotes (nunca un archivo entero).

  python tools/rb_usdjpy_ticks_check.py
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "tools"))
import ath_rb_usdjpy as RB  # noqa: E402

D = Path("E:/dukascopy_parquet_dev/USDJPY")
OUT = ROOT / "docs/research/ath_plantillas_20261209"


def srv(ns: np.ndarray) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(pd.to_datetime(ns, utc=True).tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7))


def main() -> int:
    ops = pd.read_csv(OUT / "OPS_RB-USDJPY_DESC.csv.gz", parse_dates=["entrada"])
    ops = ops[ops.entrada.dt.year <= 2022].set_index("entrada")
    m1 = RB.cargar(RB.FUENTES_JPY[:1], "America/New_York", 7)
    rng = {}
    for dia in ops.index:
        g = m1[m1.dia == dia]; mi = g.minuto.to_numpy(); r = (mi >= 180) & (mi < 360)
        rng[dia] = (g.bid_high.to_numpy()[r].max(), g.bid_low.to_numpy()[r].min())
    filas = []
    for f in sorted(D.glob("USDJPY_ticks_*.parquet")):
        pf = pq.ParquetFile(f); buf = []
        for b in pf.iter_batches(columns=["time_utc_ns", "bid", "ask"], batch_size=2_000_000):
            t = b.to_pandas(); s = srv(t.time_utc_ns.to_numpy())
            t["dia"] = s.normalize(); t["minuto"] = s.hour * 60 + s.minute
            buf.append(t[(t.minuto >= 360) & (t.minuto < 1080) & t.dia.isin(ops.index)])
        if not buf: continue
        T = pd.concat(buf)
        for dia, g in T.groupby("dia"):
            hi, lo = rng[dia]; w = hi - lo; bid, ask = g.bid.to_numpy(), g.ask.to_numpy()
            iu = np.argmax(ask >= hi) if (ask >= hi).any() else None; idn = np.argmax(bid <= lo) if (bid <= lo).any() else None
            if iu is None and idn is None: continue
            if idn is None or (iu is not None and iu < idn):
                lado, i, e = 1, iu, ask[iu]; st = np.nonzero(bid[i:] <= lo)[0]; x = bid[i + st[0]] if len(st) else bid[-1]
            else:
                lado, i, e = -1, idn, bid[idn]; st = np.nonzero(ask[i:] >= hi)[0]; x = ask[i + st[0]] if len(st) else ask[-1]
            filas.append(dict(entrada=dia, lado_tick=lado, R_bruto_tick=lado * (x - e) / w))
        print(f.name, len(filas), flush=True)
    X = ops.join(pd.DataFrame(filas).set_index("entrada"), how="inner")
    res = dict(n=len(X), R_bruto_m1=float(X.R_bruto.mean()), R_bruto_tick=float(X.R_bruto_tick.mean()),
               misma_direccion=float((X.lado == X.lado_tick).mean()), corr=float(X.R_bruto.corr(X.R_bruto_tick)),
               dif_media=float((X.R_bruto_tick - X.R_bruto).mean()))
    (OUT / "CHEQUEO_TICKS_RB_USDJPY.json").write_text(json.dumps(res, indent=1), encoding="utf-8"); print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
