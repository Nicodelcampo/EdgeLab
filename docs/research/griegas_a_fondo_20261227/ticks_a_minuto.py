"""K68: excluye — todo lo que no sea DESC, ticks fuera de horario regular y sin agresor. Junta por minuto las compras y ventas de ES y NQ, de 09:20 a 16:00. Uso: ticks_a_minuto.py ES|NQ"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
from edgelab.sdk import senales as S


def main():
    s = sys.argv[1]; M = S.cargar_con_pasado(s, ("DESC",)); D = np.sort(M.ses[M.pedidas()]); f = pq.ParquetFile(Path("data/ticks_crudos") / f"{s}_ticks.parquet"); k = f.schema_arrow.names.index("trade_date"); L = []; n = 0
    for i in range(f.num_row_groups):
        e = f.metadata.row_group(i).column(k).statistics
        if e is not None and e.has_min_max and not ((D >= e.min) & (D <= e.max)).any(): continue
        x = f.read_row_group(i, columns=["ts_utc_ns", "volume", "aggressor", "contract", "trade_date", "outside_regular"]).to_pandas(); x = x[x.trade_date.isin(D) & ~x.outside_regular]
        if len(x): n += len(x); x["bucket_utc_ns"] = x.ts_utc_ns // 60_000_000_000 * 60_000_000_000; v = x.volume.astype("int64"); x["volume"] = v; x["signed_volume"] = v * x.aggressor.astype("int64"); L.append(x.groupby(["trade_date", "contract", "bucket_utc_ns"], observed=True)[["volume", "signed_volume"]].sum())
    g = pd.concat(L).groupby(level=[0, 1, 2]).sum().reset_index(); t = pd.to_datetime(g.bucket_utc_ns, utc=True).dt.tz_convert("America/New_York"); m = t.dt.hour * 60 + t.dt.minute; g = g[m.between(560, 959)]; g.to_parquet(Path("data/flujo_60s") / f"{s}__60s.parquet"); print(s, "ticks", n, "minutos", len(g), "días", g.trade_date.nunique(), g.trade_date.min(), g.trade_date.max(), "contratos", sorted(g.contract.astype(str).unique()), "minutos con dos contratos", int(g.duplicated("bucket_utc_ns").sum()))


if __name__ == "__main__": main()
