"""K68: excluye — sólo repasa operaciones ya leídas. Rehace aparte: el lado y el tamaño, con otra cuenta y a mano, desde los factores guardados; y entrada, stop de 0,75 rangos y salida, desde las velas crudas. RECORRIDO: motivo, el stop se toca con máximos y mínimos del minuto. Deja afuera las cinco ruedas de octubre de 2020 con el reloj corrido en el archivo crudo (K76, todas DESC). Uso: verificar.py CARPETA_LOCAL [desc]"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent; RAIZ = D.parents[2]


def lados(local: Path) -> pd.DataFrame:
    P = {}
    for h in ("0031", "0131", "0201", "0231", "0301"):
        z = np.load(local / f"factores_{h}.npz"); ses, d, y, W = z["ses"], z["d"], z["y"], z["W"].astype(float); an = ses // 10000; p = np.full(len(ses), np.nan)
        for a in np.unique(an):
            e = d & (an < a)
            if e.sum() >= 800: U, s, V = np.linalg.svd(W[e], full_matrices=False); p[an == a] = W[an == a] @ (V.T @ (s / (s ** 2 + 10. * W.shape[1]) * (U.T @ (y[e] - y[e].mean()))))
        r = np.full(len(p), np.nan); antes: list[float] = []
        for i in range(len(p)):
            if len(antes) >= 60 and np.isfinite(p[i]): r[i] = p[i] / np.mean(np.square(antes)) ** .5
            if d[i] and np.isfinite(p[i]): antes.append(p[i])
        P[h] = pd.Series(r, ses)
    acu = pd.concat(P, axis=1).reindex(ses).mean(axis=1, skipna=False).to_numpy(); F = []; hist: list[float] = []
    for i in range(len(ses)):
        v = np.array(hist[-250:]); v = v[np.isfinite(v)]; m = np.median(v) if len(v) >= 60 else np.nan; F.append((ses[i], np.sign(acu[i]) if abs(acu[i]) >= m else 0., np.clip(abs(acu[i]) / m, .5, 2.)))
        if d[i]: hist.append(abs(acu[i]))
    return pd.DataFrame(F, columns=["fecha", "lado_v", "w_v"])


def main(local: Path, desc: bool) -> None:
    x = pd.read_pickle(local / ("ORO_DESC.pkl" if desc else "ORO_LECTURA.pkl")); x = x[x.bloque.isin(["DESC"] if desc else ["REP", "HOLDOUT"]) & (x.fecha >= 20200101) & ~x.fecha.between(20201019, 20201023)].reset_index(drop=True); L = lados(local); x = x.merge(L, on="fecha", how="left")
    m = pd.read_parquet(RAIZ / "data/m1nt8/GC_M1_nonadj_utc.parquet", filters=[("datetime", ">=", pd.Timestamp("2019-12-20")), ("datetime", "<", pd.Timestamp("2026-09-30 22:00"))]); m = m[~m.index.duplicated(keep="last")].sort_index(); t = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); m["d"] = t.year * 10000 + t.month * 100 + t.day; m["mi"] = t.hour * 60 + t.minute; G = {d: g.set_index("mi") for d, g in m[(m.mi >= 181) & (m.mi <= 970)].groupby("d") if d in set(x.fecha)}; F = []
    for r in x.itertuples():
        g = G[r.fecha]; w = g[(g.index >= 181) & (g.index < 955)]; e = w.open.iloc[0]; s = e - r.lado_v * .75 * r.u; to = w[(w.low <= s) if r.lado_v > 0 else (w.high >= s)]; z = g[g.index >= 955]
        px = (min(to.open.iloc[0], s) if r.lado_v > 0 else max(to.open.iloc[0], s)) if len(to) else (z.open.iloc[0] if len(z) else w.close.iloc[-1]); F.append(r.lado_v * (px - e) / r.u)
    n = np.array(F) - x.costo.to_numpy(); w = x.w_v.to_numpy(); dif = np.abs(n - x.neto.to_numpy()); az = np.random.default_rng(21); me, i = np.unique(x.fecha // 100, return_inverse=True); A = np.stack([np.bincount(i, v, len(me)) for v in (n * w, w)], 1); B = A[az.integers(0, len(A), (5000, len(A)))].sum(1)
    out = dict(ops=len(x), dias_que_opera_la_cuenta_aparte=int(((L.lado_v != 0) & L.fecha.isin(x.fecha)).sum()), lado_igual=round(float((x.lado_v == x.lado).mean()), 4), tamano_igual=round(float((np.abs(x.w_v - x.w) < 1e-3).mean()), 4), precio_igual=round(float((dif < 2e-3).mean()), 4), mayor_diferencia=round(float(dif.max()), 4), neto=round(float((n * w).sum() / w.sum()), 4), p=round(float((1 + (B[:, 0] <= 0).sum()) / 5001), 4)); print(json.dumps(out, indent=1))
    if not desc: q = json.loads((D / "RESULTADO.json").read_text(encoding="utf-8"))["NUEVOS"]; out["igual_a_lo_leido"] = bool(q["ops"] == out["ops"] and abs(q["neto"] - out["neto"]) < 2e-3); print(out["igual_a_lo_leido"]); (D / "VERIFICACION.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__": main(Path(sys.argv[1]), len(sys.argv) > 2)
