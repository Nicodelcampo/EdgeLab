"""Comprar en Kalshi lo que está más barato que en las casas. Uso: python medir.py <unido.parquet> <operaciones.parquet> <desde aaaa-mm> <hasta aaaa-mm> <salida.json>. K68: sin futuros."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

GRANDES = ("E0", "SP1", "I1", "D1", "F1")


def res(x):
    if len(x) < 10: return {"n": len(x)}
    e = x.groupby("ev").g.agg(["sum", "size"]); c = x.g.mean(); se = np.sqrt(((e["sum"] - c * e["size"]) ** 2).sum()) / len(x) + 1e-9; k = e["sum"].sort_values(ascending=False)
    return {"n": len(x), "partidos": len(e), "centavos": round(float(c), 2), "t": round(float(c / se), 1), "esperado": round(float(x.v.mean()), 2), "precio": round(float(x.q.mean()), 1), "% puesto": round(float(x.g.sum() / x.q.sum() * 100), 1), "sin los 10 mejores": round(float(x[~x.ev.isin(k.index[:10])].g.mean()), 2), "contratos": float(x.n.median())}


def compras(u, t, a, z, cuota="cie"):
    """Primera compra ajena de SÍ y de NO entre a y z segundos antes del comienzo: el precio que se paga cruzando la punta. Una por contrato y lado."""
    d = t.merge(u, on="ticker"); f = d.inicio.astype("int64") // 10 ** {"ns": 9, "us": 6, "ms": 3, "s": 0}[d.inicio.dt.unit] - d.seg; d = d[(f <= a) & (f >= z)].sort_values("seg", kind="stable"); d["lado"] = np.where(d.compra, "SI", "NO"); d = d.groupby(["ticker", "lado"], as_index=False).first()
    p = np.select([d.k == "H", d.k == "D"], [d[cuota + "H"], d[cuota + "D"]], d[cuota + "A"]).astype(float) * 100; si = d.lado == "SI"; d["q"] = np.where(si, d.p, 100 - d.p); d["justo"] = np.where(si, p, 100 - p); d["com"] = 7 * d.q * (100 - d.q) / 1e4; d["v"] = d.justo - d.q - d.com; d["g"] = 100. * np.where(si, d.si, ~d.si.astype(bool)) - d.q - d.com; return d[d.justo.notna() & d.q.between(2, 98)]


if __name__ == "__main__":
    u = pd.read_parquet(sys.argv[1]); h = (pd.to_datetime(u.cierre_k, utc=True, format="ISO8601") - u.inicio).dt.total_seconds() / 3600; u = u[h.between(1.6, 4)]; u["mes"] = u.fecha.dt.strftime("%Y-%m"); u = u[u.mes.between(sys.argv[3], sys.argv[4])]; t = pd.read_parquet(sys.argv[2]); S = {}; x = compras(u, t, 600, 0)
    S["principal: 2 centavos o más, últimos 10 minutos"] = res(x[x.v >= 2]); S["control: todo, sin pedir diferencia"] = res(x)
    for a, b in ((-99, -5), (-5, -3), (-3, -1), (-1, 0), (0, 1), (1, 2), (2, 4), (4, 99)): S[f"diferencia {a} a {b}"] = res(x[(x.v >= a) & (x.v < b)])
    for n, m in (("ligas grandes", x.liga.isin(GRANDES)), ("resto", ~x.liga.isin(GRANDES)), ("compro SÍ", x.lado == "SI"), ("compro NO", x.lado == "NO"), ("empate", x.k == "D"), ("equipo", x.k != "D")): S["2 centavos, " + n] = res(x[m & (x.v >= 2)]); S["1 centavo, " + n] = res(x[m & (x.v >= 1)])
    for me, y in x.groupby("mes"): S["2 centavos, mes " + me] = res(y[y.v >= 2])
    # cuotas de otro partido de la misma liga
    w = u.copy(); e = w.drop_duplicates("ev"); az = np.random.default_rng(7); otro = dict(zip(e.ev, e.groupby("liga").ev.transform(lambda s: az.permutation(s.values)))); tabla = e.set_index("ev")[["cieH", "cieD", "cieA"]]; w[["cieH", "cieD", "cieA"]] = tabla.loc[w.ev.map(otro)].values; y = compras(w, t, 600, 0); S["placebo: cuotas de otro partido"] = res(y[y.v >= 2])
    for n, a, b in (("1 h a 10 min", 3600, 600), ("3 a 1 h", 10800, 3600)): y = compras(u, t, a, b); S[f"cuota de cierre contra {n} (mira adelante)"] = res(y[y.v >= 2])
    # la cuota previa se junta viernes (fin de semana) o martes (resto) a la tarde: se usa desde las 20 UTC de ese día
    pv = u[u.preH.notna()].copy(); ds = pv.fecha.dt.dayofweek; atras = np.where(ds.isin([4, 5, 6, 0]), (ds - 4) % 7, (ds - 1) % 7); junta = (pv.fecha - pd.to_timedelta(atras, unit="D")).dt.tz_localize("UTC") + pd.Timedelta(hours=20)
    for n, a, b in (("24 a 1 h", 24, 1), ("últimos 10 min", 1 / 6, 0)):
        ok = pv.inicio - pd.Timedelta(hours=a) >= junta; y = compras(pv[ok], t, int(a * 3600), int(b * 3600), "pre"); S[f"segunda, cuota previa: {n}"] = res(y[y.v >= 2]); S[f"  control {n}"] = res(y)
    # ¿quién explica mejor el resultado? error cuadrático de la cuota y del precio de Kalshi
    y = x[x.lado == "SI"]; o = y.si.astype(float) * 100; S["error cuadrático"] = {"cuota": round(float(((y.justo - o) ** 2).mean()), 1), "Kalshi": round(float(((y.q - o) ** 2).mean()), 1), "diferencia media en centavos": round(float((y.q - y.justo).mean()), 2), "desvío": round(float((y.q - y.justo).std()), 2)}
    print("partidos", u.ev.nunique()); print("\n".join(f"{k}: {v}" for k, v in S.items())); Path(sys.argv[5]).write_text(json.dumps(S, indent=1, ensure_ascii=False))
