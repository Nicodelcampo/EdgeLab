"""K68: excluye — sólo repasa operaciones ya leídas. Rehace aparte, desde las velas y el VIX crudos: lado, tensión, entrada, stop de 118 puntos y salida. RECORRIDO: motivo, el stop se toca con máximos y mínimos del minuto. Deja afuera las cinco ruedas de octubre de 2020 con el reloj corrido en el archivo crudo (K76, todas DESC). Uso: verificar.py CARPETA_LOCAL [desc]"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent; RAIZ = D.parents[2]


def main(local: Path, desc: bool) -> None:
    x = pd.read_pickle(local / ("CIERRE_DESC.pkl" if desc else "CIERRE_LECTURA.pkl")); x = x[x.bloque.isin(["DESC"] if desc else ["REP", "HOLDOUT"]) & (x.fecha >= 20200101) & ~x.fecha.between(20201019, 20201023)].reset_index(drop=True)
    m = pd.read_parquet(RAIZ / "data/m1nt8/NQ_M1_nonadj_utc.parquet", filters=[("datetime", ">=", pd.Timestamp("2019-12-20")), ("datetime", "<", pd.Timestamp("2026-09-30 22:00"))]); m = m[~m.index.duplicated(keep="last")].sort_index(); t = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); m["d"] = t.year * 10000 + t.month * 100 + t.day; m["mi"] = t.hour * 60 + t.minute; G = {d: g.set_index("mi") for d, g in m[(m.mi >= 570) & (m.mi <= 960)].groupby("d") if d in set(x.fecha)}
    v = pd.read_parquet(RAIZ / "data/m1nt8/cboe_volatility_daily.parquet", columns=["vix_close", "vix9d_close"]).dropna(); F = []
    for f in x.fecha:
        g = G[f]; p = v[pd.to_datetime(v.index) < pd.Timestamp(str(f))].iloc[-1]; lado = np.sign(g.open.get(900, np.nan) - g.open.get(570, np.nan)); r = dict(te=bool(p.vix_close > 22 or p.vix9d_close > p.vix_close), lado=lado, puntos=np.nan); w = g[(g.index >= 902) & (g.index < 955)]
        if len(w) and lado:
            e = w.open.iloc[0]; s = e - lado * 118; to = w[(lado * (w.open - s) <= 0) | ((w.low if lado > 0 else -w.high) <= lado * s)]; z = g[g.index >= 955]; r["puntos"] = lado * ((min(lado * to.open.iloc[0], lado * s) * lado if len(to) else (z.open.iloc[0] if len(z) else w.close.iloc[-1])) - e)
        F.append(r)
    y = pd.DataFrame(F); y["neto"] = 2 * y.puntos - (x.bruto - x.neto); dif = (y.neto - x.neto).abs(); te = y.te.to_numpy()
    out = dict(ruedas=len(x), con_tension=int(te.sum()), tension_igual=round(float((y.te == x.te).mean()), 4), lado_igual=round(float((y.lado == x.lado).mean()), 4), precio_igual=round(float((dif < 1.01).mean()), 4), mayor_diferencia_usd=round(float(dif.max()), 2), neto=round(float(y.neto[te].mean()), 2), neto_sin_tension=round(float(y.neto[~te].mean()), 2))
    a = (x.y * 10 + x.groupby("y").tam.transform(lambda s: pd.qcut(s.rank(method="first"), 3, labels=False))).to_numpy(int); n = y.neto.to_numpy(); n0 = n - pd.Series(n).groupby(a).transform("mean").to_numpy(); az = np.random.default_rng(21); B = []; o = np.argsort(a, kind="stable"); n0, c, a = n0[o], te[o], a[o]
    for _ in range(4000): B.append(n0[c[np.lexsort((az.random(len(a)), a))]].mean())
    out["p_barajando_a_igual_anio_y_tamano"] = round(float((1 + np.sum(np.array(B) >= n0[c].mean())) / 4001), 4); print(json.dumps(out, indent=1))
    if not desc: L = json.loads((D / "RESULTADO.json").read_text())["NUEVOS"]; out["igual_a_lo_leido"] = bool(L["ops"] == out["con_tension"] and abs(L["neto"] - out["neto"]) < .5); print(out["igual_a_lo_leido"]); (D / "VERIFICACION.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__": main(Path(sys.argv[1]), len(sys.argv) > 2)
