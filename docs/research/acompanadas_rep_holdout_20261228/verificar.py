"""K68: excluye — sólo repasa operaciones ya leídas. Rehace aparte, desde las velas crudas: precio y minuto de entrada y de salida, rango medio de 20 días y quién estaba abierto. RECORRIDO: sólo comprueba que cada precio exista en su vela. Uso: verificar.py CARPETA_LOCAL [desc]"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent; RAIZ = D.parents[2]


def main(local: Path, desc: bool) -> None:
    T = pd.read_pickle(local / "ACOMP_TABLAS.pkl"); G = pd.concat(T.values(), ignore_index=True); G = G[(G.bloque == "DESC") == desc]; m = pd.read_parquet(RAIZ / "data/m1nt8/NQ_M1_nonadj_utc.parquet", filters=[("datetime", "<", pd.Timestamp("2026-09-30 22:00"))]); m = m[~m.index.duplicated(keep="last")].sort_index()
    t = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); n = (t + pd.Timedelta(hours=6)).normalize(); m["d"] = n.year * 10000 + n.month * 100 + n.day; mi = t.hour * 60 + t.minute; m["mi"] = np.where(mi >= 1080, mi - 1440, mi); m = m[(m.mi < 1020) & (n.dayofweek < 5)]; k = m.set_index(["d", "mi"]); an = m.groupby("d"); an = (an.high.max() - an.low.min()).rolling(20, min_periods=10).mean().shift(1)
    G = G.assign(me=G.m0 - 360, ms=G.y0 - 360); v = k.reindex(pd.MultiIndex.from_arrays([G.fecha, G.me])); s = k.reindex(pd.MultiIndex.from_arrays([G.fecha, G.ms])); p = k.reindex(pd.MultiIndex.from_arrays([G.fecha, G.ms - 1])); sale = (G.e + G.lado * G.b * G.a).to_numpy(); hay = np.isfinite(s.low.to_numpy()) & (G.y0 >= 0).to_numpy(); ok = (np.fmin(s.low, p.close.to_numpy()).to_numpy() - .3 <= sale) & (sale <= np.fmax(s.high, p.close.to_numpy()).to_numpy() + .3)
    out = dict(entrada_en_su_vela={r: round(float((((v.low.to_numpy() - .3 <= G.e) & (G.e <= v.high.to_numpy() + .3))[(G.regla == r).to_numpy()]).mean()), 3) for r in T}, salida_en_su_vela={r: round(float(ok[hay & (G.regla == r).to_numpy()].mean()), 3) for r in T}, unidad_igual_al_1_por_ciento=round(float((np.abs(an.reindex(G.fecha).to_numpy() / G.a.to_numpy() - 1) < .01).mean()), 3))
    x = G[G.regla.isin(["T", "ORB_NQ"])].reset_index(drop=True); j = x.reset_index().merge(G[["fecha", "regla", "m0", "y0", "lado"]], on="fecha", suffixes=("", "_c")); j = j[(j.regla != j.regla_c) & (j.m0_c < j.m0)]; suma = lambda w: (w.lado_c.groupby([w["index"], w.regla_c]).sum().unstack(fill_value=0).reindex(range(len(x)), fill_value=0).mul(x.lado, axis=0) > 0).any(axis=1).to_numpy()
    con, estricta = suma(j[j.y0_c >= j.m0]), suma(j[j.y0_c > j.m0]); g = x.regla.to_numpy(); d = x.neto.to_numpy(); a = (x.fecha // 10000).to_numpy()

    def dif(w: np.ndarray) -> float: z = [(d[w & (g == r)].mean() - d[~w & (g == r)].mean(), 1 / (1 / (w & (g == r)).sum() + 1 / (~w & (g == r)).sum())) for r in ("T", "ORB_NQ")]; return sum(b * q for b, q in z) / sum(q for _, q in z)

    r = np.random.default_rng(21); az = []; celdas = [np.flatnonzero((a == y) & (g == q)) for y in np.unique(a) for q in ("T", "ORB_NQ")]
    for _ in range(3000):
        w = con.copy()
        for c in celdas: w[c] = r.permutation(con[c])
        az.append(dif(w))
    out |= dict(operaciones=len(x), acompanadas=int(con.sum()), neto=round(float(d[con].mean()), 4), diferencia=round(float(dif(con)), 4), si_la_companera_cierra_en_ese_minuto_no_cuenta=dict(cambian=int((con != estricta).sum()), neto=round(float(d[estricta].mean()), 4), diferencia=round(float(dif(estricta)), 4)), p_barajando_dentro_del_anio=round(float((np.array(az) >= dif(con)).mean()), 4))
    print(json.dumps(out, indent=1))
    if not desc: L = json.loads((D / "RESULTADO.json").read_text())["NUEVOS"]; out["igual_a_lo_leido"] = L["ops"] == out["acompanadas"] and abs(L["neto"] - out["neto"]) < 2e-4 and abs(L["diferencia"] - out["diferencia"]) < 2e-4; print(out["igual_a_lo_leido"]); (D / "VERIFICACION.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__": main(Path(sys.argv[1]), len(sys.argv) > 2)
