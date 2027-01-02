"""Baja los meses con días DESC y guarda sólo los ETF de la lista, por minuto. Uso: bajar.py <carpeta en RAM> <parte> <partes>. El mes crudo se borra.

K68: no aplica — ETF al contado. Los días que no son DESC no se guardan."""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parents[2]), str(AQ.parent / "acciones_en_juego_intradia_20261225")]
import extraer as E  # noqa: E402

LISTA = "SPY QQQ IWM VXX UVXY SVXY VIXY TVIX XIV VIXM VXZ SVIX UVIX TQQQ SQQQ SOXL SOXS TNA TZA UPRO SPXU LABU LABD NUGT DUST JNUG JDST UCO SCO BOIL KOLD USO UNG GLD SLV TLT HYG".split()

if __name__ == "__main__":
    tmp, i, n = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); ms = [(a, m) for a in range(2009, 2027) for m in range(1, 13) if a * 100 + m <= 202609]; ms = [x for x in ms if E.dias_mes(*x)][i::n]
    for a, m in ms:
        s = tmp / f"e_{a}{m:02d}.parquet"; f = tmp / f"crudo{i}.parquet"
        if s.exists(): continue
        if subprocess.run(["curl", "-sL", "--fail", "-m", "200", "--retry", "3", "-o", str(f), E.URL.format(a=a, m=m)]).returncode: print("no bajó", a, m, flush=True); continue
        d = E.dias_mes(a, m); t = pq.read_table(f, columns=["timestamp", "ticker", "open", "high", "low", "close", "volume"], filters=pc.field("ticker").isin(LISTA)); q = t["timestamp"].cast(pa.int64()).to_numpy(); u = 60_000_000_000 if q.max() > 1e17 else 60_000_000 if q.max() > 1e14 else 60_000; k = q // u; dia = k // 1440
        f.unlink(); ok = np.isin(dia, list(d)); t = t.filter(pa.array(ok)); dia, k = dia[ok], k[ok]; ses = np.array([d[x][0] for x in dia]); mi = np.array([k[j] % 1440 + d[x][1] for j, x in enumerate(dia)], dtype="int16"); pq.write_table(t.drop(["timestamp"]).append_column("ses", pa.array(ses)).append_column("m", pa.array(mi)), s)
    print("listo", i, len(ms))
