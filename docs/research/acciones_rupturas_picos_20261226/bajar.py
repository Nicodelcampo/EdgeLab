"""Baja un mes por vez y guarda por acción y día: niveles previos, camino por minuto con volumen y 5 días previos en velas de 5 minutos.
Uso: python -I bajar.py <tmp> <eleccion|reserva> <parte> <partes>. El mes crudo se pisa. Los días previos pueden no ser DESC: sólo dan niveles, ATR y medias."""
import datetime as dt, subprocess, sys, time
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parents[2]), str(AQ.parent / "acciones_en_juego_intradia_20261225")]
import extraer as E
from edgelab.holdout import a5_bloque
H = 25; U = E.U; NC = 8                                      # días de historia; o h l c dv dv5 dvpre div
X = ["base", "ay", "atr", "dv14", "rv5", "rvpre", "ret_ay", "r5", "r20", "s1", "s2", "preH", "preL", "ayH", "ayL", "d5H", "d5L", "d20H", "d20L", "rango_ay", "n"]


def dias(a, m):
    ny, d, o = ZoneInfo("America/New_York"), dt.date(a, m, 1), []
    while d.month == m:
        s = int(d.strftime("%Y%m%d")); b = a5_bloque(s)
        if d.weekday() < 5 and b != "TERMINAL": o.append(((d - dt.date(1970, 1, 1)).days, s, int(dt.datetime(d.year, d.month, d.day, 12, tzinfo=ny).utcoffset().total_seconds() / 60), b == "DESC"))
        d += dt.timedelta(1)
    return o


def cinco(x, f): return f(x.reshape(len(x), 78, 5), 2)


