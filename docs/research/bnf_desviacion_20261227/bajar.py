"""K68: sin futuros. Baja un mes por vez del M1 de acciones y guarda por acción y día: apertura, extremos, cierre, dólares, precio cada 5 minutos y extremos cada 15. Los días que no son DESC sólo guardan apertura, cierre, extremos y volumen (pasado de la media).
Uso: python bajar.py SALIDA PARTE PARTES"""
import datetime as dt, os, subprocess, sys, time
from zoneinfo import ZoneInfo
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
from edgelab.holdout import a5_bloque
URL = "https://huggingface.co/datasets/mito0o852/OHLCV-1m/resolve/main/data/ohlcv_{a}-{m:02d}.parquet"; NY = ZoneInfo("America/New_York")
def dias(a, m):
    d, L = dt.date(a, m, 1), []
    while d.month == m:
        k = int(d.strftime("%Y%m%d"))
        if d.weekday() < 5 and k < 20261001: L.append(((d - dt.date(1970, 1, 1)).days, k, int(dt.datetime(d.year, d.month, d.day, 12, tzinfo=NY).utcoffset().total_seconds() // 60), a5_bloque(k) == "DESC"))
        d += dt.timedelta(1)
    return L
def meses():
    T = [(a, m) for a in range(2003, 2027) for m in range(1, 13) if a * 100 + m < 202610]; D = [any(x[3] for x in dias(*t)) for t in T]
    return [t for i, t in enumerate(T) if D[i] or any(D[i + 1:i + 3])]                       # dos meses previos a cada tramo, para la media
def resumir(tk, k, mm, o, h, l, c, v, desc):
    """Entran filas ordenadas por acción, día y minuto."""
    nuevo = np.r_[True, (tk[1:] != tk[:-1]) | (k[1:] != k[:-1])]; i0 = np.flatnonzero(nuevo); g = np.cumsum(nuevo) - 1; fin = np.r_[i0[1:], len(tk)] - 1; dv = np.add.reduceat(c * v, i0)
    R = dict(tk=tk[i0], dia=k[i0], o=o[i0], h=np.maximum.reduceat(h, i0), l=np.minimum.reduceat(l, i0), c=c[fin], dv=dv, m0=mm[i0], m1=mm[fin], n=np.diff(np.r_[i0, len(tk)]))
    ok = (dv > 3e6) & desc[k[i0]]; pos = np.where(ok, np.cumsum(ok) - 1, -1); f = pos[g] >= 0; gg, s = pos[g][f], (mm[f] - 570); n = int(ok.sum())
    P = np.full((n, 79), np.nan, np.float32); s5 = s // 5; q = np.r_[True, (gg[1:] != gg[:-1]) | (s5[1:] != s5[:-1])][:len(gg)]; P[gg[q], s5[q]] = o[f][q]; P[:, 78] = R["c"][ok]
    for j in range(77, -1, -1): P[:, j] = np.where(np.isfinite(P[:, j]), P[:, j], P[:, j + 1])
    s15 = s // 15; q = np.flatnonzero(np.r_[True, (gg[1:] != gg[:-1]) | (s15[1:] != s15[:-1])][:len(gg)]); X = np.full((n, 2, 26), np.nan, np.float32)
    if len(q): X[gg[q], 0, s15[q]] = np.minimum.reduceat(l[f], q); X[gg[q], 1, s15[q]] = np.maximum.reduceat(h[f], q)
    R.update(fila=np.flatnonzero(ok), P=P, X=X); return R
def liviano(S):
    """Deja 9 precios del día (09:30, 09:35, 10:00, 10:30, 11:30, 13:30, 15:00, 15:30, 15:55) y los extremos desde las 09:45."""
    if S["P"].shape[1] == 9: return S
    with np.errstate(all="ignore"): S["X"] = np.stack([np.fmin.reduce(S["X"][:, 0, 1:], 1), np.fmax.reduce(S["X"][:, 1, 1:], 1)], 1) if len(S["X"]) else np.zeros((0, 2), np.float32)
    S["P"] = S["P"][:, [0, 1, 6, 12, 24, 48, 66, 72, 77]]; return S
def mes(a, m, sal, tmp):
    destino = f"{sal}/{a}{m:02d}.npz"
    if os.path.exists(destino): return
    t0 = time.time()
    for i in range(12):
        if subprocess.run(["curl", "-sL", "--fail", "-m", "240", "--connect-timeout", "15", "--speed-limit", "300000", "--speed-time", "15", "-o", tmp, URL.format(a=a, m=m)]).returncode == 0: break
        time.sleep(4 * (i + 1))
    else: print("no bajó", a, m, flush=True); return
    D = dias(a, m); base = D[0][0]; pos = np.full(D[-1][0] - base + 1, -1); pos[[x[0] - base for x in D]] = np.arange(len(D)); off = np.array([x[2] for x in D]); desc = np.array([x[3] for x in D]); pf = pq.ParquetFile(tmp); L, resto, orden = [], None, True
    for rg in range(pf.num_row_groups):
        t = pf.read_row_group(rg, columns=["ticker", "timestamp", "open", "high", "low", "close", "volume"])
        if resto is not None: t = pa.concat_tables([resto, t.cast(resto.schema)])
        ult = t["ticker"][len(t) - 1]
        if rg < pf.num_row_groups - 1:
            corte = pc.index(t["ticker"], ult).as_py(); resto = t.slice(corte); t = t.slice(0, corte)
            if corte == 0: continue
        ts = pc.divide(t["timestamp"].cast(pa.int64()), 60_000_000_000).to_numpy(); j = ts // 1440 - base; d = np.where((j >= 0) & (j < len(pos)), pos[np.clip(j, 0, len(pos) - 1)], -1); mm = ts % 1440 + off[np.maximum(d, 0)]; f = (d >= 0) & (mm >= 570) & (mm < 960)
        if not f.any(): continue
        e = t["ticker"].combine_chunks().dictionary_encode() if not pa.types.is_dictionary(t["ticker"].type) else t["ticker"].combine_chunks(); cod = e.indices.to_numpy()[f]; nom = np.array(e.dictionary.to_pylist(), "<U12"); z = [t[x].to_numpy().astype(np.float64)[f] for x in ("open", "high", "low", "close", "volume")]; d, mm = d[f], mm[f]; s = np.lexsort((mm, d, cod))
        R = resumir(cod[s], d[s], mm[s], *(x[s] for x in z), desc); R["tk"] = nom[R["tk"]]; L.append(R)
    n0 = np.cumsum([0] + [len(r["tk"]) for r in L])[:-1]; S = {x: np.concatenate([r[x] for r in L]) for x in L[0] if x != "fila"}; S["fila"] = np.concatenate([r["fila"] + b for r, b in zip(L, n0)]); S["dia"] = np.array([x[1] for x in D])[S["dia"]]
    for x in ("o", "h", "l", "c", "dv"): S[x] = S[x].astype(np.float32)
    S = liviano(S); np.savez(destino + ".tmp.npz", **S); os.rename(destino + ".tmp.npz", destino); print(a, m, len(S["tk"]), len(S["fila"]), round(time.time() - t0), "s", flush=True)
if __name__ == "__main__":
    sal, parte, partes = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = meses()
    if parte < 0: print(len(L)); sys.exit()
    for t in L[parte::partes]: mes(*t, sal, f"{sal}/tmp{parte}.parquet")
