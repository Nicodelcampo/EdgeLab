"""¿El desequilibrio entre compras y ventas agresivas de las horas previas anticipa las horas siguientes, en el mismo mercado o en otro? Uso: flujo.py <carpeta de salida>.
Resultados sólo de sesiones DESC; las demás entran únicamente como pasado del rango medio y del puesto. Entra en la apertura del minuto siguiente a la hora de decisión.
K68: excluye — cada operación entra y sale en la misma sesión y el mismo contrato (el de más volumen)."""
import sys
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.costos import friccion_rt_puntos
from edgelab.holdout import a5_bloque

RAIZ = Path(__file__).resolve().parents[3]
TICK = dict(ES=.25, NQ=.25, YM=1., RTY=.1, GC=.1, **{"6E": .00005, "6B": .0001, "6J": .0000005}, ZB=1 / 32, MBT=5.); COSTO = dict(ES="MES", NQ="MNQ", YM="MYM", RTY="M2K", GC="MGC", ZB="ZB", MBT="MBT", **{"6E": "6E", "6B": "6B", "6J": "6J"}); MK = list(TICK)
m = lambda h: (int(h[:2]) * 60 + int(h[3:]) - 1080) % 1440          # minutos desde las 18:00 de Nueva York
HORAS = ("21:00", "03:00", "08:20", "09:30", "10:00", "10:30", "12:00", "14:00", "15:00"); VENTANAS = (30, 60, 180, 9999); SALIDAS = (60, 180, 9999); CIERRE = m("15:55")


def mercado(s: str) -> dict:
    p = RAIZ / "data" / ("zonas_ticks" if s in ("ES", "NQ") else "flujo_60s") / f"{s}__60s.parquet"; d = pd.read_parquet(p, columns=["session_date", "contract", "bucket_utc_ns", "open", "high", "low", "close", "volume", "signed_volume"])
    d["f"] = d.session_date.astype(str).str.replace("-", "").astype(int); v = d.groupby(["f", "contract"]).volume.sum().reset_index().sort_values("volume").drop_duplicates("f", keep="last"); d = d.merge(v[["f", "contract"]], on=["f", "contract"])
    t = pd.to_datetime(d.bucket_utc_ns, utc=True).dt.tz_convert("America/New_York"); d["mi"] = (t.dt.hour * 60 + t.dt.minute - 1080) % 1440; ses = np.sort(d.f.unique()); i = np.searchsorted(ses, d.f); M = {"ses": ses}
    for k in ("open", "close", "volume", "signed_volume"): X = np.full((len(ses), 1440), np.nan); X[i, d.mi] = d[k]; M[k] = X
    g = d.groupby("f"); r = (g.high.max() - g.low.min()).to_numpy(float); M["u"] = pd.Series(r).shift(1).rolling(20, min_periods=10).mean().to_numpy(); return M


def puesto(x: np.ndarray, n: int = 60) -> np.ndarray:
    """Puesto entre las 60 sesiones anteriores, de −1 a 1."""
    return np.array([np.nan if not np.isfinite(x[i]) or (w := x[max(0, i - n):i][np.isfinite(x[max(0, i - n):i])]).size < 20 else 2 * ((w < x[i]).mean() + (w == x[i]).mean() / 2) - 1 for i in range(len(x))])


def armar(todas: np.ndarray) -> tuple[dict, dict]:
    """Señales (mercado, hora, ventana, clase) y resultados (mercado, hora, salida) → bruto y costo por sesión, sobre el mismo calendario."""
    S, R = {}, {}
    for s in MK:
        M = mercado(s); q = np.searchsorted(todas, M["ses"]); O, C, V, F, u = M["open"], M["close"], np.nan_to_num(M["volume"]), np.nan_to_num(M["signed_volume"]), M["u"]; cv, cf = (np.c_[np.zeros(len(V)), z.cumsum(1)] for z in (V, F)); ult = pd.DataFrame(C).ffill(axis=1).to_numpy(); desc = np.array([a5_bloque(int(x)) == "DESC" for x in M["ses"]])
        en = lambda x: (lambda y: (y.__setitem__(q, x), y)[1])(np.full(len(todas), np.nan)); prim = lambda k: pd.DataFrame(O[:, k:k + 6]).bfill(axis=1).iloc[:, 0].to_numpy()
        for h in HORAS:
            k = m(h); e = prim(k)
            for w in VENTANAS:
                a = max(0, k - w)
                if w != 9999 and a == 0: continue
                fl = puesto((cf[:, k] - cf[:, a]) / np.where(cv[:, k] - cv[:, a] > 0, cv[:, k] - cv[:, a], np.nan)); pr = puesto((ult[:, k - 1] - prim(a)) / u); S[s, h, w, "flujo"] = en(fl); S[s, h, w, "precio"] = en(pr); S[s, h, w, "flujo sin precio"] = en(fl - pr)
            for z in SALIDAS:
                b = min(k + z, CIERRE)
                if z != 9999 and k + z >= CIERRE: continue
                x = (prim(b) - e) / u; x[~desc] = np.nan; R[s, h, z] = (en(x), en(np.where(desc, friccion_rt_puntos(COSTO[s], "base") / TICK[s] / u, np.nan)))
    return S, R