def mes(a, m, tmp, est, etf, medir, tag):
    t0 = time.time(); f = tmp / f"mes{tag}.parquet"
    for k in range(12):
        if subprocess.run(["curl", "-sL", "--fail", "-m", "300", "--connect-timeout", "15", "--speed-limit", "400000", "--speed-time", "15", "-o", str(f), E.URL.format(a=a, m=m)]).returncode == 0: break
        time.sleep(3 * (k + 1))
    else: raise SystemExit(f"no bajó {a}-{m}")
    t1 = time.time(); L = dias(a, m); spy = pq.read_table(f, columns=["timestamp"], filters=[("ticker", "==", "SPY")])["timestamp"].cast(pa.int64()).to_numpy() // 60_000_000_000
    n = {k: int((((q := spy[spy // 1440 == k] % 1440 + of) >= 570) & (q < 960)).sum()) for k, _, of, _ in L}
    L = [z for z in L if n[z[0]] > 0]; kd = np.array([z[0] for z in L]); ses = np.array([z[1] for z in L]); off = np.array([z[2] for z in L]); des = np.array([z[3] for z in L]); val = np.array([n[k] >= 385 for k in kd]); nd = len(L)
    pos = np.full(kd[-1] - kd[0] + 1, -1); pos[kd - kd[0]] = np.arange(nd); hist = est["h"]; nue = {}; S = []; mu, nu = np.zeros((nd, 390)), np.zeros(nd); pf = pq.ParquetFile(f)

    def cerrar(tk, partes):
        d, mm, o_, h_, l_, c_, v_ = (np.concatenate(z) for z in zip(*partes)); P0 = hist.get(tk)
        if P0 is None and (len(d) < 200 or (c_ * v_).sum() < 5e6): return
        reg = mm >= 570; A = np.full((5, nd * 390), np.nan); i = d[reg] * 390 + mm[reg] - 570
        for r, x in zip(A, (o_, h_, l_, c_, v_)): r[i] = x[reg]
        o, h, l, c, v = A.reshape(5, nd, 390); dv = np.nan_to_num(c * v); prox, cf, hf, lf, of, _ = E.rellenar(o, h, l, c, v); b = val & np.isfinite(o[:, :5]).any(1) & np.isfinite(o[:, 360:]).any(1)
        F = np.full((nd, NC), np.nan, "f4"); HL = np.full((nd, 2, 78), np.nan, "f4"); g = ~reg; pre = np.full((nd, 2), np.nan)
        if g.any(): z1, z2 = np.full(nd, -np.inf), np.full(nd, np.inf); np.maximum.at(z1, d[g], h_[g]); np.minimum.at(z2, d[g], l_[g]); pre[:, 0] = np.where(np.isfinite(z1), z1, np.nan); pre[:, 1] = np.where(np.isfinite(z2), z2, np.nan)
        dvp = np.bincount(d[g], (c_ * v_)[g], nd) if g.any() else np.zeros(nd)
        if b.any():
            F[b, 0] = prox[b, 0]; F[b, 1] = np.nanmax(hf[b], 1); F[b, 2] = np.nanmin(lf[b], 1); F[b, 3] = cf[b, 389]; F[b, 4] = dv[b].sum(1); F[b, 5] = dv[b, :5].sum(1); F[b, 6] = dvp[b]
            HL[b, 0] = np.nan_to_num(cinco(np.nan_to_num(hf[b], nan=-1), np.max), nan=-1); HL[b, 1] = cinco(np.nan_to_num(lf[b], nan=1e9), np.min); HL[(HL <= 0) | (HL >= 1e9)] = np.nan
        P, Q = (np.vstack([P0[0], F]), np.concatenate([P0[1], HL])) if P0 is not None else (F, HL); n0 = len(P) - nd; m0 = len(Q) - nd
        ant = np.r_[np.nan, P[:-1, 3]]
        with np.errstate(all="ignore"): rz = P[:, 0] / ant; P[:, 7] = (np.abs(np.log(rz)) > .35) & (np.abs(np.maximum(rz, 1 / rz)[:, None] / E.RATIOS - 1) < E.TOL).any(1)
        nue[tk] = (P[-H:], Q[-5:])
        if not medir or tk in etf and tk != "SPY": return
        for j in range(nd):
            q = n0 + j
            if not (des[j] and val[j] and b[j]) or q < 15 or P[q, 7]: continue
            W = P[q - 14:q]; ok = np.isfinite(W[:, 3]); ay = P[q - 1, 3]
            if ok.sum() < 10 or not ay > 5 or W[ok, 4].mean() < 30e6: continue
            ca = np.where((W[:, 7] > 0) | ~np.isfinite(ant[q - 14:q]), W[:, 0], ant[q - 14:q]); atr = np.nanmean((np.fmax(W[:, 1], ca) - np.fmin(W[:, 2], ca)) / ca)
            if atr * ay <= .5: continue
            if tk != "SPY": mu[j] += np.nan_to_num(cf[j, 389] / prox[j], nan=1.0); nu[j] += 1
            z = lambda k: P[q - k:q] if q >= k and not np.nansum(P[q - k + 1:q, 7]) and np.isfinite(P[q - k:q, 3]).mean() > .8 else np.full((k, NC), np.nan)
            with np.errstate(all="ignore"):
                r = np.diff(np.log(cf[j])); w5, w20 = z(5), z(20); rv5 = P[q, 5] / np.nanmean(W[:, 5])
                x = [P[q, 0], ay, atr, W[ok, 4].mean(), rv5, P[q, 6] / max(np.nanmean(W[:, 6]), 1e4), ay / P[q - 2, 3] - 1 if not P[q - 1, 7] else 0., ay / w5[0, 0] - 1, ay / w20[0, 0] - 1, np.nanmean(r[1:30] * r[:29]), np.nanmean(r[31:] * r[30:-1]),
                     *pre[j], P[q - 1, 1], P[q - 1, 2], w5[:, 1].max(), w5[:, 2].min(), w20[:, 1].max(), w20[:, 2].min(), (P[q - 1, 1] - P[q - 1, 2]) / ay, np.isfinite(o[j]).sum()]
            pic = np.full((5, 2, 78), np.nan, 'f4'); y = Q[max(m0 + j - 5, 0):m0 + j]; pic[5 - len(y):] = y; mal = np.flatnonzero(P[q - 4:q, 7] > 0)
            if len(mal): pic[:mal[-1] + 1] = np.nan
            if rv5 >= 1 or tk == "SPY": S.append((j, tk, x, E.cod(np.stack([of[j], hf[j], lf[j], cf[j]]), P[q, 0]), np.clip(dv[j] / (x[3] / 390) * 20, 0, 65000).astype("u2"), E.cod(pic, P[q, 0])))
            else: S.append((j, tk, x, None, None, None))
    ab, pt = None, []
    for rg in range(pf.num_row_groups):
        t = pf.read_row_group(rg); ts = pc.divide(t["timestamp"].cast(pa.int64()), 60_000_000_000).to_numpy(); k = ts // 1440 - kd[0]; dd = np.where((k >= 0) & (k < len(pos)), pos[np.clip(k, 0, len(pos) - 1)], -1); mm = ts % 1440 + np.where(dd >= 0, off[np.maximum(dd, 0)], 0); q = np.flatnonzero((dd >= 0) & (mm >= 240) & (mm < 960))
        en = t["ticker"].combine_chunks(); en = (en.chunk(0) if isinstance(en, pa.ChunkedArray) else en).dictionary_encode(); ind = en.indices.to_numpy(zero_copy_only=False)[q]; nom = en.dictionary.to_pylist(); dd, mm = dd[q], mm[q]; co = [t[c].to_numpy()[q] for c in ("open", "high", "low", "close", "volume")]; del t
        if not len(q): continue
        cor = np.r_[0, np.flatnonzero(np.diff(ind)) + 1, len(ind)]
        for i0, i1 in zip(cor[:-1], cor[1:]):
            tk = nom[ind[i0]]
            if tk != ab:
                if ab is not None: cerrar(ab, pt)
                ab, pt = tk, []
            pt.append((dd[i0:i1], mm[i0:i1], *[c[i0:i1] for c in co]))
    if ab is not None: cerrar(ab, pt)
    tot = min(H, est["n"] + nd); vac = lambda k, *s: np.full((k, *s), np.nan, "f4")
    for tk, (p, z) in hist.items():
        if tk not in nue: nue[tk] = (np.vstack([p, vac(nd, NC)])[-H:], np.concatenate([z, vac(nd, 2, 78)])[-5:])
    est["h"] = {tk: (np.vstack([vac(tot - len(p), NC), p]) if len(p) < tot else p[-tot:], np.concatenate([vac(5 - len(z), 2, 78), z]) if len(z) < 5 else z) for tk, (p, z) in nue.items() if np.isfinite(p[:, 3]).any()}; est["n"] = tot
    if medir and S:
        J = np.array([s[0] for s in S]); T = np.array([s[1] for s in S]).astype("U12"); V = np.array([s[2] for s in S], "f8"); ca = np.array([s[3] is not None for s in S]); acc = T != "SPY"; r20 = np.full(len(S), np.nan); r5 = r20.copy(); que = T == "SPY"
        for j in np.unique(J):
            z = np.flatnonzero((J == j) & acc)
            for col, r in ((7, r5), (8, r20)): w = z[np.isfinite(V[z, col])]; r[w] = np.argsort(np.argsort(V[w, col])) / max(len(w) - 1, 1)
            w = z[ca[z]]; que[w[np.argsort(-V[w, 4])[:40]]] = True
            for sg in (1, -1): y = w[np.isfinite(r20[w])]; que[y[np.argsort(sg * r20[y])[:15]]] = True
        k = np.flatnonzero(que & ca); np.savez_compressed(tmp / f"p_{a}{m:02d}.npz", tk=T[k], dia=ses[J[k]], x=np.c_[V[k], r5[k], r20[k]], p=np.stack([S[i][3] for i in k]), v=np.stack([S[i][4] for i in k]), pic=np.stack([S[i][5] for i in k]), dias=ses, mu=(mu / np.maximum(nu, 1)[:, None]).astype("f4"), nu=nu)
    print(f"{a}{m:02d}", "bajar", round(t1 - t0), "proc", round(time.time() - t1), "medir", medir, "filas", len(S), "por día", round(nu[nu > 0].mean()) if medir and (nu > 0).any() else 0, flush=True)


if __name__ == "__main__":
    tmp = Path(sys.argv[1]); parte, partes = int(sys.argv[3]), int(sys.argv[4]); etf = set()
    for lin in (tmp / "nasdaqtraded.txt").read_text().splitlines()[1:]:
        c = lin.split("|")
        if len(c) > 8 and (c[5] == "Y" or c[7] == "Y"): etf.add(c[1])
    if sys.argv[2] == "tercero":                             # los DESC de 2003 en adelante que no están en los otros dos grupos
        from edgelab.holdout import a5_meses
        v = {z for q in (E.ELECCION, E.RESERVA) for b in q for z in E.meses(*b)}; B = []
        for z in ((y, m) for y in range(2003, 2027) for m, c in sorted(a5_meses(y).items()) if c == "DESC" and y * 100 + m <= 202603 and (y, m) not in v):
            n = z[0] * 12 + z[1]; k = f"{z[0]}{z[1]:02d}"
            if B and n == B[-1][2] + 1: B[-1][1:] = [k, n]
            else: B.append([k, k, n])
        B = [(a, b) for a, b, _ in B]
    elif "-" in sys.argv[2]: B = [tuple(sys.argv[2].split("-"))]
    else: B = {"eleccion": E.ELECCION, "reserva": E.RESERVA}[sys.argv[2]]
    B = sorted(B, key=lambda b: -len(list(E.meses(*b)))); carga = [0] * partes; mio = []
    for b in B:
        i = int(np.argmin(carga)); carga[i] += len(list(E.meses(*b))) + 1
        if i == parte: mio.append(b)
    for ini, fin in mio:
        ms = list(E.meses(ini, fin))
        if all((tmp / f"p_{a}{m:02d}.npz").exists() for a, m in ms): continue
        a, m = ms[0]; est = dict(h={}, n=0); mes(*((a - 1, 12) if m == 1 else (a, m - 1)), tmp, est, etf, False, parte)
        for a, m in ms: mes(a, m, tmp, est, etf, True, parte)
    (tmp / f"mes{parte}.parquet").unlink(missing_ok=True)
