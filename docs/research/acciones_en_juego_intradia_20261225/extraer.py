"""Baja un mes por vez del dataset M1 de acciones y guarda sólo un resumen por acción y día (sólo días DESC).

Uso: python -I extraer.py <carpeta_temporal> <eleccion|reserva>
El mes crudo se pisa siempre en <carpeta_temporal>/mes.parquet. Salida: <carpeta_temporal>/r_AAAAMM.npz + bitacora.jsonl.
Todo lo «previo» (volumen de 14 días, ATR, medias por media hora) usa días anteriores a la operación, contiguos y DESC.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

sys.path.insert(0, "/home/user/EdgeLab")
from edgelab.holdout import a5_bloque  # noqa: E402

URL = "https://huggingface.co/datasets/mito0o852/OHLCV-1m/resolve/main/data/ohlcv_{a}-{m:02d}.parquet"
ELECCION = [("202506", "202508"), ("202410", "202412"), ("202307", "202310"), ("202201", "202203"), ("202105", "202106"),
            ("202008", "202010"), ("201910", "201911"), ("201906", "201907"), ("201806", "201808"), ("201704", "201708"),
            ("201605", "201606"), ("201409", "201502"), ("201405", "201406"), ("201306", "201310"), ("201205", "201207"),
            ("201011", "201104"), ("201007", "201009")]
RESERVA = [("202602", "202603"), ("202502", "202504"), ("202312", "202402"), ("202205", "202207"), ("202108", "202109"),
           ("202005", "202006"), ("201902", "201904"), ("201712", "201801"), ("201608", "201610"), ("201504", "201507"),
           ("201312", "201401"), ("201211", "201212"), ("201106", "201108")]
NF = 23                              # o h l c dv dv5 dv15 dv30 dv60 dvpre + 13 medias horas
HH = np.arange(0, 391, 30)
GRILLA = np.arange(0, 390, 5)        # precio = apertura de la primera vela en o después de t
TARDE_T = np.array([0, 5, 15, 30, 60, 90, 150, 210, 270, 330, 360, 375])
RATIOS = np.array([1.5, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50, 100])
TOL = np.where(RATIOS < 2, 0.015, 0.035)   # división: salto a menos de 3,5 % de un cociente entero (1,5 % para 3 por 2)
CFG = {"acciones": True, "etf": False, "prefijo": "r_", "ruta_liquidas": False}   # la segunda ronda (R2_extraer.py) lo cambia
U = 0.5e-4                           # unidad de guardado: medio punto básico contra la apertura del día


def meses(ini, fin):
    a, m = int(ini[:4]), int(ini[4:])
    while a * 100 + m <= int(fin):
        yield a, m
        a, m = (a + 1, 1) if m == 12 else (a, m + 1)


def dias_mes(a, m):
    """{dia UTC (entero desde 1970): (yyyymmdd, desfase en minutos)} sólo de los días DESC."""
    import datetime as dt
    from zoneinfo import ZoneInfo
    ny, out, d = ZoneInfo("America/New_York"), {}, dt.date(a, m, 1)
    while d.month == m:
        if d.weekday() < 5 and a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC":
            off = dt.datetime(d.year, d.month, d.day, 12, tzinfo=ny).utcoffset().total_seconds() / 60
            out[(d - dt.date(1970, 1, 1)).days] = (int(d.strftime("%Y%m%d")), int(off))
        d += dt.timedelta(days=1)
    return out


def cod(x, base):
    z = np.round((x / base - 1) / U)
    return np.where(np.isfinite(z), np.clip(z, -32000, 32000), -32768).astype(np.int16)


def rellenar(o, h, l, c, v):
    """Velas densas nd x 390: apertura «próxima» (para ejecutar) y resto plano al último cierre."""
    nd = o.shape[0]; idx = np.arange(390)
    ok = np.isfinite(o)
    sig = np.where(ok, idx, 9999); sig = np.minimum.accumulate(sig[:, ::-1], axis=1)[:, ::-1]
    prox = np.where(sig < 9999, np.take_along_axis(np.nan_to_num(o), np.minimum(sig, 389), 1), np.nan)
    ant = np.where(ok, idx, -1); ant = np.maximum.accumulate(ant, axis=1)
    cf = np.where(ant >= 0, np.take_along_axis(np.nan_to_num(c), np.maximum(ant, 0), 1), np.nan)
    return prox, cf, np.where(ok, h, cf), np.where(ok, l, cf), np.where(ok, o, cf), nd


def procesar(tk, d, m, cols, nd, validos, hist, util, sal, etf):
    o = np.full(nd * 390, np.nan); h, l, c, v = o.copy(), o.copy(), o.copy(), np.zeros(nd * 390)
    reg = m >= 570
    dvpre = np.bincount(d[~reg], weights=(cols[3] * cols[4])[~reg], minlength=nd) if (~reg).any() else np.zeros(nd)
    i = d[reg] * 390 + m[reg] - 570
    for arr, x in zip((o, h, l, c, v), cols): arr[i] = x[reg]
    o, h, l, c, v = (x.reshape(nd, 390) for x in (o, h, l, c, v))
    dv = np.nan_to_num(c * v)
    F = np.full((nd, NF), np.nan)
    tot = dv.sum(1)
    if tot.max() < 5e6 and hist is None: return None
    prox, cf, hf, lf, of, _ = rellenar(o, h, l, c, v)
    bien = validos & np.isfinite(o[:, :5]).any(1) & np.isfinite(o[:, 360:]).any(1)
    b = bien
    with np.errstate(all="ignore"):
        F[b, 0] = prox[b, 0]; F[b, 1] = np.nanmax(hf[b], 1); F[b, 2] = np.nanmin(lf[b], 1); F[b, 3] = cf[b, 389]; F[b, 4] = tot[b]
        for k, n in enumerate((5, 15, 30, 60)): F[b, 5 + k] = dv[b, :n].sum(1)
        F[b, 9] = dvpre[b]
        px = np.column_stack([prox[:, t] for t in HH[:-1]] + [cf[:, 389]])
        F[b, 10:23] = (px[b, 1:] / px[b, :-1] - 1)
    H = np.vstack([hist, F]) if hist is not None else F
    n0 = H.shape[0] - nd
    es_etf = tk in etf
    if not CFG["etf" if es_etf else "acciones"] and tk not in ("SPY", "QQQ", "IWM"): return F
    for j in range(nd):
        if not util[j] or not bien[j]: continue
        q = n0 + j
        if q < 15: continue
        P = H[q - 14:q]; ay = P[-1]
        if not np.isfinite(ay[3]): continue
        ok = np.isfinite(P[:, 3])
        if ok.sum() < 10: continue
        dv14 = P[ok, 4].mean()
        if dv14 < (100e6 if CFG["etf"] and es_etf else 30e6) or ay[3] <= 5: continue
        ca = H[q - 15:q - 1, 3]
        rz = P[:, 0] / ca
        part = (np.abs(np.log(rz)) > 0.35) & ((np.abs(np.maximum(rz, 1 / rz)[:, None] / RATIOS - 1) < TOL).any(1))
        ca = np.where(part | ~np.isfinite(ca), P[:, 0], ca)
        tr = (np.fmax(P[:, 1], ca) - np.fmin(P[:, 2], ca)) / ca
        atr = np.nanmean(tr)
        if atr * ay[3] <= 0.5 and not (CFG["etf"] and es_etf): continue
        gz = F[j, 0] / ay[3]
        if abs(np.log(gz)) > 0.35 and (np.abs(max(gz, 1 / gz) / RATIOS - 1) < TOL).any():
            sal["div"].append((tk, j, float(ay[3]), float(F[j, 0]))); continue
        with np.errstate(all="ignore"):
            rv = [F[j, 5 + k] / np.nanmean(P[:, 5 + k]) for k in range(4)] + [F[j, 9] / max(np.nanmean(P[:, 9]), 1e4)]
            r = np.diff(np.log(cf[j])); r1, r2 = r[:30], r[30:]
            s1, s2 = np.nanmean(r1[1:] * r1[:-1]), np.nanmean(r2[1:] * r2[:-1])
            ret_ay = ay[3] / H[q - 2, 3] - 1 if np.isfinite(H[q - 2, 3]) else np.nan
        base = F[j, 0]
        sal["tk"].append(tk); sal["d"].append(j); sal["etf"].append(es_etf)
        sal["x"].append([base, ay[3], base / ay[3] - 1, atr, dv14, *rv, ret_ay, s1, s2, F[j, 4], np.isfinite(o[j]).sum(),
                         ay[3] / ay[0] - 1])
        g = np.concatenate([prox[j, GRILLA], [cf[j, 389]], prox[j, TARDE_T + 1], prox[j, TARDE_T + 2]])
        sal["g"].append(cod(g, base))
        sal["hh"].append(np.clip(np.nan_to_num(np.concatenate([ay[10:23], np.nanmean(P[:, 10:23], 0)]) / U), -32000, 32000).astype(np.int16))
        if max(rv[0], rv[1], rv[2]) >= 1.0 or tk == "SPY":
            sal["p"][len(sal["tk"]) - 1] = cod(np.stack([of[j], hf[j], lf[j], cf[j]]), base)
    return F


def correr_mes(a, m, tmp, estado, etf, prueba):
    t0 = time.time(); f = tmp / "mes.parquet"
    for intento in range(12):
        r = subprocess.run(["curl", "-sL", "--fail", "-m", "240", "--connect-timeout", "15", "--speed-limit", "500000", "--speed-time", "12", "-o", str(f), URL.format(a=a, m=m)])
        if r.returncode == 0: break
        time.sleep(3 * (intento + 1))
    else: raise SystemExit(f"no bajó {a}-{m}")
    t1 = time.time()
    dias = dias_mes(a, m); claves = np.array(sorted(dias)); offs = np.array([dias[k][1] for k in claves])
    spy = pq.read_table(f, columns=["timestamp", "volume"], filters=[("ticker", "==", "SPY")])
    ts = spy["timestamp"].cast(pa.int64()).to_numpy() // 60_000_000_000
    n_spy = {}
    for k, of in zip(claves, offs):
        mm = ts[(ts // 1440) == k] % 1440 + of
        n_spy[k] = int(((mm >= 570) & (mm < 960)).sum())
    claves = np.array([k for k in claves if n_spy[k] > 0]); offs = np.array([dias[k][1] for k in claves])
    ses = [dias[k][0] for k in claves]; nd = len(ses)
    validos = np.array([n_spy[k] >= 385 for k in claves])
    n_prev = estado["n"]
    util = validos & (np.arange(nd) + n_prev >= 15)
    pos = np.full(claves[-1] - claves[0] + 1, -1); pos[claves - claves[0]] = np.arange(nd)
    sal = {"tk": [], "d": [], "x": [], "g": [], "hh": [], "p": {}, "div": [], "etf": []}
    nuevo, vistos, rep, arr = {}, set(), 0, None
    pf = pq.ParquetFile(f)

    def cerrar(tk, partes):
        d, mm, *cols = (np.concatenate(z) for z in zip(*partes))
        if len(d) < 200 and tk not in estado["h"]: return
        F = procesar(tk, d, mm, cols, nd, validos, estado["h"].get(tk), util, sal, etf)
        if F is not None: nuevo[tk] = F

    abierto, partes = None, []
    for rg in range(pf.num_row_groups):
        t = pf.read_row_group(rg)
        tsm = pc.divide(t["timestamp"].cast(pa.int64()), 60_000_000_000).to_numpy()
        k = tsm // 1440 - claves[0]
        dd = np.where((k >= 0) & (k < len(pos)), pos[np.clip(k, 0, len(pos) - 1)], -1)
        mm = tsm % 1440 + np.where(dd >= 0, offs[np.maximum(dd, 0)], 0)
        q = np.flatnonzero((dd >= 0) & (mm >= 240) & (mm < 960))
        enc = t["ticker"].combine_chunks()
        enc = (enc.chunk(0) if isinstance(enc, pa.ChunkedArray) else enc).dictionary_encode()
        ind = enc.indices.to_numpy(zero_copy_only=False)[q]; nom = enc.dictionary.to_pylist()
        dd, mm = dd[q], mm[q]; cols = [t[c].to_numpy()[q] for c in ("open", "high", "low", "close", "volume")]
        del t
        if not len(q): continue
        cor = np.concatenate([[0], np.flatnonzero(np.diff(ind)) + 1, [len(ind)]])
        for i0, i1 in zip(cor[:-1], cor[1:]):
            tk = nom[ind[i0]]
            if tk != abierto:
                if abierto is not None: cerrar(abierto, partes)
                if tk in vistos: rep += 1
                vistos.add(tk); abierto, partes = tk, []
            partes.append((dd[i0:i1], mm[i0:i1], *[c[i0:i1] for c in cols]))
    if abierto is not None: cerrar(abierto, partes)
    for tk in estado["h"]:
        if tk not in nuevo: nuevo[tk] = np.full((nd, NF), np.nan)
    estado["h"] = {tk: F if (h := estado["h"].get(tk)) is None else np.vstack([h, F])[-16:] for tk, F in nuevo.items() if np.nanmax(np.append(F[:, 4], 0)) > 0}
    # las que faltaban en el mes previo se completan con vacío para que las filas coincidan
    n_tot = min(16, n_prev + nd)
    estado["h"] = {tk: (np.vstack([np.full((n_tot - len(F), NF), np.nan), F]) if len(F) < n_tot else F[-n_tot:]) for tk, F in estado["h"].items()}
    estado["n"] = n_tot
    # recorrido por minuto sólo de las 30 con más volumen relativo de apertura (5, 15 y 30 min) de cada día, y SPY
    if sal["tk"]:
        X = np.array(sal["x"], np.float64); D = np.array(sal["d"]); quedan = set()
        for j in np.unique(D):
            z = np.flatnonzero(D == j)
            for col in (5, 6, 7): quedan |= set(z[np.argsort(-np.nan_to_num(X[z, col]))[:30]].tolist())
        if CFG["ruta_liquidas"]: quedan |= set(np.flatnonzero((X[:, 4] >= 100e6) & (X[:, 5] >= 2) | np.array(sal["etf"])).tolist())
        ip = np.array([i for i in sal["p"] if i in quedan or sal["tk"][i] == "SPY"])
        np.savez_compressed(tmp / f"{CFG['prefijo']}{a}{m:02d}.npz", tk=np.array(sal["tk"]), dia=np.array(ses)[D], x=X.astype(np.float32),
                            g=np.array(sal["g"]), hh=np.array(sal["hh"]), etf=np.array(sal["etf"]), ip=ip, p=np.array([sal["p"][i] for i in ip], np.int16))
    tam = (tmp / f"{CFG['prefijo']}{a}{m:02d}.npz").stat().st_size / 1e6 if sal["tk"] else 0
    lin = dict(mes=f"{a}{m:02d}", bajar=round(t1 - t0), proc=round(time.time() - t1), simbolos=len(vistos), repetidos=rep, sesiones=nd,
               incompletos={str(s): n_spy[k] for s, k, v in zip(ses, claves, validos) if not v}, utiles=int(util.sum()),
               filas=len(sal["tk"]), divisiones=[(t, ses[j], round(x, 2), round(y, 2)) for t, j, x, y in sal["div"]][:12], mb=round(tam, 2))
    with open(tmp / ("bitacora_prueba.jsonl" if prueba else "bitacora.jsonl"), "a") as fh: fh.write(json.dumps(lin) + "\n")
    print(json.dumps(lin), flush=True)


def main():
    tmp = Path(sys.argv[1]); cual = sys.argv[2]
    etf = set()
    for lin in (tmp / "nasdaqtraded.txt").read_text().splitlines()[1:]:
        c = lin.split("|")
        if len(c) > 8 and (c[5] == "Y" or c[7] == "Y"): etf.add(c[1])
    bloques = {"eleccion": ELECCION, "reserva": RESERVA}.get(cual) or [tuple(cual.split("-"))]
    for ini, fin in bloques:
        ms = list(meses(ini, fin))
        # se saltea el bloque ya hecho (16 columnas = versión vigente del resumen)
        if all((q := tmp / f"{CFG['prefijo']}{a}{m:02d}.npz").exists() and np.load(q)["x"].shape[1] == 16 for a, m in ms): continue
        estado = {"h": {}, "n": 0}
        for a, m in ms: correr_mes(a, m, tmp, estado, etf, cual not in ("eleccion", "reserva"))


if __name__ == "__main__":
    main()