def tstat(S: np.ndarray, X: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Operar a favor del signo cuando la señal está en el 40 % más extremo de cada lado: media bruta, t y cantidad."""
    d = np.where(np.abs(S) > .4, np.sign(S), np.nan) * X; n = np.isfinite(d).sum(0); mu = np.nanmean(d, 0); return mu, mu / np.nanstd(d, 0, ddof=1) * np.sqrt(n), n


if __name__ == "__main__":
    todas = np.unique(np.concatenate([mercado(s)["ses"] for s in MK])); S, R = armar(todas); P = []
    for (s, h, w, c), (t, z) in product(S, [(t, z) for t in MK for z in SALIDAS]):
        if (t, h, z) in R and (s == t or c == "flujo"): P.append((s, h, w, c, t, z))
    A = np.stack([S[p[:4]] for p in P], 1); X = np.stack([R[p[4], p[1], p[5]][0] for p in P], 1); K = np.stack([R[p[4], p[1], p[5]][1] for p in P], 1); mu, t, n = tstat(A, X)
    T = pd.DataFrame(P, columns="origen hora ventana senal mercado salida".split()).assign(dias=n, bruto=mu, t=t, costo=np.nanmean(K, 0)); corte = np.median(todas[np.isfinite(X).any(1)])
    for q, z in (("mitad1", todas <= corte), ("mitad2", todas > corte)): T[q] = tstat(A[z], X[z])[0]
    T["sentido"] = np.sign(T.bruto); T["neto"] = T.bruto.abs() - T.costo; ok = (T.dias >= 30).to_numpy(); G = np.random.default_rng(3).choice(np.arange(10, len(todas) - 10), 60, replace=False); L = []
    for g in G: y = tstat(np.roll(A, g, 0), X)[1]; y[tstat(np.roll(A, g, 0), X)[2] < 30] = np.nan; L.append(y)
    Y = np.array(L); prop = (T.origen == T.mercado).to_numpy(); pd.set_option("display.width", 230, "display.max_columns", 30); print("sesiones", len(todas), "celdas", int(ok.sum()))
    for nom, q in {"flujo propio": prop & (T.senal == "flujo"), "flujo sin precio": T.senal == "flujo sin precio", "precio solo": T.senal == "precio", "flujo de otro": ~prop}.items():
        q = np.asarray(q) & ok; a = T.t[q].abs(); mx = np.nanmax(np.abs(Y[:, q]), 1); m2 = np.nanmean(np.abs(Y[:, q]) > 2, 1); print(f"{nom}: {q.sum()} celdas; |t|>2 {(a > 2).mean():.3f} (corridas {m2.mean():.3f}, 95 % {np.quantile(m2, .95):.3f}); t máx {a.max():.2f} (corridas mediana {np.median(mx):.2f}, 95 % {np.quantile(mx, .95):.2f}); netas positivas {(T.neto[q] > 0).mean():.2f}; sentido medio {T.bruto[q].mean():+.4f}")
        z = T[q & (T.neto > 0) & (T.mitad1 * T.mitad2 > 0)]; print(z.reindex(z.t.abs().sort_values(ascending=False).index).head(8).round(3).to_string(index=False))
    T.round(5).to_csv(Path(sys.argv[1]) / "FLUJO.csv", index=False, lineterminator="\n")
