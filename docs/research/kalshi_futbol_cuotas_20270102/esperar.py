"""Orden que espera al precio de las casas más un margen. Uso: python esperar.py <unido.parquet> <operaciones.parquet> <desde aaaa-mm> <hasta aaaa-mm> <salida.json>. K68: sin futuros."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from medir import GRANDES


def res(x):
    if len(x) < 10: return {"n": len(x)}
    r = {"n": len(x), "partidos": x.ev.nunique()}
    for n, c in (("contra el cierre", "v"), ("contra el resultado", "g")):
        y = x[x[c].notna()]; e = y.groupby("ev")[c].agg(["sum", "size"]); m = y[c].mean(); r[n] = round(float(m), 2); r["t " + n.split()[-1]] = round(float(m / (np.sqrt(((e["sum"] - m * e["size"]) ** 2).sum()) / len(y) + 1e-9)), 1)
    return {**r, "pongo": round(float((100 - x.q).mean()), 1), "contratos que pasaron, mediana": float(x.pasa.median())}


def junta(pv):
    """Cuándo se conoce la cuota previa: viernes a las 20 UTC para viernes a lunes, martes a las 20 para el resto."""
    ds = pv.fecha.dt.dayofweek; atras = np.where(ds.isin([4, 5, 6, 0]), (ds - 4) % 7, (ds - 1) % 7); return (pv.fecha - pd.to_timedelta(atras, unit="D")).dt.tz_localize("UTC") + pd.Timedelta(hours=20)


def seg(s): return s.map(lambda t: int(t.timestamp()))


def ordenes(u, t, ancla, desde, m):
    """Vendo a los dos lados a precio justo + m; llena si alguien pagó MÁS que mi precio entre desde y el comienzo."""
    L = []; u = u[u[ancla + "H"].notna()]; ini = seg(u.inicio); a = desde(u); base = u.assign(ini=ini, a=a)
    for lado in ("SI", "NO"):
        s = lado == "SI"; d = base.copy(); p = np.select([d.k == "H", d.k == "D"], [d[ancla + "H"], d[ancla + "D"]], d[ancla + "A"]).astype(float) * 100; c = np.select([d.k == "H", d.k == "D"], [d.cieH, d.cieD], d.cieA).astype(float) * 100
        d["q"] = np.ceil((p if s else 100 - p) + m - 1e-9); d["cierre_justo"] = c if s else 100 - c; d = d[d.q.between(3, 97)]; x = t[t.compra == s].merge(d, on="ticker"); pr = x.p if s else 100 - x.p; x = x[(x.seg >= x.a) & (x.seg < x.ini) & (pr > x.q)]
        y = x.groupby("ticker").agg(pasa=("n", "sum")).join(d.set_index("ticker")); com = np.where(y.liga.isin(GRANDES), 1.75, 0) * y.q * (100 - y.q) / 1e4; gano = ~y.si.astype(bool) if s else y.si.astype(bool); y["g"] = y.q - 100. * ~gano - com; y["v"] = y.q - y.cierre_justo - com; L.append(y.assign(lado=lado).reset_index())
    return pd.concat(L, ignore_index=True)


if __name__ == "__main__":
    u = pd.read_parquet(sys.argv[1]); h = (pd.to_datetime(u.cierre_k, utc=True, format="ISO8601") - u.inicio).dt.total_seconds() / 3600; u = u[h.between(1.6, 4)]; u["mes"] = u.fecha.dt.strftime("%Y-%m"); u = u[u.mes.between(sys.argv[3], sys.argv[4])]; t = pd.read_parquet(sys.argv[2]); S = {}
    A = lambda d: seg(d.inicio) - 600; B = lambda d: np.maximum(seg(junta(d)), seg(d.inicio) - 86400)
    for n, anc, des in (("A", "cie", A), ("B", "pre", B)):
        for m in (2, 1, 3, 4, 6):
            x = ordenes(u, t, anc, des, m); S[f"{n} a {m} centavos"] = res(x)
            if m in (2, 4):
                for z, k in (("ligas grandes", x.liga.isin(GRANDES)), ("resto", ~x.liga.isin(GRANDES)), ("vendo SÍ", x.lado == "SI"), ("vendo NO", x.lado == "NO"), ("empate", x.k == "D")): S[f"   {n} {m}c, {z}"] = res(x[k])
                for me, y in x.groupby("mes"): S[f"   {n} {m}c, mes {me}"] = res(y)
    print("partidos", u.ev.nunique(), "con cuota previa", u[u.preH.notna()].ev.nunique()); print("\n".join(f"{k}: {list(v.values())}" for k, v in S.items())); Path(sys.argv[5]).write_text(json.dumps(S, indent=1, ensure_ascii=False))
