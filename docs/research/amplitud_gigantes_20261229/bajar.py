"""K68: no aplica, acciones sin contratos. Baja cada mes de acciones por minuto y guarda, de las 200 con más dólares operados, apertura, cierre y dólares por minuto de la rueda regular.
Uso: bajar.py CARPETA PARTE PARTES. Baja los meses DESC (hasta 2026-03) y el anterior a cada uno, que sólo sirve para armar la lista y las medias."""
import datetime as dt, subprocess, sys, time
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
from edgelab.holdout import a5_meses
URL = "https://huggingface.co/datasets/mito0o852/OHLCV-1m/resolve/main/data/ohlcv_{}-{:02d}.parquet"; NY = ZoneInfo("America/New_York")


def anterior(y, m): return (y - 1, 12) if m == 1 else (y, m - 1)


def meses_desc(): return sorted((y, m) for y in range(2003, 2027) for m, b in a5_meses(y).items() if b == "DESC" and (2003, 10) <= (y, m) <= (2026, 3))


def mes(y, m, car, tag, fijos=("SPY", "QQQ", "QQQQ")):
    f = car / f"crudo{tag}.parquet"
    for k in range(8):
        if subprocess.run(["curl", "-sL", "--fail", "-m", "200", "-o", str(f), URL.format(y, m)]).returncode == 0: break
        time.sleep(2 * k + 2)
    else: return print("no bajó", y, m)
    t = pq.read_table(f, columns=["timestamp", "open", "close", "volume", "ticker"]); f.unlink(); ts = pc.cast(t["timestamp"], pa.int64()).to_numpy() // 60_000_000_000
    tk = t["ticker"].combine_chunks().dictionary_encode(); tk = tk.combine_chunks() if isinstance(tk, pa.ChunkedArray) else tk; nom = np.array(tk.dictionary.to_pylist()); ix = tk.indices.to_numpy(); o, c, v = (t[k].to_numpy() for k in ("open", "close", "volume")); dv = c * v
    dia = ts // 1440; dd = np.unique(dia); off = np.array([int(dt.datetime.combine(dt.date(1970, 1, 1) + dt.timedelta(int(x)), dt.time(12), NY).utcoffset().total_seconds() // 60) for x in dd]); jd = np.searchsorted(dd, dia); mi = ts % 1440 + off[jd] - 570; reg = (mi >= 0) & (mi < 390)
    spy = np.bincount(jd[reg & (ix == np.flatnonzero(nom == "SPY")[0])], minlength=len(dd)); ok = spy >= 385; nd = np.cumsum(ok) - 1; reg &= ok[jd]; tot = np.bincount(ix[reg], dv[reg], len(nom)); top = np.argsort(-tot)[:200]
    top = np.unique(np.r_[top, [np.flatnonzero(nom == k)[0] for k in fijos if (nom == k).any()]]); pos = np.full(len(nom), -1); pos[top] = np.arange(len(top)); q = reg & (pos[ix] >= 0)
    A = np.full((3, len(top), ok.sum(), 390), np.nan, "f4"); z = (pos[ix[q]], nd[jd[q]], mi[q]); A[0][z], A[1][z], A[2][z] = o[q], c[q], dv[q]
    ses = np.array([int((dt.date(1970, 1, 1) + dt.timedelta(int(x))).strftime("%Y%m%d")) for x in dd[ok]]); np.savez(car / f"m_{y}{m:02d}.npz", A=A, tk=nom[top].astype("U12"), dv=tot[top], ses=ses)


def main():
    car, i, n = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); M = sorted(set(meses_desc()) | {anterior(*x) for x in meses_desc()})[i::n]
    for y, m in M:
        if not (car / f"m_{y}{m:02d}.npz").exists(): t0 = time.time(); mes(y, m, car, i); print(y, m, round(time.time() - t0, 1), flush=True)


if __name__ == "__main__": main()
