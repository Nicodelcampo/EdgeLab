"""K68: no aplica, acciones sin contratos. De cada mes DESC (y el anterior) guarda, para toda acción con algún día de 1 millón de dólares o más, los precios a las horas que usan las reglas de IDEAS.md.
Uso: horas.py CARPETA PARTE PARTES [diario]. Con «diario» baja los meses que faltan y guarda sólo X en x_AAAAMM.npz: hace falta el año entero para saber qué subió y qué cayó antes. d_AAAAMM.npz: O [acción, día, hora] primera apertura en los 5 minutos desde la hora; C último cierre ANTES de la hora; X máximo, mínimo, cierre y dólares del día.
Los meses que no son DESC sólo sirven como pasado: lista del mes y medias."""
import datetime as dt, subprocess, sys, time
from pathlib import Path
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ.parent / "amplitud_gigantes_20261229"))
import bajar as B
HORAS = np.array(sorted({0, 1, 2, 15, 16, 270, 271, 279, 330, 331, 360, 361, 380, 381, 385, 386, 389, *range(30, 361, 30)}))


def puntos(o, c):
    """(primera apertura en [h, h+5), último cierre antes de h) para cada hora."""
    n = o.shape[2]; j = np.where(np.isfinite(c), np.arange(n, dtype="i4"), -1); j = np.maximum.accumulate(j, 2); O, C = [], []
    for h in HORAS:
        w = o[:, :, h:h + 5]; k = np.isfinite(w).argmax(2)[..., None]; O.append(np.take_along_axis(w, k, 2)[..., 0])
        i = j[:, :, h - 1] if h else np.full(o.shape[:2], -1); C.append(np.where(i >= 0, np.take_along_axis(c, np.maximum(i, 0)[..., None], 2)[..., 0], np.nan))
    return np.stack(O, 2), np.stack(C, 2)


def mes(y, m, car, tag, solo_dia=False):
    f = car / f"crudo{tag}.parquet"
    for k in range(7):
        if subprocess.run(["curl", "-sL", "--fail", "-m", "240", "-o", str(f), B.URL.format(y, m)]).returncode == 0: break
        time.sleep(20 * k + 5)
    else: return print("no bajó", y, m, flush=True)
    pf = pq.ParquetFile(f, memory_map=False); idn, off, P = {}, {}, []                       # por partes y sólo la rueda: entero no entra en memoria
    for lote in pf.iter_batches(2_000_000, columns=["timestamp", "open", "high", "low", "close", "volume", "ticker"]):
        ts = pc.cast(lote.column("timestamp"), pa.int64()).to_numpy(zero_copy_only=False) // 60_000_000_000; dia = ts // 1440
        for x in np.unique(dia): off.setdefault(int(x), int(dt.datetime.combine(dt.date(1970, 1, 1) + dt.timedelta(int(x)), dt.time(12), B.NY).utcoffset().total_seconds() // 60))
        ks = np.array(sorted(off)); mi = ts % 1440 + np.array([off[k] for k in ks])[np.searchsorted(ks, dia)] - 570; q = (mi >= 0) & (mi < 390); tk = lote.column("ticker").dictionary_encode()
        loc = np.array([idn.setdefault(n, len(idn)) for n in tk.dictionary.to_pylist()], "i4"); P.append((loc[tk.indices.to_numpy(zero_copy_only=False)][q], dia[q].astype("i4"), mi[q].astype("i2"), *(lote.column(k).to_numpy(zero_copy_only=False)[q].astype("f4") for k in ("open", "high", "low", "close", "volume"))))
    del pf, lote; f.unlink(); ix, dia, mi, o, h, l, c, v = (np.concatenate(z) for z in zip(*P)); del P; nom = np.array(list(idn)); dd = np.unique(dia); jd = np.searchsorted(dd, dia); reg = np.ones(len(ix), bool)
    spy = np.bincount(jd[reg & (ix == np.flatnonzero(nom == "SPY")[0])], minlength=len(dd)); ok = spy >= 385; nd = np.cumsum(ok) - 1; reg &= ok[jd]; ND = int(ok.sum()); ix, d, mi, o, h, l, c, v = (z[reg] for z in (ix, nd[jd], mi, o, h, l, c, v))
    dol = np.bincount(ix * ND + d, c.astype("f8") * v, len(nom) * ND).reshape(-1, ND); sel = np.flatnonzero(dol.max(1) >= 1e6); pos = np.full(len(nom), -1); pos[sel] = np.arange(len(sel)); q = pos[ix] >= 0; ix, d, mi, o, h, l, c = (z[q] for z in (pos[ix], d, mi, o, h, l, c))
    S = (len(sel), ND, 390); Do, Dc = (np.full(S, np.nan, "f4") for _ in "oc"); Do[ix, d, mi] = o; Dc[ix, d, mi] = c; O, C = puntos(Do, Dc)
    X = np.full((len(sel), ND, 4), np.nan, "f4"); hi = np.full(S[0] * ND, -np.inf, "f4"); lo = np.full(S[0] * ND, np.inf, "f4"); np.maximum.at(hi, ix * ND + d, h); np.minimum.at(lo, ix * ND + d, l); X[..., 0], X[..., 1] = np.where(np.isfinite(hi), hi, np.nan).reshape(S[:2]), np.where(np.isfinite(lo), lo, np.nan).reshape(S[:2])
    j = np.maximum.accumulate(np.where(np.isfinite(Dc), np.arange(390, dtype="i4"), -1), 2)[:, :, -1]; X[..., 2] = np.where(j >= 0, np.take_along_axis(Dc, np.maximum(j, 0)[..., None], 2)[..., 0], np.nan); X[..., 3] = dol[sel]
    ses = np.array([int((dt.date(1970, 1, 1) + dt.timedelta(int(x))).strftime("%Y%m%d")) for x in dd[ok]]); np.savez(car / f"{'x' if solo_dia else 'd'}_{y}{m:02d}.npz", **({} if solo_dia else dict(O=O, C=C)), X=X, tk=nom[sel].astype("U12"), ses=ses, horas=HORAS); return len(sel), ND


def main():
    car, i, n = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); car.mkdir(parents=True, exist_ok=True)
    con = set(B.meses_desc()) | {B.anterior(*x) for x in B.meses_desc()}; dia = len(sys.argv) > 4; todos = {(y, m) for y in range(2003, 2027) for m in range(1, 13) if (2003, 9) <= (y, m) <= (2026, 3)}
    for y, m in sorted(todos - con if dia else con)[i::n]:
        if not (car / f"{'x' if dia else 'd'}_{y}{m:02d}.npz").exists(): t0 = time.time(); r = mes(y, m, car, f"{i}{'x' if dia else ''}", dia); print(y, m, r, round(time.time() - t0, 1), flush=True)


if __name__ == "__main__": main()
